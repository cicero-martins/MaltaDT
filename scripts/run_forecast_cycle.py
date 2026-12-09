"""Daily forecast cycle: forcing and case on this machine, run on simit.

The cycle of date D (UTC) runs from D - 2 days to D + 2 days, restarted from
the latest earlier cycle whose run ended ok and wrote a restart at D - 2 days.
With no such cycle the run starts cold on D - 5 days, so that the first four
days are spin-up, the length after which the hindcasts of 2026 agree with the
HF radar (docs/hfr_calypso_validation.md). Only cycles on a mesh of the same
nodes and faces as MESH (RESTART_MESHES) are restart candidates, so a change to
a mesh of other topology starts the chain cold. v03m differs from v03 in the
bed level alone, and a restart written on v03 starts a run on v03m with the
bed of v03m (docs/autotimestep_level_spikes.md, Section 8). The forcing and the case are built
here by build_forecast_forcing.py, the case is copied to simit with the
scripts it needs, and forecast_cycle_simit.sh is launched there in the
background; the machine here does not wait for the run.

When the products of the day are not yet out (CMEMS publishes around 06 UTC,
the 00 UTC IFS run is complete around 08 UTC), the forcing step is retried
every 30 min for up to 6 h.

The forcing downloads of a cycle are removed once its case is written, and
the local cases of all but the latest seven cycles once a new one is built.

Log in data/forecast/logs/<cycle>.log.

    python run_forecast_cycle.py              # cycle of today (UTC)
    python run_forecast_cycle.py --cycle 2026-11-30 [--cold]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
REMOTE = "simit"
FC = "/storage/ciceromartinsjr/MaltaDT/forecast"
OUT = ROOT / "model" / "forecast"
BEFORE, AFTER, COLD_BEFORE = 2, 2, 5
RETRY_EVERY_S, RETRY_FOR_H = 1800, 6
KEEP_LOCAL = 7                        # local cases kept, one per cycle
MESH = "v03m"                         # bed level as the median over the area of each node
RESTART_MESHES = ("v03m", "v03")      # meshes of the same nodes and faces, whose restarts serve MESH
SCRIPTS = ("forecast_cycle_simit.sh", "run_fm_simit.sh", "extract_surface_map.py")
LOG = None


def log(msg):
    line = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%SZ} {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def ssh(cmd, check=True):
    r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=30", "-o", "LogLevel=ERROR",
                        REMOTE, cmd], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"ssh failed ({r.returncode}): {cmd}\n{r.stderr.strip()}")
    return r.stdout.strip()


def case_name(start, stop, cycle):
    return f"{MESH}_3d20s_{start:%m%d}_{stop:%m%d}_fc{cycle:%Y%m%d}"


def earlier_cycle(start):
    """Case and zos offset of the latest earlier cycle on RESTART_MESHES that wrote a restart at `start`."""
    s8 = f"{start:%Y%m%d}"
    dirs = " ".join(f"{FC}/{m}_3d20s_*_fc2*" for m in RESTART_MESHES)
    # newest cycle first, by the date after _fc
    out = ssh(f"for c in $(ls -1d {dirs} 2>/dev/null | awk -F_fc '{{print $NF, $0}}' "
              f"| sort -r | cut -d' ' -f2); do "
              f'[ "$(cat $c/STATUS 2>/dev/null)" = ok ] && '
              f"ls $c/output/$(basename $c)_0000_{s8}_000000_rst.nc >/dev/null 2>&1 "
              f"&& {{ basename $c; cat $c/case.json; break; }}; done", check=False)
    if not out:
        return None, None
    name, _, js = out.partition("\n")
    return name.strip(), json.loads(js)["zos_offset"]


def prune_local(keep_case):
    """Local cases of all but the latest KEEP_LOCAL cycles are removed; the runs
    themselves stay on simit."""
    cases = sorted((p for p in OUT.glob("*_fc2*") if p.is_dir()), key=lambda p: p.name.rsplit("_fc", 1)[1])
    for p in cases[:-KEEP_LOCAL]:
        if p.name != keep_case:
            shutil.rmtree(p, ignore_errors=True)
            log(f"local case {p.name} removed")


def main():
    global LOG
    ap = argparse.ArgumentParser()
    ap.add_argument("--cycle", default=f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d}")
    ap.add_argument("--cold", action="store_true", help="start cold even if a restart exists")
    a = ap.parse_args()
    cycle = dt.date.fromisoformat(a.cycle)
    c8 = f"{cycle:%Y%m%d}"
    (ROOT / "data/forecast/logs").mkdir(parents=True, exist_ok=True)
    LOG = ROOT / f"data/forecast/logs/{c8}.log"

    state = ssh(f"cat {FC}/*_fc{c8}/STATUS 2>/dev/null", check=False)
    if state in ("ok", "running"):
        log(f"cycle {cycle} already {state} on simit, nothing to do")
        return 0
    start = cycle - dt.timedelta(days=BEFORE)
    stop = cycle + dt.timedelta(days=AFTER)
    prev, offset = (None, None) if a.cold else earlier_cycle(start)
    if prev is None:
        start = cycle - dt.timedelta(days=COLD_BEFORE)
    case = case_name(start, stop, cycle)
    log(f"cycle {cycle}: {case}, " + (f"restart from {prev}, zos offset {offset:+.3f} m" if prev
                                       else "cold start"))

    args = [PY, "-u", str(ROOT / "scripts/build_forecast_forcing.py"), "--mesh", MESH, "--start", f"{start}",
            "--stop", f"{stop}", "--cycle", f"{cycle}"]
    if prev:
        args += ["--restart-from", prev, "--zos-offset", f"{offset}"]
    t_end = time.time() + RETRY_FOR_H * 3600
    while True:
        r = subprocess.run(args, capture_output=True, text=True, cwd=ROOT)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(r.stdout[-20000:] + r.stderr[-5000:])
        if r.returncode == 0 and (OUT / case / "case.json").exists():
            log("forcing and case built")
            prune_local(case)
            break
        tail = (r.stderr.strip() or r.stdout.strip()).splitlines()[-1:] or ["?"]
        if time.time() > t_end:
            log(f"forcing failed for {RETRY_FOR_H} h, giving up: {tail[0]}")
            return 2
        log(f"forcing not ready ({tail[0][:200]}), retry in {RETRY_EVERY_S // 60} min")
        time.sleep(RETRY_EVERY_S)

    ssh(f"rm -rf {FC}/{case} && mkdir -p {FC}")
    for cmd in (["scp", "-q", "-o", "BatchMode=yes", "-r", str(OUT / case), f"{REMOTE}:{FC}/"],
                ["scp", "-q", "-o", "BatchMode=yes"] + [str(ROOT / "scripts" / s) for s in SCRIPTS]
                + [f"{REMOTE}:{FC}/{case}/scripts/"]):
        if cmd[-1].endswith("/scripts/"):
            ssh(f"mkdir -p {FC}/{case}/scripts")
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            log(f"copy to simit failed: {r.stderr.strip()}")
            return 3
    ssh(f"sed -i 's/\\r$//' {FC}/{case}/scripts/*.sh")
    # the subshell detaches the job from the ssh session, which otherwise waits for the run
    ssh(f"cd {FC}/{case} && (setsid nohup bash scripts/forecast_cycle_simit.sh {case} {prev or 'cold'} "
        f"> {FC}/{case}/cycle.log 2>&1 < /dev/null &)")
    time.sleep(30)
    log("launched on simit: " + ssh(f"tail -n 2 {FC}/{case}/cycle.log; cat {FC}/{case}/STATUS", check=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
