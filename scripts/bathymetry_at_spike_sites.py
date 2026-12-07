"""Bed levels at the sites of the water level spikes under autoTimeStep = 3.

For each site the 10 m grid sampled by the mesh builder
(mepa_4036_merged_10m_wgs84_mesh_sampling.tif) is drawn with the cells of mesh
v03 over it, the cells that carried a spike outlined, together with the
source of each 10 m cell (sonar, LiDAR, neither and so EMODnet) and a profile
through the spike cells comparing the 10 m grid, the EMODnet DTM and the node
bed levels of the mesh. The source is read from the two original MEPA grids
(ED50 / UTM 33N) through the same datum operation as the merged product.

    python bathymetry_at_spike_sites.py --spikes level_spikes.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
import xarray as xr
from pyproj import Transformer
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_merged_bathymetry import MALTA_PIPELINE  # noqa: E402

GRID = ROOT / "data/processed/mepa_4036_merged_10m_wgs84_mesh_sampling.tif"
SHELF = ROOT / "data/external/emodnet_shelf.tif"
RAW = ROOT / "data/raw/mepa_4036"
NET = ROOT / "model/hindcast/v03_3d20s_0111_0125_uv_thd_at3_2026/malta_v03_net.nc"
FIG = ROOT / "docs/figures/level_spikes_bathymetry.png"
HALF = 0.006          # half width of the window, degrees of longitude
SITES = ("Qawra", "west Gozo", "Zonqor")


def read_window(path, lon0, lon1, lat0, lat1):
    with rasterio.open(path) as r:
        w = from_bounds(lon0, lat0, lon1, lat1, r.transform)
        z = r.read(1, window=w, boundless=True, fill_value=np.nan).astype(float)
        if r.nodata is not None:
            z[z == r.nodata] = np.nan
        t = r.window_transform(w)
    xs = t.c + t.a * (np.arange(z.shape[1]) + 0.5)
    ys = t.f + t.e * (np.arange(z.shape[0]) + 0.5)
    return xs, ys, z


def sample(path, lon, lat, to_src=None):
    with rasterio.open(path) as r:
        if to_src is not None:
            lon, lat = to_src(lon, lat)
        v = np.array([x[0] for x in r.sample(zip(np.ravel(lon), np.ravel(lat)))], dtype=float)
        if r.nodata is not None:
            v[v == r.nodata] = np.nan
    return v.reshape(np.shape(lon))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spikes", required=True, help="archive written by level_spikes_autotimestep.py extract")
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.colors import ListedColormap
    import geopandas as gpd

    sp = pd.DataFrame(json.loads(Path(a.spikes).read_text())["spikes"],
                      columns=["case", "time", "x", "y", "s1", "site"])
    sp = sp[sp.site.isin(SITES)]
    # WGS84 lon, lat to ED50 / UTM 33N, the inverse of the operation of the merged product
    tr = Transformer.from_pipeline(MALTA_PIPELINE.replace(" +step +proj=axisswap +order=2,1", ""))
    to_utm = lambda lon, lat: tr.transform(np.asarray(lon), np.asarray(lat), direction="INVERSE")  # noqa: E731

    net = xr.open_dataset(NET)
    nx, ny, nz = net.mesh2d_node_x.values, net.mesh2d_node_y.values, net.mesh2d_node_z.values
    fnodes = net.mesh2d_face_nodes.values
    start = int(net.mesh2d_face_nodes.attrs.get("start_index", 0))
    polys, fz, cx, cy = [], [], [], []
    for row in fnodes:
        idx = np.array([int(n) - start for n in row if np.isfinite(n) and n >= start])
        polys.append(np.c_[nx[idx], ny[idx]])
        fz.append(nz[idx])
        cx.append(nx[idx].mean()); cy.append(ny[idx].mean())
    cx, cy = np.array(cx), np.array(cy)
    coast = gpd.read_file(ROOT / "data/processed/malta_coastline_wgs84.gpkg")

    fig, axs = plt.subplots(len(SITES), 3, figsize=(16, 5 * len(SITES)),
                            gridspec_kw={"width_ratios": [1, 1, 1.3]})
    rows = []
    for ax, site in zip(axs, SITES):
        s = sp[sp.site == site]
        pts = s[["x", "y"]].drop_duplicates().to_numpy()
        # cells carrying a spike in at least half as many snapshots as the most frequent one
        face_of = {tuple(p): int(np.argmin(np.hypot((cx - p[0]) * 0.81, cy - p[1]))) for p in pts}
        n_snap = (s.assign(face=[face_of[(x, y)] for x, y in zip(s.x, s.y)])
                  .drop_duplicates(["case", "time", "face"]).groupby("face").size())
        spike_faces = sorted(n_snap[n_snap >= 0.5 * n_snap.max()].index.astype(int))
        # the cells counted most often, around which the window is centred
        k = s.groupby(["x", "y"]).size().idxmax()
        f0 = int(np.argmin(np.hypot((cx - k[0]) * 0.81, cy - k[1])))
        lon_c, lat_c = cx[f0], cy[f0]
        lon0, lon1 = lon_c - HALF, lon_c + HALF
        lat0, lat1 = lat_c - HALF * 0.81, lat_c + HALF * 0.81
        xs, ys, z = read_window(GRID, lon0, lon1, lat0, lat1)
        gx, gy = np.meshgrid(xs, ys)
        son = sample(RAW / "son_sbed", gx, gy, to_utm)
        lid = sample(RAW / "lid_sbed", gx, gy, to_utm)
        src = np.where(np.isfinite(son), 0, np.where(np.isfinite(lid), 1, 2)).astype(float)

        near = np.where((cx > lon0) & (cx < lon1) & (cy > lat0) & (cy < lat1))[0]
        for j, (data, cmap, title) in enumerate(((z, "viridis", "10 m grid sampled by the mesh (m)"),
                                                (src, ListedColormap(["#2e86c1", "#f5b041", "#bfc9ca"]),
                                                 "source: sonar (blue), LiDAR (orange), none (grey)"))):
            m = ax[j].pcolormesh(xs, ys, data, cmap=cmap, shading="nearest",
                                 vmin=None if j else max(np.nanmin(z), -150), vmax=None if j else 0)
            if j == 0:
                fig.colorbar(m, ax=ax[j], fraction=0.046)
            ax[j].add_collection(PolyCollection([polys[i] for i in near], facecolor="none", edgecolor="w", lw=0.4))
            ax[j].add_collection(PolyCollection([polys[i] for i in spike_faces], facecolor="none",
                                                edgecolor="r", lw=1.6))
            coast.boundary.plot(ax=ax[j], color="k", lw=0.7)
            ax[j].set_xlim(lon0, lon1); ax[j].set_ylim(lat0, lat1)
            ax[j].set_aspect(1 / np.cos(np.radians(36))); ax[j].tick_params(labelsize=6)
            ax[j].ticklabel_format(useOffset=False)
            ax[j].set_title(title, fontsize=9)
        ax[0].set_ylabel(site, fontsize=11)

        # zonal profile through the most frequent spike cell
        lons = np.linspace(lon0, lon1, 400)
        lats = np.full_like(lons, lat_c)
        p10 = sample(GRID, lons, lats)
        pem = sample(SHELF, lons, lats)
        ax[2].plot(lons, p10, color="k", lw=1, label="10 m grid")
        ax[2].plot(lons, pem, color="#2e86c1", lw=1.5, label="EMODnet DTM")
        band = near[np.abs(cy[near] - lat_c) < 0.0006]
        for i in band:
            ax[2].plot(polys[i][:, 0], fz[i], "o", ms=3, color="r" if i in spike_faces else "0.5",
                       label="mesh nodes of spike cells" if i == spike_faces[0] else None)
        for i in spike_faces:
            ax[2].axvspan(polys[i][:, 0].min(), polys[i][:, 0].max(), color="r", alpha=0.08)
        ax[2].set_xlim(lon0, lon1); ax[2].ticklabel_format(useOffset=False); ax[2].tick_params(labelsize=7)
        ax[2].set_ylabel("bed level (m)"); ax[2].set_title(f"zonal profile at {lat_c:.4f} N", fontsize=9)
        h, l = ax[2].get_legend_handles_labels()
        ax[2].legend(h, l, fontsize=7, loc="lower right")

        for i in spike_faces:
            p = polys[i]
            # the 10 m lattice over the bounding box of the cell
            qx, qy = np.meshgrid(np.arange(p[:, 0].min(), p[:, 0].max(), 1e-4),
                                 np.arange(p[:, 1].min(), p[:, 1].max(), 1e-4 * 0.81))
            zin = sample(GRID, qx, qy).ravel()
            ssrc = np.where(np.isfinite(sample(RAW / "son_sbed", qx, qy, to_utm)), 0,
                            np.where(np.isfinite(sample(RAW / "lid_sbed", qx, qy, to_utm)), 1, 2)).ravel()
            rows.append({"site": site, "face": i, "lon": round(cx[i], 4), "lat": round(cy[i], 4),
                         "nodes": " ".join(f"{v:.0f}" for v in fz[i]),
                         "grid_min": np.nanmin(zin), "grid_median": np.nanmedian(zin), "grid_max": np.nanmax(zin),
                         "sonar_%": 100 * np.mean(ssrc == 0), "lidar_%": 100 * np.mean(ssrc == 1),
                         "emodnet": float(sample(SHELF, [cx[i]], [cy[i]])[0]),
                         "spike_snapshots": int(s[np.hypot((s.x - cx[i]) * 0.81, s.y - cy[i]) < 0.0008]
                                                [["case", "time"]].drop_duplicates().shape[0])})
    fig.tight_layout()
    fig.savefig(FIG, dpi=110)
    tab = pd.DataFrame(rows)
    pd.set_option("display.width", 220)
    print(tab.round(1).to_string(index=False))
    print("written", FIG.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
