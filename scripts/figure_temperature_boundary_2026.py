"""Top-layer temperature of the runs from 15 June 2026 under each open boundary and vertical discretisation.

The summer run (Riemann boundary, stretched sigma layers) cools by 4 to 6 degC
against CMEMS within its first three weeks, while the run with the level
prescribed at the boundary on the same layers and the run with the Riemann
boundary on z-sigma layers stay within 1 to 2 degC (docs/drifters_2026_dataset.md,
Section 6). Two panels set the three runs beside CMEMS from 15 June to 11 July,

    (a) the daily mean of the top layer at the station blue_buoy;
    (b) the area-weighted mean of the top layer over domain B at 00 UTC
        (top_temperature_2026.py), against the mean of the CMEMS surface level
        over the box of domain B weighted by the cosine of latitude.

Inputs: outputs/blue_currents_2026/summer_station.nc and summer_wlb_station.nc
(blue_currents_2026.py --extract), outputs/blue_currents_2026/zsigma_blue_top_daily.csv
(top layer of the z-sigma run at blue_buoy, taken from its history file on simit),
data/processed/top_temperature_2026.csv and the daily CMEMS temperature of the
summer of 2026.

    python figure_temperature_boundary_2026.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
ST = ROOT / "outputs" / "blue_currents_2026"
CMEMS = next((ROOT / "data" / "raw" / "cmems_2026-summer").glob("cmems_thetao_*.nc"))
DOMAIN = ROOT / "data" / "processed" / "top_temperature_2026.csv"
FIGURE = ROOT / "figures" / "temperature_boundary_2026.png"
BLUE_LONLAT = (14.5388, 35.9294)
EXTENT = (14.03, 15.01, 35.69, 36.31)
START, STOP = pd.Timestamp("2026-06-15"), pd.Timestamp("2026-07-11")
RUNS = (("Riemann boundary, stretched σ (summer run)", "#257de0", "-"),
        ("prescribed level, stretched σ", "#f47230", "-"),
        ("Riemann boundary, z-σ", "#7a5195", "-"))
CASES = ("v03_3d20s_0615_0915_uv_thd_ren", "v03_3d20s_0615_0711_uv_thd_wlb_2026",
         "v03_3d20z_0615_0711_uv_thd_tsens_bs_2026")


def station_top(name: str) -> pd.Series:
    with xr.open_dataset(ST / name) as st:
        s = pd.Series(st.t.isel(laydim=-1).values, index=pd.to_datetime(st.time.values))
    return s.resample("1D").mean()[START:STOP]


def main() -> int:
    blue = [station_top("summer_station.nc"), station_top("summer_wlb_station.nc"),
            pd.read_csv(ST / "zsigma_blue_top_daily.csv", index_col=0, parse_dates=True).iloc[:, 0][START:STOP]]
    th = xr.open_dataset(CMEMS).thetao.isel(depth=0)
    cm_blue = th.sel(longitude=BLUE_LONLAT[0], latitude=BLUE_LONLAT[1], method="nearest") \
        .to_series().resample("1D").mean()[START:STOP]
    box = th.sel(longitude=slice(*EXTENT[:2]), latitude=slice(*EXTENT[2:]))
    w = np.cos(np.radians(box.latitude))
    cm_dom = box.weighted(w.where(box.notnull().any("time"), 0)).mean(("latitude", "longitude")).to_series()
    cm_dom.index = cm_dom.index.normalize()

    dom = pd.read_csv(DOMAIN, index_col=0, parse_dates=True)
    # the summer run is joined across its restart of 25 June
    summer = dom.filter(like="ren1").iloc[:, 0].combine_first(dom.filter(like="ren2").iloc[:, 0])
    domain = [summer, dom[CASES[1]], dom[CASES[2]]]

    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.4), sharey=True, layout="constrained")
    for ax, series, cm, title in ((axs[0], blue, cm_blue, "(a) top layer at BLUE, daily mean"),
                                  (axs[1], domain, cm_dom, "(b) top layer over domain B, area mean at 00 UTC")):
        ax.plot(cm.index + pd.Timedelta(hours=12 * int(ax is axs[0])), cm.values, color="#00b894", lw=2.0,
                label="CMEMS, surface level")
        for (label, color, ls), s in zip(RUNS, series):
            s = s.dropna()
            x = s.index + pd.Timedelta(hours=12 * int(ax is axs[0]))
            ax.plot(x, s.values, color=color, ls=ls, lw=1.5, marker="o" if ax is axs[1] else None, ms=3.5,
                    label=label)
        ax.axvline(pd.Timestamp("2026-06-25"), color="0.5", lw=0.8, ls=":")
        ax.set_title(title, loc="left", fontsize=9.5)
        ax.set_xlim(START, STOP)
        ax.grid(alpha=0.3)
        ax.tick_params(labelsize=8)
    axs[0].set_ylabel("Temperature (°C)", fontsize=9)
    axs[0].text(pd.Timestamp("2026-06-25"), axs[0].get_ylim()[0], " release of the tracers", fontsize=7.5,
                color="0.4", va="bottom")
    axs[0].legend(fontsize=8, frameon=False, loc="lower left")
    fig.autofmt_xdate()
    fig.savefig(FIGURE, dpi=150)
    print("wrote", FIGURE)
    for (label, _, _), s in zip(RUNS, blue):
        d = (s - cm_blue).dropna()
        print(f"BLUE {label}: {d.iloc[0]:+.2f} on {d.index[0].date()}, min {d.min():+.2f}, mean {d.mean():+.2f}")
    for (label, _, _), s in zip(RUNS, domain):
        d = (s - cm_dom.reindex(s.index)).dropna()
        print(f"domain {label}: " + ", ".join(f"{k.date()} {v:+.2f}" for k, v in d.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
