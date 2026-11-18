"""Mass of the passive tracers of the renewal runs inside each harbour.

The renewal runs carry one passive tracer per harbour (build_hindcast_v02.py
--tracers), released at a concentration of 1 over the whole column inside the
polygons of renewal_polygons.py when the second case starts from the restart
file. The mass of each tracer, the integral of the concentration over the
volume of the cells, is summed inside its own harbour, inside the other
harbour and over the whole domain, from the partitioned map files, each
partition contributing the faces it owns. The fraction of the initial mass
left inside the harbour of release is the Eulerian counterpart of the
remaining fraction of the particles in docs/harbour_renewal_particles.md.

Usage, on simit-server, from model/hindcast:
    python tracer_mass_renewal.py <case> [--stride 2]
which writes <case>_tracer_mass.csv beside the case.
"""

from __future__ import annotations

import argparse
import glob
import sys
from pathlib import Path

import netCDF4
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from renewal_polygons import HARBOURS, TRACERS  # noqa: E402


def inside(x, y, poly):
    """Even-odd test of points against a polygon in longitude and latitude."""
    px = np.array([p[0] for p in poly])
    py = np.array([p[1] for p in poly])
    c = np.zeros(x.shape, dtype=bool)
    j = len(poly) - 1
    for i in range(len(poly)):
        cross = ((py[i] > y) != (py[j] > y)) & (
            x < (px[j] - px[i]) * (y - py[i]) / (py[j] - py[i] + 1e-30) + px[i])
        c ^= cross
        j = i
    return c


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--stride", type=int, default=2, help="take every n-th map time")
    args = ap.parse_args(argv)

    files = sorted(glob.glob(f"{args.case}/output/{args.case}_0*_map.nc"))
    total = None
    for f in files:
        rank = int(f.split("_")[-2])
        with netCDF4.Dataset(f) as nc:
            v = nc.variables
            own = np.asarray(v["mesh2d_flowelem_domain"][:]) == rank
            x = np.asarray(v["mesh2d_face_x"][:])[own]
            y = np.asarray(v["mesh2d_face_y"][:])[own]
            area = np.asarray(v["mesh2d_flowelem_ba"][:])[own]
            dsig = np.diff(np.asarray(v["mesh2d_interface_sigma"][:]))
            masks = {h: inside(x, y, p) for h, p in HARBOURS.items()}
            nt = len(v["time"])
            idx = np.arange(0, nt, args.stride)
            if total is None:
                time = netCDF4.num2date(v["time"][idx], v["time"].units,
                                        only_use_cftime_datetimes=False)
                time = pd.to_datetime([str(t) for t in time])
                cols = [f"{k}_{where}" for k in TRACERS
                        for where in ("gh_poly", "mx_poly", "domain")] + ["vol_gh", "vol_mx"]
                total = pd.DataFrame(0.0, index=time, columns=cols)
            for n, it in enumerate(idx):
                h = np.asarray(v["mesh2d_waterdepth"][it, :])[own]
                vol = area[:, None] * h[:, None] * dsig[None, :]
                total.iloc[n, total.columns.get_loc("vol_gh")] += vol[masks["Grand Harbour"]].sum()
                total.iloc[n, total.columns.get_loc("vol_mx")] += vol[masks["Marsamxett"]].sum()
                for k in TRACERS:
                    m = np.asarray(v[f"mesh2d_{k}"][it, :, :])[own] * vol
                    total.iloc[n, total.columns.get_loc(f"{k}_gh_poly")] += m[masks["Grand Harbour"]].sum()
                    total.iloc[n, total.columns.get_loc(f"{k}_mx_poly")] += m[masks["Marsamxett"]].sum()
                    total.iloc[n, total.columns.get_loc(f"{k}_domain")] += m.sum()
        print(f"partition {rank} done", flush=True)
    out = Path(f"{args.case}_tracer_mass.csv")
    total.index.name = "time"
    total.to_csv(out)
    print(f"written {out}, {len(total)} times")
    return 0


if __name__ == "__main__":
    sys.exit(main())
