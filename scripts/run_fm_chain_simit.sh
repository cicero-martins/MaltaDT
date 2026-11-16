#!/usr/bin/env bash
#
# Run two D-Flow FM cases in sequence on simit-server, the second starting
# from the restart file of the first.
#
# The cases are those written by build_hindcast_v02.py with --stop-at and with
# --restart-from. The second is started only when the first has written the
# restart file named in the MDU of the second for every partition, so that a
# first case ended by an error does not leave the second to fail on its own.
# Each case is partitioned by run_fm_simit.sh in its own directory, and the
# partitions agree, since on one machine the same mesh and number of domains
# give the same partition.
#
# Both cases must write the output for D-Water Quality or neither, since
# waqInterval changes the numbering of the flow nodes and FM refuses a restart
# file whose numbering differs (flownode mismatches).
#
# Usage, on simit-server, from ~/MaltaDT:
#     bash scripts/run_fm_chain_simit.sh <first_case_dir> <second_case_dir> <n_partitions>
#
set -euo pipefail

FIRST="$(realpath "$1")"
SECOND="$(realpath "$2")"
N="$3"
HERE="$(dirname "$(realpath "$0")")"

# The MDU written on Windows ends its lines with a carriage return
MDU="$SECOND/$(basename "$SECOND").mdu"
RST="$(grep -i '^restartFile' "$MDU" | cut -d= -f2 | tr -d '[:space:]')"
STAMP="$(grep -i '^restartDateTime' "$MDU" | cut -d= -f2 | tr -d '[:space:]')"
[[ -n "$RST" && -n "$STAMP" ]] || { echo "ERROR: no restart declared in $MDU"; exit 3; }
DATE="${STAMP:0:8}_${STAMP:8:6}"

bash "$HERE/run_fm_simit.sh" "$FIRST" "$N"

# FM inserts the rank of the partition before the date of the restart name
for k in $(seq 0 $((N - 1))); do
    if [[ "$N" -gt 1 ]]; then
        f="$SECOND/${RST/_${DATE}/_$(printf %04d "$k")_${DATE}}"
    else
        f="$SECOND/$RST"
    fi
    [[ -f "$f" ]] || { echo "ERROR: restart file missing, second case not started: $f"; exit 7; }
done

bash "$HERE/run_fm_simit.sh" "$SECOND" "$N"
