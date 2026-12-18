"""Slope of the sea level across domain B in the July 2026 runs against CMEMS.

The level is averaged over boxes along the four sides of domain B and over a
strip off the east coast of Malta, where the July drifters crossed, in the
merged surface maps of each run (extract_surface_map.py) and in the 15-minute
sea surface height of the CMEMS analysis-forecast product. Model faces are
weighted by their area. Both series are taken to the hour and filtered by a
centred running mean of 25 hours, which removes the tide and the seiches of
the plateau and keeps the subinertial slope. The difference of level between
two boxes gives the component of the geostrophic surface current normal to
the line joining them, v = g / f * d(eta) / dx and u = -g / f * d(eta) / dy,
so that a current of 0.05 m/s across 66 km needs a difference of some 3 cm.

The comparison tests whether the weakly reflective (Riemann) boundary, which
receives half the CMEMS height as the incoming wave and leaves the outgoing
part to the model, retains the large-scale slope of the level that sustains
the depth-uniform part of the shelf current of CMEMS.

    python level_slope_2026.py

Output: data/processed/level_slope_2026.csv, figures/level_slope_2026_jul.png.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
HIND = ROOT / "model" / "hindcast"
CMEMS = ROOT / "data" / "raw" / "cmems_2026-07" / "cmems_zos_2026-07-02_2026-07-10.nc"
OUT = ROOT / "data" / "processed" / "level_slope_2026.csv"
FIGURE = ROOT / "figures" / "level_slope_2026_jul.png"

G = 9.81
F = 2 * 7.2921e-5 * np.sin(np.radians(35.95))
M_PER_DEG_LAT = 111_320.0
M_PER_DEG_LON = M_PER_DEG_LAT * np.cos(np.radians(35.95))

# lon0, lon1, lat0, lat1, clear of the islands
BOXES = {"west": (14.05, 14.15, 35.75, 36.25), "east": (14.90, 15.00, 35.75, 36.25),
         "north": (14.10, 14.95, 36.20, 36.30), "south": (14.10, 14.95, 35.70, 35.80),
         "corridor": (14.60, 14.70, 35.80, 36.00), "corridor_east": (14.90, 15.00, 35.80, 36.00)}
# pairs: (name, box a, box b, axis), the difference being a minus b
PAIRS = (("east - west", "east", "west", "x"), ("north - south", "north", "south", "y"),
         ("corridor east - corridor", "corridor_east", "corridor", "x"))


def case(name: str, file: str | None = None) -> Path:
    return HIND / name / "output" / (file or f"{name}_surface_map.nc")


RUNS = {
    "short run, Riemann": case("v03_3d20s_0703_0709_uv_thd_2026"),
    "Riemann with depth-mean current": case("v03_3d20s_0703_0709_uvr_thd_2026"),
    "hourly boundary current": case("v03_3d20s_0703_0709_uvh_thd_2026"),
    "ICON-2I wind and pressure": case("v03_3d20s_0703_0709_uv_thd_icon2i_2026"),
    "prescribed level": case("v03_3d20s_0703_0709_uv_thd_wlb_2026"),
    "prescribed level, SWAN": case("v03_3d20s_0703_0709_uv_thd_wlb_swan_2026"),
    "summer run, from 15 June": case("v03_3d20s_0615_0915_uv_thd_ren2_2026"),
    "z-sigma run, from 15 June": case("v03_3d20z_0615_0711_uv_thd_tsens_bs_2026"),
    "Riemann, CMEMS initial state": case("v03_3d20s_0703_0709_uv_thd_ini_2026"),
    "prescribed level, CMEMS initial state": case("v03_3d20s_0703_0709_uv_thd_wlb_ini_2026"),
    "prescribed level, from 15 June": case("v03_3d20s_0615_0711_uv_thd_wlb_2026"),
    "momentum filter and anti-creep, from 15 June": case("v03_3d20s_0615_0711_uv_thd_f1ac_2026"),
    "prescribed level, filter and anti-creep, from 15 June": case("v03_3d20s_0615_0711_uv_thd_wlb_f1ac_2026"),
}
WINDOW = slice("2026-07-06 08:00", "2026-07-08 18:00")     # drifting part of the July deployment


def face_area(xb: np.ndarray, yb: np.ndarray) -> np.ndarray:
    x = np.where(np.isfinite(xb), xb, np.nan) * M_PER_DEG_LON
    y = np.where(np.isfinite(yb), yb, np.nan) * M_PER_DEG_LAT
    x2, y2 = np.roll(x, -1, 1), np.roll(y, -1, 1)
    # the closing vertex of a triangle stored with a fill value takes the first vertex
    n = np.isfinite(x).sum(1)
    last = n - 1
    rows = np.arange(x.shape[0])
    x2[rows, last], y2[rows, last] = x[rows, 0], y[rows, 0]
    return 0.5 * np.abs(np.nansum(x * y2 - x2 * y, 1))


def model_series(path: Path) -> pd.DataFrame:
    ds = xr.open_dataset(path)
    x, y = ds.mesh2d_face_x.values, ds.mesh2d_face_y.values
    area = face_area(ds.mesh2d_face_x_bnd.values, ds.mesh2d_face_y_bnd.values)
    s1 = ds.mesh2d_s1.values
    out = {}
    for b, (x0, x1, y0, y1) in BOXES.items():
        m = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
        w = area[m] / area[m].sum()
        out[b] = s1[:, m] @ w
    return pd.DataFrame(out, index=pd.DatetimeIndex(ds.time.values))


def cmems_series() -> pd.DataFrame:
    ds = xr.open_dataset(CMEMS).zos
    out = {}
    for b, (x0, x1, y0, y1) in BOXES.items():
        sub = ds.sel(longitude=slice(x0, x1), latitude=slice(y0, y1))
        # cells of one product share one area up to the cosine of latitude, which varies by 0.5 per cent here
        out[b] = sub.mean(("latitude", "longitude")).values
    return pd.DataFrame(out, index=pd.DatetimeIndex(ds.time.values))


def centre(b: str) -> tuple[float, float]:
    x0, x1, y0, y1 = BOXES[b]
    return (x0 + x1) / 2, (y0 + y1) / 2


def slopes(level: pd.DataFrame) -> pd.DataFrame:
    hourly = level.resample("1h").mean()
    low = hourly.rolling(25, center=True, min_periods=25).mean()
    out = {}
    for name, a, b, axis in PAIRS:
        d = low[a] - low[b]
        (xa, ya), (xb, yb) = centre(a), centre(b)
        if axis == "x":
            dist = (xa - xb) * M_PER_DEG_LON
            out[f"{name}: d eta (cm)"] = 100 * d
            out[f"{name}: geostrophic v (m/s)"] = G / F * d / dist
        else:
            dist = (ya - yb) * M_PER_DEG_LAT
            out[f"{name}: d eta (cm)"] = 100 * d
            out[f"{name}: geostrophic u (m/s)"] = -G / F * d / dist
    return pd.DataFrame(out)


def main() -> int:
    series = {"CMEMS": slopes(cmems_series())}
    for label, path in RUNS.items():
        if not path.exists():
            print(f"missing {path}")
            continue
        series[label] = slopes(model_series(path))
    rows = []
    for label, s in series.items():
        s = s.loc["2026-07-04":"2026-07-08 23:00"]
        rows.append(dict(source=label, window="6 Jul 08 to 8 Jul 18", **s.loc[WINDOW].mean().to_dict()))
        for day, g in s.groupby(s.index.date):
            rows.append(dict(source=label, window=str(day), **g.mean().to_dict()))
    table = pd.DataFrame(rows)
    table.to_csv(OUT, index=False, float_format="%.4f")
    w = table[table.window.str.startswith("6 Jul")].set_index("source").drop(columns="window")
    pd.set_option("display.width", 250)
    print(w.round(3).to_string())
    print()
    cols = [c for c in table.columns if "geostrophic" in c and "east - west" in c or "corridor" in c and "geostrophic" in c]
    print(table.pivot(index="window", columns="source", values=cols[0]).round(3).to_string())

    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(len(PAIRS), 1, figsize=(11, 9), sharex=True, layout="constrained")
    colours = dict(zip(series, ["k", "#2a78d6", "#5fa8e8", "#9ecae1", "#8e44ad", "#1a9e77",
                                "#7f7f7f", "#eb6834", "#c0392b",
                                # initial state and length of run, dashed in the colour of their reference
                                "#2a78d6", "#1a9e77", "#eb6834", "#d4a017", "#8e44ad"]))
    dashed = ("Riemann, CMEMS initial state", "prescribed level, CMEMS initial state",
              "prescribed level, from 15 June")
    for ax, (name, *_rest) in zip(axs, PAIRS):
        key = next(c for c in series["CMEMS"].columns if c.startswith(name) and "geostrophic" in c)
        for label, s in series.items():
            s = s.loc["2026-07-03":"2026-07-09"]
            ax.plot(s.index, s[key], color=colours[label], lw=2.2 if label == "CMEMS" else 1.2,
                    ls="--" if label in dashed else "-", label=label)
        ax.axvspan(pd.Timestamp("2026-07-06 08:00"), pd.Timestamp("2026-07-08 18:00"), color="0.9", zorder=0)
        ax.axhline(0, color="0.5", lw=0.6)
        ax.set_ylabel(key.split(": ")[1])
        ax.set_title(name, loc="left", fontsize=10)
        ax.grid(alpha=0.3)
    axs[0].legend(fontsize=7.5, ncol=3)
    fig.savefig(FIGURE, dpi=140)
    print("wrote", FIGURE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
