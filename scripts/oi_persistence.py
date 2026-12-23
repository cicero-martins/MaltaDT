"""Persistence of a radar analysis written into the restart files, against a control run.

Second step of the assimilation test (docs/hfr_assimilation_requirements.md). Two runs start
from the same restart time, the control from the restart files of the seed run and the other
from the same files with the increment of oi_radar_analysis.py added. Hour by hour the script
writes

  rms_diff        rms over the domain of the difference of the top-layer current of the two runs;
  proj            projection of that difference on the initial increment, as a fraction of it;
  rms_radar_*     rms departure of the top layer of each run from the radar observations of the
                  hour, with the operator of the analysis and no background check, the hours
                  after the start being observations not assimilated;
  drifter columns the top-layer velocity of each run at the hourly positions of the drifters.

    python oi_persistence.py <control case dir> <analysed case dir> --library <library.nc> \\
        --increment <increment_3d file> --window jul26 --out <csv>
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

from oi_radar_analysis import Radar, background, drifters, km, operator


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("control", type=Path)
    ap.add_argument("analysed", type=Path)
    ap.add_argument("--library", type=Path, required=True)
    ap.add_argument("--increment", type=Path, required=True)
    ap.add_argument("--window", default="jul26")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)

    lib = xr.open_dataset(a.library)
    fx, fy = km(lib.x.values, lib.y.values)
    inc = xr.open_dataset(a.increment)
    d0u, d0v = inc.du.values[:, -1], inc.dv.values[:, -1]
    n0 = float((d0u**2 + d0v**2).sum())
    ctl, ana = background(a.control, lib), background(a.analysed, lib)
    times = pd.DatetimeIndex(xr.open_dataset(next((a.control / "output").glob("*_0000_map.nc"))).time.values)
    radar = Radar(a.window)
    dr = drifters(a.window)
    rows = []
    for t in times[times.minute == 0]:
        uc, vc = ctl(t)
        ua, va = ana(t)
        du, dv = ua[:, -1] - uc[:, -1], va[:, -1] - vc[:, -1]
        row = dict(time=t, rms_diff=float(np.sqrt(np.nanmean(du**2 + dv**2))),
                   proj=float(np.nansum(du * d0u + dv * d0v) / n0))
        obs = radar.at(t)
        if not obs.empty:
            Hu, Hv, keep = operator(obs, fx, fy, radar.half)
            y = obs.y.values[keep]
            for lab, u, v in (("control", uc, vc), ("analysed", ua, va)):
                row[f"rms_radar_{lab}"] = float(np.sqrt(np.mean((y - (Hu @ u[:, -1] + Hv @ v[:, -1]))**2)))
            row["n_radar"] = len(y)
        g = dr[dr.time == t]
        if g.empty:
            rows.append(row)
        for _, p in g.iterrows():
            px, py = km(p.lon, p.lat)
            j = int(np.argmin(np.hypot(fx - px, fy - py)))
            rows.append(row | dict(deployment=p.deployment, u_obs=p.u, v_obs=p.v,
                                   u_control=uc[j, -1], v_control=vc[j, -1],
                                   u_analysed=ua[j, -1], v_analysed=va[j, -1]))
        print(t, {k: round(v, 3) for k, v in row.items() if isinstance(v, float)}, flush=True)
    pd.DataFrame(rows).to_csv(a.out, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
