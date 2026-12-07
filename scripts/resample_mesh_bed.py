"""Bed level of a mesh as the median of the 10 m grid over the area of each node.

build_mesh_v02.py samples the 10 m MEPA grid bilinearly at each node, so that a
node carries the value of the pixels beneath it and no average over the area
it represents. On a cliff or a rocky bottom the sampled pixel may lie at the
top or the foot of the relief, and a single anomalous pixel of the sonar
mosaic enters the mesh unchanged. This script writes a copy of a mesh, with
the same nodes and faces, in which the bed level of each node is the median
of the 10 m pixels within a square centred on the node whose side is the
median length of the edges meeting at it. Pixels above 0 m, emerged land of
the LiDAR survey, enter the median as 0 m, so that a node on the shore takes
the level of the shoreline rather than of the cliff behind it. A node whose
square is less than half covered by the 10 m grid keeps the value of the
source mesh, sampled from EMODnet. The minimum depth inside the harbours of
the source mesh is applied again.

    python resample_mesh_bed.py --mesh v03 --out v03m --harbour-min-depth 0.5
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import numpy as np
import rasterio
import xarray as xr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_mesh_v02 import HARBOUR_BOX  # noqa: E402

GRID = ROOT / "data/processed/mepa_4036_merged_10m_wgs84_mesh_sampling.tif"


def node_spacing(lon, lat, edges) -> np.ndarray:
    """Median length of the edges meeting at each node, m."""
    k = np.cos(np.radians(lat.mean()))
    L = np.hypot((lon[edges[:, 0]] - lon[edges[:, 1]]) * 111.32e3 * k,
                 (lat[edges[:, 0]] - lat[edges[:, 1]]) * 110.57e3)
    nodes = np.r_[edges[:, 0], edges[:, 1]]
    lengths = np.r_[L, L]
    order = np.argsort(nodes, kind="stable")
    nodes, lengths = nodes[order], lengths[order]
    out = np.full(lon.size, np.nan)
    bounds = np.r_[np.flatnonzero(np.diff(nodes)) + 1, nodes.size]
    start = 0
    for b in bounds:
        out[nodes[start]] = np.median(lengths[start:b])
        start = b
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mesh", default="v03")
    ap.add_argument("--out", required=True)
    ap.add_argument("--harbour-min-depth", type=float, default=0.5)
    a = ap.parse_args()
    src_dir = ROOT / "data/processed" / f"mesh_{a.mesh}"
    out_dir = ROOT / "data/processed" / f"mesh_{a.out}"
    out_dir.mkdir(parents=True, exist_ok=True)

    ds = xr.open_dataset(src_dir / f"malta_{a.mesh}_net.nc")
    lon, lat = ds.mesh2d_node_x.values, ds.mesh2d_node_y.values
    z0 = ds.mesh2d_node_z.values.copy()
    edges = ds.mesh2d_edge_nodes.values.astype(int) - int(ds.mesh2d_edge_nodes.attrs.get("start_index", 0))
    spacing = node_spacing(lon, lat, edges)

    with rasterio.open(GRID) as r:
        g = r.read(1).astype("float32")
        if r.nodata is not None and np.isfinite(r.nodata):
            g[g == r.nodata] = np.nan
        t = r.transform
    g = np.minimum(g, 0.0)          # emerged pixels enter as the shoreline
    k = np.cos(np.radians(lat.mean()))
    z = z0.copy()
    used = np.zeros(lon.size, bool)
    for i in range(lon.size):
        hx = 0.5 * spacing[i] / (111.32e3 * k)
        hy = 0.5 * spacing[i] / 110.57e3
        c0, r0 = ~t * (lon[i] - hx, lat[i] + hy)
        c1, r1 = ~t * (lon[i] + hx, lat[i] - hy)
        c0, c1 = max(int(np.floor(c0)), 0), min(int(np.ceil(c1)), g.shape[1])
        r0, r1 = max(int(np.floor(r0)), 0), min(int(np.ceil(r1)), g.shape[0])
        if c1 <= c0 or r1 <= r0:
            continue
        w = g[r0:r1, c0:c1]
        ok = np.isfinite(w)
        if ok.mean() >= 0.5:
            z[i] = float(np.median(w[ok]))
            used[i] = True
    if a.harbour_min_depth > 0:
        lon0, lat0, lon1, lat1 = HARBOUR_BOX
        inside = (lon > lon0) & (lon < lon1) & (lat > lat0) & (lat < lat1) & used
        z = np.where(inside, np.minimum(z, -a.harbour_min_depth), z)

    out = ds.copy()
    out["mesh2d_node_z"] = (ds.mesh2d_node_z.dims, z.astype(ds.mesh2d_node_z.dtype), ds.mesh2d_node_z.attrs)
    out.attrs = {**ds.attrs, "history": f"bed level from scripts/resample_mesh_bed.py on mesh {a.mesh}"}
    out.to_netcdf(out_dir / f"malta_{a.out}_net.nc")
    for suffix in ("bnd", "thd"):
        f = src_dir / f"malta_{a.mesh}_{suffix}.pli"
        if f.exists():
            txt = f.read_text().replace(f"malta_{a.mesh}_", f"malta_{a.out}_")
            (out_dir / f"malta_{a.out}_{suffix}.pli").write_text(txt)

    d = z - z0
    wet = z0 < -1
    print(f"nodes {lon.size}, median over the node area at {used.sum()} ({used.mean():.0%}), "
          f"source value kept at {(~used).sum()}")
    for thr in (1, 5, 10, 20):
        print(f"  wet nodes changed by more than {thr:2d} m: {np.sum(wet & (np.abs(d) > thr))}")
    j = np.argsort(-np.abs(d))[:8]
    for i in j:
        print(f"  {lon[i]:.4f} E {lat[i]:.4f} N  spacing {spacing[i]:5.0f} m  {z0[i]:7.1f} -> {z[i]:7.1f}")
    fn = ds.mesh2d_face_nodes.values
    st = int(ds.mesh2d_face_nodes.attrs.get("start_index", 0))
    fz0 = np.array([z0[row[np.isfinite(row) & (row >= st)].astype(int) - st].mean() for row in fn])
    fz = np.array([z[row[np.isfinite(row) & (row >= st)].astype(int) - st].mean() for row in fn])
    print(f"faces with mean node bed level at or above 0 m: {(fz0 >= 0).sum()} -> {(fz >= 0).sum()}")
    print(f"written {out_dir.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
