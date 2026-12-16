"""Wind of ERA5 and ICON-2I against the anemometers over two events of interest.

Two episodes are examined in which the forcing wind is a candidate cause of a
departure of the model from the observations.

  may2026  The drift of units 9 and 11 on 20 and 21 May 2026, which run
           offshore to the north-east along the north coast of Malta to
           36.00 N at 20:27 and then south to the coast, an excursion that
           neither the model nor CMEMS reproduces (drifters_2026_dataset.md).
  jul2025  The north-westerly sea of 26 to 30 July 2025, whose height the
           coupled SWAN overestimates by about a third at BLUE
           (swan_nested_grids.md, test T2).

The hourly 10 m wind of ERA5, the forcing of the runs, and of ICON-2I, from the
historical forecast archive of Open-Meteo through compare_wind_models_2026.py,
is set against the anemometer of the BLUE buoy and the one-minute records of the
PORTO stations averaged to the hour. In May 2026 Qammieh and Cirkewwa hold no
record, and Mgarr, on Gozo, is the station nearest the tracks. ERA5 and ICON-2I
are also compared with each other along the hourly track of unit 9 in May and
at a point of the fetch north-west of Malta in July, where no wind is observed.
No correction is applied for the height of the anemometers, Qammieh standing at
128 m. Directions are those from which the wind blows, vector means being used.

    python compare_wind_events.py [--event may2026 jul2025] [--figure]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import compare_wind_models_2026 as cw  # noqa: E402
import figure_porto_stations as fp  # noqa: E402

BLUE = (14.5388, 35.9294)
FETCH = (14.20, 36.20)                 # open sea north-west of Malta and Gozo
EVENTS = {
    "may2026": dict(era5="2026-05", t0="2026-05-19 12:00", t1="2026-05-21 12:00",
                    stations=("MetMgarG", "MetKord", "MetMsida"),
                    phase=("2026-05-20 08:00", "2026-05-20 20:00"),
                    phase_name="excursion, 20 May 08 to 20 UTC",
                    marks={"release": "2026-05-20 07:58", "turn": "2026-05-20 20:27",
                           "end": "2026-05-21 09:57"},
                    title="20 and 21 May 2026, drift of units 9 and 11"),
    "jul2025": dict(era5="2025-07", t0="2025-07-25 00:00", t1="2025-07-31 23:00",
                    stations=("MetQamm", "MetCirk", "MetMgarG", "MetElmo", "MetKord"),
                    phase=("2025-07-27 00:00", "2025-07-30 23:00"),
                    phase_name="north-westerly sea, 27 to 30 July",
                    marks={},
                    title="25 to 31 July 2025, north-westerly sea at BLUE"),
}
OUT = ROOT / "data" / "processed" / "wind_events_{}.csv"
STATS = ROOT / "data" / "processed" / "wind_events_stats.csv"
FIGURE = ROOT / "figures" / "wind_events_{}.png"
COLOURS = {"obs": "#2b2b29", "ERA5": "#2a78d6", "ICON-2I": "#eb6834"}


def era5(month: str, lons, lats) -> list[pd.DataFrame]:
    """ERA5 at the points, the files of the following month appended when present."""
    d = ROOT / "data" / "raw" / f"era5_{month}"
    comp = {}
    for var in ("u10", "v10"):
        ds = xr.open_mfdataset(sorted(d.glob(f"era5_{var}_*.nc")))
        tn = "valid_time" if "valid_time" in ds.dims else "time"
        da = ds[var].rename({tn: "time"}).sortby("latitude")
        comp[var] = da.interp(longitude=xr.DataArray(lons, dims="p"),
                              latitude=xr.DataArray(lats, dims="p")).load()
    t = pd.to_datetime(comp["u10"].time.values)
    return [pd.DataFrame({"u": comp["u10"].values[:, k], "v": comp["v10"].values[:, k]}, index=t)
            for k in range(len(lons))]


def icon2i(lons, lats, t0: str, t1: str, cell: str) -> list[pd.DataFrame]:
    out = []
    for i in range(0, len(lons), 50):
        out += cw.fetch(cw.MODELS["ICON-2I"], lats[i:i + 50], lons[i:i + 50], t0[:10], t1[:10], cell)
    return out


def direction_from(u, v) -> np.ndarray:
    return np.degrees(np.arctan2(-u, -v)) % 360


def summary(obs: pd.DataFrame, mod: pd.DataFrame) -> dict:
    j = obs[["u", "v"]].join(mod[["u", "v"]], lsuffix="_o", rsuffix="_m", how="inner").dropna()
    if len(j) < 3:
        return {}
    so, sm = np.hypot(j.u_o, j.v_o), np.hypot(j.u_m, j.v_m)
    return {"hours": len(j), "speed_obs": so.mean(), "speed_mod": sm.mean(), "ratio": sm.mean() / so.mean(),
            "r_speed": np.corrcoef(so, sm)[0, 1],
            "dir_obs": float(direction_from(j.u_o.mean(), j.v_o.mean())),
            "dir_mod": float(direction_from(j.u_m.mean(), j.v_m.mean())),
            "mean_du": (j.u_m - j.u_o).mean(), "mean_dv": (j.v_m - j.v_o).mean()}


def run(name: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    ev = EVENTS[name]
    t0, t1 = ev["t0"], ev["t1"]
    sites = {"BLUE": (BLUE[0], BLUE[1], "sea", fp.blue_hourly(t0, t1))}
    for ref in ev["stations"]:
        st, lon, lat, alt = fp.STATIONS[ref]
        try:
            w = fp.wind_hourly(ref, t0, t1)
        except ValueError:          # no file in the window
            continue
        sites[f"{st} ({alt} m)"] = (lon, lat, "nearest", w)
    names = list(sites)
    lons = [sites[k][0] for k in names]
    lats = [sites[k][1] for k in names]
    e5 = era5(ev["era5"], lons, lats)
    series, rows = [], []
    for k, site in enumerate(names):
        _, _, cell, obs = sites[site]
        ic = icon2i([lons[k]], [lats[k]], t0, t1, cell)[0]
        for src, df in (("obs", obs), ("ERA5", e5[k]), ("ICON-2I", ic)):
            s = df.loc[t0:t1, ["u", "v"]].copy()
            s["site"], s["source"] = site, src
            series.append(s)
        for src, mod in (("ERA5", e5[k]), ("ICON-2I", ic)):
            for label, (a, b) in (("window", (t0, t1)), (ev["phase_name"], ev["phase"])):
                st = summary(obs.loc[a:b], mod.loc[a:b])
                if st:
                    rows.append({"event": name, "site": site, "source": src, "period": label, **st})

    # model against model where no wind is observed
    if name == "may2026":
        dr = pd.read_csv(ROOT / "data/processed/drifters_2026.csv", parse_dates=["time"])
        trk = (dr[(dr.deployment == "9_may") & (dr.status == "drifting")].set_index("time")[["lon", "lat"]]
               .resample("1h").mean().dropna())
        e5t = era5(ev["era5"], trk.lon.to_numpy(), trk.lat.to_numpy())
        ict = icon2i(trk.lon.to_numpy(), trk.lat.to_numpy(), t0, t1, "sea")
        ref = pd.DataFrame([e5t[k].reindex([t]).iloc[0] for k, t in enumerate(trk.index)], index=trk.index)
        ico = pd.DataFrame([ict[k].reindex([t]).iloc[0] for k, t in enumerate(trk.index)], index=trk.index)
        for src, df in (("ERA5", ref), ("ICON-2I", ico)):
            s = df.copy()
            s["site"], s["source"] = "track of unit 9", src
            series.append(s)
        for label, (a, b) in (("window", (t0, t1)), (ev["phase_name"], ev["phase"])):
            st = summary(ref.loc[a:b], ico.loc[a:b])
            rows.append({"event": name, "site": "track of unit 9", "source": "ICON-2I vs ERA5",
                         "period": label, **st})
    else:
        e5f = era5(ev["era5"], [FETCH[0]], [FETCH[1]])[0]
        icf = icon2i([FETCH[0]], [FETCH[1]], t0, t1, "sea")[0]
        for src, df in (("ERA5", e5f), ("ICON-2I", icf)):
            s = df.loc[t0:t1, ["u", "v"]].copy()
            s["site"], s["source"] = "fetch NW of Malta", src
            series.append(s)
        for label, (a, b) in (("window", (t0, t1)), (ev["phase_name"], ev["phase"])):
            st = summary(e5f.loc[a:b], icf.loc[a:b])
            rows.append({"event": name, "site": "fetch NW of Malta", "source": "ICON-2I vs ERA5",
                         "period": label, **st})

    ser = pd.concat(series)
    ser.index.name = "time"
    ser["speed"] = np.hypot(ser.u, ser.v)
    ser["dir_from"] = direction_from(ser.u, ser.v)
    return ser, pd.DataFrame(rows)


def figure(name: str, ser: pd.DataFrame) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ev = EVENTS[name]
    sites = [s for s in ser.site.unique()]
    fig, axes = plt.subplots(len(sites), 2, figsize=(13, 2.2 * len(sites)), sharex=True,
                             layout="constrained", squeeze=False)
    for i, site in enumerate(sites):
        g = ser[ser.site == site]
        for src, c in COLOURS.items():
            h = g[g.source == src]
            if h.empty:
                continue
            lab = "observed" if src == "obs" else src
            axes[i, 0].plot(h.index, h.speed, color=c, lw=1.4 if src == "obs" else 1.1, label=lab)
            axes[i, 1].plot(h.index, h.dir_from, ".", color=c, ms=3.5, label=lab)
        axes[i, 0].set_ylabel("speed (m/s)", fontsize=8)
        axes[i, 1].set(ylim=(0, 360), yticks=(0, 90, 180, 270, 360))
        axes[i, 1].set_ylabel("from (°)", fontsize=8)
        axes[i, 0].set_title(site, loc="left", fontsize=9)
        for ax in axes[i]:
            ax.axvspan(pd.Timestamp(ev["phase"][0]), pd.Timestamp(ev["phase"][1]), color="#eeece6", zorder=0)
            for t in ev["marks"].values():
                ax.axvline(pd.Timestamp(t), color="#8c8a82", lw=0.8, ls="--")
            ax.tick_params(labelsize=8)
            ax.grid(color="#e4e2dc", lw=0.6)
    axes[0, 0].legend(fontsize=8, frameon=False, ncol=3)
    fig.suptitle(f"{ev['title']}, hourly wind at 10 m and at the anemometers", fontsize=10, x=0.01,
                 ha="left")
    for ax in axes[-1]:
        ax.tick_params(axis="x", rotation=30)
    out = Path(str(FIGURE).format(name))
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--event", nargs="+", choices=tuple(EVENTS), default=list(EVENTS))
    ap.add_argument("--figure", action="store_true")
    a = ap.parse_args(argv)
    allstats = []
    for name in a.event:
        ser, st = run(name)
        ser.to_csv(Path(str(OUT).format(name)), float_format="%.3f")
        allstats.append(st)
        if a.figure:
            print("written", figure(name, ser).relative_to(ROOT))
    res = pd.concat(allstats)
    if STATS.exists():
        old = pd.read_csv(STATS)
        res = pd.concat([old[~old.event.isin(a.event)], res])
    res.to_csv(STATS, index=False, float_format="%.3f")
    pd.set_option("display.width", 220)
    print(res.round(2).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
