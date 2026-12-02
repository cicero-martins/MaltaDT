"""Windows after rain events suited to a satellite series over the harbours.

A rain event delivers runoff of turbid and coloured water to the heads of the
harbours and so creates a contrast between harbour and sea whose decay over the
following days carries the renewal. This script finds the rain events in the
one-minute record of the PORTO station at Msida, the only harbour station with
a rain gauge, and scores the seven days after each event by the clear sky at
the time of the PlanetScope overpass and by the clear Sentinel-2 and Landsat
8/9 acquisitions over the harbours.

Clear sky at the overpass. The global radiation of Msida between 08:30 and
10:30 UTC is divided by the clear-sky radiation of the Haurwitz model over the
same interval, and the ratio is normalised by its 95th percentile within each
calendar month, which absorbs the calibration of the sensor and the aerosol of
the season. A morning counts as clear when the normalised ratio reaches 0.85
and the one-minute radiation varies by less than 8 per cent of its clear-sky
value, which excludes broken cloud. The SuperDove constellation of PlanetScope
crosses at mid-morning local time, so the window is a proxy and not the time of
each image.

Events. Days of 1 mm or more are joined into one wet spell, and a spell
totalling at least --threshold mm is an event, dated by its last wet day. The
window is the seven days after it, and it is interrupted by the first day of
2 mm or more.

Inputs: data/raw/porto/MetMsida/*.csv (download_porto_stations.py) and
data/processed/satellite_scenes_harbours.csv (survey_satellite_scenes.py).
Outputs: data/processed/satellite_event_windows.csv and
figures/satellite_event_windows.png.

Usage:
    python satellite_event_windows.py --threshold 10
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LAT, LON = 35.903, 14.484             # Msida, as stated by the portal
OVERPASS = ("08:30", "10:30")         # UTC
CLEAR_RATIO = 0.85
CLEAR_VARIATION = 0.08
SCENE_CLEAR = 0.05                    # obstructed fraction of the harbour window
WET_DAY = 1.0                         # mm
INTERRUPT = 2.0                       # mm
WINDOW = 7                            # days


def solar_cos_zenith(t: pd.DatetimeIndex) -> np.ndarray:
    """Cosine of the solar zenith angle (NOAA approximation), t in UTC."""
    doy = t.dayofyear.values
    hour = t.hour.values + t.minute.values / 60
    g = 2 * np.pi / 365 * (doy - 1 + (hour - 12) / 24)
    decl = (0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g)
            - 0.006758 * np.cos(2 * g) + 0.000907 * np.sin(2 * g)
            - 0.002697 * np.cos(3 * g) + 0.00148 * np.sin(3 * g))
    eqt = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g)
                    - 0.014615 * np.cos(2 * g) - 0.040849 * np.sin(2 * g))
    tst = hour * 60 + eqt + 4 * LON
    ha = np.deg2rad(tst / 4 - 180)
    lat = np.deg2rad(LAT)
    return np.sin(lat) * np.sin(decl) + np.cos(lat) * np.cos(decl) * np.cos(ha)


def load_msida(folder: Path) -> pd.DataFrame:
    frames = [pd.read_csv(f, usecols=["time", "global_rad", "rain", "wind_speed"],
                          parse_dates=["time"])
              for f in sorted(folder.glob("MetMsida_*.csv"))]
    return pd.concat(frames).drop_duplicates("time").set_index("time").sort_index()


def daily(m: pd.DataFrame) -> pd.DataFrame:
    rain = m["rain"].resample("D").sum(min_count=60)
    wind = m["wind_speed"].resample("D").mean()
    win = m.between_time(*OVERPASS).copy()
    cz = np.clip(solar_cos_zenith(win.index), 0.01, None)
    win["clear_sky"] = 1098 * cz * np.exp(-0.057 / cz)          # Haurwitz, W/m2
    win["dev"] = (win["global_rad"] - win["global_rad"].rolling(15, center=True).median()).abs()
    g = win.groupby(win.index.floor("D"))
    d = pd.DataFrame({"ratio": g["global_rad"].mean() / g["clear_sky"].mean(),
                      "variation": g["dev"].mean() / g["clear_sky"].mean(),
                      "n": g["global_rad"].count()})
    d = d[d["n"] >= 90]
    ref = d.groupby(d.index.month)["ratio"].transform(lambda s: s.quantile(0.95))
    d["ratio_norm"] = d["ratio"] / ref
    d["clear"] = ((d["ratio_norm"] >= CLEAR_RATIO) & (d["variation"] < CLEAR_VARIATION)).astype(float)
    out = pd.DataFrame({"rain": rain, "wind": wind}).join(d[["ratio_norm", "variation", "clear"]])
    return out


def events(d: pd.DataFrame, threshold: float) -> list[tuple[pd.Timestamp, pd.Timestamp, float]]:
    wet = d["rain"].fillna(0) >= WET_DAY
    spells, start = [], None
    for day, w in wet.items():
        if w and start is None:
            start = day
        if not w and start is not None:
            spells.append((start, last))
            start = None
        if w:
            last = day
    if start is not None:
        spells.append((start, last))
    return [(a, b, d.loc[a:b, "rain"].sum()) for a, b in spells
            if d.loc[a:b, "rain"].sum() >= threshold]


def score(d: pd.DataFrame, scenes: pd.DataFrame, evs) -> pd.DataFrame:
    rows = []
    for a, b, total in evs:
        days = pd.date_range(b + pd.Timedelta(days=1), periods=WINDOW)
        w = d.reindex(days)
        heavy = np.flatnonzero(w["rain"].fillna(0).values >= INTERRUPT)
        dry = int(heavy[0]) if heavy.size else WINDOW
        clear = w["clear"].fillna(0).values.astype(bool)[:dry]
        lags = [i + 1 for i, c in enumerate(clear) if c]
        sc = scenes[(scenes["day"] >= days[0]) & (scenes["day"] <= days[dry - 1])] if dry else scenes.iloc[:0]
        s2 = sc[(sc["sensor"] == "Sentinel-2") & (sc["obstructed"] < SCENE_CLEAR)]
        ls = sc[(sc["sensor"] == "Landsat") & (sc["obstructed"] < SCENE_CLEAR)]
        # the last clear morning before the event gives the reference image
        pre = d.loc[a - pd.Timedelta(days=7):a - pd.Timedelta(days=1), "clear"]
        pre = pre.index[pre == 1]
        rows.append(dict(
            event_start=a.date(), event_end=b.date(), rain_mm=round(total, 1),
            peak_day_mm=round(d.loc[a:b, "rain"].max(), 1),
            clear_before=pre[-1].date() if len(pre) else None,
            dry_days=dry, clear_mornings=len(lags),
            clear_in_first_5=int(sum(1 for l in lags if l <= 5)),
            clear_lags=" ".join(map(str, lags)),
            missing_radiation=int(w["clear"].isna().sum()),
            s2_clear=" ".join(sorted({f"{t:%d/%m}" for t in s2["day"]})),
            landsat_clear=" ".join(sorted({f"{t:%d/%m}" for t in ls["day"]})),
            wind_mean=round(w["wind"].iloc[:max(dry, 1)].mean(), 1),
        ))
    df = pd.DataFrame(rows)
    # a window is the more useful the more clear mornings it holds early on,
    # with a Sentinel-2 or Landsat scene to anchor the PlanetScope radiometry
    df["usable"] = (df["clear_in_first_5"] >= 3) & ((df["s2_clear"] != "") | (df["landsat_clear"] != ""))
    return df


def figure(d: pd.DataFrame, scenes: pd.DataFrame, ev: pd.DataFrame, path: Path) -> None:
    # three rows of equal length over the whole record
    edges = pd.date_range(d.index.min(), d.index.max(), periods=4)
    seasons = list(zip(edges[:-1], edges[1:]))
    fig, axes = plt.subplots(len(seasons), 1, figsize=(12, 2.6 * len(seasons)))
    axes = np.atleast_1d(axes)
    for ax, (a, b), lab in zip(axes, seasons, "abc"):
        dd = d.loc[a:b]
        for _, e in ev.iterrows():
            s = pd.Timestamp(e["event_end"]) + pd.Timedelta(days=0.5)
            if a <= s <= b:
                ax.axvspan(s, s + pd.Timedelta(days=e["dry_days"]),
                           color="#2a9d8f" if e["usable"] else "#bbbbbb", alpha=0.25, lw=0)
        ax.bar(dd.index, dd["rain"], width=0.8, color="#1f5aa6", label="Daily rain at Msida")
        top = max(30, float(np.nanmax(dd["rain"].values)) * 1.05 if dd["rain"].notna().any() else 30)
        ax.set_ylim(0, top * 1.25)
        cl = dd.index[dd["clear"].fillna(0).astype(bool)]
        ax.plot(cl, np.full(len(cl), top * 1.08), "|", color="#d08c00", ms=6,
                label="Clear morning (08:30-10:30 UTC)")
        sc = scenes[(scenes["day"] >= a) & (scenes["day"] <= b) & (scenes["obstructed"] < SCENE_CLEAR)]
        for sensor, y, mk, col in (("Sentinel-2", 1.17, "v", "#333333"), ("Landsat", 1.17, "D", "#9c2a6b")):
            t = sc.loc[sc["sensor"] == sensor, "day"]
            ax.plot(t, np.full(len(t), top * y), mk, color=col, ms=3.5, ls="none",
                    label=f"Clear {sensor} scene over the harbours")
        ax.plot([], [], "s", color="#2a9d8f", alpha=0.35, label="Window after an event, usable")
        ax.plot([], [], "s", color="#bbbbbb", alpha=0.6, label="Window after an event, other")
        ax.set_xlim(a, b)
        ax.set_ylabel("mm/day")
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
        ax.spines[["top", "right"]].set_visible(False)
        ax.text(-0.06, 1.0, f"({lab})", transform=ax.transAxes, va="top")
    axes[0].legend(loc="upper right", fontsize=7, ncol=3, frameon=False, bbox_to_anchor=(1, 1.38))
    fig.tight_layout()
    fig.savefig(path, dpi=150)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--threshold", type=float, default=10.0, help="mm per wet spell")
    args = ap.parse_args(argv)
    m = load_msida(ROOT / "data" / "raw" / "porto" / "MetMsida")
    d = daily(m)
    scenes = pd.read_csv(ROOT / "data" / "processed" / "satellite_scenes_harbours.csv",
                         parse_dates=["time"])
    scenes["day"] = scenes["time"].dt.floor("D")
    ev = score(d, scenes, events(d, args.threshold))
    out = ROOT / "data" / "processed" / "satellite_event_windows.csv"
    ev.to_csv(out, index=False)
    figure(d, scenes, ev, ROOT / "figures" / "satellite_event_windows.png")
    pd.set_option("display.width", 250, "display.max_columns", 20)
    print(ev.to_string(index=False))
    print(f"\nclear mornings per month (fraction of days with radiation):")
    print(d.groupby(d.index.to_period("M"))["clear"].mean().round(2).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
