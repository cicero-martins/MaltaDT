"""Time-mean response of the current to each forcing perturbation of the Green's function runs.

For each perturbed case the top-layer and depth-mean current minus that of the control is
averaged over the hours of a window and written with the face coordinates, together with the
time-mean current of the control, for the figures of docs/hfr_green_functions_jul26.md.

    python gf_response_maps.py <control case> <case>:<label> [...] --library <library.nc> \\
        --start "2026-07-06 00:00" --stop "2026-07-09 00:00" --out <nc>
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

from oi_radar_analysis import background

# interfaces of the 20 stretched sigma layers, bed to surface
SIGMA = np.array([-1, -.8624, -.7426, -.6381, -.5472, -.4679, -.3989, -.3388, -.2864, -.2408, -.201,
                  -.1664, -.1363, -.11, -.0871, -.0672, -.0498, -.0347, -.0215, -.01, 0.0])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("control", type=Path)
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--library", type=Path, required=True)
    ap.add_argument("--start", default="2026-07-06 00:00")
    ap.add_argument("--stop", default="2026-07-09 00:00")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    lib = xr.open_dataset(a.library)
    w = np.diff(SIGMA)
    cases = [(Path(c.rsplit(":", 1)[0]), c.rsplit(":", 1)[1]) for c in a.cases]
    states = {"control": background(a.control, lib)} | {lab: background(c, lib) for c, lab in cases}
    times = pd.date_range(a.start, a.stop, freq="1h")
    acc = {k: np.zeros((4, lib.sizes["face"])) for k in states}
    for t in times:
        for k, f in states.items():
            u, v = f(t)
            acc[k] += np.stack([u[:, -1], v[:, -1], u @ w, v @ w])
        print(t, flush=True)
    ds = xr.Dataset(coords=dict(x=("face", lib.x.values), y=("face", lib.y.values)))
    for k, m in acc.items():
        m = m / len(times)
        if k != "control":
            m = m - acc["control"] / len(times)
        for i, name in enumerate(("u_top", "v_top", "u_mean", "v_mean")):
            ds[f"{k}_{name}"] = ("face", m[i].astype("float32"))
    ds.attrs.update(start=a.start, stop=a.stop,
                    note="control fields are time means, other fields are time means minus the control")
    ds.to_netcdf(a.out)
    print(a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
