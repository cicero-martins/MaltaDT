"""Forecast page of the hindcast portal, from the latest cycle of the daily chain.

The cycle of date D (forecast_cycle_simit.sh) writes on simit the surface file
of its run from D - 1 day onwards. This script copies it beside the case
written here by build_forecast_forcing.py, regrids it and builds the page with
the builder of the hindcast page (build_hindcast_portal.configure), under
forecast/ in the portal of the hindcast, where the row of buttons of every
page leads to it. Against the hindcast page:

  frames before D 00:00 come from the analysis forcing of the cycle and are
    labelled as analysis, the others as forecast, and the page opens at the
    frame nearest to the time of the build;
  the wind panel shows the IFS wind of the cycle at the BLUE buoy, linear in
    time between the hours of the forcing, as the model reads it;
  the stations carry the model alone.

The page is published with the rest of the portal by publish_longwave_portal.py.

    python build_forecast_portal.py                  # latest cycle with STATUS ok
    python build_forecast_portal.py --cycle 20261130
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_hindcast_portal as bh  # noqa: E402

ROOT = bh.ROOT
REMOTE = "simit"
FC = "/storage/ciceromartinsjr/MaltaDT/forecast"
LOCAL = ROOT / "model" / "forecast"
PORTAL = bh.OUT / "v03_3d20s_0722_0801_uv_thd"
BLUE = (14.5388, 35.9294)
SHOWN_BEFORE = pd.Timedelta("1D")     # the page starts at D - 1 day


def ssh(cmd: str) -> str:
    return subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "LogLevel=ERROR", REMOTE, cmd],
                          capture_output=True, text=True, check=True).stdout.strip()


def latest_ok(cycle: str | None) -> str:
    pattern = f"*_fc{cycle}" if cycle else "*_fc2*"
    out = ssh(f"cd {FC} && for c in {pattern}; do grep -qx ok $c/STATUS 2>/dev/null && echo $c; done "
              "| awk -F_fc '{print $NF, $0}' | sort | tail -1 | cut -d' ' -f2")
    if not out:
        sys.exit(f"no cycle {cycle or ''} with STATUS ok on simit")
    return out


def wind_loader(case_dir: Path):
    """IFS wind of the case at the BLUE buoy at the frames of the page."""
    def load(times):
        uv = []
        for key in ("u10", "v10"):
            da = xr.open_dataset(case_dir / f"era5_{key}.nc")[key]
            da = da.interp(longitude=BLUE[0], latitude=BLUE[1]).interp(time=times)
            uv.append([None if not np.isfinite(x) else round(float(x), 2) for x in da.values])
        return {"u": uv[0], "v": uv[1]}
    return load


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cycle", help="YYYYMMDD; default the latest cycle with STATUS ok")
    ap.add_argument("--portal", type=Path, default=PORTAL, help="portal of the hindcast")
    a = ap.parse_args(argv)
    case = latest_ok(a.cycle)
    d = pd.Timestamp(case.rsplit("_fc", 1)[1])
    case_dir = LOCAL / case
    if not (case_dir / "case.json").exists():
        sys.exit(f"no local case {case_dir}, written by build_forecast_forcing.py")
    (case_dir / "output").mkdir(exist_ok=True)
    surf = case_dir / "output" / f"{case}_surface_map.nc"
    subprocess.run(["scp", "-q", "-o", "BatchMode=yes",
                    f"{REMOTE}:{FC}/{case}/output/{case}_surface_map.nc", str(surf)], check=True)
    # a surface file written over the whole run keeps only the frames shown
    ds = xr.open_dataset(surf)
    t = pd.to_datetime(ds.time.values)
    if t[0] < d - SHOWN_BEFORE:
        cut = ds.sel(time=slice(d - SHOWN_BEFORE, None)).load()
        ds.close()
        cut.to_netcdf(surf)
    else:
        ds.close()

    out_dir = a.portal / "forecast"
    out_dir.mkdir(parents=True, exist_ok=True)
    for p in (out_dir / "data" / "vel").glob("*.i16"):
        p.unlink()
    bh.regrid(case_dir, case, out_dir)
    bw = bh.configure(case_dir, out_dir, "forecast")
    bw.PAGE = (bw.PAGE.replace("<title>Valletta hindcast</title>", "<title>Valletta forecast</title>")
                      .replace('font-weight:600">Valletta hindcast</div>',
                               'font-weight:600">Valletta forecast</div>')
                      .replace("<h1>Hindcast</h1>", "<h1>Forecast</h1>")
                      .replace("CMEMS and ERA5 forcing", "CMEMS and ECMWF IFS forcing"))
    bw.SRC_LABEL = "Forecast"
    bw.SRC_DESC = (f"cycle of {d:%d %b %Y}, 20 stretched sigma layers forced by the CMEMS "
                   f"analysis-forecast and ECMWF IFS; analysis before {d:%d %b} 00:00 UTC")
    bw.FC_START = f"{d:%Y-%m-%d} 00:00"
    bw.START_AT = min(pd.Timestamp.now("UTC").tz_localize(None).floor("30min"), d + pd.Timedelta("2D"))
    bw.MET_LABEL = "Wind, IFS"
    bw.MET_TITLE = f"ECMWF IFS wind of the cycle at the BLUE buoy ({BLUE[0]} E, {BLUE[1]} N)"
    bw.load_wind = wind_loader(case_dir)
    bw.build()
    meta = bh.finish(out_dir, None)
    (out_dir / "data" / "cycle.json").write_text(json.dumps({"case": case, "cycle": f"{d:%Y-%m-%d}"}))
    print(f"forecast page of {case} in {out_dir}, opens at {meta['times'][meta['start_t']]}")
    # the other pages of the portal receive the button of the forecast
    import portal_nav
    portal_nav.patch_portal(a.portal)
    return 0


if __name__ == "__main__":
    sys.exit(main())
