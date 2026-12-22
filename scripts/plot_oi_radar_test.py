"""Figure of the first analysis test of the radar currents (oi_radar_analysis.py), July 2026.

Reads the outputs fetched from simit into outputs/oi_radar and writes figures/oi_radar_test_jul26.png.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "oi_radar"
RUNS = {"short run from 3 July": "v03_3d20s_0703_0709_uv_thd_2026",
        "summer run from 15 June": "v03_3d20s_0615_0915_uv_thd_ren2_2026"}
# centre of each stretched sigma layer as a fraction of the column, bottom to top
SIGMA = np.array([-1., -.8624, -.7426, -.6381, -.5472, -.4679, -.3989, -.3388, -.2864, -.2408, -.201, -.1664,
                  -.1363, -.11, -.0871, -.0672, -.0498, -.0347, -.0215, -.01, 0.])
HOUR = "20260706_1200"


def main() -> int:
    fig = plt.figure(figsize=(13, 8.5))
    gs = fig.add_gridspec(2, 3, height_ratios=(1.25, 1))
    ax = fig.add_subplot(gs[0, :2])
    ds = xr.open_dataset(OUT / RUNS["short run from 3 July"] / f"increment_3d_{HOUR}.nc")
    obs = pd.read_csv(OUT / RUNS["short run from 3 July"] / f"obs_{HOUR}.csv")
    sp = np.hypot(ds.du[:, -1], ds.dv[:, -1])
    sc = ax.scatter(ds.x, ds.y, c=sp, s=2, cmap="viridis", vmin=0, vmax=0.4)
    # one arrow per cell of 0.03 degrees, so that the fine coastal faces do not crowd the map
    cell = pd.Series(np.arange(ds.sizes["face"])).groupby(
        [np.floor(ds.x.values / 0.03), np.floor(ds.y.values / 0.03)]).first().values
    ax.quiver(ds.x[cell], ds.y[cell], ds.du[cell, -1], ds.dv[cell, -1], scale=5, width=0.002, color="w")
    tot = obs[obs.kind == "total"]
    ax.plot(tot.lon, tot.lat, "k+", ms=3, mew=0.5, label="total")
    rad = obs[obs.kind == "radial"]
    ax.plot(rad.lon, rad.lat, ".", color="#e8402e", ms=2, label="radial, Ta' Barkat and Għar Lapsi")
    dr = pd.read_csv(OUT / RUNS["short run from 3 July"] / "analysis_hours.csv").dropna(subset=["u_obs"])
    for n, (_, g) in enumerate(dr.groupby("deployment")):
        ax.plot(g.lon, g.lat, color="#f5a623", lw=1.5, label="drifter tracks, 6 to 8 July" if n == 0 else None)
    ax.set_aspect(1 / np.cos(np.radians(35.9)))
    ax.set_xlim(14.1, 15.05)
    ax.set_ylim(35.65, 36.25)
    ax.legend(fontsize=7.5, loc="lower left")
    fig.colorbar(sc, ax=ax, shrink=0.8, label="top-layer increment (m/s)")
    ax.set_title("(a) Increment of the top-layer current, 6 July 12:00, short run", fontsize=9, loc="left")

    ax = fig.add_subplot(gs[0, 2])
    centre = (SIGMA[1:] + SIGMA[:-1]) / 2 * 132
    for (lab, case), col in zip(RUNS.items(), ("#257de0", "#00b894")):
        p = pd.read_csv(OUT / case / "increment_profile.csv")
        prof = p[[f"rms_inc_l{i:02d}" for i in range(20)]].median().values
        ax.plot(prof, centre, marker="o", ms=3, color=col, label=lab)
    ax.set_ylim(-80, 0)
    ax.set_xlabel("rms increment over the domain (m/s)")
    ax.set_ylabel("depth of the layer centre at 132 m (m)")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7.5, loc="lower right")
    ax.set_title("(b) Increment by layer, median of the hours", fontsize=9, loc="left")

    for i, (lab, case) in enumerate(RUNS.items()):
        ax = fig.add_subplot(gs[1, i])
        d = pd.read_csv(OUT / case / "analysis_hours.csv", parse_dates=["time"]).dropna(subset=["u_obs"])
        for dep, g in d.groupby("deployment"):
            ax.plot(g.time, g.v_obs, color="k", lw=1.2, label="drifter" if dep == d.deployment.iloc[0] else None)
            ax.plot(g.time, g.v_b, color="#257de0", lw=1, alpha=0.6, label="background" if dep == d.deployment.iloc[0] else None)
            ax.plot(g.time, g.v_a, color="#e8402e", lw=1.2, label="analysis" if dep == d.deployment.iloc[0] else None)
        ax.axhline(0, color="0.6", lw=0.5)
        ax.grid(alpha=0.3)
        ax.set_ylabel("northward velocity (m/s)")
        ax.legend(fontsize=7.5, loc="lower left", ncol=3)
        ax.set_title(f"({'cd'[i]}) At the drifters, {lab}", fontsize=9, loc="left")
        ax.tick_params(axis="x", labelsize=7, rotation=30)
    ax = fig.add_subplot(gs[1, 2])
    rows = []
    for lab, case in RUNS.items():
        d = pd.read_csv(OUT / case / "analysis_hours.csv").dropna(subset=["u_obs"])
        for s, su, sv in (("background", "u_b", "v_b"), ("analysis", "u_a", "v_a")):
            wo, wm = d.u_obs + 1j * d.v_obs, d[su] + 1j * d[sv]
            a, b = wo - wo.mean(), wm - wm.mean()
            rows.append((f"{lab.split()[0]}, {s}", abs((np.conj(a) * b).mean() / np.sqrt((abs(a)**2).mean() * (abs(b)**2).mean())),
                         np.sqrt((abs(wm - wo)**2).mean())))
    y = np.arange(len(rows))
    ax.barh(y + 0.2, [r[1] for r in rows], 0.4, color="#257de0", label="complex correlation")
    ax.barh(y - 0.2, [r[2] for r in rows], 0.4, color="#f5a623", label="rms vector difference (m/s)")
    ax.set_yticks(y, [r[0] for r in rows], fontsize=8)
    ax.invert_yaxis()
    ax.legend(fontsize=7.5, loc="lower right")
    ax.grid(alpha=0.3, axis="x")
    ax.set_title("(e) Fit to the drifters over 110 hours", fontsize=9, loc="left")
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "oi_radar_test_jul26.png", dpi=150)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
