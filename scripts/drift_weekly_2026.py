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


def analyse() -> int:
    blue = pd.read_csv(ROOT / "data" / "processed" / "blue_buoy_10min.csv", parse_dates=["timestamp"],
                       index_col="timestamp")
    # hourly medians of the ten-minute values, so that sustained spikes of a few samples do not enter
    blue_h = pd.DataFrame(dict(u=blue.current_u.resample("1h").median() / 100,
                               v=blue.current_v.resample("1h").median() / 100))
    rows = []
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
    res = pd.DataFrame(rows)
    res.to_csv(ROOT / "data" / "processed" / "drift_weekly_2026.csv", index=False)
    pd.set_option("display.width", 250)
    show = ["season", "week", "model_v_top", "cmems_v_top", "model_v_radar", "cmems_v_radar", "radar_v",
            "model_v_blue", "blue_v", "model_t_top", "cmems_t_top", "wind_x", "wind_y", "wind_speed"]
    print(res[show].round(2).to_string(index=False))
    figure(res)
    return 0


def figure(res: pd.DataFrame) -> None:
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(4, 2, figsize=(12, 10), sharex="col", gridspec_kw=dict(width_ratios=(82, 49)))
    for col, season in enumerate(SEASONS):
        r = res[res.season == season]
        x = pd.to_datetime(r.week) + pd.Timedelta("3.5D")
        panels = (
            ("v, radar area (m/s)",
             (("model", r.model_v_radar, "#257de0"), ("CMEMS", r.cmems_v_radar, "#00b894"),
              ("HF radar", r.radar_v, "k"))),
            ("v, BLUE buoy (m/s)",
             (("model, top layer", r.model_v_blue, "#257de0"), ("buoy", r.blue_v, "k"))),
            ("v, top layer over domain B (m/s)",
             (("model", r.model_v_top, "#257de0"), ("CMEMS, 1 m", r.cmems_v_top, "#00b894"))),
            ("Wind at BLUE in the run (m/s)",
             (("eastward", r.wind_x, "#f47230"), ("northward", r.wind_y, "#7a5195"))),
        )
        for row, (title, lines) in enumerate(panels):
            ax = axes[row, col]
            for label, y, color in lines:
                ax.plot(x, y, marker="o", ms=3.5, lw=1.4, color=color, label=label)
            ax.axhline(0, color="0.6", lw=0.5)
            ax.grid(alpha=0.3)
            ax.set_title(f"{title}, {season} 2026", fontsize=9, loc="left")
            if col == 0:
                ax.legend(fontsize=7.5, frameon=False, loc="lower left", ncol=3)
        if season == "summer":
            for ax in axes[:, col]:
                ax.axvspan(pd.Timestamp("2026-07-21"), pd.Timestamp("2026-08-18"), color="0.92", zorder=0)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "drift_weekly_2026.png", dpi=150)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--extract", action="store_true")
    p.add_argument("--hindcast", type=Path, default=ROOT / "model" / "hindcast")
    a = p.parse_args(argv)
    if a.extract:
        extract(a.hindcast)
        return 0
    return analyse()


if __name__ == "__main__":
    raise SystemExit(main())
