"""Weekly departure of the surface current of the 2026 renewal runs from CMEMS and the HF radar.

In the summer run the mean surface flow at the BLUE buoy and over the area of
the HF radar departs from CMEMS, the radar and the buoy from 21 July to
17 August (docs/harbour_renewal_2026.md, Section 8). The weekly medians here
locate departures of that kind over both runs, summer and winter, and set
them beside the wind and the temperature of the top layer. Medians are used
in place of means because the current of the buoy holds episodes of a few
hours above 1 m/s that the HF radar does not show.

--extract (on simit) takes, week by week from the start of the tracer leg
of each run, the median of the top-layer and depth-mean velocity and of the
top-layer temperature of each face over all partitions of the map output,
and writes outputs/drift_weekly_2026/<season>_weekly.nc.

Without --extract, the model is gathered onto the CMEMS grid (mean of the
faces in each cell) and compared week by week with the median of the daily
CMEMS fields over domain B, with the median of the totals of the CALYPSO radar
of quality flag 1 over the cells valid in half of the hours of the week or
more, and with the median of the hourly medians of the buoy at the station
blue_buoy of the run (blue_currents_2026.py), together with the wind of the
run at that station.
The table goes to data/processed/drift_weekly_2026.csv and the figure to
figures/drift_weekly_2026.png.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "drift_weekly_2026"
EXTENT = (14.03, 15.01, 35.69, 36.31)
SEASONS = {
    "summer": dict(case="v03_3d20s_0615_0915_uv_thd_ren2_2026", start="2026-06-25", stop="2026-09-15",
                   cmems="cmems_2026-summer", hfr="calypso_total_sum26.nc"),
    "winter": dict(case="v03_3d20s_0101_0301_uv_thd_ren2_2026", start="2026-01-11", stop="2026-03-01",
                   cmems="cmems_2026-winter", hfr="calypso_total_win26.nc"),
}
KEYS = ("u_top", "v_top", "u_dav", "v_dav", "t_top")


def weeks(spec) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    edges = pd.date_range(spec["start"], spec["stop"], freq="7D")
    return [(a, b) for a, b in zip(edges[:-1], edges[1:])]


def extract(hindcast: Path) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for season, spec in SEASONS.items():
        case = spec["case"]
        bins = weeks(spec)
        files = sorted((hindcast / case / "output").glob(f"{case}_[0-9][0-9][0-9][0-9]_map.nc"))
        parts = []
        for part, f in enumerate(files):
            with xr.open_dataset(f) as m:
                own = (m["mesh2d_flowelem_domain"].values == part) if "mesh2d_flowelem_domain" in m else \
                    np.ones(m.sizes["mesh2d_nFaces"], bool)
                dsig = np.diff(m["mesh2d_interface_sigma"].values)
                times = pd.DatetimeIndex(m.time.values)
                acc = {k: np.full((len(bins), own.sum()), np.nan) for k in KEYS}
                for w, (t0, t1) in enumerate(bins):
                    idx = np.where((times >= t0) & (times < t1))[0]
                    if not len(idx):
                        continue
                    u = m["mesh2d_ucx"][idx].values[:, own]
                    v = m["mesh2d_ucy"][idx].values[:, own]
                    hours = dict(u_top=u[:, :, -1], v_top=v[:, :, -1],
                                 u_dav=(u * dsig).sum(axis=2), v_dav=(v * dsig).sum(axis=2),
                                 t_top=m["mesh2d_tem1"][idx, :, -1].values[:, own])
                    for k in KEYS:
                        acc[k][w] = np.median(hours[k], axis=0)
                parts.append(xr.Dataset({k: (("week", "face"), a) for k, a in acc.items()} |
                                        dict(x=("face", m["mesh2d_face_x"].values[own]),
                                             y=("face", m["mesh2d_face_y"].values[own]))))
                print(season, f.name, flush=True)
        out = xr.concat(parts, dim="face")
        out["week"] = [a for a, _ in bins]
        out.to_netcdf(OUT / f"{season}_weekly.nc")


def days(spec) -> pd.DatetimeIndex:
    return pd.date_range(spec["start"], spec["stop"], freq="1D", inclusive="left")


def extract_daily(hindcast: Path) -> None:
    """Daily median of the top-layer northward velocity of each face."""
    OUT.mkdir(parents=True, exist_ok=True)
    for season, spec in SEASONS.items():
        case = spec["case"]
        dd = days(spec)
        files = sorted((hindcast / case / "output").glob(f"{case}_[0-9][0-9][0-9][0-9]_map.nc"))
        parts = []
        for part, f in enumerate(files):
            with xr.open_dataset(f) as m:
                own = (m["mesh2d_flowelem_domain"].values == part) if "mesh2d_flowelem_domain" in m else \
                    np.ones(m.sizes["mesh2d_nFaces"], bool)
                times = pd.DatetimeIndex(m.time.values)
                acc = np.full((len(dd), own.sum()), np.nan)
                for k, t0 in enumerate(dd):
                    idx = np.where((times >= t0) & (times < t0 + pd.Timedelta("1D")))[0]
                    if len(idx):
                        acc[k] = np.median(m["mesh2d_ucy"][idx, :, -1].values[:, own], axis=0)
                parts.append(xr.Dataset(dict(v_top=(("day", "face"), acc),
                                             x=("face", m["mesh2d_face_x"].values[own]),
                                             y=("face", m["mesh2d_face_y"].values[own]))))
                print(season, "daily", f.name, flush=True)
        out = xr.concat(parts, dim="face")
        out["day"] = dd
        out.to_netcdf(OUT / f"{season}_daily.nc")


def to_grid(x, y, val, ref: xr.DataArray) -> xr.DataArray:
    """Mean of the model faces inside each CMEMS cell."""
    lon, lat = ref.longitude.values, ref.latitude.values
    i = np.round((y - lat[0]) / np.diff(lat).mean()).astype(int)
    k = np.round((x - lon[0]) / np.diff(lon).mean()).astype(int)
    ok = (i >= 0) & (i < len(lat)) & (k >= 0) & (k < len(lon))
    s, n = np.zeros(ref.shape), np.zeros(ref.shape)
    np.add.at(s, (i[ok], k[ok]), val[ok])
    np.add.at(n, (i[ok], k[ok]), 1)
    return xr.DataArray(np.where(n > 0, s / np.maximum(n, 1), np.nan), coords=ref.coords, dims=ref.dims)


def daily(season, spec, cm, hf, good, blue_h, sta) -> list[dict]:
    """Daily medians at the buoy and over the radar area, and the daily mean over the domain."""
    mod = xr.open_dataset(OUT / f"{season}_daily.nc")
    week_start = {d: w0 for w0, w1 in weeks(spec) for d in pd.date_range(w0, w1, freq="1D", inclusive="left")}
    out = []
    for k, t0 in enumerate(mod.day.values):
        t0 = pd.Timestamp(t0)
        win = slice(t0, t0 + pd.Timedelta("1D") - pd.Timedelta("1s"))
        cv = cm["vo"].sel(time=win).isel(depth=0).median("time")
        g = to_grid(mod.x.values, mod.y.values, mod.v_top.isel(day=k).values, cv)
        box = (cv.longitude >= EXTENT[0]) & (cv.longitude <= EXTENT[1]) & \
              (cv.latitude >= EXTENT[2]) & (cv.latitude <= EXTENT[3])
        both = g.notnull() & cv.notnull() & box
        gw = good.sel(time=win)
        hv = hf.NSCT.sel(time=win).where(gw).median("time").where(gw.mean("time") >= 0.5)
        hv = hv.interp(longitude=cv.longitude, latitude=cv.latitude)
        cov = both & hv.notnull()
        o, s = blue_h[win], sta[win]
        out.append(dict(
            # days after the last whole week stay in the daily series and enter no weekly value
            season=season, day=t0.date(), week=week_start[t0].date() if t0 in week_start else None,
            model_v_top=float(g.where(both).mean()), cmems_v_top=float(cv.where(both).mean()),
            radar_cells=int(cov.sum()),
            model_v_radar=float(g.where(cov).mean()) if cov.sum() else np.nan,
            cmems_v_radar=float(cv.where(cov).mean()) if cov.sum() else np.nan,
            radar_v=float(hv.where(cov).mean()) if cov.sum() else np.nan,
            blue_v=float(o.v.median()), model_v_blue=float(s.v.median()),
            wind_x=float(s.wx.median()), wind_y=float(s.wy.median()),
        ))
    return out


def analyse() -> int:
    blue = pd.read_csv(ROOT / "data" / "processed" / "blue_buoy_10min.csv", parse_dates=["timestamp"],
                       index_col="timestamp")
    # hourly medians of the ten-minute values, so that sustained spikes of a few samples do not enter
    blue_h = pd.DataFrame(dict(u=blue.current_u.resample("1h").median() / 100,
                               v=blue.current_v.resample("1h").median() / 100))
    rows, daily_rows = [], []
    for season, spec in SEASONS.items():
        mod = xr.open_dataset(OUT / f"{season}_weekly.nc")
        cm = {k: xr.open_dataset(next((ROOT / "data" / "raw" / spec["cmems"]).glob(f"cmems_{k}_*.nc")))[k]
              for k in ("uo", "vo", "thetao")}
        dz = xr.DataArray(np.gradient(cm["uo"].depth.values), dims="depth", coords={"depth": cm["uo"].depth})
        hf = xr.open_dataset(ROOT / "data" / "raw" / "hfr_calypso" / spec["hfr"]).squeeze("depth", drop=True)
        good = hf.QCflag == 1
        with xr.open_dataset(ROOT / "outputs" / "blue_currents_2026" / f"{season}_station.nc") as st:
            top = st.isel(laydim=-1)
            sta = pd.DataFrame(dict(u=top.u.values, v=top.v.values, wx=st.windx.values, wy=st.windy.values),
                               index=st.time.values)
        for w, (t0, t1) in enumerate(weeks(spec)):
            win = slice(t0, t1 - pd.Timedelta("1s"))
            c = {k: da.sel(time=win).median("time") for k, da in cm.items()}
            ref = c["uo"].isel(depth=0)
            g = {k: to_grid(mod.x.values, mod.y.values, mod[k].isel(week=w).values, ref) for k in KEYS}
            box = (ref.longitude >= EXTENT[0]) & (ref.longitude <= EXTENT[1]) & \
                  (ref.latitude >= EXTENT[2]) & (ref.latitude <= EXTENT[3])
            both = g["u_top"].notnull() & ref.notnull() & box
            wgt = dz.where(c["uo"].notnull())
            cmv_dav = (c["vo"] * wgt).sum("depth") / wgt.sum("depth")
            gw = good.sel(time=win)
            keep = gw.mean("time") >= 0.5
            hu = hf.EWCT.sel(time=win).where(gw).median("time").where(keep)
            hv = hf.NSCT.sel(time=win).where(gw).median("time").where(keep)
            hu = hu.interp(longitude=ref.longitude, latitude=ref.latitude)
            hv = hv.interp(longitude=ref.longitude, latitude=ref.latitude)
            cov = both & hv.notnull()
            o = blue_h[win]
            s = sta[win]
            rows.append(dict(
                season=season, week=t0.date(),
                model_v_top=float(g["v_top"].where(both).mean()),
                cmems_v_top=float(c["vo"].isel(depth=0).where(both).mean()),
                model_v_dav=float(g["v_dav"].where(both).mean()),
                cmems_v_dav=float(cmv_dav.where(both).mean()),
                model_t_top=float(g["t_top"].where(both).mean()),
                cmems_t_top=float(c["thetao"].isel(depth=0).where(both).mean()),
                radar_cells=int(cov.sum()),
                model_u_radar=float(g["u_top"].where(cov).mean()), model_v_radar=float(g["v_top"].where(cov).mean()),
                cmems_u_radar=float(c["uo"].isel(depth=0).where(cov).mean()),
                cmems_v_radar=float(c["vo"].isel(depth=0).where(cov).mean()),
                radar_u=float(hu.where(cov).mean()), radar_v=float(hv.where(cov).mean()),
                blue_u=float(o.u.median()), blue_v=float(o.v.median()),
                model_u_blue=float(s.u.median()), model_v_blue=float(s.v.median()),
                wind_x=float(s.wx.median()), wind_y=float(s.wy.median()),
                wind_speed=float(np.hypot(s.wx, s.wy).median()),
            ))
        daily_rows.extend(daily(season, spec, cm, hf, good, blue_h, sta))
    day_res = pd.DataFrame(daily_rows)
    day_res.to_csv(ROOT / "data" / "processed" / "drift_daily_2026.csv", index=False)
    res = pd.DataFrame(rows)
    # spread within each week of the daily values over the domain
    for (season, week), grp in day_res.groupby(["season", "week"]):
        sel = (res.season == season) & (res.week == week)
        for k in ("model_v_top", "cmems_v_top"):
            res.loc[sel, f"{k}_q25"] = grp[k].quantile(0.25)
            res.loc[sel, f"{k}_q75"] = grp[k].quantile(0.75)
    res.to_csv(ROOT / "data" / "processed" / "drift_weekly_2026.csv", index=False)
    pd.set_option("display.width", 250)
    show = ["season", "week", "model_v_top", "cmems_v_top", "model_v_radar", "cmems_v_radar", "radar_v",
            "model_v_blue", "blue_v", "model_t_top", "cmems_t_top", "wind_x", "wind_y", "wind_speed"]
    print(res[show].round(2).to_string(index=False))
    figure(res, day_res)
    return 0


U12_PROFILE = ROOT / "outputs" / "drifters_2026" / "prof_u12_ren2.nc"   # drifter_temperature_2026.py
BLUE_LONLAT = (14.5388, 35.9294)


def temperature_daily(season: str, spec) -> pd.DataFrame:
    """Daily mean temperature of the top layer and of CMEMS at BLUE, and at the moored unit 12 in summer.

    The temperature sensor of BLUE is out of operation throughout 2026, so the
    observed temperature is that of unit 12, moored 5 km off the north coast
    from 21 July, and the winter has no observation.
    """
    import drifter_temperature_2026 as dt
    dd = days(spec)
    out = pd.DataFrame(index=dd)
    with xr.open_dataset(ROOT / "outputs" / "blue_currents_2026" / f"{season}_station.nc") as st:
        out["model_blue"] = pd.Series(st.t.isel(laydim=-1).values, index=st.time.values).resample("1D").mean()
    th = xr.open_dataset(next((ROOT / "data" / "raw" / spec["cmems"]).glob("cmems_thetao_*.nc"))).thetao
    out["cmems_blue"] = th.isel(depth=0).sel(longitude=BLUE_LONLAT[0], latitude=BLUE_LONLAT[1],
                                             method="nearest").to_series().resample("1D").mean()
    if season == "summer":
        obs = pd.read_csv(ROOT / "data" / "processed" / "drifters_2026.csv", parse_dates=["time"])
        out["u12_sensor"] = obs[obs.deployment == "12_moored"].set_index("time").sst.resample("1D").mean()
        with xr.open_dataset(U12_PROFILE) as ds:
            ds = ds.isel(point=0) if "point" in ds.dims else ds
            top = np.ravel(dt.model_temperature(ds)["top layer"])
            out["u12_model"] = pd.Series(top, index=pd.to_datetime(ds.time.values)).resample("1D").mean()
            lon, lat = float(ds.lon.values.ravel()[0]), float(ds.lat.values.ravel()[0])
        hours = pd.date_range(dd[0], dd[-1] + pd.Timedelta("23h"), freq="1h")
        cm = dt.cmems_at(dt.CMEMS["u12"], hours, np.full(hours.size, lon), np.full(hours.size, lat))
        out["u12_cmems"] = pd.Series(cm, index=hours).resample("1D").mean()
    return out.reindex(dd)


def buoy_wind_daily(spec) -> pd.DataFrame:
    """Daily median of the eastward and northward wind recorded at BLUE, from its direction of origin."""
    b = pd.read_csv(ROOT / "data" / "processed" / "blue_buoy_10min.csv", parse_dates=["timestamp"],
                    index_col="timestamp")
    d = np.radians(b.wind_direction)
    w = pd.DataFrame(dict(x=-b.wind_speed * np.sin(d), y=-b.wind_speed * np.cos(d)))
    return w.resample("1h").median().resample("1D").median().reindex(days(spec))


def figure(res: pd.DataFrame, day_res: pd.DataFrame) -> None:
    """Temperature, then the current as daily medians over weekly steps, then each component of the wind."""
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(6, 2, figsize=(13, 16), sharex="col", gridspec_kw=dict(width_ratios=(82, 49)))
    blue, green, orange = "#257de0", "#00b894", "#f47230"
    for col, (season, spec) in enumerate(SEASONS.items()):
        r = res[res.season == season]
        d = day_res[day_res.season == season]
        xd = pd.to_datetime(d.day) + pd.Timedelta("12h")
        edges = [w0 for w0, _ in weeks(spec)] + [weeks(spec)[-1][1]]
        x_day = days(spec) + pd.Timedelta("12h")

        ax = axes[0, col]
        t = temperature_daily(season, spec)
        if season == "summer":
            # unit 12 from 21 July, and BLUE (dashed, no observation) from the start of the leg,
            # so that the departure already formed before the mooring is seen
            lines = (("unit 12, sensor", "u12_sensor", "k", "-"), ("model, unit 12", "u12_model", blue, "-"),
                     ("CMEMS, unit 12", "u12_cmems", green, "-"),
                     ("model, BLUE", "model_blue", blue, (0, (4, 2))),
                     ("CMEMS, BLUE", "cmems_blue", green, (0, (4, 2))))
            title = "Temperature at the moored unit 12 and at BLUE (°C)"
        else:
            lines = (("model, top layer", "model_blue", blue, "-"), ("CMEMS", "cmems_blue", green, "-"))
            title = "Temperature at BLUE, no observation (°C)"
        for label, key, color, ls in lines:
            ax.plot(x_day, t[key], lw=1.4, color=color, ls=ls, label=label)
        ax.set_title(f"{title}, {season} 2026", fontsize=9, loc="left")

        panels = {
            1: ("v, radar area (m/s)", (("model", "model_v_radar", blue), ("CMEMS", "cmems_v_radar", green),
                                         ("HF radar", "radar_v", "k"))),
            2: ("v, BLUE buoy (m/s)", (("model, top layer", "model_v_blue", blue), ("buoy", "blue_v", "k"))),
        }
        for row, (title, lines) in panels.items():
            ax = axes[row, col]
            # daily medians carry the reading, weekly medians stay behind as a thin pale step
            for label, key, color in lines:
                ax.stairs(r[key].values, edges, color=color, lw=1.0, alpha=0.4, baseline=None)
                ax.plot(xd, d[key], lw=1.4, color=color, label=label)
            ax.set_title(f"{title}, {season} 2026", fontsize=9, loc="left")
        ax = axes[3, col]
        xw = pd.to_datetime(r.week) + pd.Timedelta("3.5D")
        for label, key, color in (("model", "model_v_top", blue), ("CMEMS, 1 m", "cmems_v_top", green)):
            ax.fill_between(xw, r[f"{key}_q25"], r[f"{key}_q75"], color=color, alpha=0.2, lw=0)
            ax.plot(xw, r[key], marker="o", ms=3.5, lw=1.4, color=color, label=label)
        ax.set_title(f"v, top layer over domain B (m/s), {season} 2026", fontsize=9, loc="left")

        bw = buoy_wind_daily(spec)
        for row, comp, name in ((4, "x", "Eastward"), (5, "y", "Northward")):
            ax = axes[row, col]
            ax.plot(x_day, bw[comp], lw=1.4, color="k", label="buoy anemometer")
            ax.plot(xd, d[f"wind_{comp}"], lw=1.4, color=orange, label="ERA5, wind of the run")
            ax.set_title(f"{name} wind at BLUE (m/s), {season} 2026", fontsize=9, loc="left")

        for row in range(6):
            ax = axes[row, col]
            if row:
                ax.axhline(0, color="0.6", lw=0.5)
            ax.grid(alpha=0.3)
            if col == 0 or row == 0:
                # the summer temperature starts on 21 July, leaving the upper left of its panel free
                loc = "upper left" if (row, col) == (0, 0) else "lower left"
                ax.legend(fontsize=7.5, frameon=False, loc=loc, ncol=3)
        axes[1, col].text(0.99, 1.02, "daily (thick), weekly (pale step)", transform=axes[1, col].transAxes,
                          ha="right", va="bottom", fontsize=7.5, color="0.35")
        if season == "summer":
            for ax in axes[:, col]:
                ax.axvspan(pd.Timestamp("2026-07-21"), pd.Timestamp("2026-08-18"), color="0.95", zorder=0)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "drift_weekly_2026.png", dpi=150)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--extract", action="store_true")
    p.add_argument("--extract-daily", action="store_true")
    p.add_argument("--hindcast", type=Path, default=ROOT / "model" / "hindcast")
    a = p.parse_args(argv)
    if a.extract or a.extract_daily:
        (extract_daily if a.extract_daily else extract)(a.hindcast)
        return 0
    return analyse()


if __name__ == "__main__":
    raise SystemExit(main())
