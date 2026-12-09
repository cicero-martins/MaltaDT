"""Surface current of several runs over one window against the CALYPSO HF radar.

The functions of hfr_skill.py are applied to a set of runs that share a window
and differ in the mesh or the numerics, so that their skill against the totals
of the network and the radial velocities of Ta' Barkat (BARK) is read side by
side over the same cells and hours. Each run is read from the hourly surface
map of its top layer, <case>_surface_map.nc, in the directory given. Runs
restarted from a spun-up state enter from their first hour. The corridor is
that of the drifter tracks of July 2026, which hfr_skill.py also applies to
the window without drifters.

    python hfr_skill_cases.py --window jan26 --maps <dir> \\
        --cases <case> <case> ... --labels <label> <label> ...
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import hfr_skill as hs  # noqa: E402

CORRIDOR_OF = "jul26"
COLOURS = ["0.25", "#2e86c1", "#c0392b", "#27ae60"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--window", required=True)
    ap.add_argument("--maps", type=Path, required=True)
    ap.add_argument("--cases", nargs="+", required=True)
    ap.add_argument("--labels", nargs="+", required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "data/processed/hfr_skill_cases.csv")
    ap.add_argument("--figure", type=Path, default=ROOT / "docs/figures/hfr_skill_cases.png")
    a = ap.parse_args()

    fms = {lab: xr.open_dataset(a.maps / f"{c}_surface_map.nc") for c, lab in zip(a.cases, a.labels)}
    times = None
    for fm in fms.values():
        t = pd.to_datetime(fm.time.values)
        times = t if times is None else times.intersection(t)
    t_ok = set(times.to_numpy())
    area = hs.domain(next(iter(fms.values())))

    tot = hs.totals(a.window, area, t_ok)
    mask = np.isfinite(tot["u"])
    box = hs.in_box(CORRIDOR_OF, tot["lon"], tot["lat"])
    rad = hs.radials(a.window, area, t_ok)
    th = np.radians(rad["dir"])
    rbox = hs.in_box(CORRIDOR_OF, rad["lon"], rad["lat"])
    print(f"{a.window}: {len(tot['times'])} hours, {tot['lon'].size} total cells, {mask.sum()} good totals, "
          f"{box.sum()} corridor cells; radials {hs.SITE}: {rad['lon'].size} bins, {np.isfinite(rad['r']).sum()} good")

    rows, series, rseries = [], {}, {}
    ho = hs.box_series(tot["u"], tot["v"], box)
    for lab, fm in fms.items():
        um, vm = hs.model_at(fm, tot["times"], tot["lon"], tot["lat"])
        um, vm = np.where(mask, um, np.nan), np.where(mask, vm, np.nan)
        for region, sel in (("domain B", slice(None)), ("corridor", box)):
            st = hs.vector_stats(tot["u"][:, sel].ravel(), tot["v"][:, sel].ravel(),
                                 um[:, sel].ravel(), vm[:, sel].ravel())
            rows.append(dict(case=lab, product="total", region=region, **st))
        bm = hs.box_series(um, vm, box)
        rows.append(dict(case=lab, product="total", region="corridor mean",
                         **hs.vector_stats(ho[0], ho[1], bm[0], bm[1])))
        series[lab] = bm
        ur, vr = hs.model_at(fm, rad["times"], rad["lon"], rad["lat"])
        rm = ur * np.sin(th) + vr * np.cos(th)
        for region, sel in (("domain B", slice(None)), ("corridor", rbox)):
            st = hs.scalar_stats(rad["r"][:, sel].ravel(), rm[:, sel].ravel())
            rows.append(dict(case=lab, product=f"radial {hs.SITE}", region=region, **st))
        x = np.where(np.isfinite(rad["r"][:, rbox]), rm[:, rbox], np.nan)
        rseries[lab] = np.where(np.isfinite(x).sum(1) >= 10, np.nanmean(x, 1), np.nan)
    df = pd.DataFrame(rows)
    df.to_csv(a.out, index=False, float_format="%.4g")
    cols = ["case", "product", "region", "n", "rmse", "rho", "phase", "std_ratio", "r", "bias_u", "bias_v",
            "bias", "speed_o", "speed_m"]
    with pd.option_context("display.width", 220, "display.max_columns", 30):
        print(df[[c for c in cols if c in df]].round(3).to_string(index=False))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t = pd.to_datetime(tot["times"])
    fig, axs = plt.subplots(3, 1, figsize=(13, 8), sharex=True, layout="constrained")
    for ax, k, name in zip(axs[:2], (0, 1), ("eastward", "northward")):
        ax.plot(t, ho[k], color="k", lw=1.5, label="HF radar, totals")
        for (lab, s), col in zip(series.items(), COLOURS):
            ax.plot(t, s[k], color=col, lw=1.0, label=lab)
        ax.axhline(0, color="0.6", lw=0.6); ax.grid(alpha=0.3)
        ax.set_ylabel(f"{name} (m/s)")
    good = np.isfinite(rad["r"][:, rbox])
    xo = np.where(good, rad["r"][:, rbox], np.nan)
    with np.errstate(invalid="ignore"):
        mo = np.where(good.sum(1) >= 10, np.nanmean(xo, 1), np.nan)
    tr = pd.to_datetime(rad["times"])
    axs[2].plot(tr, mo, color="k", lw=1.5, label=f"HF radar, radials {hs.SITE}")
    for (lab, s), col in zip(rseries.items(), COLOURS):
        axs[2].plot(tr, s, color=col, lw=1.0, label=lab)
    axs[2].axhline(0, color="0.6", lw=0.6); axs[2].grid(alpha=0.3)
    axs[2].set_ylabel("radial, away from\nthe antenna (m/s)")
    axs[0].legend(fontsize=8, ncol=4)
    axs[2].legend(fontsize=8, ncol=4)
    axs[0].set_title(f"Surface current over the radar cells within {hs.CORRIDOR_KM:g} km of the drifter tracks "
                     f"of July 2026, totals (top two) and radials of {hs.SITE} (bottom)", loc="left", fontsize=10)
    fig.savefig(a.figure, dpi=130)
    print("written", a.figure)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
