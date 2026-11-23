"""Renewal by inlet from the offline D-Water Quality tracers, and the offline transport against FM.

Reads the region masses written by renewal_waq_inlets.py on simit-server and
copied to data/processed/renewal/, together with the masses of the FM tracers
gh and mx written by tracer_mass_renewal.py, and prints

    the renewal time of each region tracer in its own region and in its harbour,
    for both seasons;
    the remaining fraction of the harbour tracers over the first six days of the
    summer release for FM and for the offline variants of the horizontal
    dispersion (waq_disp/<tag>_regions.csv);
    the mean of the sum of the tracers over the wet volume, a check of mass.

With --figure it draws figures/waq_dispersion_2026.png, the six-day comparison,
and figures/waq_inlets_2026.png, the fraction of each inlet tracer left in its
own region in both seasons.

Usage:
    python waq_renewal_summary.py [--figure]
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "processed" / "renewal"
CASES = {"summer": "v03_3d20s_0615_0915_uv_thd_ren2_2026",
         "winter": "v03_3d20s_0101_0301_uv_thd_ren2_2026"}
E = np.exp(-1)
# Local names after the nautical ones, as used at the University of Malta
LABELS = {"cMsida": "Msida Creek", "cPieta": "Pietà Creek", "cManoel": "Manoel Island",
          "cMXrest": "Marsamxett, rest", "cMarsa": "Marsa",
          "cFrench": "French Creek (Dockyard)", "cDockyard": "Dockyard Creek (Cospicua)",
          "cKalkara": "Kalkara Creek", "cGHrest": "Grand Harbour, rest"}
VARIANTS = {"d01_s24": "constant 0.1 m²/s", "d1_s24": "constant 1 m²/s",
            "d10_s24": "constant 10 m²/s", "d1_s15": "constant 1 m²/s, scheme 15",
            "diu6d": "FM diffusivity field"}


def tau(s: pd.Series) -> float:
    """Time in days at which s first falls below 1/e, linearly interpolated."""
    t = (s.index - s.index[0]).total_seconds() / 86400
    below = np.nonzero(s.values < E)[0]
    if not len(below):
        return np.nan
    k = below[0]
    return t[k - 1] + (s.values[k - 1] - E) / (s.values[k - 1] - s.values[k]) * (t[k] - t[k - 1])


def fm_curves(case: str) -> pd.DataFrame:
    f = pd.read_csv(BASE / f"{case}_tracer_mass.csv", index_col=0, parse_dates=True)
    return pd.DataFrame({"gh": f.gh_gh_poly / f.gh_gh_poly.iloc[0],
                         "mx": f.mx_mx_poly / f.mx_mx_poly.iloc[0]})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--figure", action="store_true")
    args = ap.parse_args(argv)

    inlets = {s: pd.read_csv(BASE / "waq_inlets" / f"{c}_regions.csv", index_col=0, parse_dates=True)
              for s, c in CASES.items()}
    rows = []
    for key, label in LABELS.items():
        r = {"region": label}
        for s, w in inlets.items():
            r[f"own {s}"] = tau(w[f"{key}_own"])
            r[f"harbour {s}"] = tau(w[f"{key}_harbour"])
        rows.append(r)
    print("renewal time by region, constant dispersion 1 m2/s, days")
    print(pd.DataFrame(rows).to_string(index=False, float_format=lambda v: f"{v:.2f}"))

    for s, w in inlets.items():
        fm = fm_curves(CASES[s]).reindex(w.index)
        print(f"\n{s}, {w.index[0]} to {w.index[-1]}")
        for k in ("gh", "mx"):
            print(f"  {k}: tau offline {tau(w[f'{k}_total']):.2f}, FM {tau(fm[k].dropna()):.2f} d")
        for d in (1, 3, 7, 14, 21, 30, 45, 60, 80):
            if d * 24 < len(w):
                print(f"  day {d:2d}: mean of the sum over the wet volume {w.sum_volume_mean.iloc[d * 24]:.3f}, "
                      f"largest departure {w.sum_departure_max.iloc[d * 24]:.1f}")

    curves = {"FM": fm_curves(CASES["summer"])}
    for tag in VARIANTS:
        w = pd.read_csv(BASE / "waq_disp" / f"{tag}_regions.csv", index_col=0, parse_dates=True)
        curves[tag] = pd.DataFrame({"gh": w.gh_total, "mx": w.mx_total})
    idx = curves["diu6d"].index
    print("\nsummer release, six days, remaining fraction of the harbour tracers")
    print(f"{'case':30s} {'tauGH':>6s} {'tauMX':>6s}  " + "  ".join(f"GH{d}d  MX{d}d" for d in (1, 3, 5)))
    for k, v in curves.items():
        v = v.reindex(idx)
        vals = "  ".join(f"{v.gh.iloc[d * 24]:.3f} {v.mx.iloc[d * 24]:.3f}" for d in (1, 3, 5))
        print(f"{VARIANTS.get(k, k):30s} {tau(v.gh.dropna()):6.2f} {tau(v.mx.dropna()):6.2f}  {vals}")

    if args.figure:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
        styles = {"FM": dict(color="k", lw=2.2), "d01_s24": dict(color="tab:blue"),
                  "d1_s24": dict(color="tab:orange"), "d10_s24": dict(color="tab:green"),
                  "diu6d": dict(color="tab:red", lw=1.8)}
        for ax, k, name in zip(axes, ("gh", "mx"), ("Grand Harbour", "Marsamxett")):
            for tag, st in styles.items():
                v = curves[tag].reindex(idx)[k]
                t = (v.index - idx[0]).total_seconds() / 86400
                ax.plot(t, v.values, label="FM tracer" if tag == "FM" else VARIANTS[tag], **st)
            ax.axhline(E, color="0.5", ls="--", lw=0.8)
            ax.set_yscale("log")
            ax.set_ylim(0.03, 1.05)
            ax.set_xlim(0, 6)
            ax.set_xlabel("days after release, 25 June 2026")
            ax.set_title(name)
            ax.grid(alpha=0.3, which="both")
        axes[0].set_ylabel("remaining fraction")
        axes[1].legend(fontsize=8, loc="lower left")
        fig.tight_layout()
        out = ROOT / "figures" / "waq_dispersion_2026.png"
        fig.savefig(out, dpi=150)
        print(f"wrote {out}")

        fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
        colours = plt.get_cmap("tab10")
        for ax, (s, w) in zip(axes, inlets.items()):
            t = (w.index - w.index[0]).total_seconds() / 86400
            for i, (key, label) in enumerate(LABELS.items()):
                ls = "-" if key in ("cMsida", "cPieta", "cManoel", "cMXrest") else "--"
                ax.plot(t, w[f"{key}_own"].values, ls=ls, color=colours(i), label=label)
            ax.axhline(E, color="0.5", ls="--", lw=0.8)
            ax.set_yscale("log")
            ax.set_ylim(0.01, 1.05)
            ax.set_xlim(0, 10)
            ax.set_xlabel(f"days after release, {w.index[0]:%d %B %Y}")
            ax.set_title(s.capitalize())
            ax.grid(alpha=0.3, which="both")
        axes[0].set_ylabel("fraction left in its own region")
        axes[1].legend(fontsize=7, loc="upper right")
        fig.tight_layout()
        out = ROOT / "figures" / "waq_inlets_2026.png"
        fig.savefig(out, dpi=150)
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
