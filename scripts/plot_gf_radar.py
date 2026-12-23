"""Figures of the Green's function fit of forcing parameters to the radar currents, July 2026.

Reads the outputs of gf_radar_fit.py (fit.json, drifters.csv) and of gf_response_maps.py and
writes, under figures/,

  gf_radar_fit_jul26.png       response of the radar observations to each perturbation and the
                               parameters fitted, with their spread;
  gf_radar_maps_jul26.png      time-mean response of the top-layer and depth-mean current to each
                               perturbation over 6 to 9 July 2026;
  gf_radar_drifters_jul26.png  northward velocity at the drifters and the statistics of the fit.

The run with the fitted parameters enters the drifter figure when its directory is passed with
--fitted.

    python plot_gf_radar.py [--fit outputs/gf_radar/jul26_0609] [--maps <nc>] [--fitted <dir>]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"

LABELS = ["tilt_north", "tilt_east", "current_south", "wind_scale", "wind_rotate"]
NAMES = {"tilt_north": "level tilt, north", "tilt_east": "level tilt, east",
         "current_south": "uniform current, south", "wind_scale": "wind speed",
         "wind_rotate": "wind direction"}
PERT = {"tilt_north": "+0.05 m per 100 km", "tilt_east": "−0.05 m per 100 km",
        "current_south": "−0.05 m/s", "wind_scale": "× 1.25", "wind_rotate": "+20°"}
UNIT = {"tilt_north": (0.05, "m/100 km"), "tilt_east": (-0.05, "m/100 km"),
        "current_south": (-0.05, "m/s"), "wind_scale": (0.25, "of the speed"),
        "wind_rotate": (20.0, "°")}
COLOR = {"tilt_north": "#0072B2", "tilt_east": "#56B4E9", "current_south": "#D55E00",
         "wind_scale": "#009E73", "wind_rotate": "#CC79A7"}
GREY, INK = "#8a8a8a", "#222222"


def style(ax):
    ax.grid(color="#e2e2e2", lw=0.5)
    ax.tick_params(labelsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def fig_fit(fit: dict, out: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    y = np.arange(len(LABELS))[::-1]
    ax = axes[0]
    resp = [fit["single_parameter"][k]["rms_response"] for k in LABELS]
    ax.barh(y, resp, color=[COLOR[k] for k in LABELS], height=0.6)
    for yi, r, k in zip(y, resp, LABELS):
        ax.text(r + 0.002, yi, f"{r:.3f}", va="center", fontsize=8)
    ax.set_yticks(y, [f"{NAMES[k]}\n{PERT[k]}" for k in LABELS], fontsize=8)
    ax.set_xlabel("rms change of the current at the radar observations (m/s)", fontsize=8)
    ax.set_xlim(0, max(resp) * 1.25)
    ax.set_title("(a) Response to the perturbation applied", fontsize=10, loc="left")
    style(ax)
    ax = axes[1]
    eta = [fit["eta_inflated"][k] for k in LABELS]
    sd = [fit["posterior_std_inflated"][k] for k in LABELS]
    ax.axvline(0, color=INK, lw=0.6)
    ax.axvline(1, color=GREY, lw=0.8, ls=":")
    ax.errorbar(eta, y, xerr=sd, fmt="none", ecolor=INK, elinewidth=1, capsize=3)
    ax.scatter(eta, y, c=[COLOR[k] for k in LABELS], s=60, zorder=3, edgecolor="white", linewidth=1.5)
    for yi, e, k in zip(y, eta, LABELS):
        size, unit = UNIT[k]
        val = e * size
        txt = f"{1 + val:.3f} {unit}" if k == "wind_scale" else f"{val:+.3f} {unit}"
        if k == "wind_scale":
            txt = f"× {1 + val:.2f}"
        elif k == "wind_rotate":
            txt = f"{val:+.0f}°"
        ax.text(e, yi + 0.28, txt, ha="center", fontsize=8)
    ax.set_yticks(y, ["" for _ in LABELS])
    ax.set_xlabel("fitted value, in units of the perturbation applied", fontsize=8)
    ax.set_ylim(-0.6, len(LABELS) - 0.3)
    ax.text(1, -0.55, " perturbation\n applied", color=GREY, fontsize=7, va="bottom")
    ax.set_title(f"(b) Parameters fitted to the radar, rms {fit['rms_before']:.3f} → {fit['rms_after']:.3f} m/s",
                 fontsize=10, loc="left")
    style(ax)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def fig_maps(ds: xr.Dataset, out: Path) -> None:
    x, y = ds.x.values, ds.y.values
    box = (x > 13.9) & (x < 15.05) & (y > 35.55) & (y < 36.4)
    fig, axes = plt.subplots(2, 6, figsize=(17, 6.4), sharex=True, sharey=True, layout="constrained")
    rows = (("top", "top layer"), ("mean", "depth mean"))
    for r, (lev, levname) in enumerate(rows):
        for c, k in enumerate(["control"] + LABELS):
            ax = axes[r, c]
            u, v = ds[f"{k}_u_{lev}"].values, ds[f"{k}_v_{lev}"].values
            sp = np.hypot(u, v)
            ctl = k == "control"
            sc = ax.scatter(x[box], y[box], c=sp[box], s=0.8, cmap="Greys" if ctl else "Oranges",
                            vmin=0, vmax=0.3 if ctl else 0.1, rasterized=True)
            # one arrow per cell of 0.06 degrees, the length scaled within each panel
            gx, gy = np.floor(x[box] / 0.06), np.floor(y[box] / 0.06)
            df = pd.DataFrame(dict(gx=gx, gy=gy, x=x[box], y=y[box], u=u[box], v=v[box])).groupby(["gx", "gy"]).mean()
            ref = float(np.round(max(np.percentile(np.hypot(df.u, df.v), 90), 0.005), 3))
            q = ax.quiver(df.x, df.y, df.u, df.v, scale=ref * 14, width=0.004,
                          color=INK if ctl else COLOR[k])
            ax.quiverkey(q, 0.80, 1.02, ref, f"{ref:.3f} m/s", labelpos="W", fontproperties=dict(size=7))
            if r == 0:
                ax.set_title("control, mean current" if ctl else f"{NAMES[k]}, {PERT[k]}", fontsize=9, pad=14)
            if c == 0:
                ax.set_ylabel(levname, fontsize=9)
            ax.set_aspect(1 / np.cos(np.radians(36.0)))
            ax.tick_params(labelsize=7)
            if c == 0:
                fig.colorbar(sc, ax=axes[r, 0], location="bottom", shrink=0.8, pad=0.02,
                             label="control speed (m/s)").ax.tick_params(labelsize=7)
        fig.colorbar(sc, ax=axes[r, 1:], location="right", shrink=0.8,
                     label="speed of the response (m/s)").ax.tick_params(labelsize=7)
    fig.savefig(out, dpi=150)
    plt.close(fig)


def stats(uo, vo, um, vm) -> dict:
    o, m = uo + 1j * vo, um + 1j * vm
    a, b = o - o.mean(), m - m.mean()
    rho = abs((a * np.conj(b)).sum()) / np.sqrt((abs(a) ** 2).sum() * (abs(b) ** 2).sum())
    return dict(rho=float(rho), rms=float(np.sqrt(np.mean(abs(o - m) ** 2))), mv=float(np.mean(vm)))


def fig_drifters(fit: dict, dr: pd.DataFrame, out: Path, fitted: pd.DataFrame | None) -> None:
    eta = np.array([fit["eta"][k] for k in LABELS])
    gu = np.stack([(dr[f"u_{k}"] - dr.u_control).values for k in LABELS], 1)
    gv = np.stack([(dr[f"v_{k}"] - dr.v_control).values for k in LABELS], 1)
    dr = dr.assign(u_predicted=dr.u_control + gu @ eta, v_predicted=dr.v_control + gv @ eta)
    series = [("control", "control", GREY), ("current_south", NAMES["current_south"] + ", " + PERT["current_south"],
                                              COLOR["current_south"]),
              ("wind_scale", NAMES["wind_scale"] + ", " + PERT["wind_scale"], COLOR["wind_scale"]),
              ("predicted", "predicted with the fitted parameters", "#7a3db8")]
    if fitted is not None:
        dr = dr.merge(fitted[["time", "deployment", "u_fitted", "v_fitted"]], on=["time", "deployment"])
        series.append(("fitted", "run with the fitted parameters", INK))
    deps = sorted(dr.deployment.unique())
    fig = plt.figure(figsize=(11, 7.4))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1])
    for i, dep in enumerate(deps):
        ax = fig.add_subplot(gs[0, i])
        g = dr[dr.deployment == dep].sort_values("time")
        ax.plot(g.time, g.v_obs, color=INK, lw=2.2, label="drifter")
        for k, name, col in series:
            ax.plot(g.time, g[f"v_{k}"], color=col, lw=1.3, ls="--" if k == "fitted" else "-", label=name)
        ax.axhline(0, color=INK, lw=0.5)
        ax.set_title(f"({'ab'[i]}) Unit {dep.split('_')[0]}, northward velocity", fontsize=10, loc="left")
        ax.set_ylabel("m/s", fontsize=8)
        ax.tick_params(axis="x", labelrotation=30)
        style(ax)
        if i == 0:
            ax.legend(fontsize=7, frameon=False, loc="lower left")
    rows = ["control", "tilt_north", "tilt_east", "current_south", "wind_scale", "wind_rotate", "predicted"]
    if fitted is not None:
        rows.append("fitted")
    st = {k: stats(dr.u_obs, dr.v_obs, dr[f"u_{k}"], dr[f"v_{k}"]) for k in rows}
    names = {"control": "control", "predicted": "predicted, fitted", "fitted": "run, fitted"} | NAMES
    cols = {"control": GREY, "predicted": "#7a3db8", "fitted": INK} | COLOR
    yy = np.arange(len(rows))[::-1]
    for j, (key, lab) in enumerate((("rho", "complex correlation"), ("rms", "rms vector difference (m/s)"))):
        ax = fig.add_subplot(gs[1, j])
        vals = [st[k][key] for k in rows]
        ax.barh(yy, vals, color=[cols[k] for k in rows], height=0.6)
        for yi, v in zip(yy, vals):
            ax.text(v + 0.005, yi, f"{v:.2f}" if key == "rho" else f"{v:.3f}", va="center", fontsize=8)
        ax.set_yticks(yy, [names[k] for k in rows] if j == 0 else ["" for _ in rows], fontsize=8)
        ax.set_xlabel(lab, fontsize=8)
        ax.set_xlim(0, max(vals) * 1.2)
        ax.set_title(f"({'cd'[j]}) Fit at the drifters, {len(dr)} hours", fontsize=10, loc="left")
        style(ax)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fit", type=Path, default=ROOT / "outputs/gf_radar/jul26_0609")
    ap.add_argument("--maps", type=Path, default=ROOT / "outputs/gf_radar/response_maps_0609.nc")
    ap.add_argument("--fitted", type=Path, default=None)
    a = ap.parse_args(argv)
    fit = json.loads((a.fit / "fit.json").read_text())
    dr = pd.read_csv(a.fit / "drifters.csv", parse_dates=["time"])
    fig_fit(fit, FIG / "gf_radar_fit_jul26.png")
    if a.maps.exists():
        fig_maps(xr.open_dataset(a.maps), FIG / "gf_radar_maps_jul26.png")
    fitted = pd.read_csv(a.fitted / "drifters.csv", parse_dates=["time"]) if a.fitted else None
    fig_drifters(fit, dr, FIG / "gf_radar_drifters_jul26.png", fitted)
    print("figures written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
