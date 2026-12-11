"""Mean surface current and drifter skill of the July 2026 run under variants of its forcing.

The short run of 3 to 9 July 2026 in the working configuration is set beside
three runs of the same window that differ from it in one element each, namely
the wind and pressure of ICON-2I in place of ERA5, a prescribed water level at
the open boundary in place of the weakly reflective (Riemann) condition, and
that prescribed-level run coupled with SWAN. Each variant is scored first by

    python drifter_skill_2026.py --month jul --case <case> --label <label>

which writes its gridded top-layer current and its metrics. The figure shows
the mean current over the drifting part of the deployment for CMEMS and for
each run, with the observed tracks, and the Liu-Weisberg skill against the
windage.

    python drifter_forcing_variants_2026.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "drifters_2026"
DATA = ROOT / "data" / "processed"
FIGURE = ROOT / "figures" / "drifter_forcing_variants_2026_jul.png"
COAST = DATA / "malta_coastline_wgs84.gpkg"

# label: (title, reader, metrics file, source in that file)
FIELDS = {
    "cmems": ("CMEMS, hourly surface", OUT / "jul_cmems.nc", DATA / "drifter_skill_2026.csv", "cmems"),
    "short": ("short run, ERA5, Riemann boundary", OUT / "jul_model.nc", DATA / "drifter_skill_2026.csv", "model"),
    "icon2i": ("ICON-2I wind and pressure", OUT / "icon2i" / "jul_model.nc",
               DATA / "drifter_skill_2026_icon2i.csv", "model"),
    "wlb": ("prescribed level at the boundary", OUT / "wlb" / "jul_model.nc",
            DATA / "drifter_skill_2026_wlb.csv", "model"),
    "wlb_swan": ("prescribed level, coupled with SWAN", OUT / "wlb_swan" / "jul_model.nc",
                 DATA / "drifter_skill_2026_wlb_swan.csv", "model"),
}
COLOURS = {"cmems": "#eb6834", "short": "#2a78d6", "icon2i": "#8e44ad", "wlb": "#1a9e77", "wlb_swan": "#7f7f7f"}


def main() -> int:
    record = pd.read_csv(DATA / "drifters_2026.csv", parse_dates=["time"])
    record["deployment"] = record.deployment.fillna("")
    obs = record[(record.status == "drifting") & record.in_domain_b & record.deployment.str.endswith("jul")]
    window = slice(obs.time.min(), obs.time.max())
    coast = gpd.read_file(COAST)
    fig, axs = plt.subplots(2, 3, figsize=(15, 8.6), layout="constrained")
    letters = "abcdef"
    for k, (label, (title, reader, _, _)) in enumerate(FIELDS.items()):
        ax = axs.flat[k]
        with xr.open_dataset(reader) as ds:
            mean = ds.sel(time=window).mean("time")
            land = ds.land_binary_mask.values == 1
            u = np.where(land, np.nan, mean.x_sea_water_velocity.values)
            v = np.where(land, np.nan, mean.y_sea_water_velocity.values)
            glon, glat = ds.lon.values, ds.lat.values
        pc = ax.pcolormesh(glon, glat, np.hypot(u, v), vmin=0, vmax=0.4, cmap="viridis", shading="auto")
        s = max(1, glon.size // 30)
        L, A = np.meshgrid(glon[::s], glat[::s])
        ax.quiver(L, A, u[::s, ::s], v[::s, ::s], scale=4, width=0.003, color="w")
        coast.plot(ax=ax, color="#d9d4c7", edgecolor="#8c8678", linewidth=0.5)
        for _, g in obs.groupby("deployment"):
            ax.plot(g.lon, g.lat, color="#e8402e", lw=1.4)
        ax.set(xlim=(14.30, 14.90), ylim=(35.68, 36.20), aspect=1 / np.cos(np.radians(35.94)))
        ax.set_title(f"({letters[k]}) {title}", loc="left", fontsize=10)
        ax.tick_params(labelsize=8)
    fig.colorbar(pc, ax=list(axs.flat[:5]), shrink=0.6, label="Mean speed (m/s)")

    bx = axs.flat[5]
    for label, (title, _, metrics, source) in FIELDS.items():
        m = pd.read_csv(metrics)
        m = m[(m.month == "jul") & (m.source == source)]
        g = m.groupby("windage").lw.mean()
        bx.plot(g.index * 100, g.values, "o-", color=COLOURS[label], label=title)
        print(f"{label:9s} " + " ".join(f"{x:.2f}" for x in g.values))
    bx.set(xlabel="Windage (% of the 10 m wind)", ylabel="Mean Liu-Weisberg skill", ylim=(0, 0.7), xticks=[0, 1, 2, 3])
    bx.set_title("(f) skill over the 12 segments", loc="left", fontsize=10)
    bx.legend(fontsize=7.5, loc="lower left")
    bx.grid(alpha=0.3)
    fig.savefig(FIGURE, dpi=150, bbox_inches="tight")
    print("wrote", FIGURE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
