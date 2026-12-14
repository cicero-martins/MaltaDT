"""Drifter skill of the CALYPSO HF radar surface current, July 2026.

The hourly totals of the CALYPSO network written by download_hfr_calypso.py
enter with the overall quality flag of the European HFR Node equal to 1 (good),
as in hfr_skill.py. They are interpolated bilinearly from the radar grid of
some 3 km onto the regular grid of 0.002 degrees of the July readers of
drifter_skill_2026.py, and where the radar holds no valid value at a grid point
and hour the hourly CMEMS surface current of the reader of CMEMS takes its
place, so that particles leaving the coverage keep moving. The wind and the
land mask are those of that reader. The twelve segments of 24 hours of July
are then simulated and scored as in drifter_skill_2026.py, and the share of
each simulated track that lies inside the radar coverage is recorded, so that
the score can also be given over the segments that the radar covers.

The velocity of the units from fix to fix is set against the radar where it
has a valid value at the place and hour of the fix, and against CMEMS and the
runs at the same fixes.

The figure shows the mean current over the drifting part of the deployment in
the radar, over the cells valid at half of the hours or more, in CMEMS and in
two runs of the model, the skill against the windage, and the four segments a
day apart in the field of the radar.

    python hfr_drifter_skill_2026.py

Output: outputs/drifters_2026/hfr/, data/processed/drifter_skill_2026_hfr.csv,
figures/hfr_drifter_skill_2026_jul.png.
"""
from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drifter_skill_2026 as skill  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HFR = ROOT / "data" / "raw" / "hfr_calypso" / "calypso_total_jul26.nc"
OUT = ROOT / "outputs" / "drifters_2026"
DATA = ROOT / "data" / "processed"
METRICS = DATA / "drifter_skill_2026_hfr.csv"
FIGURE = ROOT / "figures" / "hfr_drifter_skill_2026_jul.png"
COAST = DATA / "malta_coastline_wgs84.gpkg"
EXTENT = (14.30, 14.90, 35.68, 36.20)       # tracks
MAP_EXTENT = (14.03, 15.01, 35.69, 36.31)   # domain B, the grid of the readers
# bands of latitude over 14.10 to 14.95 E for the coverage of the radar, the first being the northern side of domain B
BANDS = ((36.30, 36.40), (36.20, 36.30), (36.10, 36.20), (36.00, 36.10), (35.69, 36.00))
# fields set beside the radar: label, title, reader, metrics file, source in that file
FIELDS = (("cmems", "CMEMS, hourly surface", OUT / "jul_cmems.nc", DATA / "drifter_skill_2026.csv", "cmems"),
          ("short", "short run, from rest, Riemann", OUT / "jul_model.nc", DATA / "drifter_skill_2026.csv", "model"),
          ("wlb_ini", "CMEMS initial state, prescribed level", OUT / "wlb_ini" / "jul_model.nc",
           DATA / "drifter_skill_2026_wlb_ini.csv", "model"))
COLOURS = {"hfr": "#00b894", "cmems": "#f47230", "short": "#257de0", "wlb_ini": "#1757ac"}
DRAWN = {(9, 0): "#257de0", (9, 4): "#00b894", (11, 0): "#f47230", (11, 4): "#f2a600"}


def radar_on_grid(grid: xr.Dataset) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Radar u, v and validity on the reader grid at the reader times, NaN where the radar holds nothing."""
    ds = xr.open_dataset(HFR).squeeze("depth", drop=True)
    good = ds.QCflag == 1
    u = ds.EWCT.where(good).sel(time=grid.time.values)
    v = ds.NSCT.where(good).sel(time=grid.time.values)
    # a grid point takes a value only where the four surrounding radar cells are valid
    ui = u.interp(latitude=grid.lat.values, longitude=grid.lon.values).values.astype(np.float32)
    vi = v.interp(latitude=grid.lat.values, longitude=grid.lon.values).values.astype(np.float32)
    valid = np.isfinite(ui) & np.isfinite(vi)
    return ui, vi, valid


def build_reader() -> tuple[Path, Path]:
    """Radar current filled with CMEMS, and the validity of the radar, on the July grid."""
    path, cover = OUT / "hfr" / "jul_hfr.nc", OUT / "hfr" / "jul_hfr_valid.nc"
    if path.exists() and cover.exists():
        return path, cover
    path.parent.mkdir(parents=True, exist_ok=True)
    with xr.open_dataset(OUT / "jul_cmems.nc") as cm:
        cm = cm.load()
    u, v, valid = radar_on_grid(cm)
    land = cm.land_binary_mask.values == 1
    valid &= ~land[None]
    uf = np.where(valid, u, cm.x_sea_water_velocity.values)
    vf = np.where(valid, v, cm.y_sea_water_velocity.values)
    skill.write_reader(path, cm.time.values, cm.lon.values, cm.lat.values, uf.astype(np.float32),
                       vf.astype(np.float32), cm.x_wind.values, cm.y_wind.values, ~land)
    xr.Dataset({"valid": (("time", "lat", "lon"), valid.astype(np.int8))},
               coords={"time": cm.time.values, "lat": cm.lat.values, "lon": cm.lon.values}).to_netcdf(cover)
    print(f"radar: {valid[:, ~land].mean():.2f} of wet grid points and hours valid")
    return path, cover


def coverage(sim: Path, seg: pd.DataFrame, cover: Path) -> list[float]:
    """Share of the scored positions of each segment where the radar is valid."""
    with xr.open_dataset(sim) as ds, xr.open_dataset(cover) as cv:
        times = pd.to_datetime(ds.time.values)
        out = []
        for n, s in enumerate(seg.itertuples()):
            m = (times >= s.t0) & (times <= s.t0 + pd.Timedelta(hours=skill.SEGMENT_HOURS)) \
                & np.isfinite(ds.lon.values[n])
            pts = dict(time=xr.DataArray(times[m], dims="p"), lon=xr.DataArray(ds.lon.values[n][m], dims="p"),
                       lat=xr.DataArray(ds.lat.values[n][m], dims="p"))
            out.append(float((cv.valid.sel(**pts, method="nearest").values == 1).mean()))
    return out


def along_track(record: pd.DataFrame) -> pd.DataFrame:
    """Velocity of the units from fix to fix against the radar where valid, and the other fields there."""
    obs = record[(record.status == "drifting") & record.in_domain_b & record.deployment.str.endswith("jul")]
    parts = []
    for _, g in obs.groupby("deployment"):
        g = g.sort_values("time")
        dt = np.diff(g.time.values).astype("timedelta64[s]").astype(float)
        lat = g.lat.values
        parts.append(pd.DataFrame(dict(
            time=g.time.values[:-1] + np.diff(g.time.values) / 2,
            lon=(g.lon.values[:-1] + g.lon.values[1:]) / 2, lat=(lat[:-1] + lat[1:]) / 2,
            u=np.diff(g.lon.values) * 111320 * np.cos(np.radians(lat[:-1])) / dt,
            v=np.diff(lat) * 110540 / dt)))
    o = pd.concat(parts, ignore_index=True)
    ds = xr.open_dataset(HFR).squeeze("depth", drop=True)
    good = ds.QCflag == 1
    pts = dict(time=xr.DataArray(o.time.values, dims="p"), latitude=xr.DataArray(o.lat.values, dims="p"),
               longitude=xr.DataArray(o.lon.values, dims="p"))
    hu = ds.EWCT.where(good).interp(**pts).values
    hv = ds.NSCT.where(good).interp(**pts).values
    ok = np.isfinite(hu) & np.isfinite(hv)
    rows = [dict(source="observed", n=int(ok.sum()), u=o.u[ok].mean(), v=o.v[ok].mean(),
                 speed=np.hypot(o.u[ok], o.v[ok]).mean()),
            dict(source="HF radar", n=int(ok.sum()), u=hu[ok].mean(), v=hv[ok].mean(),
                 speed=np.hypot(hu[ok], hv[ok]).mean())]
    for label, title, reader, _, _ in FIELDS:
        with xr.open_dataset(reader) as r:
            p = {k: xr.DataArray(o[k].values[ok], dims="p") for k in ("time", "lon", "lat")}
            u, v = r.x_sea_water_velocity.interp(**p).values, r.y_sea_water_velocity.interp(**p).values
        rows.append(dict(source=title, n=int(np.isfinite(u).sum()), u=np.nanmean(u), v=np.nanmean(v),
                         speed=np.nanmean(np.hypot(u, v))))
    return pd.DataFrame(rows)


def mean_field(reader: Path, window: slice, cover: Path | None = None):
    with xr.open_dataset(reader) as ds:
        mean = ds.sel(time=window).mean("time")
        u, v = mean.x_sea_water_velocity.values, mean.y_sea_water_velocity.values
        land = ds.land_binary_mask.values == 1
        glon, glat = ds.lon.values, ds.lat.values
    if cover is not None:
        # the radar alone, over the points valid at half of the hours or more
        with xr.open_dataset(cover) as cv:
            frac = cv.valid.sel(time=window).mean("time").values
        hu, hv, _ = radar_on_grid(xr.Dataset(coords={"time": pd.date_range(window.start.ceil("h"),
                                                                             window.stop.floor("h"), freq="h"),
                                                     "lat": glat, "lon": glon}))
        u, v = np.nanmean(hu, 0), np.nanmean(hv, 0)
        land |= frac < 0.5
    return glon, glat, np.where(land, np.nan, u), np.where(land, np.nan, v)


def band_coverage() -> pd.DataFrame:
    """Share of radar cells and hours with a value, and with a value of good quality, by band of latitude."""
    ds = xr.open_dataset(HFR).squeeze("depth", drop=True).sel(time=slice("2026-07-03", "2026-07-09"))
    rows = []
    for la0, la1 in BANDS:
        sub = ds.sel(latitude=slice(la0, la1), longitude=slice(14.10, 14.95))
        fin = np.isfinite(sub.EWCT.values)
        rows.append(dict(band=f"{la0:.2f}-{la1:.2f} N", any=fin.mean(),
                         good=(fin & (sub.QCflag.values == 1)).mean()))
    return pd.DataFrame(rows)


def figure(metrics: pd.DataFrame, record: pd.DataFrame, seg: pd.DataFrame, cover: Path) -> Path:
    obs = record[(record.status == "drifting") & record.in_domain_b & record.deployment.str.endswith("jul")]
    window = slice(obs.time.min(), obs.time.max())
    coast = gpd.read_file(COAST)
    axd = plt.figure(figsize=(17, 9.4), layout="constrained").subplot_mosaic(
        [["a", "b", "c", "d"], ["e", "e", "f", "f"]])
    fig = axd["a"].figure
    maps = [("HF radar, CALYPSO totals", OUT / "hfr" / "jul_hfr.nc", cover)] + \
           [(title, reader, None) for _, title, reader, _, _ in FIELDS]
    lon0, lon1, lat0, lat1 = MAP_EXTENT
    aspect = 1 / np.cos(np.radians((lat0 + lat1) / 2))
    for k, (title, reader, cv) in enumerate(maps):
        ax = axd["abcd"[k]]
        glon, glat, u, v = mean_field(reader, window, cv)
        pc = ax.pcolormesh(glon, glat, np.hypot(u, v), vmin=0, vmax=0.4, cmap="viridis", shading="auto")
        step = 16
        L, A = np.meshgrid(glon[::step], glat[::step])
        ax.quiver(L, A, u[::step, ::step], v[::step, ::step], scale=3, width=0.003, color="w")
        coast.plot(ax=ax, color="#d9d4c7", edgecolor="#8c8678", linewidth=0.5)
        for _, g in obs.groupby("deployment"):
            ax.plot(g.lon, g.lat, color="#e8402e", lw=1.4)
        ax.set(xlim=(lon0, lon1), ylim=(lat0, lat1), aspect=aspect)
        ax.set_title(f"({'abcd'[k]}) {title}", loc="left", fontsize=9)
        ax.tick_params(labelsize=7)
    fig.colorbar(pc, ax=[axd[k] for k in "abcd"], shrink=0.8, label="Mean speed (m/s)")

    bx = axd["e"]
    curves = [("HF radar, gaps from CMEMS", metrics, "hfr", COLOURS["hfr"])]
    for label, title, _, mfile, source in FIELDS:
        m = pd.read_csv(mfile)
        curves.append((title, m[m.month == "jul"], source, COLOURS[label]))
    for title, m, source, colour in curves:
        g = m[m.source == source].groupby("windage").lw.mean()
        bx.plot(g.index * 100, g.values, "o-", color=colour, label=title)
    bx.set(xlabel="Windage (% of the 10 m wind)", ylabel="Liu-Weisberg skill", ylim=(0, 1))
    bx.set_title("(e) mean skill over 12 segments", loc="left", fontsize=9)
    bx.legend(fontsize=7.5)
    bx.grid(alpha=0.3)

    cx = axd["f"]
    lon0, lon1, lat0, lat1 = EXTENT
    coast.plot(ax=cx, color="#d9d4c7", edgecolor="#8c8678", linewidth=0.5)
    tracks = {b: g.sort_values("time") for b, g in obs.groupby("buoy")}
    for g in tracks.values():
        cx.plot(g.lon, g.lat, color="0.55", lw=1.0)
    with xr.open_dataset(OUT / "hfr" / "jul_hfr_w0.01.nc") as ds:
        times = pd.to_datetime(ds.time.values)
        lon, lat = ds.lon.values, ds.lat.values
    day = pd.Timedelta(hours=skill.SEGMENT_HOURS)
    for n, s in enumerate(seg.itertuples()):
        colour = DRAWN.get((s.buoy, s.segment))
        if colour is None:
            continue
        g = tracks[s.buoy]
        o = g[(g.time >= s.t0) & (g.time <= s.t0 + day + pd.Timedelta(minutes=15))]
        cx.plot(o.lon, o.lat, color=colour, lw=3.0)
        cx.plot(o.lon.iloc[-1], o.lat.iloc[-1], "o", ms=6, color=colour, mec="k", mew=0.6)
        m = (times >= s.t0) & (times <= s.t0 + day) & np.isfinite(lon[n])
        cx.plot(np.r_[s.lon0, lon[n][m]], np.r_[s.lat0, lat[n][m]], color=colour, lw=1.4, ls=(0, (4, 2)))
        cx.plot(lon[n][m][-1], lat[n][m][-1], "o", ms=6, mfc="white", mec=colour, mew=1.6)
        cx.plot(s.lon0, s.lat0, "o", ms=3.5, color="k")
    cx.set(xlim=(lon0, lon1), ylim=(lat0, lat1), aspect=aspect)
    cx.set_title("(f) segments a day apart in the radar field, windage 1 %", loc="left", fontsize=9)
    cx.tick_params(labelsize=7)
    fig.savefig(FIGURE, dpi=150)
    plt.close(fig)
    return FIGURE


def main() -> int:
    record = pd.read_csv(skill.RECORD, parse_dates=["time"])
    record["deployment"] = record.deployment.fillna("")
    seg = skill.segments(record, "jul")
    reader, cover = build_reader()
    rows = []
    for w in skill.WINDAGES:
        sim = OUT / "hfr" / f"jul_hfr_w{w:.2f}.nc"
        if not sim.exists():
            skill.simulate(reader, seg, w, sim)
        cov = coverage(sim, seg, cover)
        for r in skill.score(sim, seg, record):
            n = int(np.flatnonzero((seg.deployment == r["deployment"]).values
                                   & (seg.segment == r["segment"]).values)[0])
            rows.append(dict(month="jul", source="hfr", windage=w, radar_share=cov[n], **r))
    metrics = pd.DataFrame(rows)
    metrics.to_csv(METRICS, index=False, float_format="%.4f")
    summary = metrics.groupby("windage").agg(lw=("lw", "mean"), sep_24h=("sep_24h_km", "mean"),
                                             sim=("sim_path_km", "sum"), obs=("obs_path_km", "sum"),
                                             radar_share=("radar_share", "mean"))
    summary["path_ratio"] = summary.sim / summary.obs
    print(summary.drop(columns=["sim", "obs"]).round(3).to_string())
    print("coverage of the radar from 3 to 9 July, 14.10 to 14.95 E")
    print(band_coverage().round(2).to_string(index=False))
    one = metrics[np.isclose(metrics.windage, 0.01)]
    cm = pd.read_csv(FIELDS[0][3])
    cm = cm[(cm.month == "jul") & (cm.source == "cmems") & np.isclose(cm.windage, 0.01)]
    both = one.merge(cm, on=["deployment", "segment"], suffixes=("_hfr", "_cmems"))
    print("segments at a windage of 1 per cent, radar against CMEMS")
    print(both[["deployment", "segment", "t0_hfr", "radar_share", "lw_hfr", "lw_cmems",
                "sep_24h_km_hfr", "sep_24h_km_cmems"]].round(2).to_string(index=False))
    print("velocity along the tracks at fixes where the radar is valid (m/s)")
    print(along_track(record).round(3).to_string(index=False))
    print("wrote", figure(metrics, record, seg, cover))
    return 0


if __name__ == "__main__":
    sys.exit(main())
