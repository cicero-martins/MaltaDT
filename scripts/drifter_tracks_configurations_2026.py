"""Simulated and observed drifter tracks of July 2026 under each configuration of the model.

One panel for each field, with the observed tracks of units 9 and 11 from 6 to
8 July and the twelve segments of 24 hours released from them every 6 hours
at a windage of 1 per cent, as scored by drifter_skill_2026.py. The mean
Liu-Weisberg skill and separation after 24 hours of each field are written in
its panel. Two figures are drawn,

    figures/drifter_tracks_forcing_2026_jul.png
        CMEMS, the short run and its variants in the wind and pressure, the
        condition on the level at the boundary and the coupling with SWAN;
    figures/drifter_tracks_spinup_2026_jul.png
        CMEMS, the short runs from rest and from the CMEMS initial state under
        each boundary condition, and the runs from 15 June.

Each run is scored first by

    python drifter_skill_2026.py --month jul --case <case> --label <label>

which writes its particle tracks under outputs/drifters_2026/<label> and its
metrics to data/processed/drifter_skill_2026_<label>.csv.

    python drifter_tracks_configurations_2026.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drifter_skill_2026 as skill  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "drifters_2026"
DATA = ROOT / "data" / "processed"
COAST = DATA / "malta_coastline_wgs84.gpkg"
WINDAGE = 0.01
EXTENT = (14.30, 14.90, 35.68, 36.20)
UNIT_COLOURS = {9: "#2a78d6", 11: "#eb6834"}

# label: (title, track directory, metrics file, source in that file)
FIELDS = {
    "cmems": ("CMEMS, hourly surface", OUT, DATA / "drifter_skill_2026.csv", "cmems"),
    "short": ("short run, from rest, Riemann", OUT, DATA / "drifter_skill_2026.csv", "model"),
    "icon2i": ("short run, ICON-2I wind and pressure", OUT / "icon2i",
               DATA / "drifter_skill_2026_icon2i.csv", "model"),
    "wlb": ("short run, from rest, prescribed level", OUT / "wlb", DATA / "drifter_skill_2026_wlb.csv", "model"),
    "wlb_swan": ("short run, prescribed level, SWAN", OUT / "wlb_swan",
                 DATA / "drifter_skill_2026_wlb_swan.csv", "model"),
    "ini": ("short run, CMEMS initial state, Riemann", OUT / "ini", DATA / "drifter_skill_2026_ini.csv", "model"),
    "wlb_ini": ("short run, CMEMS initial state, prescribed level", OUT / "wlb_ini",
                DATA / "drifter_skill_2026_wlb_ini.csv", "model"),
    "ren2": ("summer run from 15 June, Riemann", OUT / "ren2", DATA / "drifter_skill_2026_ren2.csv", "model"),
    "zsigma": ("z-sigma run from 15 June, Riemann", OUT / "zsigma",
               DATA / "drifter_skill_2026_zsigma.csv", "model"),
    "wlb_long": ("run from 15 June, prescribed level", OUT / "wlb_long",
                 DATA / "drifter_skill_2026_wlb_long.csv", "model"),
}
FIGURES = {
    "forcing": (("cmems", "short", "icon2i", "wlb", "wlb_swan"), 3),
    "spinup": (("cmems", "short", "ini", "ren2", "wlb", "wlb_ini", "wlb_long", "zsigma"), 4),
}


def panel(ax, label: str, coast, obs: pd.DataFrame, seg: pd.DataFrame, letter: str) -> None:
    title, folder, metrics, source = FIELDS[label]
    coast.plot(ax=ax, color="#d9d4c7", edgecolor="#8c8678", linewidth=0.5)
    for buoy, g in obs.groupby("buoy"):
        g = g.sort_values("time")
        ax.plot(g.lon, g.lat, color="k", lw=1.8, zorder=4)
        ax.annotate(str(buoy), (g.lon.iloc[0], g.lat.iloc[0]), xytext=(-12, 2), textcoords="offset points",
                    fontsize=8, fontweight="bold", ha="right")
    with xr.open_dataset(folder / f"jul_{source}_w{WINDAGE:.2f}.nc") as ds:
        times = pd.to_datetime(ds.time.values)
        lon, lat = ds.lon.values, ds.lat.values
    for n, s in enumerate(seg.itertuples()):
        m = (times >= s.t0) & (times <= s.t0 + pd.Timedelta(hours=skill.SEGMENT_HOURS)) & np.isfinite(lon[n])
        ax.plot(np.r_[s.lon0, lon[n][m]], np.r_[s.lat0, lat[n][m]], color=UNIT_COLOURS[s.buoy], lw=1.0, alpha=0.8)
        ax.plot(lon[n][m][-1:], lat[n][m][-1:], "o", ms=3, color=UNIT_COLOURS[s.buoy], alpha=0.8)
    ax.scatter(seg.lon0, seg.lat0, s=10, color="k", zorder=5)
    mm = pd.read_csv(metrics)
    mm = mm[(mm.month == "jul") & (mm.source == source) & np.isclose(mm.windage, WINDAGE)]
    ax.text(0.03, 0.03, f"skill {mm.lw.mean():.2f}\nseparation at 24 h {mm.sep_24h_km.mean():.1f} km",
            transform=ax.transAxes, fontsize=8, va="bottom",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.7", lw=0.5))
    lon0, lon1, lat0, lat1 = EXTENT
    ax.set(xlim=(lon0, lon1), ylim=(lat0, lat1), aspect=1 / np.cos(np.radians((lat0 + lat1) / 2)))
    ax.set_title(f"({letter}) {title}", loc="left", fontsize=9)
    ax.tick_params(labelsize=7)
    ax.grid(alpha=0.25, lw=0.5)


def main() -> int:
    record = pd.read_csv(DATA / "drifters_2026.csv", parse_dates=["time"])
    record["deployment"] = record.deployment.fillna("")
    obs = record[(record.status == "drifting") & record.in_domain_b & record.deployment.str.endswith("jul")]
    seg = skill.segments(record, "jul")
    coast = gpd.read_file(COAST)
    for name, (labels, ncol) in FIGURES.items():
        nrow = int(np.ceil(len(labels) / ncol))
        fig, axs = plt.subplots(nrow, ncol, figsize=(3.9 * ncol, 4.1 * nrow), layout="constrained",
                                sharex=True, sharey=True)
        for k, ax in enumerate(axs.flat):
            if k < len(labels):
                panel(ax, labels[k], coast, obs, seg, "abcdefghij"[k])
            else:
                ax.set_axis_off()
        handles = [plt.Line2D([], [], color="k", lw=1.8, label="observed, units 9 and 11"),
                   plt.Line2D([], [], color=UNIT_COLOURS[9], lw=1.0, marker="o", ms=3,
                              label="simulated from unit 9, 24 h"),
                   plt.Line2D([], [], color=UNIT_COLOURS[11], lw=1.0, marker="o", ms=3,
                              label="simulated from unit 11, 24 h"),
                   plt.Line2D([], [], color="k", lw=0, marker="o", ms=3, label="release")]
        fig.supxlabel("Longitude (°E)", fontsize=9)
        fig.supylabel("Latitude (°N)", fontsize=9)
        fig.legend(handles=handles, loc="outside upper center", ncol=4, fontsize=8, frameon=False)
        path = ROOT / "figures" / f"drifter_tracks_{name}_2026_jul.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
