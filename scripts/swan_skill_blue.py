"""Waves of the coupled runs at the BLUE buoy against the buoy and CMEMS.

The hourly map of the coastal SWAN grid (wavm-valletta-swan_coastal.nc) of
each coupled case is read at the grid node nearest to the buoy, which lies at
104 m of depth on that grid (docs/swan_nested_grids.md). The significant wave
height, the smoothed peak period (tps) and the peak direction, converted
from the Cartesian convention of the map to the nautical one, are compared
with the ten-minute record of the buoy (data/processed/blue_buoy_10min.csv),
averaged over the hour centred on each map time, the direction as a vector
mean, and with the CMEMS Mediterranean wave product at the same point (VHM0,
VTPK, VMDR), whose file build_swan_case.py leaves in data/raw/cmems_waves.
The first hours of a cold start are excluded with --skip-hours.

    python swan_skill_blue.py --maps <dir> --cases <case> ... --labels <label> ... \\
        --cmems data/raw/cmems_waves/medsea_wav_20250724_20250801.nc
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parent.parent
BUOY = ROOT / "data/processed/blue_buoy_10min.csv"
BLUE = (14.5388, 35.9294)
COLOURS = ["#2e86c1", "#c0392b", "#27ae60", "0.45"]


def circ_mean(deg: pd.Series) -> float:
    r = np.radians(deg.dropna())
    if r.empty:
        return np.nan
    return float(np.degrees(np.arctan2(np.sin(r).mean(), np.cos(r).mean())) % 360)


def ang_diff(a, b):
    """Signed difference a - b in degrees, within -180 to 180."""
    return (np.asarray(a) - np.asarray(b) + 180) % 360 - 180


def buoy_hourly(times: pd.DatetimeIndex) -> pd.DataFrame:
    b = pd.read_csv(BUOY, parse_dates=["timestamp"], index_col="timestamp")
    rows = []
    for t in times:
        w = b.loc[t - pd.Timedelta("30min"):t + pd.Timedelta("30min")]
        rows.append(dict(hs=w.sig_wave_height.mean(), tp=w.peak_wave_period.mean(),
                         dir=circ_mean(w.peak_wave_direction)))
    return pd.DataFrame(rows, index=times)


def cmems_at(path: Path, times: pd.DatetimeIndex) -> pd.DataFrame:
    ds = xr.open_dataset(path)
    lon = "longitude" if "longitude" in ds.coords else "lon"
    lat = "latitude" if "latitude" in ds.coords else "lat"
    p = ds.sel({lon: BLUE[0], lat: BLUE[1]}, method="nearest")
    if not np.isfinite(p.VHM0).any():
        # nearest point masked as land: the nearest sea point instead
        LON, LAT = np.meshgrid(ds[lon].values, ds[lat].values)
        ok = np.isfinite(ds.VHM0.isel(time=0).values)
        k = np.argmin(np.where(ok, (LON - BLUE[0]) ** 2 + (LAT - BLUE[1]) ** 2, np.inf))
        j, i = np.unravel_index(k, LON.shape)
        p = ds.isel({lat: j, lon: i})
    df = pd.DataFrame({"hs": p.VHM0.values, "tp": p.VTPK.values, "dir": p.VMDR.values},
                      index=pd.to_datetime(p.time.values))
    return df.reindex(times)


def swan_at(path: Path) -> pd.DataFrame:
    ds = xr.open_dataset(path)
    d2 = (ds.x.values - BLUE[0]) ** 2 + (ds.y.values - BLUE[1]) ** 2
    j, i = np.unravel_index(np.argmin(d2), d2.shape)
    p = ds.isel(nmax=j, mmax=i)
    # the directions of the D-Waves map are Cartesian, towards which the waves travel,
    # counterclockwise from east, whatever DirConvention of the MDW; at the northern
    # boundary of the outer grid the map gives 330 to 331 degrees where the TPAR files
    # of CMEMS impose 298 to 302 nautical, the two related by nautical = 270 - Cartesian
    return pd.DataFrame({"hs": p.hsign.values, "tp": p.tps.values,
                         "dir": (270.0 - p.pdir.values) % 360.0,
                         "tm10": p.tmm10.values, "depth": p.depth.values},
                        index=pd.to_datetime(p.time.values))


def stats(o: pd.Series, m: pd.Series, angular: bool = False) -> dict:
    ok = o.notna() & m.notna()
    if ok.sum() < 3:
        return dict(n=int(ok.sum()))
    if angular:
        d = ang_diff(m[ok], o[ok])
        return dict(n=int(ok.sum()), bias=float(np.mean(d)), rmse=float(np.sqrt(np.mean(d ** 2))))
    d = m[ok] - o[ok]
    return dict(n=int(ok.sum()), bias=float(d.mean()), rmse=float(np.sqrt((d ** 2).mean())),
                r=float(np.corrcoef(o[ok], m[ok])[0, 1]))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--maps", type=Path, required=True, help="directory holding <case>/wavm-*.nc")
    ap.add_argument("--cases", nargs="+", required=True)
    ap.add_argument("--labels", nargs="+", required=True)
    ap.add_argument("--cmems", type=Path, required=True)
    ap.add_argument("--skip-hours", type=float, default=6.0)
    ap.add_argument("--out", type=Path, default=ROOT / "data/processed/swan_skill_blue.csv")
    ap.add_argument("--figure", type=Path, default=ROOT / "docs/figures/swan_skill_blue.png")
    a = ap.parse_args()

    runs = {lab: swan_at(a.maps / c / "wavm-valletta-swan_coastal.nc") for c, lab in zip(a.cases, a.labels)}
    times = None
    for df in runs.values():
        times = df.index if times is None else times.intersection(df.index)
    times = times[times >= times[0] + pd.Timedelta(hours=a.skip_hours)]
    obs = buoy_hourly(times)
    series = {"CMEMS": cmems_at(a.cmems, times)} | {k: v.reindex(times) for k, v in runs.items()}
    print(f"{len(times)} hours, {times[0]} to {times[-1]}; buoy Hs present in {obs.hs.notna().sum()}")
    rows = []
    for lab, df in series.items():
        for q in ("hs", "tp", "dir"):
            rows.append(dict(series=lab, quantity=q, **stats(obs[q], df[q], angular=q == "dir")))
    for lab, df in runs.items():
        print(f"{lab}: depth at the node {df.depth.median():.0f} m, Tm-1,0 median {df.tm10.median():.2f} s")
    tab = pd.DataFrame(rows)
    tab.to_csv(a.out, index=False, float_format="%.4g")
    print(tab.round(3).to_string(index=False))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(3, 1, figsize=(13, 8), sharex=True, layout="constrained")
    names = {"hs": "significant wave\nheight (m)", "tp": "peak period (s)", "dir": "peak direction,\nfrom (deg)"}
    for ax, q in zip(axs, ("hs", "tp", "dir")):
        mk = dict(ls="none", marker=".", ms=4) if q == "dir" else dict(lw=1.5)
        ax.plot(times, obs[q], color="k", label="BLUE buoy", **mk)
        ax.plot(times, series["CMEMS"][q], color="0.6", label="CMEMS", **(mk | dict(lw=1.2) if q != "dir" else mk))
        for lab, col in zip(runs, COLOURS):
            ax.plot(times, series[lab][q], color=col, label=lab, **(mk | dict(lw=1.0) if q != "dir" else mk))
        ax.set_ylabel(names[q], fontsize=9); ax.grid(alpha=0.3)
    axs[2].set_ylim(0, 360); axs[2].set_yticks([0, 90, 180, 270, 360])
    axs[0].legend(fontsize=8, ncol=5)
    fig.savefig(a.figure, dpi=130)
    print("written", a.figure)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
