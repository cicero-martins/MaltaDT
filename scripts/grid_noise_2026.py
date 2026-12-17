"""Grid-scale noise of the surface fields on the coarse faces of domain B in runs of July 2026.

On each face the departure of a field from the mean of its neighbours (faces
whose centres lie within 1.6 face sizes) is taken as the grid-scale part of the
field, and its standard deviation over the faces of 1.5 km and more west of
14.25 E and east of 14.75 E measures the noise on either side of the islands.
The fields are the water level and the speed of the top layer in the merged
surface maps of extract_surface_map.py. The figure maps the water depth and the
grid-scale part of the level in each run at a common time, and gives the noise
on the western and eastern faces against time.

    python grid_noise_2026.py --cases <case> <case> --labels <label> <label> \\
        [--time "2026-07-08 12:00"] [--figure <png>] [--out <csv>]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr
from matplotlib.collections import PolyCollection
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
KX = 111.32 * np.cos(np.radians(35.9))       # km per degree of longitude
KY = 111.0
BOX = (14.02, 14.60, 35.69, 36.32)           # western part of domain B, mapped
COLOURS = ["0.2", "#c0392b", "#2e86c1", "#27ae60"]


def geometry(d: xr.Dataset):
    xb, yb = d.mesh2d_face_x_bnd.values, d.mesh2d_face_y_bnd.values
    cx, cy = np.nanmean(xb, 1), np.nanmean(yb, 1)
    area = np.array([0.5 * abs(np.dot(x[np.isfinite(x)] * KX, np.roll(y[np.isfinite(y)] * KY, 1))
                               - np.dot(y[np.isfinite(y)] * KY, np.roll(x[np.isfinite(x)] * KX, 1)))
                     for x, y in zip(xb, yb)])
    return xb, yb, cx, cy, np.sqrt(area)


def neighbour_matrix(cx, cy, size, faces):
    """Padded index array of the neighbours of the given faces, -1 where absent."""
    tree = cKDTree(np.c_[cx * KX, cy * KY])
    lists = [np.setdiff1d(tree.query_ball_point([cx[i] * KX, cy[i] * KY], 1.6 * size[i]), [i])
             for i in faces]
    m = max(len(n) for n in lists)
    nb = -np.ones((len(faces), m), int)
    for k, n in enumerate(lists):
        nb[k, :len(n)] = n
    return nb


def roughness(v, faces, nb):
    """Field minus the mean of the neighbours, for every time (rows) and the given faces."""
    vals = np.where(nb >= 0, v[:, np.where(nb >= 0, nb, 0)], np.nan)
    return v[:, faces] - np.nanmean(vals, axis=2)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", nargs="+", required=True)
    ap.add_argument("--labels", nargs="+", required=True)
    ap.add_argument("--time", default="2026-07-08 12:00")
    ap.add_argument("--figure", type=Path, default=ROOT / "figures/grid_noise_2026_jul.png")
    ap.add_argument("--out", type=Path, default=ROOT / "data/processed/grid_noise_2026_jul.csv")
    a = ap.parse_args()

    files = [ROOT / "model/hindcast" / c / "output" / f"{c}_surface_map.nc" for c in a.cases]
    d0 = xr.open_dataset(files[0])
    xb, yb, cx, cy, size = geometry(d0)
    coarse = size > 1.5
    west = np.where(coarse & (cx < 14.25))[0]
    east = np.where(coarse & (cx > 14.75))[0]
    inbox = np.where((cx > BOX[0]) & (cx < BOX[1]) & (cy > BOX[2]) & (cy < BOX[3]))[0]
    nbw, nbe, nbb = (neighbour_matrix(cx, cy, size, f) for f in (west, east, inbox))
    depth = d0.mesh2d_waterdepth.isel(time=0).values

    rows, maps = [], {}
    for f, lab in zip(files, a.labels):
        d = xr.open_dataset(f)
        s1 = d.mesh2d_s1.values * 100.0
        spd = np.hypot(d.mesh2d_ucx.values, d.mesh2d_ucy.values)
        t = pd.DatetimeIndex(d.time.values)
        for side, faces, nb in (("west", west, nbw), ("east", east, nbe)):
            rows.append(pd.DataFrame({"time": t, "run": lab, "side": side,
                                      "level_cm": np.nanstd(roughness(s1, faces, nb), axis=1),
                                      "speed_ms": np.nanstd(roughness(spd, faces, nb), axis=1)}))
        k = int(np.argmin(np.abs(t - pd.Timestamp(a.time))))
        maps[lab] = roughness(s1[k:k + 1], inbox, nbb)[0]
    df = pd.concat(rows)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.out, index=False, float_format="%.4f")

    polys = [np.c_[xb[i][np.isfinite(xb[i])], yb[i][np.isfinite(yb[i])]] for i in inbox]
    n = len(a.labels)
    fig = plt.figure(figsize=(4.2 * (n + 1) + 6.5, 6.0))
    gs = fig.add_gridspec(1, n + 2, width_ratios=[1] * (n + 1) + [1.6])
    lim = np.nanpercentile(np.abs(np.concatenate(list(maps.values()))), 98)
    panels = [("water depth (m)", depth[inbox], "Blues", (0, np.nanpercentile(depth[inbox], 99)))]
    panels += [(f"level minus neighbour mean (cm), {lab}", maps[lab], "RdBu_r", (-lim, lim)) for lab in a.labels]
    for j, (title, val, cm, clim) in enumerate(panels):
        ax = fig.add_subplot(gs[0, j])
        pc = PolyCollection(polys, array=val, cmap=cm, edgecolor="k", linewidth=0.05)
        pc.set_clim(*clim)
        ax.add_collection(pc)
        ax.set_xlim(BOX[0], BOX[1]); ax.set_ylim(BOX[2], BOX[3])
        ax.set_aspect(1 / np.cos(np.radians(36)))
        ax.set_title(f"({'abcdef'[j]}) {title}", fontsize=9)
        ax.tick_params(labelsize=8)
        fig.colorbar(pc, ax=ax, shrink=0.6)
    ax = fig.add_subplot(gs[0, n + 1])
    for lab, col in zip(a.labels, COLOURS):
        for side, ls in (("west", "-"), ("east", "--")):
            s = df[(df.run == lab) & (df.side == side)]
            ax.plot(s.time, s.speed_ms, ls, color=col, lw=1.2, label=f"{lab}, {side}")
    ax.set_ylabel("grid-scale speed of the top layer (m/s)")
    ax.set_title(f"({'abcdef'[n + 1]}) noise on faces of 1.5 km and more", fontsize=9)
    ax.legend(fontsize=8, loc="upper left")
    ax.grid(alpha=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()
    a.figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.figure, dpi=110)

    daily = df.assign(day=df.time.dt.floor("D")).groupby(["run", "side", "day"])[["level_cm", "speed_ms"]].mean()
    print(daily.round(3).unstack(["run", "side"]).to_string())
    print("written", a.figure, a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
