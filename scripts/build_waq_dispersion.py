"""Horizontal dispersion of D-Water Quality from the eddy diffusivity applied by FM.

FM transports its tracers with a horizontal diffusivity that is the background
dicouv plus a Smagorinsky term growing with the size of the cell, some 0.11
m2/s inside the harbours and 0.4 m2/s in the median, 2 m2/s in the mean, over
the sea (map variable mesh2d_diu, written with Wrimap_horizontal_diffusivity_diu).
A single dispersion for the whole domain does not reproduce both, and the
offline renewal departs from the FM tracers. This script writes the time mean
of mesh2d_diu over a run as an additional dispersion array of D-Water Quality,
one value per exchange, read by build_renewal_waq.py --dispersion-file.

Each horizontal exchange of the merged hydrodynamics joins two faces of one
layer; the edge between them is found in the merged geometry by its pair of
faces, and the FM edge at the same position in the partitioned map gives the
value. An exchange with the open boundary takes the value of the boundary edge
of its face. FM numbers the layers from the bottom and D-Water Quality from the
top. Vertical exchanges carry the background Dicoww of FM. The vertical
diffusion file of the FM output holds the eddy viscosity of the k-epsilon model
alone, which VertDisp adds, and falls to 1e-9 to 1e-11 m2/s inside the
stratified column, where the FM tracers keep the background.

The file has the layout of the flow file, an integer time in seconds from the
reference time followed by one float per exchange, and holds the same field at
0 and at the largest integer time, so that it stays constant over any run.
Edges without a diffusivity in the map take the background dicouv.

Usage, on simit-server:
    python build_waq_dispersion.py <hyd file> <FM case dir with diu> <output .dsp>
"""

from __future__ import annotations

import argparse
import glob
import sys
from pathlib import Path

import numpy as np
import xarray as xr
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_renewal_waq import read_hyd  # noqa: E402

DICOUV = 0.1          # background horizontal diffusivity of the FM runs, m2/s
DICOWW = 1e-6         # background vertical diffusivity of the FM runs, m2/s
LAST = 2**31 - 1      # time of the second record, beyond any run, s


def fm_edges(case: Path):
    """Coordinates and time-mean diffusivity (edge, layer from the bottom) of all partitions."""
    xs, ys, ds = [], [], []
    for f in sorted(glob.glob(str(case / "output" / "*_0[0-9][0-9][0-9]_map.nc"))):
        with xr.open_dataset(f) as m:
            sig = m["mesh2d_layer_sigma"].values
            if sig[0] > sig[-1]:
                raise SystemExit(f"layers of {f} not ordered from the bottom")
            # the first record is the restart state, written before any step
            diu = m["mesh2d_diu"].isel(time=slice(1, None)).mean("time", skipna=True).values
            xs.append(m["mesh2d_edge_x"].values)
            ys.append(m["mesh2d_edge_y"].values)
            ds.append(diu)
    return np.concatenate(xs), np.concatenate(ys), np.concatenate(ds)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("hyd", type=Path)
    ap.add_argument("case", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args(argv)

    hyd = read_hyd(args.hyd)
    d = args.hyd.parent
    nper = int(hyd["number-water-quality-segments-per-layer"])
    nlay = int(hyd["number-water-quality-layers"])
    nq1 = int(hyd["number-horizontal-exchanges"])
    nq3 = int(hyd["number-vertical-exchanges"])
    poi = np.fromfile(d / hyd["pointers-file"], dtype=np.int32).reshape(-1, 4)[:nq1, :2]

    with xr.open_dataset(d / hyd["waqgeom-file"]) as g:
        ef = g["mesh2d_edge_faces"].values
        start = int(g["mesh2d_edge_faces"].attrs.get("start_index", 0))
        ex, ey = g["mesh2d_edge_x"].values, g["mesh2d_edge_y"].values
    ef = np.where(np.isfinite(ef), ef, -1).astype(np.int64) - start      # 0-based, <0 for none
    pair = {}
    bnd = {}
    for k, (a, b) in enumerate(ef):
        if a >= 0 and b >= 0:
            pair[(min(a, b), max(a, b))] = k
        else:
            bnd.setdefault(max(a, b), []).append(k)

    x, y, diu = fm_edges(args.case)
    if diu.shape[1] != nlay:
        raise SystemExit(f"{diu.shape[1]} FM layers against {nlay}")
    tree = cKDTree(np.c_[x, y])
    dist, near = tree.query(np.c_[ex, ey])
    print(f"geometry edges matched to FM edges, largest offset {dist.max():.2e} degrees")
    if dist.max() > 1e-6:
        raise SystemExit("edges of the merged geometry missing from the FM map")
    val = diu[near]                                                    # merged edge, FM layer
    nan = ~np.isfinite(val)
    print(f"{int(nan.sum())} of {val.size} edge layers without a diffusivity, set to dicouv {DICOUV}")
    val = np.where(nan, DICOUV, val)

    disp = np.zeros(nq1 + nq3, dtype=np.float32)
    disp[nq1:] = DICOWW
    frm, to = poi[:, 0], poi[:, 1]
    lay = (np.maximum(frm, to) - 1) // nper
    fa = (frm - 1) % nper
    fb = (to - 1) % nper
    missing = 0
    for q in range(nq1):
        if frm[q] > 0 and to[q] > 0:
            k = pair.get((min(fa[q], fb[q]), max(fa[q], fb[q])))
        else:
            f = fb[q] if frm[q] < 0 else fa[q]
            k = bnd.get(f, [None])[0]
        if k is None:
            missing += 1
            continue
        disp[q] = val[k, nlay - 1 - lay[q]]
    print(f"{nq1} horizontal exchanges, {missing} without an edge, left at zero")
    h = disp[:nq1]
    print(f"dispersion over the horizontal exchanges: median {np.median(h):.3f}, "
          f"mean {h.mean():.3f}, p99 {np.percentile(h, 99):.2f}, max {h.max():.1f} m2/s")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "wb") as fh:
        for t in (0, LAST):
            np.array([t], dtype=np.int32).tofile(fh)
            disp.tofile(fh)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
