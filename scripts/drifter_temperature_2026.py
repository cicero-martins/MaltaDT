"""Temperature of the drifter sensors of 2026 against the model and CMEMS.

The sensors of units 9 and 11 are compared fix by fix over their drifting
parts inside domain B, on 20 and 21 May and from 6 to 8 July, and the sensor
of unit 12, moored 5 km off the north coast at 36.006 N, 14.431 E from 21 July,
over its record. The model temperature is read from the profiles extracted at
the fixes, or as a series at the mooring, by extract_profiles_map.py from the
partitioned maps of the runs, in the top layer (1 per cent of the column) and
interpolated to depths of 1, 2, 5 and 10 m below the surface, since the depth
of the sensor is not established. The CMEMS reference is the hourly mean of
the surface level (about 1 m) of the Mediterranean analysis-forecast product,
interpolated linearly in time and space (download_cmems_hindcast.py
--temperature-hourly).

At the mooring the record of the sensor and the model are averaged to the
hour, and the comparison is given over the hours, over daily means, and for
the mean daily cycle (the departure of each hour from the mean of its day,
averaged by hour of the day in UTC).

    python drifter_temperature_2026.py --profiles <dir>

<dir> holds prof_may_short.nc, prof_jul_short.nc, prof_jul_ren2.nc,
prof_jul_zs.nc, prof_jul_icon2i.nc, prof_jul_wlb.nc, prof_jul_wlb_swan.nc,
prof_jul_ini.nc, prof_jul_wlbini.nc, prof_jul_wlblong.nc and prof_u12_ren2.nc. The z-sigma run is that of 15 June to 11 July, whose profiles
carry the elevation of the layer centres in place of sigma, with the layers
below the bed left empty. The last six July runs repeat the short run with
one element of the forcing, the initial state or the length of the run changed,
and enter the table alone. Output:
data/processed/drifter_temperature_2026.csv,
figures/drifter_temperature_2026.png.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
DRIFTERS = ROOT / "data/processed/drifters_2026.csv"
CMEMS = {"may": ROOT / "data/raw/cmems_2026-05/cmems-sst-1h_2026-05-16_2026-05-23.nc",
         "jul": ROOT / "data/raw/cmems_2026-07/cmems-sst-1h_2026-07-02_2026-07-10.nc",
         "u12": ROOT / "data/raw/cmems_2026-summer/cmems-sst-1h_2026-07-20_2026-11-01.nc"}
OUT = ROOT / "data/processed/drifter_temperature_2026.csv"
FIGURE = ROOT / "figures/drifter_temperature_2026.png"
DEPTHS = (1.0, 2.0, 5.0, 10.0)
RUNS = {"may": {"short run, cold start 17 May": "prof_may_short.nc"},
        "jul": {"short run, cold start 3 July": "prof_jul_short.nc",
                "summer run, from 15 June": "prof_jul_ren2.nc",
                "z-sigma run, from 15 June": "prof_jul_zs.nc",
                "short run, ICON-2I wind and pressure": "prof_jul_icon2i.nc",
                "short run, prescribed level at the boundary": "prof_jul_wlb.nc",
                "short run, prescribed level, coupled with SWAN": "prof_jul_wlb_swan.nc",
                "short run, CMEMS initial state": "prof_jul_ini.nc",
                "short run, prescribed level, CMEMS initial state": "prof_jul_wlbini.nc",
                "prescribed level, from 15 June": "prof_jul_wlblong.nc"}}
# Variants of the short run of July in one element of the forcing
# (drifter_forcing_variants_2026.py), entered in the table and left out of the figure
VARIANTS = ("short run, ICON-2I wind and pressure", "short run, prescribed level at the boundary",
            "short run, prescribed level, coupled with SWAN", "short run, CMEMS initial state",
            "short run, prescribed level, CMEMS initial state", "prescribed level, from 15 June")
U12_RUN = ("summer run, from 15 June", "prof_u12_ren2.nc")


def model_temperature(ds: xr.Dataset) -> dict:
    """Top layer and temperature at DEPTHS below the surface, over the leading dimensions."""
    tem = ds.mesh2d_tem1.values                    # (..., layer), layer 0 at the bed
    if "mesh2d_flowelem_zcc" in ds:                # z-sigma, layers below the bed empty
        zc = ds.mesh2d_s1.values[..., None] - ds.mesh2d_flowelem_zcc.values
    else:
        sigma = ds.layer_sigma.values              # -1 at the bed, 0 at the surface
        h = ds.mesh2d_waterdepth.values[..., None]
        zc = -sigma * h                            # depth of each layer centre below the surface
    out = {"top layer": tem[..., -1]}
    for d in DEPTHS:
        # depth increases from the top layer down, so the layers are reversed for interp
        flat_t, flat_z = tem.reshape(-1, tem.shape[-1]), zc.reshape(-1, zc.shape[-1])
        v = np.array([np.interp(d, z[ok][::-1], t[ok][::-1], left=np.nan, right=np.nan) if ok.sum() > 1
                      else np.nan for z, t in zip(flat_z, flat_t)
                      for ok in [np.isfinite(t) & np.isfinite(z)]])
        out[f"{d:g} m"] = v.reshape(tem.shape[:-1])
    out["depth of the top layer centre"] = zc[..., -1]
    return out


def cmems_at(path: Path, time, lon, lat) -> np.ndarray:
    ds = xr.open_dataset(path).thetao
    if "depth" in ds.dims:
        ds = ds.isel(depth=0)
    sel = dict(time=xr.DataArray(pd.to_datetime(time), dims="p"),
               longitude=xr.DataArray(np.asarray(lon), dims="p"),
               latitude=xr.DataArray(np.asarray(lat), dims="p"))
    return ds.interp(**sel).values


def stats(o, m) -> dict:
    o, m = np.asarray(o, float), np.asarray(m, float)
    ok = np.isfinite(o) & np.isfinite(m)
    if ok.sum() < 3:
        return dict(n=int(ok.sum()))
    d = m[ok] - o[ok]
    return dict(n=int(ok.sum()), bias=d.mean(), rmse=np.sqrt((d ** 2).mean()),
                r=np.corrcoef(o[ok], m[ok])[0, 1], std_o=o[ok].std(), std_m=m[ok].std())


def daily_cycle(s: pd.Series) -> pd.Series:
    anom = s - s.groupby(s.index.floor("D")).transform("mean")
    return anom.groupby(anom.index.hour).mean()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profiles", type=Path, required=True)
    a = ap.parse_args()
    obs = pd.read_csv(DRIFTERS, parse_dates=["time"])
    rows, fixes = [], {}

    # drifting units, fix by fix
    for dep, runs in RUNS.items():
        pts = None
        for label, name in runs.items():
            ds = xr.open_dataset(a.profiles / name)
            t, lon, lat = pd.to_datetime(ds.time.values), ds.lon.values, ds.lat.values
            if pts is None:
                key = pd.DataFrame({"time": t, "lon": lon.round(6), "lat": lat.round(6)})
                o = obs.assign(lon=obs.lon.round(6), lat=obs.lat.round(6))
                pts = key.merge(o[["time", "lon", "lat", "buoy", "sst"]], on=["time", "lon", "lat"], how="left")
                pts["CMEMS, surface level"] = cmems_at(CMEMS[dep], t, lon, lat)
                rows.append(dict(window=dep, source="CMEMS, surface level", level="about 1 m",
                                 **stats(pts.sst, pts["CMEMS, surface level"])))
            mt = model_temperature(ds)
            for lev, v in mt.items():
                if lev.startswith("depth"):
                    pts[f"{label}: {lev}"] = v
                    continue
                pts[f"{label}: {lev}"] = v
                rows.append(dict(window=dep, source=label, level=lev, **stats(pts.sst, v)))
        fixes[dep] = pts
        print(f"{dep}: {len(pts)} fixes, sensor {pts.sst.min():.2f} to {pts.sst.max():.2f} degC")

    # moored unit 12, hourly
    label, name = U12_RUN
    ds = xr.open_dataset(a.profiles / name)
    ds = ds.isel(point=0) if "point" in ds.dims else ds
    tm = pd.to_datetime(ds.time.values)
    mt = model_temperature(ds)
    u = obs[obs.deployment == "12_moored"].set_index("time").sst
    o_h = u.resample("1h").mean()
    lon, lat = float(ds.lon.values.ravel()[0]), float(ds.lat.values.ravel()[0])
    hours = o_h.index
    cm = pd.Series(cmems_at(CMEMS["u12"], hours, np.full(hours.size, lon), np.full(hours.size, lat)), index=hours)
    u12 = pd.DataFrame({"sensor": o_h, "CMEMS, surface level": cm})
    for lev, v in mt.items():
        u12[f"{label}: {lev}"] = pd.Series(v, index=tm).resample("1h").mean().reindex(hours)
    end_model = tm[-1]
    for col in u12.columns[1:]:
        if col.endswith("centre"):
            continue
        for span, sel in (("model period", u12.index <= end_model), ("whole record", slice(None))):
            if span == "whole record" and not col.startswith("CMEMS"):
                continue
            x = u12[sel]
            dd = x.resample("1D").mean()
            src, _, lev = col.partition(": ")
            rows.append(dict(window=f"u12, {span}", source=src, level=lev or "about 1 m", **stats(x.sensor, x[col])))
            rows.append(dict(window=f"u12 daily, {span}", source=src, level=lev or "about 1 m",
                             **stats(dd.sensor, dd[col])))
    cyc = {c: daily_cycle(u12.loc[u12.index <= end_model, c].dropna())
           for c in ["sensor", "CMEMS, surface level", f"{label}: top layer", f"{label}: 2 m"]}
    for c, s in cyc.items():
        print(f"daily cycle {c}: range {s.max() - s.min():.2f} degC, maximum at {s.idxmax()} UTC")
    print(f"unit 12: model to {end_model}, top layer centre at {np.nanmedian(mt['depth of the top layer centre']):.2f} m, "
          f"water depth {float(np.nanmedian(ds.mesh2d_waterdepth.values)):.1f} m")

    tab = pd.DataFrame(rows)
    tab.to_csv(OUT, index=False, float_format="%.3f")
    with pd.option_context("display.width", 200, "display.max_rows", 200):
        print(tab.round(2).to_string(index=False))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    col = {"sensor": "k", "CMEMS, surface level": "#eb6834", "top layer": "#2a78d6", "2 m": "#7b4fc4",
           "summer": "#2a78d6", "short": "#27ae60", "z-sigma": "#c0392b"}
    fig = plt.figure(figsize=(14, 10), layout="constrained")
    gs = fig.add_gridspec(3, 3)
    ax = fig.add_subplot(gs[0, :])
    dd = u12.resample("1D").mean()
    ax.plot(u12.index, u12.sensor, color="0.75", lw=0.5)
    ax.plot(dd.index, dd.sensor, color="k", lw=1.8, label="unit 12 sensor, daily mean (hourly in grey)")
    ax.plot(dd.index, dd["CMEMS, surface level"], color=col["CMEMS, surface level"], lw=1.4, label="CMEMS, surface level")
    ax.plot(dd.index, dd[f"{label}: top layer"], color=col["top layer"], lw=1.4, label=f"model, {label}, top layer")
    ax.plot(dd.index, dd[f"{label}: 5 m"], color=col["top layer"], lw=1.0, ls="--", label="model, 5 m")
    ax.set_ylabel("temperature (°C)"); ax.grid(alpha=0.3); ax.legend(fontsize=8, ncol=2)
    ax.set_title("(a) Unit 12, moored at 36.006 N, 14.431 E", loc="left", fontsize=10)
    for k, (dep, title) in enumerate((("may", "(b) Units 9 and 11, 20 and 21 May"),
                                      ("jul", "(c) Units 9 and 11, 6 to 8 July"))):
        ax = fig.add_subplot(gs[1 + k, :2])
        p = fixes[dep].sort_values("time")
        for b, mk in ((9, "o"), (11, "s")):
            q = p[p.buoy == b]
            ax.plot(q.time, q.sst, mk, ms=3, color="k", label=f"unit {b} sensor")
        ax.plot(p.time, p["CMEMS, surface level"], ".", ms=3, color=col["CMEMS, surface level"], label="CMEMS")
        for lab in (r for r in RUNS[dep] if r not in VARIANTS):
            c = col["summer"] if lab.startswith("summer") else col["z-sigma"] if lab.startswith("z-sigma") else col["short"]
            ax.plot(p.time, p[f"{lab}: top layer"], ".", ms=3, color=c, label=f"model, {lab}, top layer")
        ax.set_ylabel("temperature (°C)"); ax.grid(alpha=0.3); ax.legend(fontsize=7, ncol=2)
        ax.set_title(title, loc="left", fontsize=10)
    ax = fig.add_subplot(gs[1:, 2])
    names = {"sensor": "unit 12 sensor", "CMEMS, surface level": "CMEMS", f"{label}: top layer": "model, top layer",
             f"{label}: 2 m": "model, 2 m"}
    colours = {"sensor": "k", "CMEMS, surface level": col["CMEMS, surface level"],
               f"{label}: top layer": col["top layer"], f"{label}: 2 m": col["2 m"]}
    for c, s in cyc.items():
        ax.plot(s.index, s.values, color=colours[c], lw=1.6, label=names[c])
    ax.axhline(0, color="0.6", lw=0.6); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    ax.set_xlabel("hour of the day (UTC)"); ax.set_ylabel("departure from the daily mean (°C)")
    ax.set_title("(d) Mean daily cycle at unit 12, model period", loc="left", fontsize=10)
    FIGURE.parent.mkdir(exist_ok=True)
    fig.savefig(FIGURE, dpi=120)
    print("written", FIGURE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
