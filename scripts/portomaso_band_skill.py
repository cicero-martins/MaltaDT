"""Water level at Portomaso against model stations by period band.

The 10 s record of the PORTO sea level station at Portomaso, St Julian's
(14.493 E, 35.922 N), is averaged to one minute, cleared of isolated jumps
and compared with the one-minute level of the model at the stations nearest
to it, which lie on the same stretch of coast 3 to 5 km away. For each period
band the standard deviation of both series is given together with the
correlation and the regression slope of the band-passed model on the
band-passed record. The model series come from the archive written by
compare_mesh_bed_runs.py extract.

    python portomaso_band_skill.py --archive cmp.nc
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/porto/SLevPMaso"
FIG = ROOT / "docs/figures/portomaso_band_skill.png"
BANDS = [(4, 12), (12, 30), (30, 120), (120, 300)]     # minutes
STATIONS = ["mx_mouth", "gh_mouth", "offshore_4km", "blue_buoy"]


def bandpass(x: np.ndarray, lo_min: float, hi_min: float) -> np.ndarray:
    """Band between periods lo_min and hi_min of a one-minute series with no gaps, by FFT masking."""
    x = x - x.mean()
    f = np.fft.rfftfreq(x.size, 1.0)
    X = np.fft.rfft(x)
    return np.fft.irfft(np.where((f >= 1 / hi_min) & (f <= 1 / lo_min), X, 0), x.size)


def read_portomaso(t0, t1) -> pd.Series:
    files = sorted(RAW.glob("SLevPMaso_*.csv"))
    d = pd.concat(pd.read_csv(f, parse_dates=["time"], index_col="time") for f in files).avg_level
    d = d[~d.index.duplicated()].sort_index().loc[t0:t1]
    # isolated jumps: departures from a 5-minute running median beyond 0.15 m
    med = d.rolling("5min", center=True).median()
    d = d.where((d - med).abs() < 0.15)
    m = d.resample("1min").mean()
    return m


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--archive", required=True)
    a = ap.parse_args()
    ds = xr.open_dataset(a.archive)
    t = pd.to_datetime(ds.time.values)
    obs = read_portomaso(t[0], t[-1]).reindex(t)
    gap = obs.isna()
    print(f"Portomaso: {len(obs)} minutes, missing {gap.mean():.1%}, longest gap "
          f"{gap.astype(int).groupby((~gap).cumsum()).sum().max()} min")
    o = obs.interpolate(limit_direction="both").to_numpy()
    rows = []
    series = {}
    for lo, hi in BANDS:
        ob = bandpass(o, lo, hi)
        ok = ~gap.to_numpy()
        rows.append({"band": f"{lo}-{hi}", "series": "Portomaso", "std cm": 100 * ob[ok].std()})
        series[(lo, hi, "obs")] = ob
        for c in [str(x) for x in ds.case.values]:
            for s in STATIONS:
                mb = bandpass(np.nan_to_num(ds.level.sel(case=c, station=s).values), lo, hi)
                r = np.corrcoef(ob[ok], mb[ok])[0, 1]
                slope = np.polyfit(ob[ok], mb[ok], 1)[0]
                rows.append({"band": f"{lo}-{hi}", "series": f"{c} {s}", "std cm": 100 * mb[ok].std(),
                             "corr": r, "slope": slope})
                series[(lo, hi, c, s)] = mb
    tab = pd.DataFrame(rows)
    pd.set_option("display.width", 200)
    print(tab.round(2).to_string(index=False))
    tab.round(3).to_csv(Path(a.archive).with_name("portomaso_band_skill.csv"), index=False)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.signal import welch
    colours = {"v03-mode5": "0.25", "v03-mode3": "#2e86c1", "v03m-mode3": "#c0392b"}
    fig, axs = plt.subplots(3, 1, figsize=(15, 10), gridspec_kw={"height_ratios": [1, 1, 1.2]})
    for ax, (lo, hi), (d0, d1) in zip(axs[:2], [(30, 120), (30, 120)],
                                      [("2026-01-12", "2026-01-25"), ("2026-01-19", "2026-01-21")]):
        sel = (t >= d0) & (t < d1)
        ax.plot(t[sel], 100 * np.where(gap, np.nan, series[(lo, hi, "obs")])[sel], color="k", lw=1.2,
                label="Portomaso, recorded")
        for c, col in colours.items():
            ax.plot(t[sel], 100 * series[(lo, hi, c, "mx_mouth")][sel], color=col, lw=0.8,
                    label=f"{c}, Marsamxett mouth")
        ax.set_ylabel(f"level, {lo} to {hi} min (cm)", fontsize=8); ax.tick_params(labelsize=7)
    axs[0].legend(fontsize=8, ncol=4, loc="upper right")
    ax = axs[2]
    f, p = welch(o - o.mean(), fs=1.0, nperseg=4096)
    ax.loglog(f[1:] * 60, p[1:], color="k", lw=1.2, label="Portomaso, recorded")
    for c, col in colours.items():
        x = np.nan_to_num(ds.level.sel(case=c, station="mx_mouth").values)
        f, p = welch(x - x.mean(), fs=1.0, nperseg=4096)
        ax.loglog(f[1:] * 60, p[1:], color=col, lw=0.9, label=f"{c}, Marsamxett mouth")
    ax.axvspan(0.5, 2, color="0.9", zorder=0)
    ax.set_xlabel("frequency (cph), 30 to 120 minutes shaded", fontsize=8)
    ax.set_ylabel("PSD (m$^2$ min)", fontsize=8); ax.legend(fontsize=8); ax.tick_params(labelsize=7)
    fig.tight_layout(); fig.savefig(FIG, dpi=110)
    print("written", FIG.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
