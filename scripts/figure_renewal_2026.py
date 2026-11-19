"""Figures of the renewal of the harbours in the renewal runs of 2026, tracers and particles.

Two figures, drawn by two commands.

curves     the remaining fraction of the tracers of FM beside that of the
           particles of renewal_opendrift.py over the same release, for each
           harbour and season, from the tracer masses of
           tracer_mass_renewal.py and the remaining fractions written by the
           particle runs, copied to data/processed/renewal/ and
           data/processed/renewal/particles/<case><tag>/.
positions  the particles released in both harbours at four instants of the
           winter and the summer run, drawn on simit-server beside the
           particle files, which are not copied.

Usage:
    python figure_renewal_2026.py curves
    python figure_renewal_2026.py positions     (on simit-server, from ~/MaltaDT)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from renewal_polygons import HARBOURS  # noqa: E402

DATA = ROOT / "data" / "processed" / "renewal"
FIGURES = ROOT / "figures"
CASES = {"summer": "v03_3d20s_0615_0915_uv_thd_ren2_2026",
         "winter": "v03_3d20s_0101_0301_uv_thd_ren2_2026"}
TRACER_COLUMN = {"Grand Harbour": "gh_gh_poly", "Marsamxett": "mx_mx_poly"}
# particle runs drawn for each season: (folder tag, Kz label, legend, colour, style)
PARTICLES = {
    "summer": [("", "map", "particles, Kz of k-ε, 40 m", "#c0392b", "-"),
               ("_15m", "map", "particles, Kz of k-ε, 15 m", "#e67e22", "--"),
               ("", "1e-04", "particles, Kz 10⁻⁴ m²/s", "#7f8c8d", "-."),
               ("", "1e-02", "particles, Kz 10⁻² m²/s", "#7f8c8d", ":")],
    "winter": [("", "map", "particles, Kz of k-ε, 40 m", "#2c6fbb", "-"),
               ("_w", "map", "particles, Kz of k-ε, with w of FM", "#16a085", "--"),
               ("_kzlow", "1e-04", "particles, Kz 10⁻⁴ m²/s", "#7f8c8d", "-.")],
}


def days(index: pd.Index) -> np.ndarray:
    return np.asarray((index - index[0]) / pd.Timedelta(days=1))


def curves() -> Path:
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.4), sharex=True, sharey=True)
    for row, season in zip(axes, CASES):
        case = CASES[season]
        tracer = pd.read_csv(DATA / f"{case}_tracer_mass.csv", index_col="time", parse_dates=True)
        for ax, harbour in zip(row, HARBOURS):
            col = TRACER_COLUMN[harbour]
            ax.plot(days(tracer.index), tracer[col] / tracer[col].iloc[0], color="k", lw=2.0,
                    label="tracer of FM")
            for tag, kz, label, colour, style in PARTICLES[season]:
                f = DATA / "particles" / f"{case}{tag}" / f"remaining_kz{kz}.csv"
                r = pd.read_csv(f, index_col=0, parse_dates=True)[harbour]
                ax.plot(days(r.index), r.values, color=colour, ls=style, lw=1.3, label=label)
            ax.axhline(np.exp(-1), color="0.6", lw=0.7, ls="--")
            ax.set_title(f"{harbour}, {season}, release {tracer.index[0]:%d %B %Y}", fontsize=10)
            ax.set_xlim(0, 30)
            ax.set_ylim(0, 1.02)
            ax.grid(True, lw=0.3, alpha=0.5)
            ax.legend(fontsize=7, loc="upper right")
        row[0].set_ylabel("remaining fraction r(t)")
    for ax in axes[-1]:
        ax.set_xlabel("days after release")
    fig.tight_layout()
    out = FIGURES / "renewal_methods_2026.png"
    fig.savefig(out, dpi=150)
    return out


def positions() -> Path:
    import xarray as xr

    runs = [("winter", "particles_kzmap.nc"), ("summer", "particles_kzmap.nc")]
    show = (0, 2, 5, 10)
    fig, axes = plt.subplots(len(runs), len(show), figsize=(16, 7.5), sharex=True, sharey=True)
    for row, (season, name) in zip(axes, runs):
        case = CASES[season]
        cur = xr.open_dataset(ROOT / "model" / "hindcast" / case / "output" / "currents_3d.nc")
        p = xr.open_dataset(ROOT / "outputs" / "renewal" / case / name)
        s = np.load(ROOT / "outputs" / "renewal" / case / "seeds.npz")
        t0 = pd.Timestamp(p.time.values[0])
        for ax, day in zip(row, show):
            ax.pcolormesh(cur.lon, cur.lat, cur.land_binary_mask.values, cmap="Greys",
                          vmin=0, vmax=2, shading="auto")
            for poly in HARBOURS.values():
                q = np.array(list(poly) + [poly[0]])
                ax.plot(q[:, 0], q[:, 1], "k-", lw=0.6)
            i = min(day * 24, p.sizes["time"] - 1)
            for n, colour in ((0, "#c0392b"), (1, "#2c6fbb")):
                k = s["harbour"] == n
                ax.scatter(p.lon.values[k, i], p.lat.values[k, i], s=0.3, c=colour, alpha=0.4)
            when = t0 + pd.Timedelta(days=day)
            ax.set_title(f"{season}, day {day}, {when:%d %b %Y}", fontsize=9)
            ax.set_xlim(14.48, 14.535)
            ax.set_ylim(35.875, 35.912)
            ax.set_aspect(1 / np.cos(np.radians(35.9)))
    fig.tight_layout()
    out = FIGURES / "renewal_positions_2026.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=110)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("figure", choices=("curves", "positions"))
    args = ap.parse_args(argv)
    print("written", curves() if args.figure == "curves" else positions())
    return 0


if __name__ == "__main__":
    sys.exit(main())
