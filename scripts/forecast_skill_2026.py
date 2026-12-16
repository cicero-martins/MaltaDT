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

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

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
RADIAL_STATS = ROOT / "data" / "processed" / "forecast_radial_2026.csv"
BLUE = (14.5388, 35.9294)
CMEMS_CUR = ROOT / "data" / "raw" / "cmems_2026-autumn" / "cmems-surface-1h_2026-11-24_2026-12-17.nc"
# radials of Ta' Barkat (download_hfr_calypso.py, ERDDAP subset in CSV over the bins about BLUE);
# the bin at 6.04 km and 344 degrees lies 0.6 km from the buoy
HFR_RADIAL = ROOT / "data" / "raw" / "hfr_calypso" / "calypso_radial_BARK_fc26_blue.csv"
HFR_BIN = (6.04, 344.0)
HFR_AWAY = 343.99   # geodesic azimuth at the bin pointing away from the antenna
AREA_KM = 4.0                 # radius about BLUE of the faces extracted from the maps
KM_LON, KM_LAT = 90.2, 111.0  # km per degree at the latitude of the buoy
BARK = (14.5561, 35.8825)     # Ta' Barkat
HFR_BIN_RANGE = (4.53, 7.55)  # km, the range cell of 3.02 km about 6.04 km
HFR_BIN_BEAR = (341.5, 346.5) # degrees, the bearing cell of 5 degrees about 344
AREA_RADII = (0.5, 1.0, 2.0)  # km, radii of the area means compared with the nearest face
AREA_STATS = ROOT / "data" / "processed" / "forecast_current_area_2026.csv"
AREA_FIGURE = ROOT / "figures" / "forecast_current_area_2026.png"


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


def extract_area(forecast: Path) -> None:
    """Top-layer velocity of every face within AREA_KM of BLUE from the partitioned maps.

    The ghost faces shared between partitions enter once, duplicates of position
    being dropped, since not every map carries mesh2d_flowelem_domain. Written to
    outputs/forecast_skill_2026/area/<case>.nc with the position and the area
    of each face.
    """
    (OUT / "area").mkdir(parents=True, exist_ok=True)
    for case_dir in sorted(p for p in forecast.iterdir() if p.is_dir()):
        case = case_dir.name
        status = (case_dir / "STATUS").read_text().strip() if (case_dir / "STATUS").exists() else ""
        target = OUT / "area" / f"{case}.nc"
        if not status.startswith("ok") or target.exists():
            continue
        parts = []
        # partitions only, <case>_NNNN_map.nc, leaving out merged or surface maps
        for part in sorted((case_dir / "output").glob(f"{case}_[0-9][0-9][0-9][0-9]_map.nc")):
            with xr.open_dataset(part) as m:
                x, y = m.mesh2d_face_x.values, m.mesh2d_face_y.values
                dist = np.hypot((x - BLUE[0]) * KM_LON, (y - BLUE[1]) * KM_LAT)
                sel = np.flatnonzero(dist <= AREA_KM)
                if sel.size == 0:
                    continue
                sub = m[["mesh2d_ucx", "mesh2d_ucy"]].isel(mesh2d_nFaces=sel, mesh2d_nLayers=-1).load()
                parts.append(xr.Dataset({
                    "u": sub.mesh2d_ucx, "v": sub.mesh2d_ucy,
                    "x": ("mesh2d_nFaces", x[sel]), "y": ("mesh2d_nFaces", y[sel]),
                    "area": ("mesh2d_nFaces", m.mesh2d_flowelem_ba.values[sel]),
                }).drop_vars([c for c in sub.coords if c != "time"], errors="ignore"))
        ds = xr.concat(parts, dim="mesh2d_nFaces")
        _, first = np.unique(np.round(ds.x.values, 6) + 1j * np.round(ds.y.values, 6), return_index=True)
        ds = ds.isel(mesh2d_nFaces=np.sort(first))
        ds.attrs["case"] = case
        ds.to_netcdf(target)
        print(f"{case}: {ds.sizes['mesh2d_nFaces']} faces within {AREA_KM} km")


def area_footprints(x: np.ndarray, y: np.ndarray) -> dict:
    """Masks of the faces averaged for each footprint about BLUE."""
    from pyproj import Geod
    dist = np.hypot((x - BLUE[0]) * KM_LON, (y - BLUE[1]) * KM_LAT)
    az, _, rng = Geod(ellps="WGS84").inv(np.full(x.size, BARK[0]), np.full(x.size, BARK[1]), x, y)
    az, rng = np.asarray(az) % 360, np.asarray(rng) / 1000
    out = {"nearest face": dist == dist.min()}
    for r in AREA_RADII:
        out[f"within {r:g} km"] = dist <= r
    out["radar bin"] = ((rng >= HFR_BIN_RANGE[0]) & (rng <= HFR_BIN_RANGE[1])
                        & (az >= HFR_BIN_BEAR[0]) & (az <= HFR_BIN_BEAR[1]))
    return out


def load_area() -> pd.DataFrame:
    """Hourly area-weighted top-layer velocity for each footprint, cycle and lead."""
    rows = []
    for f in sorted((OUT / "area").glob("*.nc")):
        with xr.open_dataset(f) as ds:
            day = cycle_day(ds.attrs["case"])
            masks = area_footprints(ds.x.values, ds.y.values)
            w = ds.area.values
            u, v = ds.u.values, ds.v.values
            t = pd.DatetimeIndex(ds.time.values)
        for name, m in masks.items():
            ww = w[m] / w[m].sum()
            df = pd.DataFrame({"u": u[:, m] @ ww, "v": v[:, m] @ ww}, index=t).resample("1h").mean()
            df["footprint"], df["n_faces"], df["case"] = name, int(m.sum()), ds.attrs["case"]
            df["lead"] = np.floor((df.index - day) / pd.Timedelta("1D")).astype(int)
            rows.append(df.rename_axis("time").reset_index())
    return pd.concat(rows, ignore_index=True)


def area_comparison(obs: pd.DataFrame) -> None:
    area = load_area()
    rows = []
    for (name, lead), g in area.groupby(["footprint", "lead"]):
        if lead not in (-1, 1):
            continue
        sel = g.groupby("time")[["u", "v", "n_faces"]].mean()
        o = obs.reindex(sel.index)
        vs_blue = current_stats(sel.u, sel.v, o.blue_u, o.blue_v)
        vs_radar = stats(radial(sel.u, sel.v), o.hfr_r)
        rows.append(dict(footprint=name, lead=lead, faces=int(sel.n_faces.median()),
                         speed=vs_blue["speed_model"], speed_blue=vs_blue["speed_obs"],
                         speed_std_ratio=vs_blue["speed_std_ratio"], within_45=vs_blue["dir_within_45"],
                         cc_mag=vs_blue["cc_mag"], cc_veer=vs_blue["cc_veer"],
                         radar_n=vs_radar.get("n"), radar_bias=vs_radar.get("bias"), radar_r=vs_radar.get("r"),
                         radar_std_ratio=vs_radar.get("std_ratio")))
    tab = pd.DataFrame(rows)
    order = ["nearest face"] + [f"within {r:g} km" for r in AREA_RADII] + ["radar bin"]
    tab["footprint"] = pd.Categorical(tab.footprint, order, ordered=True)
    tab = tab.sort_values(["lead", "footprint"])
    tab.to_csv(AREA_STATS, index=False)
    with pd.option_context("display.width", 220):
        print(tab.round(3).to_string(index=False))
    area_figure(area, obs)


def area_figure(area: pd.DataFrame, obs: pd.DataFrame) -> None:
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(12, 4.5), constrained_layout=True)
    ax.scatter(obs.index, obs.hfr_r, s=6, color="#8e44ad", label="HF radar, Ta' Barkat radial", zorder=4)
    ax.plot(obs.index, radial(obs.blue_u, obs.blue_v), color="k", lw=1.0, label="BLUE")
    styles = {"nearest face": ("#2a78d6", "-"), "within 2 km": ("#e08a2a", "-"), "radar bin": ("#c0392b", "--")}
    for name, (col, ls) in styles.items():
        g = area[(area.footprint == name) & (area.lead == -1)].groupby("time")[["u", "v"]].mean().asfreq("1h")
        ax.plot(g.index, radial(g.u, g.v), color=col, ls=ls, lw=1.1, label=f"model D-1, {name}")
    ax.axhline(0, color="0.5", lw=0.6)
    ax.set_xlim(pd.Timestamp("2026-12-04"), pd.Timestamp("2026-12-16"))
    ax.set_ylabel("m/s")
    ax.set_title("Component towards 344°, away from Ta' Barkat, by footprint of the model top layer",
                 fontsize=10, loc="left")
    ax.legend(fontsize=7, frameon=False, ncol=3, loc="lower left")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.grid(alpha=0.3)
    fig.savefig(AREA_FIGURE, dpi=150)
    print(f"wrote {AREA_FIGURE}")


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


def radar_radial() -> pd.Series:
    """Radial velocity of Ta' Barkat in the bin over BLUE, positive away from the antenna.

    The tests of hfr_skill.py apply, every radial test passed except the average
    radial bearing test, which fails at every cell of the station, and the
    temporal derivative test passed or not performed.
    """
    d = pd.read_csv(HFR_RADIAL, skiprows=[1], parse_dates=["time"])
    d = d[(d.RNGE.round(2) == HFR_BIN[0]) & (d.BEAR == HFR_BIN[1])]
    good = d.RDVA.notna() & d.VART_QC.isin([0, 1])
    for test in ("OWTR_QC", "CSPD_QC", "MDFL_QC", "RDCT_QC", "POSITION_QC"):
        good &= d[test] == 1
    r = d[good].set_index("time").RDVA
    r.index = r.index.tz_localize(None)
    return r


def cmems_current_at_blue() -> pd.DataFrame:
    """Hourly CMEMS surface current at BLUE, the coastal cells absent from CMEMS taking the
    nearest sea cell before the bilinear interpolation, as in hfr_skill.py."""
    import hfr_skill
    with xr.open_dataset(CMEMS_CUR) as c:
        times = c.time.values
    u, v = hfr_skill.cmems_at(CMEMS_CUR.parent.name.removeprefix("cmems_"), times,
                              np.array([BLUE[0]]), np.array([BLUE[1]]))
    return pd.DataFrame({"cmems_u": u[:, 0], "cmems_v": v[:, 0]}, index=pd.DatetimeIndex(times))


def radial(u, v) -> pd.Series:
    """Component of the current along the azimuth of the radar bin, away from the antenna."""
    th = np.deg2rad(HFR_AWAY)
    return u * np.sin(th) + v * np.cos(th)


def current_comparison(cyc: pd.DataFrame, obs: pd.DataFrame) -> None:
    obs = obs.join(cmems_current_at_blue(), how="left").join(radar_radial().rename("hfr_r"), how="left")
    rows, rad = [], []
    for lead in LEADS:
        sel = cyc[cyc.lead == lead].groupby("time").mean(numeric_only=True)
        o = obs.reindex(sel.index)
        rows.append(dict(source="model", lead=lead,
                         **current_stats(sel.blue_u_top, sel.blue_v_top, o.blue_u, o.blue_v)))
        # CMEMS over the same hours as the model at this lead
        rows.append(dict(source="CMEMS", lead=lead, **current_stats(o.cmems_u, o.cmems_v, o.blue_u, o.blue_v)))
        for src, comp in (("model", radial(sel.blue_u_top, sel.blue_v_top)), ("CMEMS", radial(o.cmems_u, o.cmems_v)),
                          ("BLUE", radial(o.blue_u, o.blue_v))):
            rad.append(dict(source=src, lead=lead, **stats(comp, o.hfr_r)))
    tab = pd.DataFrame(rows)
    tab.to_csv(CURRENT_STATS, index=False)
    rtab = pd.DataFrame(rad)
    rtab.to_csv(RADIAL_STATS, index=False)
    with pd.option_context("display.width", 220):
        print(tab.round(3).to_string(index=False))
        print(rtab.round(3).to_string(index=False))
    current_figure(cyc, obs)
    if (OUT / "area").exists():
        area_comparison(obs)


def current_figure(cyc: pd.DataFrame, obs: pd.DataFrame) -> None:
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    colours = {-1: "#2a78d6", 1: "#c0392b"}
    green = "#1baf7a"
    os_, od = speed_direction(obs.blue_u, obs.blue_v)
    cs, cd = speed_direction(obs.cmems_u, obs.cmems_v)
    fig = plt.figure(figsize=(13, 12), constrained_layout=True)
    gs = fig.add_gridspec(4, 4)
    a = fig.add_subplot(gs[0, :])
    b = fig.add_subplot(gs[1, :], sharex=a)
    r = fig.add_subplot(gs[2, :], sharex=a)
    c = fig.add_subplot(gs[3, 0])
    roses = [fig.add_subplot(gs[3, k], projection="polar") for k in (1, 2, 3)]
    a.plot(os_.index, os_, color="k", lw=1.0, label="BLUE")
    a.plot(cs.index, cs, color=green, lw=1.2, label="CMEMS")
    # every hour is drawn, those at or below SPEED_MIN as open, faint markers
    for spd, dirn, col, lab in ((os_, od, "k", "BLUE"), (cs, cd, green, "CMEMS")):
        slow = spd <= SPEED_MIN
        b.scatter(dirn.index[~slow], dirn[~slow], s=5, color=col, label=lab)
        b.scatter(dirn.index[slow & spd.notna()], dirn[slow & spd.notna()], s=5, facecolors="none",
                  edgecolors=col, linewidths=0.4, alpha=0.35)
    r.scatter(obs.index, obs.hfr_r, s=6, color="#8e44ad", label="HF radar, Ta' Barkat radial", zorder=4)
    r.plot(obs.index, radial(obs.blue_u, obs.blue_v), color="k", lw=1.0, label="BLUE")
    r.plot(obs.index, radial(obs.cmems_u, obs.cmems_v), color=green, lw=1.2, label="CMEMS")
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
        r.plot(sel.index, radial(sel.blue_u_top, sel.blue_v_top), color=colours[lead], lw=1.0, label=lab)
    a.set_ylabel("speed (m/s)")
    a.set_title("(a) Current speed at BLUE, top layer of the model and surface level of CMEMS", fontsize=10, loc="left")
    a.legend(fontsize=8, frameon=False, ncol=4, loc="upper left")
    b.set_ylabel("towards (° from N)")
    b.set_yticks([0, 90, 180, 270, 360])
    b.legend(fontsize=7, frameon=False, ncol=4, loc="upper left", markerscale=2)
    b.set_ylim(0, 380)
    b.set_title(f"(b) Direction towards which the current flows, every hour, open markers at {SPEED_MIN} m/s or less",
                fontsize=10, loc="left")
    r.axhline(0, color="0.5", lw=0.6)
    r.set_ylabel("m/s")
    r.legend(fontsize=7, frameon=False, ncol=5, loc="lower left")
    r.set_title(f"(c) Component towards {HFR_AWAY:.0f}°, away from Ta' Barkat, in the radar bin 0.6 km from BLUE",
                fontsize=10, loc="left")
    r.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    for ax in (a, b, r):
        ax.grid(alpha=0.3)
    o = obs.reindex(sel1.index)
    ms, md = speed_direction(sel1.blue_u_top, sel1.blue_v_top)
    s_o, d_o = speed_direction(o.blue_u, o.blue_v)
    s_c, d_c = speed_direction(o.cmems_u, o.cmems_v)
    c.scatter(s_o, ms, s=5, color=colours[-1], alpha=0.6, label="model, lead D-1")
    c.scatter(s_o, s_c, s=5, color=green, alpha=0.6, label="CMEMS")
    lim = float(np.nanmax([ms.max(), s_o.max()])) * 1.05
    c.plot([0, lim], [0, lim], color="0.5", lw=0.8)
    c.set_xlim(0, lim); c.set_ylim(0, lim)
    c.set_xlabel("BLUE (m/s)"); c.set_ylabel("m/s")
    c.legend(fontsize=7, frameon=False, loc="upper left")
    c.set_title("(d) Hourly speed", fontsize=10, loc="left")
    c.grid(alpha=0.3)
    bins = np.deg2rad(np.arange(0, 361, 22.5))
    both = (s_o > SPEED_MIN) & (ms > SPEED_MIN)
    for ax, dirn, title, col in zip(roses, (d_o, md, d_c), ("(e) BLUE", "(f) model, lead D-1", "(g) CMEMS"),
                                    ("k", colours[-1], green)):
        h, _ = np.histogram(np.deg2rad(dirn[both & dirn.notna()]), bins=bins)
        ax.bar(bins[:-1] + np.diff(bins) / 2, h / h.sum(), width=np.diff(bins), color=col, alpha=0.7,
               edgecolor="white")
        ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
        ax.set_title(f"{title}, share of hours by direction towards", fontsize=8)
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
    ap.add_argument("--extract-area", action="store_true", help="faces within AREA_KM of BLUE from the maps")
    ap.add_argument("--forecast", type=Path, default=Path("/storage/ciceromartinsjr/MaltaDT/forecast"))
    args = ap.parse_args()
    if args.extract_area:
        extract_area(args.forecast)
    elif args.extract:
        extract(args.forecast)
    else:
        analyse()


if __name__ == "__main__":
    main()
