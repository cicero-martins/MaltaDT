"""Simulated and observed drifter tracks of July 2026 under each configuration of the model.

One panel for each field, with the observed tracks of units 9 and 11 from 6 to
8 July. Of the twelve segments of 24 hours scored by drifter_skill_2026.py,
released every 6 hours, the four that do not overlap in time are drawn, the
first and the fifth of each unit, at a windage of 1 per cent, each in its own
colour together with the observed track over the same 24 hours, so that the
simulated and the observed position at the end of the day can be compared.
The mean Liu-Weisberg skill and separation after 24 hours of each field, over
all twelve segments, are written in its panel. Two figures are drawn,

    figures/drifter_tracks_forcing_2026_jul.png
        CMEMS, the short run and its variants in the wind and pressure, the
        condition on the level at the boundary and the coupling with SWAN,
        and the surface current of the HF radar (hfr_drifter_skill_2026.py);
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
# segments drawn, by unit and number, the first and the fifth of each unit being a day apart
DRAWN = {(9, 0): "#257de0", (9, 4): "#00b894", (11, 0): "#f47230", (11, 4): "#f2a600"}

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
    # tracks of hfr_drifter_skill_2026.py, the radar totals filled with CMEMS outside their coverage
    "hfr": ("HF radar, gaps from CMEMS", OUT / "hfr", DATA / "drifter_skill_2026_hfr.csv", "hfr"),
}
FIGURES = {
    "forcing": (("cmems", "short", "icon2i", "wlb", "wlb_swan", "hfr"), 3),
    "spinup": (("cmems", "short", "ini", "ren2", "wlb", "wlb_ini", "wlb_long", "zsigma", "hfr"), 3),
}


def panel(ax, label: str, coast, obs: pd.DataFrame, seg: pd.DataFrame, letter: str) -> None:
    title, folder, metrics, source = FIELDS[label]
    coast.plot(ax=ax, color="#d9d4c7", edgecolor="#8c8678", linewidth=0.5)
    tracks = {}
    for buoy, g in obs.groupby("buoy"):
        g = g.sort_values("time")
        tracks[buoy] = g
        ax.plot(g.lon, g.lat, color="0.55", lw=1.0, zorder=3)
        ax.annotate(str(buoy), (g.lon.iloc[0], g.lat.iloc[0]), xytext=(-12, 2), textcoords="offset points",
                    fontsize=8, fontweight="bold", ha="right")
    with xr.open_dataset(folder / f"jul_{source}_w{WINDAGE:.2f}.nc") as ds:
        times = pd.to_datetime(ds.time.values)
        lon, lat = ds.lon.values, ds.lat.values
    day = pd.Timedelta(hours=skill.SEGMENT_HOURS)
    for n, s in enumerate(seg.itertuples()):
        colour = DRAWN.get((s.buoy, s.segment))
        if colour is None:
            continue
        g = tracks[s.buoy]
        o = g[(g.time >= s.t0) & (g.time <= s.t0 + day + pd.Timedelta(minutes=15))]
        ax.plot(o.lon, o.lat, color=colour, lw=3.0, zorder=4, solid_capstyle="round")
        ax.plot(o.lon.iloc[-1], o.lat.iloc[-1], "o", ms=6, color=colour, mec="k", mew=0.6, zorder=6)
        m = (times >= s.t0) & (times <= s.t0 + day) & np.isfinite(lon[n])
        ax.plot(np.r_[s.lon0, lon[n][m]], np.r_[s.lat0, lat[n][m]], color=colour, lw=1.4, ls=(0, (4, 2)), zorder=5)
        ax.plot(lon[n][m][-1], lat[n][m][-1], "o", ms=6, mfc="white", mec=colour, mew=1.6, zorder=6)
        ax.plot(s.lon0, s.lat0, "o", ms=3.5, color="k", zorder=7)
        ax.annotate(s.t0.strftime("%d Jul %H:%M"), (s.lon0, s.lat0), xytext=(5, 3), textcoords="offset points",
                    fontsize=6.5, color="0.2", zorder=7)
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
        handles = [plt.Line2D([], [], color="0.55", lw=1.0, label="observed track"),
                   plt.Line2D([], [], color="0.3", lw=3.0, marker="o", ms=6, mec="k", mew=0.6,
                              label="observed over the 24 h of a segment, with its end"),
                   plt.Line2D([], [], color="0.3", lw=1.4, ls=(0, (4, 2)), marker="o", ms=6, mfc="white",
                              mew=1.6, label="simulated over the same 24 h, with its end"),
                   plt.Line2D([], [], color="k", lw=0, marker="o", ms=3.5, label="release, UTC")]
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
