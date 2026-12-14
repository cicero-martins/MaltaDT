"""Currents of the renewal runs of 2026 against the BLUE buoy and CMEMS.

The buoy records a single current level whose depth is not stated in the
file supplied (docs/blue_buoy_dataset.md), so the model and CMEMS are set
against it at several depths below the surface and the depth of best
agreement is reported together with the statistics.

Two steps.

--extract (on simit) reads the history files of both legs of each renewal
run, takes the station blue_buoy and writes hourly means of the eastward and
northward velocity and of temperature on each sigma layer, with the water
level, the bed level and the sigma fraction of each layer centre read from a
map file, to outputs/blue_currents_2026/<season>_station.nc.

Without --extract, the station series fetched from simit are interpolated to
fixed depths and compared with the hourly means of the buoy and with the
daily CMEMS field at the wet cell nearest the buoy, over the window after the
ten days of spin-up. Statistics are written to
data/processed/blue_currents_2026.csv and the figure to
figures/blue_currents_2026.png.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "blue_currents_2026"
BLUE_CSV = ROOT / "data" / "processed" / "blue_buoy_10min.csv"
BLUE = (14.5388, 35.9294)
DEPTHS = (1.0, 3.0, 5.0, 10.0, 15.0, 20.0, 30.0)

SEASONS = {
    "summer": dict(cases=("v03_3d20s_0615_0915_uv_thd_ren1_2026", "v03_3d20s_0615_0915_uv_thd_ren2_2026"),
                   cmems="cmems_2026-summer", window=("2026-06-25", "2026-09-15")),
    "winter": dict(cases=("v03_3d20s_0101_0301_uv_thd_ren1_2026", "v03_3d20s_0101_0301_uv_thd_ren2_2026"),
                   cmems="cmems_2026-winter", window=("2026-01-11", "2026-03-01")),
    # the run with the level prescribed at the boundary from 15 June, against the summer run over its span
    "summer_wlb": dict(cases=("v03_3d20s_0615_0711_uv_thd_wlb_2026",),
                       cmems="cmems_2026-summer", window=("2026-06-25", "2026-07-11")),
    "summer_to_0711": dict(station="summer", cmems="cmems_2026-summer", window=("2026-06-25", "2026-07-11")),
}
FIGURE = ("summer", "winter")


def extract(hindcast: Path) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for season, spec in SEASONS.items():
        if "station" in spec or (OUT / f"{season}_station.nc").exists():
            continue
        parts = []
        for case in spec["cases"]:
            his = hindcast / case / "output" / f"{case}_0000_his.nc"
            with xr.open_dataset(his) as ds:
                names = [s.strip() for s in ds.station_name.values.astype(str)]
                st = ds.isel(station=names.index("blue_buoy"))
                sub = xr.Dataset(dict(u=st.x_velocity, v=st.y_velocity, t=st.temperature,
                                      wl=st.waterlevel, windx=st.windx, windy=st.windy))
                parts.append(sub.resample(time="1h").mean().load())
                bed = float(st.bedlevel)
        out = xr.concat(parts, dim="time")
        out = out.isel(time=~out.get_index("time").duplicated(keep="last"))
        mapf = sorted((hindcast / spec["cases"][-1] / "output").glob(f"{spec['cases'][-1]}_0000_map.nc"))[0]
        with xr.open_dataset(mapf) as m:
            sigma = m["mesh2d_layer_sigma"].values
        out["sigma"] = ("laydim", sigma)
        out["bed"] = bed
        out.to_netcdf(OUT / f"{season}_station.nc")
        print(season, out.sizes, "bed", bed, "sigma", sigma[[0, -1]])


def model_at_depths(st: xr.Dataset) -> dict[str, pd.DataFrame]:
    """Linear interpolation of each layer variable to fixed depths below the surface."""
    wl, bed = st.wl.values, float(st.bed)
    sigma = st.sigma.values  # -1 at the bed, 0 at the surface
    zc = wl[:, None] + (wl[:, None] - bed) * sigma[None, :]
    out = {}
    for key in ("u", "v", "t"):
        val = st[key].values
        cols = {}
        for d in DEPTHS:
            z = wl - d
            cols[d] = [np.interp(z[i], zc[i], val[i]) for i in range(len(z))]
        out[key] = pd.DataFrame(cols, index=st.time.values)
    return out


def cmems_at_depths(folder: Path) -> dict[str, pd.DataFrame]:
    out = {}
    for key, var in (("u", "uo"), ("v", "vo"), ("t", "thetao")):
        da = xr.open_dataset(next(folder.glob(f"cmems_{var}_*.nc")))[var]
        first = da.isel(time=0, depth=0)
        lo, la = np.meshgrid(da.longitude.values, da.latitude.values)
        dist = np.where(first.notnull().values,
                        (lo - BLUE[0]) ** 2 * np.cos(np.radians(BLUE[1])) ** 2 + (la - BLUE[1]) ** 2, np.inf)
        i, k = np.unravel_index(np.argmin(dist), dist.shape)
        col = da.isel(latitude=i, longitude=k)
        # the shallowest CMEMS level lies at 1.02 m and stands for the depths above it
        col = col.interp(depth=[max(d, float(da.depth[0])) for d in DEPTHS])
        out[key] = col.to_pandas()
        out[key].columns = list(DEPTHS)
    return out


def stats(m: pd.Series, o: pd.Series) -> dict:
    j = pd.concat([m.rename("m"), o.rename("o")], axis=1).dropna()
    if len(j) < 3:
        return dict(n=len(j))
    ma, oa = j.m - j.m.mean(), j.o - j.o.mean()
    return dict(n=len(j), bias=(j.m - j.o).mean(), rmse=np.sqrt(((j.m - j.o) ** 2).mean()),
                rmse_anom=np.sqrt(((ma - oa) ** 2).mean()), r=np.corrcoef(j.m, j.o)[0, 1],
                std_ratio=j.m.std() / j.o.std())


def complex_corr(mu, mv, ou, ov) -> tuple[float, float, int]:
    """Complex correlation of two vector series (Kundu 1976), magnitude and veering in degrees."""
    j = pd.concat([mu.rename("mu"), mv.rename("mv"), ou.rename("ou"), ov.rename("ov")], axis=1).dropna()
    w1 = (j.mu - j.mu.mean()) + 1j * (j.mv - j.mv.mean())
    w2 = (j.ou - j.ou.mean()) + 1j * (j.ov - j.ov.mean())
    c = np.sum(np.conj(w2) * w1) / np.sqrt(np.sum(np.abs(w1) ** 2) * np.sum(np.abs(w2) ** 2))
    return float(np.abs(c)), float(np.degrees(np.angle(c))), len(j)


def analyse() -> int:
    blue = pd.read_csv(BLUE_CSV, parse_dates=["timestamp"], index_col="timestamp")
    obs = pd.DataFrame(dict(u=blue.current_u / 100, v=blue.current_v / 100, t=blue.sea_temperature))
    rows, series = [], {}
    for season, spec in SEASONS.items():
        t0, t1 = (pd.Timestamp(x) for x in spec["window"])
        o = obs[t0:t1].resample("1h").mean()
        od = obs[t0:t1].resample("1D").mean()
        with xr.open_dataset(OUT / f"{spec.get('station', season)}_station.nc") as st:
            mod = model_at_depths(st.load())
        cm = cmems_at_depths(ROOT / "data" / "raw" / spec["cmems"])
        if season in FIGURE:
            series[season] = (o, mod, cm)
        for d in DEPTHS:
            for src, fld, res in (("model", mod, "hourly"), ("model", mod, "daily"), ("CMEMS", cm, "daily")):
                f = {k: fld[k][d][t0:t1] for k in ("u", "v", "t")}
                ref = o if res == "hourly" else od
                if res == "daily":
                    f = {k: s.resample("1D").mean() if src == "model" else s for k, s in f.items()}
                    f = {k: s.set_axis(s.index.normalize()) for k, s in f.items()}
                cc, veer, n = complex_corr(f["u"], f["v"], ref.u, ref.v)
                row = dict(season=season, source=src, resolution=res, depth=d, cc=cc, veer=veer, n=n,
                           mean_speed=float(np.hypot(f["u"], f["v"]).mean()))
                # the temperature sensor of the buoy is out of operation throughout 2026
                for k in ("u", "v"):
                    for s, val in stats(f[k], ref[k]).items():
                        row[f"{k}_{s}"] = val
                rows.append(row)
        rows.append(dict(season=season, source="BLUE", resolution="hourly",
                         mean_speed=float(np.hypot(o.u, o.v).mean()),
                         u_mean=float(o.u.mean()), v_mean=float(o.v.mean())))
    res = pd.DataFrame(rows)
    res.to_csv(ROOT / "data" / "processed" / "blue_currents_2026.csv", index=False)
    pd.set_option("display.width", 220)
    cols = ["season", "source", "resolution", "depth", "n", "cc", "veer", "mean_speed",
            "u_bias", "u_rmse", "u_r", "v_bias", "v_rmse", "v_r", "t_bias", "t_r"]
    print(res[[c for c in cols if c in res]].round(3).to_string(index=False))
    figure(series)
    return 0


def figure(series) -> None:
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(4, 1, figsize=(11, 10), sharex=False)
    for row, (season, (o, mod, cm)) in enumerate(series.items()):
        for col, key, name in ((0, "u", "Eastward"), (1, "v", "Northward")):
            ax = axes[row * 2 + col]
            od = o[key].resample("1D").mean()
            ax.plot(o.index, o[key], color="0.75", lw=0.5, label="BLUE, hourly")
            ax.plot(od.index + pd.Timedelta("12h"), od, color="k", lw=1.4, label="BLUE, daily")
            for d, c in ((1.0, "#257de0"), (20.0, "#f47230")):
                md = mod[key][d][o.index[0]:o.index[-1]].resample("1D").mean()
                ax.plot(md.index + pd.Timedelta("12h"), md, color=c, lw=1.2, label=f"model, {d:.0f} m, daily")
            cd = cm[key][1.0][o.index[0]:o.index[-1]]
            ax.plot(cd.index + pd.Timedelta("12h"), cd, color="#00b894", lw=1.2, ls="--", label="CMEMS, 1 m, daily")
            ax.axhline(0, color="0.6", lw=0.5)
            ax.set_ylabel("m/s")
            ax.set_title(f"{name} current at the BLUE buoy, {season} 2026", fontsize=10, loc="left")
            ax.grid(alpha=0.3)
    axes[0].legend(ncol=5, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, 1.45), frameon=False)
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "blue_currents_2026.png", dpi=150)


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
