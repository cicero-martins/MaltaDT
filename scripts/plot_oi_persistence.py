"""Figure of the persistence of a radar analysis inserted into the restart.

Reads the hourly table written by ``oi_persistence.py`` for the control run
and the run started from the analysed restart of 6 July 2026 00:00, and draws
(a) the projection of the top-layer difference on the initial increment and
its rms, (b) the rms departure of both runs from the radar observations and
(c) the northward velocity at the hourly drifter positions.

Usage: plot_oi_persistence.py [csv] [png]
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "outputs/oi_radar/persistence_0706.csv"
PNG = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "figures/oi_radar_persistence_jul26.png"

INERTIAL_H = 20.4
GREY, BLUE, INK = "#8a8a8a", "#2a6fb0", "#222222"

d = pd.read_csv(CSV, parse_dates=["time"])
t0 = d.time.min()
hours = (d.time - t0).dt.total_seconds() / 3600.0
per_hour = d.groupby("time").first().reset_index()
h1 = (per_hour.time - t0).dt.total_seconds() / 3600.0

fig, axes = plt.subplots(3, 1, figsize=(7.0, 8.2), sharex=False)

ax = axes[0]
ax.plot(h1, per_hour.proj, color=BLUE, lw=1.8, label="projection on the initial increment")
ax.axhline(0, color=INK, lw=0.6)
ax.axvline(INERTIAL_H / 2, color=GREY, lw=0.8, ls=":")
ax.axvline(INERTIAL_H, color=GREY, lw=0.8, ls=":")
ax.text(INERTIAL_H / 2, 0.92, " half inertial period", color=GREY, fontsize=8, va="top")
ax.text(INERTIAL_H, 0.92, " inertial period", color=GREY, fontsize=8, va="top")
ax.set_ylabel("fraction of the increment")
ax.set_ylim(-0.25, 1.05)
ax2 = ax.twinx()
ax2.plot(h1, per_hour.rms_diff, color=INK, lw=1.0, ls="--", label="rms difference (right axis)")
ax2.set_ylabel("rms difference (m/s)")
ax2.set_ylim(0, 0.13)
lines = ax.get_lines()[:1] + ax2.get_lines()
ax.legend(lines, [l.get_label() for l in lines], fontsize=8, loc="upper right", frameon=False,
          bbox_to_anchor=(1.0, 0.8))
ax.set_xlim(0, 24)
ax.set_xlabel("hours after the analysis of 6 July 2026 00:00")
ax.set_title("(a) Top-layer difference, analysed run minus control", fontsize=10, loc="left")

ax = axes[1]
ax.plot(h1, per_hour.rms_radar_control, color=GREY, lw=1.6, label="control")
ax.plot(h1, per_hour.rms_radar_analysed, color=BLUE, lw=1.6, label="analysed")
ax.set_xlim(0, 24)
ax.set_ylabel("rms departure (m/s)")
ax.set_xlabel("hours after the analysis of 6 July 2026 00:00")
ax.legend(fontsize=8, frameon=False, loc="lower right")
ax.set_title("(b) Departure from the radar observations, all observations", fontsize=10, loc="left")

ax = axes[2]
dr = d.dropna(subset=["u_obs"])
markers = {dep: m for dep, m in zip(sorted(dr.deployment.dropna().unique()), ["o", "s", "^", "D"])}
for dep, g in dr.groupby("deployment"):
    mk = markers.get(dep, "o")
    unit = "unit " + str(dep).split("_")[0]
    hh = (g.time - t0).dt.total_seconds() / 3600.0
    ax.plot(hh, g.v_obs, color=INK, marker=mk, ms=4, lw=0.8, label=f"drifter, {unit}")
    ax.plot(hh, g.v_control, color=GREY, marker=mk, ms=3, lw=1.2, label=f"control, {unit}")
    ax.plot(hh, g.v_analysed, color=BLUE, marker=mk, ms=3, lw=1.2, label=f"analysed, {unit}")
ax.axhline(0, color=INK, lw=0.6)
ax.set_xlim(0, 24)
ax.set_xlabel("hours after the analysis of 6 July 2026 00:00")
ax.set_ylabel("northward velocity (m/s)")
ax.legend(fontsize=7, frameon=False, ncol=2, loc="lower left")
ax.set_title("(c) Northward velocity at the hourly drifter positions", fontsize=10, loc="left")

for a in axes:
    a.grid(color="#dddddd", lw=0.5)
    a.tick_params(labelsize=8)
fig.tight_layout()
PNG.parent.mkdir(exist_ok=True)
fig.savefig(PNG, dpi=150)
print(PNG)
