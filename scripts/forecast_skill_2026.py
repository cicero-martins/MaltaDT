"""Skill of the daily forecast cycles against unit 12 and the BLUE buoy.

Each cycle of the daily chain (run_forecast_cycle.py) is named after its day D
and runs from D-2 to D+2, starting from the restart of the cycle before it, so
that every hour is covered by up to four cycles at lead days -2 to +1. The
cycle of 30 November started cold on 25 November from the CMEMS fields.
Cycles marked failed in STATUS are left out.

Two steps.

--extract (on simit) reads every cycle under the forecast directory and writes
to outputs/forecast_skill_2026/<case>.nc the hourly means of the station
blue_buoy (top-layer temperature and velocity, wind) from the history file,
and the top-layer temperature at the face nearest the mooring of unit 12
(36.006 N, 14.431 E) from the partitioned map files at 30 minutes.

Without --extract the cycles are compared with the hourly means of the sensor
of unit 12, of the current and wind of BLUE (data/processed/blue_buoy_10min.csv,
current in cm/s) and with the hourly CMEMS surface temperature at the mooring
(data/raw/cmems_2026-autumn, download_cmems_hindcast.py --temperature-hourly),
by lead day. The sea temperature sensor of BLUE is out of operation, so
temperature is scored at unit 12 alone. Statistics go to
data/processed/forecast_skill_2026.csv and the figure to
figures/forecast_skill_2026.png.

    python forecast_skill_2026.py --extract --forecast /storage/ciceromartinsjr/MaltaDT/forecast
    python forecast_skill_2026.py
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "forecast_skill_2026"
U12 = (14.4308, 36.0058)
DRIFTERS = ROOT / "data" / "processed" / "drifters_2026.csv"
BLUE_CSV = ROOT / "data" / "processed" / "blue_buoy_10min.csv"
CMEMS_SST = ROOT / "data" / "raw" / "cmems_2026-autumn" / "cmems-sst-1h_2026-10-31_2026-12-17.nc"
STATS = ROOT / "data" / "processed" / "forecast_skill_2026.csv"
FIGURE = ROOT / "figures" / "forecast_skill_2026.png"
LEADS = (-2, -1, 0, 1)
CURRENT_STATS = ROOT / "data" / "processed" / "forecast_current_2026.csv"
CURRENT_FIGURE = ROOT / "figures" / "forecast_current_2026.png"
SPEED_MIN = 0.05   # m/s, below which the direction is not compared


def extract(forecast: Path) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for case_dir in sorted(p for p in forecast.iterdir() if p.is_dir()):
        case = case_dir.name
        status = (case_dir / "STATUS").read_text().strip() if (case_dir / "STATUS").exists() else ""
        target = OUT / f"{case}.nc"
        if not status.startswith("ok") or target.exists():
            print(f"{case}: {status[:40]} skipped" if not status.startswith("ok") else f"{case}: present")
            continue
        out = case_dir / "output"
        with xr.open_dataset(out / f"{case}_0000_his.nc") as ds:
            names = [s.strip() for s in ds.station_id.values.astype(str)]
            st = ds.isel(station=names.index("blue_buoy"))
            his = xr.Dataset({
                "blue_t_top": st.temperature.isel(laydim=-1),
                "blue_u_top": st.x_velocity.isel(laydim=-1),
                "blue_v_top": st.y_velocity.isel(laydim=-1),
                "blue_wind_u": st.windx, "blue_wind_v": st.windy,
            }).drop_vars([c for c in st.coords if c != "time"], errors="ignore")
            his = his.resample(time="1h").mean().load()
        best = None
        for part in sorted(out.glob(f"{case}_*_map.nc")):
            with xr.open_dataset(part) as m:
                d2 = (m.mesh2d_face_x.values - U12[0]) ** 2 + (m.mesh2d_face_y.values - U12[1]) ** 2
                i = int(np.argmin(d2))
                if best is None or d2[i] < best[0]:
                    best = (d2[i], part, i)
        with xr.open_dataset(best[1]) as m:
            t = m.mesh2d_tem1.isel(mesh2d_nFaces=best[2], mesh2d_nLayers=-1).load()
            u12 = xr.DataArray(t.values, coords={"time_map": m.time.values}, dims="time_map")
        res = his.assign(u12_t_top=u12)
        res.attrs.update(case=case, u12_face_distance_deg=float(np.sqrt(best[0])))
        res.to_netcdf(target)
        print(f"{case}: written, unit 12 face at {np.sqrt(best[0]) * 111:.2f} km")


def cycle_day(case: str) -> pd.Timestamp:
    return pd.Timestamp(case.split("_fc")[1][:8])


def load_cycles() -> pd.DataFrame:
    rows = []
    for f in sorted(OUT.glob("*.nc")):
        with xr.open_dataset(f) as ds:
            day = cycle_day(ds.attrs["case"])
            his = ds[["blue_t_top", "blue_u_top", "blue_v_top", "blue_wind_u", "blue_wind_v"]].to_dataframe()
            u12 = ds.u12_t_top.to_series().resample("1h").mean().rename("u12_t_top")
        df = his.join(u12, how="outer")
        df.index.name = "time"
        df = df.reset_index()
        df["case"], df["cycle"] = ds.attrs["case"], day
        df["lead"] = np.floor((df.time - day) / pd.Timedelta("1D")).astype(int)
        rows.append(df)
    return pd.concat(rows, ignore_index=True)


def observations() -> pd.DataFrame:
    d = pd.read_csv(DRIFTERS, parse_dates=["time"])
    u12 = d[d.deployment == "12_moored"].set_index("time").sst
    u12.index = u12.index.tz_localize(None) if u12.index.tz is not None else u12.index
    b = pd.read_csv(BLUE_CSV, index_col=0, parse_dates=True)
    obs = pd.DataFrame({
        "u12_t": u12.resample("1h").mean(),
    }).join(pd.DataFrame({
        "blue_u": b.current_u / 100.0, "blue_v": b.current_v / 100.0,
        # direction is that from which the wind blows
        "blue_wind_u": -b.wind_speed * np.sin(np.deg2rad(b.wind_direction)),
        "blue_wind_v": -b.wind_speed * np.cos(np.deg2rad(b.wind_direction)),
    }).resample("1h").mean(), how="outer")
    with xr.open_dataset(CMEMS_SST) as c:
        sst = c.thetao.isel(depth=0) if "depth" in c.thetao.dims else c.thetao
        obs["cmems_t"] = sst.interp(longitude=U12[0], latitude=U12[1]).to_series()
    return obs


def stats(m: pd.Series, o: pd.Series) -> dict:
    ok = m.notna() & o.notna()
    m, o = m[ok], o[ok]
    if len(m) < 24:
        return dict(n=len(m))
    return dict(n=len(m), bias=(m - o).mean(), rmse=np.sqrt(((m - o) ** 2).mean()),
                r=np.corrcoef(m, o)[0, 1], std_ratio=m.std() / o.std())


def analyse() -> None:
    cyc = load_cycles()
    obs = observations()
    span = (cyc.time.min(), cyc.time.max())
    obs = obs.loc[span[0]:span[1]]
    rows = []
    pairs = (("temperature unit 12", "u12_t_top", "u12_t"),
             ("u current BLUE", "blue_u_top", "blue_u"), ("v current BLUE", "blue_v_top", "blue_v"),
             ("u wind BLUE", "blue_wind_u", "blue_wind_u"), ("v wind BLUE", "blue_wind_v", "blue_wind_v"))
    for lead in LEADS:
        sel = cyc[cyc.lead == lead].groupby("time").mean(numeric_only=True)
        for name, mcol, ocol in pairs:
            o = obs[ocol].reindex(sel.index)
            rows.append(dict(variable=name, source="model", lead=lead, **stats(sel[mcol], o)))
        # CMEMS over the same hours as the model at this lead
        rows.append(dict(variable="temperature unit 12", source="CMEMS", lead=lead,
                         **stats(obs.cmems_t.reindex(sel.index), obs.u12_t.reindex(sel.index))))
    tab = pd.DataFrame(rows)
    STATS.parent.mkdir(parents=True, exist_ok=True)
    tab.to_csv(STATS, index=False)
    with pd.option_context("display.width", 160):
        print(tab.round(3).to_string(index=False))
    figure(cyc, obs)
    current_comparison(cyc, obs)


def speed_direction(u: pd.Series, v: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Speed and the direction towards which the current flows, degrees clockwise from north."""
    return np.hypot(u, v), np.degrees(np.arctan2(u, v)) % 360


def current_stats(m_u, m_v, o_u, o_v) -> dict:
    """Speed, direction and complex correlation of the current over the hours where both exist.

    The direction is compared over the hours where both speeds exceed SPEED_MIN,
    below which the direction of the buoy is less reliable. The complex
    correlation and its veering angle follow Kundu (1976), the angle being that
    by which the model is turned from the observation, positive anticlockwise.
    """
    ok = m_u.notna() & o_u.notna()
    m_u, m_v, o_u, o_v = m_u[ok], m_v[ok], o_u[ok], o_v[ok]
    ms, md = speed_direction(m_u, m_v)
    os_, od = speed_direction(o_u, o_v)
    fast = (ms > SPEED_MIN) & (os_ > SPEED_MIN)
    dd = ((md - od + 180) % 360 - 180)[fast]
    w_m = (m_u - m_u.mean()) + 1j * (m_v - m_v.mean())
    w_o = (o_u - o_u.mean()) + 1j * (o_v - o_v.mean())
    cc = (np.conj(w_o) * w_m).sum() / np.sqrt((np.abs(w_o) ** 2).sum() * (np.abs(w_m) ** 2).sum())
    mean_dir = lambda d: np.degrees(np.arctan2(np.sin(np.deg2rad(d)).mean(), np.cos(np.deg2rad(d)).mean())) % 360
    return dict(n=int(ok.sum()), speed_model=ms.mean(), speed_obs=os_.mean(), speed_bias=(ms - os_).mean(),
                speed_rmse=np.sqrt(((ms - os_) ** 2).mean()), speed_r=np.corrcoef(ms, os_)[0, 1],
                speed_std_ratio=ms.std() / os_.std(), n_dir=int(fast.sum()),
                dir_mean_diff=np.degrees(np.arctan2(np.sin(np.deg2rad(dd)).mean(), np.cos(np.deg2rad(dd)).mean())),
                dir_median_abs=dd.abs().median(), dir_within_45=(dd.abs() <= 45).mean(),
                dir_mean_model=mean_dir(md[fast]), dir_mean_obs=mean_dir(od[fast]),
                cc_mag=np.abs(cc), cc_veer=np.degrees(np.angle(cc)))


def current_comparison(cyc: pd.DataFrame, obs: pd.DataFrame) -> None:
    rows = []
    for lead in LEADS:
        sel = cyc[cyc.lead == lead].groupby("time").mean(numeric_only=True)
        o = obs.reindex(sel.index)
        rows.append(dict(lead=lead, **current_stats(sel.blue_u_top, sel.blue_v_top, o.blue_u, o.blue_v)))
    tab = pd.DataFrame(rows)
    tab.to_csv(CURRENT_STATS, index=False)
    with pd.option_context("display.width", 200):
        print(tab.round(3).to_string(index=False))
    current_figure(cyc, obs)


def current_figure(cyc: pd.DataFrame, obs: pd.DataFrame) -> None:
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    colours = {-1: "#2a78d6", 1: "#c0392b"}
    os_, od = speed_direction(obs.blue_u, obs.blue_v)
    fig = plt.figure(figsize=(12, 9), constrained_layout=True)
    gs = fig.add_gridspec(3, 3)
    a = fig.add_subplot(gs[0, :])
    b = fig.add_subplot(gs[1, :], sharex=a)
    c = fig.add_subplot(gs[2, 0])
    d = fig.add_subplot(gs[2, 1], projection="polar")
    e = fig.add_subplot(gs[2, 2], projection="polar")
    a.plot(os_.index, os_, color="k", lw=1.0, label="BLUE")
    # every hour is drawn, those at or below SPEED_MIN as open, faint markers
    slow = os_ <= SPEED_MIN
    b.scatter(od.index[~slow], od[~slow], s=5, color="k", label="BLUE")
    b.scatter(od.index[slow], od[slow], s=5, facecolors="none", edgecolors="k", linewidths=0.4, alpha=0.35,
              label=f"BLUE, {SPEED_MIN} m/s or less")
    sel1 = cyc[cyc.lead == -1].groupby("time").mean(numeric_only=True)
    for lead in (-1, 1):
        sel = cyc[cyc.lead == lead].groupby("time").mean(numeric_only=True).asfreq("1h")
        ms, md = speed_direction(sel.blue_u_top, sel.blue_v_top)
        lab = f"model, lead D{lead:+d}"
        a.plot(ms.index, ms, color=colours[lead], lw=1.0, label=lab)
        quick = ms > SPEED_MIN
        b.scatter(md.index[quick], md[quick], s=4, color=colours[lead], label=lab)
        b.scatter(md.index[~quick & ms.notna()], md[~quick & ms.notna()], s=4, facecolors="none",
                  edgecolors=colours[lead], linewidths=0.4, alpha=0.35)
    a.set_ylabel("speed (m/s)")
    a.set_title("(a) Current speed at BLUE, top layer of the model", fontsize=10, loc="left")
    a.legend(fontsize=8, frameon=False, ncol=3, loc="upper left")
    b.set_ylabel("towards (° from N)")
    b.set_yticks([0, 90, 180, 270, 360])
    b.legend(fontsize=7, frameon=False, ncol=4, loc="upper left", markerscale=2)
    b.set_ylim(0, 380)
    b.set_title(f"(b) Direction towards which the current flows, every hour, open markers at {SPEED_MIN} m/s or less",
                fontsize=10, loc="left")
    b.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    for ax in (a, b):
        ax.grid(alpha=0.3)
    o = obs.reindex(sel1.index)
    ms, md = speed_direction(sel1.blue_u_top, sel1.blue_v_top)
    s_o, d_o = speed_direction(o.blue_u, o.blue_v)
    c.scatter(s_o, ms, s=5, color=colours[-1], alpha=0.6)
    lim = float(np.nanmax([ms.max(), s_o.max()])) * 1.05
    c.plot([0, lim], [0, lim], color="0.5", lw=0.8)
    c.set_xlim(0, lim); c.set_ylim(0, lim)
    c.set_xlabel("BLUE (m/s)"); c.set_ylabel("model, lead D-1 (m/s)")
    c.set_title("(c) Hourly speed", fontsize=10, loc="left")
    c.grid(alpha=0.3)
    bins = np.deg2rad(np.arange(0, 361, 22.5))
    for ax, (spd, dirn), title, col in ((d, (s_o, d_o), "(d) BLUE", "k"),
                                        (e, (ms, md), "(e) model, lead D-1", colours[-1])):
        both = (s_o > SPEED_MIN) & (ms > SPEED_MIN)
        h, _ = np.histogram(np.deg2rad(dirn[both]), bins=bins)
        ax.bar(bins[:-1] + np.diff(bins) / 2, h / h.sum(), width=np.diff(bins), color=col, alpha=0.7,
               edgecolor="white")
        ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
        ax.set_title(f"{title}, share of hours by direction towards", fontsize=9)
        ax.tick_params(labelsize=7)
    fig.savefig(CURRENT_FIGURE, dpi=150)
    print(f"wrote {CURRENT_FIGURE}")


def figure(cyc: pd.DataFrame, obs: pd.DataFrame) -> None:
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    colours = {-2: "#9bbbe0", -1: "#2a78d6", 0: "#e08a2a", 1: "#c0392b"}
    labels = {-2: "lead D-2", -1: "lead D-1", 0: "lead D", 1: "lead D+1"}
    fig, axs = plt.subplots(3, 1, figsize=(11, 9), sharex=True, constrained_layout=True)
    panels = ((axs[0], "u12_t_top", "u12_t", "Top-layer temperature at unit 12 (°C)"),
              (axs[1], "blue_v_top", "blue_v", "Northward current at BLUE, top layer (m/s)"),
              (axs[2], "blue_wind_v", "blue_wind_v", "Northward wind at BLUE (m/s)"))
    for ax, mcol, ocol, title in panels:
        ax.plot(obs.index, obs[ocol], color="k", lw=1.0, label="observed")
        if mcol == "u12_t_top":
            ax.plot(obs.index, obs.cmems_t, color="#1baf7a", lw=1.2, label="CMEMS")
        for lead in (-1, 1):
            # hourly reindex so that missing cycles leave a gap rather than a straight line
            s = cyc[cyc.lead == lead].groupby("time")[mcol].mean().asfreq("1h")
            ax.plot(s.index, s.values, color=colours[lead], lw=1.0, label=f"model, {labels[lead]}")
        ax.set_title(title, fontsize=10, loc="left")
        ax.grid(alpha=0.3)
    axs[0].legend(fontsize=8, frameon=False, ncol=4, loc="upper right")
    axs[-1].xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE, dpi=150)
    print(f"wrote {FIGURE}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--extract", action="store_true")
    ap.add_argument("--forecast", type=Path, default=Path("/storage/ciceromartinsjr/MaltaDT/forecast"))
    args = ap.parse_args()
    extract(args.forecast) if args.extract else analyse()


if __name__ == "__main__":
    main()
