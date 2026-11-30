#!/usr/bin/env bash
#
# One cycle of the daily forecast on simit-server: run, checks and surface map.
#
# The case is written by build_forecast_forcing.py on the machine of the
# forcing and copied to $FC/<case> together with the scripts it needs, in
# $FC/<case>/scripts, so that a cycle never rewrites a launcher that another
# run is reading. A restarted case reads the restart files of the earlier
# cycle at its start through the relative path ../<earlier case>/output, so all
# cases lie side by side in $FC, and they are partitioned here into the same
# N = 12 domains, which on one machine gives the same partition and makes the
# restart of one cycle fit the next.
#
# After the run the partitioned map is merged into the surface file of the
# portal (extract_surface_map.py), on which the checks are made. STATUS in the
# case directory ends as ok, or as failed with the reason.
#
# Usage, on simit-server:
#     bash forecast_cycle_simit.sh <case> <earlier case|cold>
#
set -uo pipefail
CASE=$1; PREV=$2
FC=/storage/ciceromartinsjr/MaltaDT/forecast
D=$FC/$CASE
N=12
PY=$HOME/miniconda3/envs/stagnone_extract/bin/python
fail() { echo "failed: $*" > "$D/STATUS"; echo "$(date -Is) failed: $*"; exit 3; }
mountpoint -q /storage || { echo "/storage not mounted"; exit 3; }
echo running > "$D/STATUS"
find "$D" -maxdepth 2 -type f \( -name '*.mdu' -o -name '*.ext' -o -name '*.sh' -o -name '*.xyn' \) \
    -exec sed -i 's/\r$//' {} +

if [[ $PREV != cold ]]; then
    MDU="$D/$CASE.mdu"
    RST="$(grep -i '^restartFile' "$MDU" | cut -d= -f2 | tr -d '[:space:]')"
    STAMP="$(grep -i '^restartDateTime' "$MDU" | cut -d= -f2 | tr -d '[:space:]')"
    [[ -n "$RST" && -n "$STAMP" ]] || fail "no restart declared in $CASE.mdu"
    DATE="${STAMP:0:8}_${STAMP:8:6}"
    # FM inserts the rank of the partition before the date of the restart name
    for k in $(seq 0 $((N - 1))); do
        f="$D/${RST/_${DATE}/_$(printf %04d "$k")_${DATE}}"
        [[ -f "$f" ]] || fail "restart file missing: $f"
    done
fi
echo "$(date -Is) cycle $CASE from $PREV"

# run_fm_simit.sh leaves with 2 when the cores of socket 0 are taken
t0=$(date +%s)
while :; do
    bash "$D/scripts/run_fm_simit.sh" "$D" "$N" > "$D/launch.log" 2>&1
    rc=$?
    [[ $rc -eq 2 ]] || break
    echo "$(date -Is) no free cores, waiting"; sleep 600
done
t1=$(date +%s)
grep -q 'Computation finished' "$D/output/${CASE}_0000.dia" 2>/dev/null \
    || fail "run did not finish (launcher exit $rc, $((t1 - t0)) s): $(grep -m1 -hE '\*\* ERROR|forrtl' "$D/output/${CASE}_0000.dia" "$D/run.log" 2>/dev/null | cut -c1-200)"
echo "$(date -Is) run finished, wall $((t1 - t0)) s"

# the page of the portal shows the cycle from D - 1 day, as the Stagnone forecast does
C8=${CASE##*_fc}
"$PY" "$D/scripts/extract_surface_map.py" "$D" --start "$(date -ud "$C8 -1 day" +%Y-%m-%d)" \
    > "$D/extract.log" 2>&1 \
    || fail "surface map, see extract.log"
"$PY" - "$D/output/${CASE}_surface_map.nc" > "$D/checks.log" 2>&1 <<'PY' || fail "checks: $(tail -1 "$D/checks.log")"
import sys
import numpy as np, xarray as xr
x = xr.open_dataset(sys.argv[1])
wet = x['mesh2d_waterdepth'] > 0.1
s1 = float(np.abs(x['mesh2d_s1'].where(wet)).max())
t = x['mesh2d_tem1'].where(wet)
s = x['mesh2d_sa1'].where(wet)
u = float(np.hypot(x['mesh2d_ucx'], x['mesh2d_ucy']).where(wet).max())
print(f's1 max {s1:.2f} m, top T {float(t.min()):.1f} to {float(t.max()):.1f} C, '
      f'top S {float(s.min()):.1f} to {float(s.max()):.1f}, top speed max {u:.2f} m/s')
if s1 > 2: sys.exit(f'water level {s1:.2f} m')
if float(t.min()) < 5 or float(t.max()) > 35: sys.exit('temperature out of 5 to 35 C')
if float(s.min()) < 30 or float(s.max()) > 42: sys.exit('salinity out of 30 to 42')
print('checks ok')
PY
echo ok > "$D/STATUS"
echo "$(date -Is) cycle $CASE ok, $(tail -2 "$D/checks.log" | head -1)"
