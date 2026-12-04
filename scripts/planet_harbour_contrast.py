"""Contrast of PlanetScope reflectance between the harbours and the open sea.

Reads the PlanetScope SuperDove scenes of an order (8-band analytic radiance,
clipped, with UDM2 and the XML metadata) and converts the radiance to
top-of-atmosphere reflectance by the coefficients of the XML. Within one scene
the path radiance of the atmosphere is the same over the harbours and over the
open sea 1 to 3 km away, so that the difference of top-of-atmosphere
reflectance between them is the contrast of the water, scaled by the
transmittance, without an atmospheric correction.

The regions, the 40 m cut from the shore and the reference area are those of
s2_harbour_contrast.py. Pixels are kept where UDM2 classes them clear and where
the near-infrared reflectance exceeds the median over the open sea by less
than 0.02, which excludes vessels, wakes and pontoons. The contrast is also
given by distance from the coastline inside the harbours and along the open
coast outside them, since the adjacency of the land and the bottom of the
shallow margins raise the reflectance near any shore.

Inputs: data/raw/planet/<order>/PSScene/*_3B_AnalyticMS_8b_clip.tif with the
matching *_udm2_clip.tif and *_metadata_clip.xml.
Outputs: data/processed/planet_harbour_contrast_<tag>.csv,
data/processed/planet_harbour_distance_<tag>.csv and
figures/planet_harbour_board_<tag>.png and figures/planet_harbour_green_<tag>.png.

Usage:
    python planet_harbour_contrast.py --order valeta_dez2025 --tag dec2025
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s2_harbour_contrast import region_masks  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BANDS = ["coastal_blue", "blue", "green_i", "green", "yellow", "red", "rededge", "nir"]
INDICES = {"red_blue": ("red", "blue"), "green_blue": ("green", "blue"),
           "rededge_red": ("rededge", "red")}
VESSEL_NIR = 0.02
DIST_BINS = [(10, 40), (40, 80), (80, 150), (150, 300), (300, 500)]


def coefficients(xml: Path) -> np.ndarray:
    text = xml.read_text(encoding="utf-8")
    pairs = re.findall(r"<ps:bandNumber>(\d+)</ps:bandNumber>\s*.*?"
                       r"<ps:reflectanceCoefficient>([0-9.eE+-]+)</ps:reflectanceCoefficient>",
                       text, flags=re.S)
    c = dict((int(b), float(v)) for b, v in pairs)
    return np.array([c[i] for i in range(1, 9)])


def scene(tif: Path):
    stem = tif.name.replace("_3B_AnalyticMS_8b_clip.tif", "")
    udm = tif.with_name(f"{stem}_3B_udm2_clip.tif")
    xml = tif.with_name(f"{stem}_3B_AnalyticMS_8b_metadata_clip.xml")
    coef = coefficients(xml)
    with rasterio.open(tif) as src:
        data = src.read().astype("float32")
        transform, shape, res = src.transform, (src.height, src.width), src.res[0]
        nodata = data.sum(axis=0) == 0
    with rasterio.open(udm) as src:
        clear = src.read(1) == 1
    rho = {b: np.where(nodata, np.nan, data[i] * coef[i]) for i, b in enumerate(BANDS)}
    rho.update({k: rho[x] - rho[y] for k, (x, y) in INDICES.items()})
    return stem, rho, clear & ~nodata, transform, shape, res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--order", required=True, help="folder under data/raw/planet")
    ap.add_argument("--tag", required=True)
    args = ap.parse_args(argv)
    folder = ROOT / "data" / "raw" / "planet" / args.order / "PSScene"
    rows, drows, maps = [], [], []
    cache = {}
    for tif in sorted(folder.glob("*_3B_AnalyticMS_8b_clip.tif")):
        stem, rho, ok, transform, shape, res = scene(tif)
        key = (tuple(transform), shape)
        if key not in cache:
            cache[key] = region_masks(transform, shape, res)
        regions, water, dist, coast = cache[key]
        sea_nir = np.nanmedian(rho["nir"][regions["Open sea"] & ok])
        ok = ok & (rho["nir"] - sea_nir < VESSEL_NIR)
        t = pd.to_datetime(stem[:15], format="%Y%m%d_%H%M%S")
        for name, m in regions.items():
            sel = m & ok
            row = dict(time=t, scene=stem, region=name, n=int(sel.sum()), n_region=int(m.sum()))
            for k in rho:
                row[k] = float(np.nanmedian(rho[k][sel])) if sel.any() else np.nan
            rows.append(row)
        harb = water & ~coast & ok
        for lo, hi in DIST_BINS:
            for where, base in (("Harbours", harb), ("Open coast", coast & ok)):
                sel = base & (dist > lo) & (dist <= hi)
                row = dict(time=t, scene=stem, where=where, bin=f"{lo}-{hi}", n=int(sel.sum()))
                for k in ("blue", "green", "red", "rededge", *INDICES):
                    row[k] = float(np.nanmedian(rho[k][sel])) if sel.sum() > 50 else np.nan
                drows.append(row)
        sea_red = np.nanmedian(rho["red"][regions["Open sea"] & ok])
        sea_green = np.nanmedian(rho["green"][regions["Open sea"] & ok])
        rgb = np.dstack([rho["red"], rho["green"], rho["blue"]])
        maps.append((t, rgb, np.where(water & ok, rho["red"] - sea_red, np.nan),
                     transform, shape, np.where(water & ok, rho["green"] - sea_green, np.nan)))
        print(f"  {stem}: {int((regions['Grand Harbour'] & ok).sum())} GH pixels", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "data" / "processed" / f"planet_harbour_contrast_{args.tag}.csv", index=False)
    dd = pd.DataFrame(drows)
    dd.to_csv(ROOT / "data" / "processed" / f"planet_harbour_distance_{args.tag}.csv", index=False)

    n = len(maps)
    fig, axes = plt.subplots(2, n, figsize=(3.6 * n, 7.4))
    axes = np.atleast_2d(axes).reshape(2, n)
    lo, hi = -0.004, 0.012
    for j, (t, rgb, red, transform, shape, _) in enumerate(maps):
        ext = (transform.c, transform.c + transform.a * shape[1],
               transform.f + transform.e * shape[0], transform.f)
        sea = np.nanpercentile(rgb[..., 2], 50)
        axes[0, j].imshow(np.clip((rgb - np.nanpercentile(rgb, 1)) / 0.12, 0, 1), extent=ext)
        im = axes[1, j].imshow(red, cmap="viridis", vmin=lo, vmax=hi, extent=ext)
        axes[0, j].set_title(f"{t:%d %b %Y %H:%M} UTC", fontsize=9)
        for ax in axes[:, j]:
            ax.set_xticks([])
            ax.set_yticks([])
    fig.colorbar(im, ax=axes[1, :], shrink=0.7, label="red TOA reflectance minus open sea")
    fig.savefig(ROOT / "figures" / f"planet_harbour_board_{args.tag}.png", dpi=130,
                bbox_inches="tight")

    # the harbours alone, green contrast, on a common crop
    crop = (453900.0, 458600.0, 3970500.0, 3974300.0)
    fig, axes = plt.subplots(1, n, figsize=(3.3 * n, 3.4))
    axes = np.atleast_1d(axes)
    for ax, (t, _, _, transform, shape, green) in zip(axes, maps):
        ext = (transform.c, transform.c + transform.a * shape[1],
               transform.f + transform.e * shape[0], transform.f)
        im = ax.imshow(green, cmap="viridis", vmin=-0.002, vmax=0.025, extent=ext)
        ax.set_xlim(crop[0], crop[1])
        ax.set_ylim(crop[2], crop[3])
        ax.set_facecolor("#d9d9d9")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(f"{t:%d %b %H:%M} UTC", fontsize=9)
    fig.colorbar(im, ax=axes, shrink=0.8, label="green TOA reflectance minus open sea")
    fig.savefig(ROOT / "figures" / f"planet_harbour_green_{args.tag}.png", dpi=150,
                bbox_inches="tight")

    ref = df[df["region"] == "Open sea"].set_index("time")
    pd.set_option("display.width", 220, "display.max_columns", 30)
    for k in ("red", "green", "blue", "red_blue", "green_blue", "rededge_red"):
        tab = df[df["region"] != "Open sea"].pivot(index="time", columns="region", values=k)
        print(f"\n{k}, region minus open sea, x1e3")
        print(((tab.sub(ref[k], axis=0)) * 1e3).round(1).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
