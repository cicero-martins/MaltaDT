"""Contrast of Sentinel-2 reflectance between the harbours and the open sea.

For each clear Sentinel-2 L2A acquisition over the harbours in a period, the
surface reflectance of bands B02, B03, B04 and B05 is read over the harbours
and the sea in front of them and summarised by its median over the Grand
Harbour, Marsamxett, their inlets and a reference area of open water, together
with the differences between visible bands, red minus blue (B04 - B02), green
minus blue (B03 - B02) and red edge minus red (B05 - B04). Sun glint and the
residual of the atmospheric correction are nearly flat across the visible
bands and cancel in the differences, while turbidity raises the red against
the blue and dissolved organic matter lowers the blue against the green.
Subtracting B11 is not used, since inside the harbours the adjacency of the
land, bright in the short-wave infrared, raises B11 above its value over the
open sea. The difference between a harbour and the
reference area is the contrast whose existence and variation decide whether a
satellite series can follow the renewal in the absence of a runoff event.

Only the window over the harbours is read from the cloud-optimised GeoTIFFs of
Earth Search, through fsspec, since GDAL under Windows rejects the certificate
chain of the bucket.

Masks. Water from the coastline of data/processed/malta_coastline_wgs84.gpkg,
the harbour pixels kept beyond 40 m of the shore to reduce the adjacency effect
of the land, and the reference area being the water of 14.527 to 14.548 E,
35.900 to 35.918 N beyond 500 m of the shore. Pixels whose B08 minus B11
exceeds 0.03 (vessels, wakes, pontoons) or whose scene class is not water are
excluded. Harbour and inlet polygons from renewal_polygons.py.

Outputs: data/processed/s2_harbour_contrast_<tag>.csv and
figures/s2_harbour_contrast_<tag>.png, figures/s2_harbour_board_<tag>.png.

Usage:
    python s2_harbour_contrast.py --start 2026-06-25 --end 2026-09-15 --tag summer2026
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import fsspec
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from scipy.ndimage import distance_transform_edt
from shapely.geometry import Polygon, box
from shapely.ops import transform as shp_transform

sys.path.insert(0, str(Path(__file__).resolve().parent))
from renewal_polygons import HARBOURS, INLETS  # noqa: E402
from survey_satellite_scenes import EARTH_SEARCH, POINT, post  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BOUNDS = (14.484, 35.870, 14.550, 35.920)          # lon/lat of the window read
REFERENCE = (14.527, 35.900, 14.548, 35.918)
SHORE_HARBOUR = 40.0                               # m
SHORE_REFERENCE = 500.0                            # m
VESSEL_NIR = 0.03
BANDS = {"B02": "blue", "B03": "green", "B04": "red", "B05": "rededge1",
         "B08": "nir", "B11": "swir16", "SCL": "scl"}
UTM = "EPSG:32633"


def scenes(start: str, end: str) -> list[dict]:
    """Clear acquisitions of the survey, with their STAC items."""
    sv = pd.read_csv(ROOT / "data" / "processed" / "satellite_scenes_harbours.csv",
                     parse_dates=["time"])
    sv = sv[(sv["sensor"] == "Sentinel-2") & (sv["obstructed"] < 0.05)
            & (sv["time"] >= start) & (sv["time"] < pd.Timestamp(end) + pd.Timedelta(days=1))]
    body = {"collections": ["sentinel-2-l2a"], "ids": list(sv["id"]), "limit": 200}
    items = {it["id"]: it for it in post(EARTH_SEARCH, body)["features"]}
    return [items[i] for i in sv["id"] if i in items]


def grid():
    tr = Transformer.from_crs("EPSG:4326", UTM, always_xy=True)
    x0, y0 = tr.transform(BOUNDS[0], BOUNDS[1])
    x1, y1 = tr.transform(BOUNDS[2], BOUNDS[3])
    # snap to the 20 m grid shared by all bands of the tile
    x0, y0 = np.floor(x0 / 20) * 20, np.floor(y0 / 20) * 20
    x1, y1 = np.ceil(x1 / 20) * 20, np.ceil(y1 / 20) * 20
    return (x0, y0, x1, y1), tr


def region_masks(transform, shape, res: float):
    """Masks of the harbours, inlets and open sea on a grid in UTM 33N.

    Also returns the water mask, the distance from the coastline in metres and
    the mask of the water outside the harbour polygons (the open coast), which
    separates the adjacency of the shore from a property of the harbour water.
    """
    tr = Transformer.from_crs("EPSG:4326", UTM, always_xy=True)
    land = gpd.read_file(ROOT / "data" / "processed" / "malta_coastline_wgs84.gpkg").to_crs(UTM)
    water = geometry_mask(land.geometry, shape, transform)          # True off the land
    dist = distance_transform_edt(water) * res
    proj = lambda g: shp_transform(lambda x, y, z=None: tr.transform(x, y), g)  # noqa: E731
    regions = {}
    harbours = np.zeros(shape, bool)
    for name, coords in {**HARBOURS, **INLETS}.items():
        inside = ~geometry_mask([proj(Polygon(coords))], shape, transform)
        if name in HARBOURS:
            harbours |= inside
        regions[name] = inside & water & (dist > SHORE_HARBOUR)
    ref = ~geometry_mask([proj(box(*REFERENCE))], shape, transform)
    regions["Open sea"] = ref & water & (dist > SHORE_REFERENCE)
    return regions, water, dist, water & ~harbours


def masks(bounds, tr):
    x0, y0, x1, y1 = bounds
    shape = (int((y1 - y0) / 10), int((x1 - x0) / 10))
    transform = rasterio.transform.from_origin(x0, y1, 10, 10)
    regions, water, _, _ = region_masks(transform, shape, 10.0)
    return regions, water, shape


def read(item: dict, bounds, shape, fs) -> dict[str, np.ndarray]:
    out = {}
    for band, key in BANDS.items():
        asset = item["assets"][key]
        with rasterio.open(asset["href"], opener=fs.open) as src:
            win = from_bounds(*bounds, src.transform)
            rs = Resampling.nearest
            a = src.read(1, window=win, out_shape=shape, resampling=rs).astype("float32")
        if band != "SCL":
            rb = (asset.get("raster:bands") or [{}])[0]
            nodata = rb.get("nodata", 0)
            # Earth Search applies the offset of baselines 04.00 onward to the
            # data while still declaring it among the band metadata
            offset = 0.0 if item["properties"].get("earthsearch:boa_offset_applied")                 else rb.get("offset", 0.0)
            a = np.where(a == nodata, np.nan, a * rb.get("scale", 1e-4) + offset)
        out[band] = a
    return out


INDICES = {"red_blue": ("B04", "B02"), "green_blue": ("B03", "B02"),
           "rededge_red": ("B05", "B04")}


def summarise(item, b, regions) -> list[dict]:
    glint = b["B11"]
    corr = {k: b[k] for k in ("B02", "B03", "B04", "B05")}
    corr.update({k: b[x] - b[y] for k, (x, y) in INDICES.items()})
    ok = (b["SCL"] == 6) & (b["B08"] - glint < VESSEL_NIR) & np.isfinite(b["B04"])
    rows = []
    for name, m in regions.items():
        sel = m & ok
        row = dict(time=item["properties"]["datetime"][:19], id=item["id"], region=name,
                   n=int(sel.sum()), n_region=int(m.sum()),
                   glint_b11=float(np.nanmedian(glint[sel])) if sel.any() else np.nan)
        for k in corr:
            row[k] = float(np.nanmedian(corr[k][sel])) if sel.any() else np.nan
        rows.append(row)
    return rows, np.where(ok, corr["red_blue"], np.nan)


def board(maps, path: Path, extent) -> None:
    n = len(maps)
    cols = 6
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(2.4 * cols, 2.0 * rows))
    vals = np.concatenate([m.ravel() for _, m in maps])
    vmin, vmax = np.nanpercentile(vals, [2, 98])
    for ax in axes.ravel():
        ax.set_axis_off()
    for ax, (t, m) in zip(axes.ravel(), maps):
        ax.imshow(m, cmap="viridis", vmin=vmin, vmax=vmax, extent=extent)
        ax.set_title(t, fontsize=7)
    sm = plt.cm.ScalarMappable(cmap="viridis", norm=plt.Normalize(vmin, vmax))
    fig.colorbar(sm, ax=axes, shrink=0.5, label="B04 minus B02, reflectance")
    fig.savefig(path, dpi=130, bbox_inches="tight")


def series(df: pd.DataFrame, wind: pd.Series | None, path: Path) -> None:
    ref = df[df["region"] == "Open sea"].set_index("time")
    fig, axes = plt.subplots(4 if wind is not None else 3, 1, figsize=(10, 9.5), sharex=True)
    for ax, band, lab in ((axes[0], "red_blue", "red minus blue"),
                          (axes[1], "green_blue", "green minus blue"),
                          (axes[2], "rededge_red", "red edge minus red")):
        for name, col in (("Grand Harbour", "#1f5aa6"), ("Marsamxett", "#d08c00"),
                          ("Marsa", "#2a9d8f"), ("Msida Creek", "#9c2a6b")):
            r = df[df["region"] == name].set_index("time")
            ax.plot(r.index, (r[band] - ref[band]) * 1e3, "o-", ms=3, lw=1, color=col, label=name)
        ax.axhline(0, color="#888888", lw=0.8)
        ax.set_ylabel(f"{lab}\nharbour minus sea (x1e-3)")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(fontsize=7, ncol=4, frameon=False)
    if wind is not None:
        axes[3].plot(wind.index, wind.values, color="#333333", lw=0.8)
        axes[3].set_ylabel("wind at BLUE (m/s)")
        axes[3].spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--tag", required=True)
    args = ap.parse_args(argv)
    bounds, tr = grid()
    regions, water, shape = masks(bounds, tr)
    fs = fsspec.filesystem("https")
    rows, maps = [], []
    for item in scenes(args.start, args.end):
        try:
            b = read(item, bounds, shape, fs)
        except Exception as e:  # noqa: BLE001
            print(f"  {item['id']}: {e}", file=sys.stderr)
            continue
        r, m = summarise(item, b, regions)
        rows += r
        maps.append((item["properties"]["datetime"][:16].replace("T", " "), m))
        print(f"  {item['id']}", flush=True)
    df = pd.DataFrame(rows)
    df["time"] = pd.to_datetime(df["time"])
    df.to_csv(ROOT / "data" / "processed" / f"s2_harbour_contrast_{args.tag}.csv", index=False)
    blue = pd.read_csv(ROOT / "data" / "processed" / "blue_buoy_10min.csv",
                       usecols=["timestamp", "wind_speed"], parse_dates=["timestamp"])
    wind = blue.set_index("timestamp")["wind_speed"].loc[args.start:args.end].resample("1h").mean()
    series(df, wind if wind.notna().any() else None,
           ROOT / "figures" / f"s2_harbour_contrast_{args.tag}.png")
    board(maps, ROOT / "figures" / f"s2_harbour_board_{args.tag}.png",
          (bounds[0], bounds[2], bounds[1], bounds[3]))
    pd.set_option("display.width", 200)
    print(df.groupby("region")[["n", "B02", "B03", "B04", "B05", "glint_b11",
                                *INDICES]].median())
    return 0


if __name__ == "__main__":
    sys.exit(main())
