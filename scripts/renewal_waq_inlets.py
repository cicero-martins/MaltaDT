"""Renewal of the harbours and their inlets from the offline tracers of D-Water Quality.

Reads the map output of a run written by build_renewal_waq.py and the volumes
of the hydrodynamics it ran on, instant by instant, since the map of ten
tracers over 535 340 segments does not fit in memory at once. The mass of a
tracer in a region is the concentration times the segment volume summed over
the segments of the region, the regions being assigned to the faces with the
priority of build_renewal_waq.py. Three quantities follow for every instant.

    <tracer>_own      mass of each region tracer inside its own region
    <tracer>_harbour  mass of each region tracer inside its own harbour
    <harbour>_total   mass of all the tracers of a harbour inside that harbour,
                      the counterpart of the FM tracer gh or mx
each divided by the initial mass of the tracer or tracers. The tracers sum to
1 in every wet segment if the transport conserves mass, and the largest
departure and the mean of the sum over the wet volume are reported.

Usage, on simit-server:
    python renewal_waq_inlets.py <hyd file> <run dir> [--regions inlets]
which writes <run dir>/renewal_regions.csv.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import netCDF4
import numpy as np
import pandas as pd
import xarray as xr
from matplotlib.path import Path as MplPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_renewal_waq import REGIONS, SEA, read_hyd  # noqa: E402
from renewal_polygons import HARBOURS  # noqa: E402

HARBOUR_OF = {"cGH": "Grand Harbour", "cMX": "Marsamxett",
              "cGHrest": "Grand Harbour", "cMXrest": "Marsamxett",
              "cMsida": "Marsamxett", "cPieta": "Marsamxett", "cManoel": "Marsamxett",
              "cMarsa": "Grand Harbour", "cFrench": "Grand Harbour",
              "cDockyard": "Grand Harbour", "cKalkara": "Grand Harbour"}


def labels(x: np.ndarray, y: np.ndarray, regions: dict) -> np.ndarray:
    """Index of the region of each face, len(regions) for the sea."""
    lab = np.full(x.size, len(regions))
    free = np.ones(x.size, bool)
    for k, poly in enumerate(regions.values()):
        m = MplPath(poly).contains_points(np.c_[x, y]) & free
        lab[m] = k
        free &= ~m
    return lab


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("hyd", type=Path)
    ap.add_argument("run", type=Path)
    ap.add_argument("--regions", default="inlets", choices=sorted(REGIONS))
    args = ap.parse_args(argv)
    regions = REGIONS[args.regions]
    names = list(regions) + [SEA]

    hyd = read_hyd(args.hyd)
    d = args.hyd.parent
    nper = int(hyd["number-water-quality-segments-per-layer"])
    nlay = int(hyd["number-water-quality-layers"])
    ref = pd.Timestamp(hyd["reference-time"][:8])
    with xr.open_dataset(d / hyd["waqgeom-file"]) as g:
        x, y = g.mesh2d_face_x.values, g.mesh2d_face_y.values
    lab = labels(x, y, regions)
    in_harbour = {h: MplPath(p).contains_points(np.c_[x, y]) for h, p in HARBOURS.items()}
    vol = np.memmap(d / hyd["volumes-file"], mode="r",
                    dtype=np.dtype([("t", "<i4"), ("v", "<f4", nper * nlay)]))
    vt = np.asarray(vol["t"])

    nc = netCDF4.Dataset(args.run / "renewal_map.nc")
    tvar = nc.variables["nTimesDlwq"]
    times = pd.to_datetime(netCDF4.num2date(tvar[:], tvar.units, only_use_cftime_datetimes=False)
                           .astype("datetime64[s]"))
    # the record at the last instant of the hydrodynamics is left out, since
    # delwaq writes it with flows that no longer match the volumes
    times = times[:-1]
    rows = []
    for i, t in enumerate(times):
        k = np.searchsorted(vt, int((t - ref).total_seconds()))
        if vt[k] != int((t - ref).total_seconds()):
            raise SystemExit(f"{t} missing from the volumes file")
        v = np.asarray(vol["v"][k]).reshape(nlay, nper)
        total = np.zeros((nlay, nper))
        row = {}
        for s in names:
            c = np.asarray(nc.variables[f"mesh2d_{s}"][i])            # (layer, face)
            c = np.where(np.abs(c) > 1e9, 0.0, c)
            total += c
            colmass = (c * v).sum(0)                                     # per face
            if s != SEA:
                row[f"{s}_own"] = colmass[lab == names.index(s)].sum()
                row[f"{s}_harbour"] = colmass[in_harbour[HARBOUR_OF[s]]].sum()
            row[f"{s}_mass_gh"] = colmass[in_harbour["Grand Harbour"]].sum()
            row[f"{s}_mass_mx"] = colmass[in_harbour["Marsamxett"]].sum()
        wet = v > 1.0
        row["sum_departure_max"] = float(np.abs(total[wet] - 1).max())
        row["sum_volume_mean"] = float((total * v)[wet].sum() / v[wet].sum())
        rows.append(row)
        if i % 48 == 0:
            print(f"  {t}", flush=True)
    nc.close()
    df = pd.DataFrame(rows, index=times)
    df.index.name = "time"
    # fractions of the initial masses
    out = pd.DataFrame(index=times)
    for s in regions:
        m0 = df[f"{s}_own"].iloc[0]
        out[f"{s}_own"] = df[f"{s}_own"] / m0
        out[f"{s}_harbour"] = df[f"{s}_harbour"] / m0
    for h, key in (("Grand Harbour", "gh"), ("Marsamxett", "mx")):
        own = [s for s in regions if HARBOUR_OF[s] == h]
        m = sum(df[f"{s}_mass_{key}"] for s in own)
        out[f"{key}_total"] = m / m.iloc[0]
    out["sum_departure_max"] = df["sum_departure_max"]
    out["sum_volume_mean"] = df["sum_volume_mean"]
    out.index.name = "time"
    path = args.run / "renewal_regions.csv"
    out.to_csv(path)
    print(f"written {path}, {len(out)} instants")
    print(out.iloc[[0, min(24, len(out) - 1), -1]].T.to_string(float_format=lambda v: f"{v:.4f}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
