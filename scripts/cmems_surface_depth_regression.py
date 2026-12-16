"""Regression of the CMEMS current over the column on its surface current at the boundary of domain B.

A correction of the boundary current by the HF radar would be known at the
surface alone, and would reach the layers below only through a relation
between the surface current and the current at depth. The relation tested is
the one held by CMEMS itself. For every CMEMS cell crossed by the open boundary
of domain B the hourly current is written as w = u + iv, its mean over the
period is removed, and at each level the complex regression coefficient on the
first level (1.0 m),

    R(z) = <w(z) w*(s)> / <|w(s)|^2>,

and the complex correlation rho(z) = <w(z) w*(s)> / (<|w(z)|^2> <|w(s)|^2>)^(1/2)
are computed. |R| is the fraction of a surface anomaly carried to depth z, its
argument the rotation, and |rho|^2 the fraction of the variance at z that the
surface accounts for. The anomaly is split at a period of 40 h into a
subinertial band and a band holding the inertial oscillation (20.4 h), the
diurnal and semidiurnal tides and the breeze, since the two bands enter a
boundary correction differently.

The hourly three-dimensional product is held for the last two months alone,
so the periods are 2 to 10 July 2026, the window of the drifter runs, and
20 October to 15 December 2026. Statistics are taken over the boundary cells
wet at each level, as median and quartiles.

Output: data/processed/cmems_surface_depth_regression.csv,
figures/cmems_surface_depth_regression.png
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr
from scipy.signal import butter, filtfilt

ROOT = Path(__file__).resolve().parents[1]
PLI = ROOT / "model" / "forecast" / "v03m_3d20s_1212_1216_fc20261214" / "malta_v03m_bnd.pli"
PERIODS = {
    "2-10 Jul 2026": ROOT / "data" / "raw" / "cmems_2026-07" / "cmems-currents-1h_2026-07-02_2026-07-10.nc",
    "20 Oct-15 Dec 2026": ROOT / "data" / "raw" / "cmems_cur1h_2026-autumn"
    / "cmems-currents-1h_2026-10-20_2026-12-15.nc",
}
OUT = ROOT / "data" / "processed" / "cmems_surface_depth_regression.csv"
FIGURE = ROOT / "figures" / "cmems_surface_depth_regression.png"
MAX_DEPTH = 200.0     # m
CUTOFF = 40.0         # h, between the subinertial band and the inertial period of 20.4 h
TRIM = 24             # h removed at each end after filtering
BANDS = ("total", "subinertial", "superinertial")
COLOURS = {"total": "#257de0", "subinertial": "#f47230", "superinertial": "#00b894"}


def boundary_cells(ds: xr.Dataset) -> list[tuple[int, int]]:
    """Indices of the CMEMS cells nearest to the points of the boundary polyline."""
    pts = np.loadtxt(PLI, skiprows=2)
    lon, lat = ds.longitude.values, ds.latitude.values
    cells = {(int(np.abs(lat - y).argmin()), int(np.abs(lon - x).argmin())) for x, y in pts}
    return sorted(cells)


def lowpass(w: np.ndarray) -> np.ndarray:
    b, a = butter(4, 1.0 / CUTOFF, fs=1.0)
    return filtfilt(b, a, w.real, axis=0) + 1j * filtfilt(b, a, w.imag, axis=0)


def regress(w: np.ndarray) -> dict[str, np.ndarray]:
    """Complex regression and correlation of every level on the first, w of shape (time, depth)."""
    s = w[:, 0]
    cross = (w * np.conj(s)[:, None]).mean(axis=0)
    var_s = (np.abs(s) ** 2).mean()
    var_z = (np.abs(w) ** 2).mean(axis=0)
    return {"R": cross / var_s, "rho": cross / np.sqrt(var_z * var_s), "rms": np.sqrt(var_z)}


def analyse(label: str, path: Path) -> pd.DataFrame:
    ds = xr.open_dataset(path).sel(depth=slice(0, MAX_DEPTH))
    depth = ds.depth.values
    rows = []
    for j, i in boundary_cells(ds):
        u = ds.uo.isel(latitude=j, longitude=i).values
        v = ds.vo.isel(latitude=j, longitude=i).values
        if np.isnan(u[:, 0]).any():
            continue
        wet = ~np.isnan(u).any(axis=0)
        w = (u + 1j * v)[:, wet]
        w = w - w.mean(axis=0)
        low = lowpass(w)
        parts = {"total": w, "subinertial": low, "superinertial": w - low}
        for band, x in parts.items():
            r = regress(x[TRIM:-TRIM])
            for k, z in enumerate(depth[wet]):
                rows.append({"period": label, "band": band, "lat": float(ds.latitude[j]),
                             "lon": float(ds.longitude[i]), "depth": float(z),
                             "R_abs": abs(r["R"][k]), "R_deg": np.degrees(np.angle(r["R"][k])),
                             "rho_abs": abs(r["rho"][k]), "rms": r["rms"][k]})
    return pd.DataFrame(rows)


def summarise(cells: pd.DataFrame) -> pd.DataFrame:
    g = cells.groupby(["period", "band", "depth"])
    out = g.agg(n_cells=("rho_abs", "size"),
                rho_med=("rho_abs", "median"),
                rho_q25=("rho_abs", lambda x: x.quantile(0.25)),
                rho_q75=("rho_abs", lambda x: x.quantile(0.75)),
                R_med=("R_abs", "median"),
                R_q25=("R_abs", lambda x: x.quantile(0.25)),
                R_q75=("R_abs", lambda x: x.quantile(0.75)),
                R_deg_med=("R_deg", "median"),
                rms_med=("rms", "median"))
    return out.reset_index()


def figure(summary: pd.DataFrame) -> None:
    periods = list(PERIODS)
    fig, axes = plt.subplots(len(periods), 3, figsize=(10, 7.5), sharey=True)
    columns = (("rho", "|ρ| with the current at 1 m"), ("R", "|R|, share of the surface anomaly"),
               ("rms", "rms of the anomaly (m/s)"))
    for r, period in enumerate(periods):
        for c, (key, title) in enumerate(columns):
            ax = axes[r, c]
            for band in BANDS:
                d = summary[(summary.period == period) & (summary.band == band) & (summary.n_cells >= 5)]
                if key == "rms":
                    ax.plot(d.rms_med, d.depth, color=COLOURS[band], lw=2, label=band)
                else:
                    ax.fill_betweenx(d.depth, d[f"{key}_q25"], d[f"{key}_q75"],
                                     color=COLOURS[band], alpha=0.15, lw=0)
                    ax.plot(d[f"{key}_med"], d.depth, color=COLOURS[band], lw=2, label=band)
            ax.set_ylim(MAX_DEPTH, 0)
            ax.grid(color="0.9", lw=0.6)
            if key != "rms":
                ax.set_xlim(0, 1.05)
            if r == 0:
                ax.set_title(title, fontsize=10)
            if c == 0:
                ax.set_ylabel(f"{period}\ndepth (m)")
    axes[0, 2].legend(frameon=False, fontsize=9, loc="lower right")
    fig.suptitle("CMEMS hourly current over the column against the current at 1 m, "
                 "boundary cells of domain B (median and quartiles)", fontsize=10)
    fig.tight_layout()
    FIGURE.parent.mkdir(exist_ok=True)
    fig.savefig(FIGURE, dpi=150)


def main() -> None:
    cells = pd.concat([analyse(k, p) for k, p in PERIODS.items()], ignore_index=True)
    summary = summarise(cells)
    summary.to_csv(OUT, index=False, float_format="%.4f")
    figure(summary)
    pick = summary[summary.depth.round().isin([1, 5, 11, 19, 30, 51, 98, 145])]
    with pd.option_context("display.width", 160, "display.max_rows", 200):
        print(pick[["period", "band", "depth", "n_cells", "rho_med", "R_med", "R_deg_med", "rms_med"]]
              .round(3).to_string(index=False))


if __name__ == "__main__":
    main()
