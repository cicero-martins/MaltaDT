"""Renewal time scales of the harbours from the passive tracers of the renewal runs.

Reads the tracer masses written by tracer_mass_renewal.py for the summer and
winter runs and gives, for each harbour, the fraction of the initial mass left
inside the harbour of release, the time at which it first falls below 1/e and
below 0.5 and 0.05, and the e-folding time of an exponential fitted to the
logarithm of the fraction. The share of each tracer held by the other harbour
and the mass over the whole domain are reported beside them, the latter as a
check of conservation, since the open boundary lies some 30 km from the mouths.

Usage:
    python tracer_renewal_times.py [--figure]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "renewal"
FIGURE = ROOT / "figures" / "tracer_renewal_2026.png"
RUNS = {"summer": "v03_3d20s_0615_0915_uv_thd_ren2_2026",
        "winter": "v03_3d20s_0101_0301_uv_thd_ren2_2026"}
HARB = {"gh": ("Grand Harbour", "gh_poly", "mx_poly"), "mx": ("Marsamxett", "mx_poly", "gh_poly")}


def first_below(days, r, level):
    k = np.where(r < level)[0]
    return float(days[k[0]]) if len(k) else np.nan


def load(run):
    d = pd.read_csv(DATA / f"{RUNS[run]}_tracer_mass.csv", index_col="time", parse_dates=True)
    days = (d.index - d.index[0]) / pd.Timedelta(days=1)
    return d, np.asarray(days)


def table():
    rows = []
    for run in RUNS:
        d, days = load(run)
        for k, (name, own, other) in HARB.items():
            m0 = d[f"{k}_{own}"].iloc[0]
            r = d[f"{k}_{own}"].to_numpy() / m0
            ok = (r > 0.02) & (days > 0)
            tau_fit = -1.0 / np.polyfit(days[ok], np.log(r[ok]), 1)[0]
            rows.append(dict(run=run, harbour=name, days=days[-1],
                             t_half=first_below(days, r, 0.5), t_efold=first_below(days, r, np.exp(-1)),
                             t_95=first_below(days, r, 0.05), tau_fit=tau_fit,
                             r_10d=np.interp(10, days, r), r_30d=np.interp(30, days, r), r_end=r[-1],
                             other_max=(d[f"{k}_{other}"] / m0).max(),
                             domain_end=d[f"{k}_domain"].iloc[-1] / d[f"{k}_domain"].iloc[0]))
    return pd.DataFrame(rows)


def figure():
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, (k, (name, own, _)) in zip(axes, HARB.items()):
        for run, colour in (("summer", "#c0392b"), ("winter", "#2c6fbb")):
            d, days = load(run)
            r = d[f"{k}_{own}"] / d[f"{k}_{own}"].iloc[0]
            ax.semilogy(days, r, color=colour, lw=1.4,
                        label=f"{run}, from {d.index[0]:%d %B %Y}")
        ax.axhline(np.exp(-1), color="0.5", lw=0.8, ls="--")
        ax.text(1, np.exp(-1) * 1.06, "1/e", color="0.4", fontsize=8)
        ax.set_title(name)
        ax.set_xlabel("days after release")
        ax.grid(True, which="both", lw=0.3, alpha=0.5)
        ax.legend(fontsize=8)
    axes[0].set_ylabel("fraction of the tracer left in the harbour")
    axes[0].set_ylim(1e-3, 1.1)
    fig.tight_layout()
    FIGURE.parent.mkdir(exist_ok=True)
    fig.savefig(FIGURE, dpi=150)
    print(f"written {FIGURE}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--figure", action="store_true")
    args = ap.parse_args(argv)
    pd.set_option("display.width", 200)
    print(table().to_string(index=False, float_format=lambda s: f"{s:.3f}"))
    if args.figure:
        figure()
    return 0


if __name__ == "__main__":
    sys.exit(main())
