"""Limit the bed slope along mesh edges within a radius of a point.

The node bed levels of an FM network (mesh2d_node_z) are adjusted where an
edge inside the radius carries a slope steeper than --max-slope. The two nodes
of such an edge are moved towards each other by equal amounts until the edge
meets the limit, and the sweep is repeated until no edge inside the radius
exceeds it or --iterations is reached. The adjustment is applied to the copy
of the network held in a case directory, before partitioning, and leaves the
mesh under data/processed unchanged. Nodes outside the radius are not moved,
so the edges crossing the circle may keep a steeper slope, and edges with a
node shallower than --min-depth, at the shoreline, are left out. With --rx0
the limit is the ratio |h1 - h2| / (h1 + h2) of the depths at the two nodes,
the measure of Beckmann and Haidvogel (1993) for the error of the pressure
gradient on terrain-following layers, in place of the slope.

The fall of the time step to 0.2 s in the z-sigma run of 15 June to 11 July
2026 arose on a transition triangle off Zonqor whose nodes span 15 m of bed
over some 120 m, at the edge of a bank rising close to the surface in the
10 m raster; the script was written to smooth that patch.

    python limit_bed_slope.py <case>/malta_v03_net.nc --lon 14.586 --lat 35.855 \\
        --radius 1500 --rx0 0.3
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import numpy as np
import xarray as xr

M_PER_DEG_LAT = 111_320.0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("net", type=Path)
    ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--lat", type=float, required=True)
    ap.add_argument("--radius", type=float, default=1500.0, help="metres")
    ap.add_argument("--max-slope", type=float, default=None)
    ap.add_argument("--rx0", type=float, default=None,
                    help="limit |h1 - h2| / (h1 + h2) along an edge instead of the slope")
    ap.add_argument("--min-depth", type=float, default=1.0,
                    help="edges with a node shallower than this, the shoreline, are left out")
    ap.add_argument("--iterations", type=int, default=200)
    a = ap.parse_args()

    ds = xr.load_dataset(a.net)
    x, y = ds.mesh2d_node_x.values, ds.mesh2d_node_y.values
    z = ds.mesh2d_node_z.values.astype(float).copy()
    z0 = z.copy()
    e = ds.mesh2d_edge_nodes.values.astype(int) - int(ds.mesh2d_edge_nodes.attrs.get("start_index", 0))
    kx = M_PER_DEG_LAT * np.cos(np.radians(a.lat))
    inside = np.hypot((x - a.lon) * kx, (y - a.lat) * M_PER_DEG_LAT) <= a.radius
    wet = z < -a.min_depth
    ed = e[inside[e[:, 0]] & inside[e[:, 1]] & wet[e[:, 0]] & wet[e[:, 1]]]
    length = np.hypot((x[ed[:, 0]] - x[ed[:, 1]]) * kx, (y[ed[:, 0]] - y[ed[:, 1]]) * M_PER_DEG_LAT)
    if (a.max_slope is None) == (a.rx0 is None):
        ap.error("give one of --max-slope and --rx0")
    def limit(zz):
        if a.rx0 is None:
            return a.max_slope * length
        h = np.clip(-zz[ed], 0.0, None)
        return a.rx0 * h.sum(1)
    crit = f"slope {a.max_slope:g}" if a.rx0 is None else f"rx0 {a.rx0:g}"
    lim = limit(z)
    steep0 = int((np.abs(z[ed[:, 0]] - z[ed[:, 1]]) > lim + 1e-6).sum())
    for it in range(a.iterations):
        lim = limit(z)
        dz = z[ed[:, 0]] - z[ed[:, 1]]
        over = np.abs(dz) - lim
        bad = over > 1e-3
        if not bad.any():
            break
        corr = 0.5 * np.sign(dz[bad]) * over[bad]
        # several edges may share a node; the mean correction per node is applied
        acc = np.zeros_like(z); cnt = np.zeros_like(z)
        np.add.at(acc, ed[bad, 0], -corr); np.add.at(cnt, ed[bad, 0], 1)
        np.add.at(acc, ed[bad, 1], corr); np.add.at(cnt, ed[bad, 1], 1)
        m = cnt > 0
        z[m] += acc[m] / cnt[m]
    lim = limit(z)
    dz = z[ed[:, 0]] - z[ed[:, 1]]
    steep1 = int((np.abs(dz) > lim + 1e-3).sum())
    moved = np.abs(z - z0) > 1e-6
    print(f"{inside.sum()} nodes and {len(ed)} edges within {a.radius:g} m; edges beyond "
          f"{crit}: {steep0} before, {steep1} after {it + 1} sweeps")
    print(f"{moved.sum()} nodes moved, largest change {np.abs(z - z0).max():.2f} m, "
          f"mean change {np.mean((z - z0)[moved]) if moved.any() else 0:+.2f} m")
    order = np.argsort(-np.abs(z - z0))[:8]
    for i in order:
        if moved[i]:
            print(f"   node {i}: {x[i]:.5f} E {y[i]:.5f} N  {z0[i]:7.2f} -> {z[i]:7.2f} m")
    backup = a.net.with_suffix(".unsmoothed.nc")
    if not backup.exists():
        shutil.copy2(a.net, backup)
    ds["mesh2d_node_z"].values[:] = z
    ds.attrs["bed_slope_limit"] = (f"limit_bed_slope.py: {crit} within {a.radius:g} m "
                                   f"of {a.lon:.4f} E {a.lat:.4f} N, {moved.sum()} nodes moved")
    ds.to_netcdf(a.net)
    print("written", a.net, "; original kept as", backup.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
