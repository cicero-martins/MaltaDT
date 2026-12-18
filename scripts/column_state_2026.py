"""Stratification and depth-mean current of the summer runs of 2026 against CMEMS.

The summer run (Riemann boundary, stretched sigma layers) cools its top layer
by 4 to 6 degC within three weeks and carries a southward current along the
July drifter tracks of -0.17 m/s, while the same run with the horizontal
momentum filter and the anti-creep correction keeps the top layer within 1 to
2 degC of CMEMS and carries -0.06 m/s. A column mixed by a spurious transport
of heat no longer balances the slope of the level by a baroclinic pressure
gradient, so that the geostrophic current of the surface reaches the whole
column. The run with the level prescribed at the boundary from 15 June, on the
same layers, carries a slope of the level 1.26 times that of CMEMS and enters
as a third case. The diagnostic tests that reading by comparing, day by day over 1 to
10 July, the temperature at fixed depths and the depth-mean current of each
run with the daily means of the CMEMS analysis-forecast product.

--extract (on simit) reads the partitioned maps of each run every three hours
and writes outputs/column_state_2026/<label>.nc with the daily mean of the
depth-mean velocity, of the level and of the temperature at fixed depths below
the surface on every face.

Without --extract the model faces are averaged inside each CMEMS cell of
1/24 degree over water deeper than 50 m, the cells are grouped by depth (plateau
of 50 to 200 m, slope and basin beyond 200 m) and over the shelf east of Malta
crossed by the July drifters, and the table goes to
data/processed/column_state_2026.csv with the figure
figures/column_state_2026_jul.png.

    python column_state_2026.py --extract --hindcast <dir>    # on simit
    python column_state_2026.py
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "column_state_2026"
CMEMS = ROOT / "data" / "raw" / "cmems_2026-summer"
DAYS = pd.date_range("2026-07-01", "2026-07-10", freq="1D")
DEPTHS = np.array([0.0, 10.0, 20.0, 30.0, 50.0, 75.0, 100.0])   # m below the surface; 0 is the top layer
RUNS = {"summer": "v03_3d20s_0615_0915_uv_thd_ren2_2026",
        "filter": "v03_3d20s_0615_0711_uv_thd_f1ac_2026",
        "wlb": "v03_3d20s_0615_0711_uv_thd_wlb_2026",
        "wlb_filter": "v03_3d20s_0615_0711_uv_thd_wlb_f1ac_2026"}
TITLES = {"CMEMS": "CMEMS", "summer": "summer run",
          "filter": "summer run, momentum filter and anti-creep",
          "wlb": "prescribed level, from 15 June",
          "wlb_filter": "prescribed level, momentum filter and anti-creep"}
COLOURS = {"CMEMS": "0.25", "summer": "#257de0", "filter": "#f47230", "wlb": "#1a9e77", "wlb_filter": "#8e44ad"}
EAST_SHELF = (14.55, 15.00, 35.75, 36.10)      # lon0, lon1, lat0, lat1, crossed by the July drifters


def extract(hindcast: Path, labels: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for label in labels:
        case = RUNS[label]
        files = sorted((hindcast / case / "output").glob(f"{case}_[0-9][0-9][0-9][0-9]_map.nc"))
        parts = []
        for part, f in enumerate(files):
            with xr.open_dataset(f) as m:
                own = m["mesh2d_flowelem_domain"].values == part
                times = pd.DatetimeIndex(m.time.values)
                sig = m["mesh2d_interface_sigma"].values             # -1 at the bed, 0 at the surface
                dsig = np.diff(sig)
                mid = 0.5 * (sig[1:] + sig[:-1])
                nf = int(own.sum())
                u = np.full((len(DAYS), nf), np.nan)
                v = np.full((len(DAYS), nf), np.nan)
                s1 = np.full((len(DAYS), nf), np.nan)
                h = np.full((len(DAYS), nf), np.nan)
                temp = np.full((len(DAYS), len(DEPTHS), nf), np.nan)
                for i, d in enumerate(DAYS):
                    k = np.where((times >= d) & (times < d + pd.Timedelta("1D"))
                                 & (times.hour % 3 == 0) & (times.minute == 0))[0]
                    if len(k) == 0:
                        continue
                    sub = m.isel(time=k)
                    hh = sub["mesh2d_waterdepth"].values[:, own]                       # (t, face)
                    uu = sub["mesh2d_ucx"].transpose("time", "mesh2d_nFaces", ...).values[:, own]
                    vv = sub["mesh2d_ucy"].transpose("time", "mesh2d_nFaces", ...).values[:, own]
                    tt = sub["mesh2d_tem1"].transpose("time", "mesh2d_nFaces", ...).values[:, own]
                    u[i] = np.nanmean(np.nansum(uu * dsig, axis=2), axis=0)
                    v[i] = np.nanmean(np.nansum(vv * dsig, axis=2), axis=0)
                    s1[i] = sub["mesh2d_s1"].values[:, own].mean(axis=0)
                    h[i] = hh.mean(axis=0)
                    # depth below the surface of the layer centres, (t, face, layer), increasing upward in sigma
                    centre = -hh[:, :, None] * mid[None, None, :]
                    tm = tt.mean(axis=0)
                    cm = centre.mean(axis=0)
                    temp[i, 0] = tm[:, -1]
                    for j, z in enumerate(DEPTHS[1:], start=1):
                        # centres decrease from the bed (layer 0) to the surface (last layer)
                        for f_ in range(nf):
                            c = cm[f_, ::-1]
                            if z <= c[-1]:
                                temp[i, j, f_] = np.interp(z, c, tm[f_, ::-1])
                parts.append(dict(x=m["mesh2d_face_x"].values[own], y=m["mesh2d_face_y"].values[own],
                                  ba=m["mesh2d_flowelem_ba"].values[own], u=u, v=v, s1=s1, h=h, temp=temp))
            print(label, f.name, flush=True)
        cat = {k: np.concatenate([p[k] for p in parts], axis=-1) for k in parts[0]}
        ds = xr.Dataset(dict(u=(("day", "face"), cat["u"]), v=(("day", "face"), cat["v"]),
                             s1=(("day", "face"), cat["s1"]), h=(("day", "face"), cat["h"]),
                             temp=(("day", "depth", "face"), cat["temp"]),
                             x=("face", cat["x"]), y=("face", cat["y"]), ba=("face", cat["ba"])),
                        coords=dict(day=DAYS, depth=DEPTHS))
        ds.to_netcdf(OUT / f"{label}.nc")
        print("wrote", OUT / f"{label}.nc", flush=True)


def cmems_fields() -> xr.Dataset:
    """Daily CMEMS depth-mean velocity and temperature at DEPTHS on its own grid."""
    sel = dict(time=slice(DAYS[0], DAYS[-1]))
    uo = xr.open_dataset(next(CMEMS.glob("cmems_uo_*.nc"))).uo.sel(**sel)
    vo = xr.open_dataset(next(CMEMS.glob("cmems_vo_*.nc"))).vo.sel(**sel)
    th = xr.open_dataset(next(CMEMS.glob("cmems_thetao_*.nc"))).thetao.sel(**sel)
    z = uo.depth.values
    bounds = np.r_[0.0, 0.5 * (z[1:] + z[:-1]), z[-1]]
    dz = xr.DataArray(np.diff(bounds), dims="depth", coords=dict(depth=z))
    wet = uo.notnull()
    thick = (dz * wet).sum("depth")
    u = (uo.fillna(0) * dz).sum("depth") / thick
    v = (vo.fillna(0) * dz).sum("depth") / thick
    bottom = (dz * wet.isel(time=0)).sum("depth")
    t = th.interp(depth=np.where(DEPTHS == 0, z[0], DEPTHS)).assign_coords(depth=DEPTHS)
    return xr.Dataset(dict(u=u, v=v, temp=t, bottom=bottom))


def to_cells(run: xr.Dataset, cm: xr.Dataset) -> dict[str, np.ndarray]:
    """Area-weighted mean of the faces inside each CMEMS cell, (day, lat, lon) and (day, depth, lat, lon)."""
    lon, lat = cm.longitude.values, cm.latitude.values
    dlon, dlat = np.diff(lon).mean(), np.diff(lat).mean()
    ix = np.floor((run.x.values - lon[0]) / dlon + 0.5).astype(int)
    iy = np.floor((run.y.values - lat[0]) / dlat + 0.5).astype(int)
    ok = (ix >= 0) & (ix < lon.size) & (iy >= 0) & (iy < lat.size)
    cell = np.where(ok, iy * lon.size + ix, -1)
    w = run.ba.values
    n = lat.size * lon.size

    def avg(a: np.ndarray) -> np.ndarray:            # a (..., face)
        lead = a.shape[:-1]
        a2 = a.reshape(-1, a.shape[-1])
        out = np.full((a2.shape[0], n), np.nan)
        for r in range(a2.shape[0]):
            good = ok & np.isfinite(a2[r])
            s = np.bincount(cell[good], weights=w[good] * a2[r, good], minlength=n)
            c = np.bincount(cell[good], weights=w[good], minlength=n)
            with np.errstate(invalid="ignore", divide="ignore"):
                out[r] = np.where(c > 0, s / c, np.nan)
        return out.reshape(*lead, lat.size, lon.size)

    cover = np.bincount(cell[ok], weights=w[ok], minlength=n).reshape(lat.size, lon.size)
    area = (dlat * 111_320.0) * (dlon * 111_320.0 * np.cos(np.radians(lat)))[:, None]
    return dict(u=avg(run.u.values), v=avg(run.v.values), temp=avg(run.temp.values), cover=cover / area)


def analyse() -> int:
    import matplotlib.pyplot as plt

    cm = cmems_fields()
    lon2, lat2 = np.meshgrid(cm.longitude.values, cm.latitude.values)
    bottom = cm.bottom.values
    runs = {k: to_cells(xr.open_dataset(OUT / f"{k}.nc"), cm) for k in RUNS if (OUT / f"{k}.nc").exists()}
    # cells fully covered by model water in both runs and deeper than 50 m in CMEMS
    full = np.all([r["cover"] > 0.9 for r in runs.values()], axis=0) & (bottom > 50)
    groups = {"plateau 50-200 m": full & (bottom <= 200), "beyond 200 m": full & (bottom > 200),
              "shelf east of Malta": full & (lon2 >= EAST_SHELF[0]) & (lon2 <= EAST_SHELF[1])
              & (lat2 >= EAST_SHELF[2]) & (lat2 <= EAST_SHELF[3])}
    fields = {"CMEMS": dict(u=cm.u.values, v=cm.v.values, temp=cm.temp.values)} | runs
    rows = []
    for g, mask in groups.items():
        deep = mask & (bottom > 110)
        for src, f in fields.items():
            for i, d in enumerate(DAYS):
                u, v = f["u"][i][mask], f["v"][i][mask]
                t = f["temp"][i]
                row = dict(group=g, source=src, day=d, cells=int(mask.sum()),
                           speed=np.nanmean(np.hypot(u, v)), u=np.nanmean(u), v=np.nanmean(v))
                for j, z in enumerate(DEPTHS):
                    row[f"t{z:.0f}"] = np.nanmean(t[j][deep])
                row["dt_0_50"] = row["t0"] - row["t50"]
                if src != "CMEMS":
                    du = u - cm.u.values[i][mask]
                    dv = v - cm.v.values[i][mask]
                    row["vector_rms"] = np.sqrt(np.nanmean(du ** 2 + dv ** 2))
                rows.append(row)
    table = pd.DataFrame(rows)
    out = ROOT / "data" / "processed" / "column_state_2026.csv"
    table.to_csv(out, index=False, float_format="%.4f")
    pd.set_option("display.width", 220)
    summ = table.groupby(["group", "source"])[["speed", "u", "v", "vector_rms", "t0", "t20", "t50", "t100",
                                               "dt_0_50"]].mean()
    print(summ.round(3).to_string())

    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.2), layout="constrained")
    g = "shelf east of Malta"
    for src in fields:
        if src not in COLOURS:
            continue
        s = table[(table.group == g) & (table.source == src)]
        axs[0].plot(s.day, s.v, color=COLOURS[src], marker="o", ms=3, label=TITLES[src])
        axs[1].plot(s.day, s.dt_0_50, color=COLOURS[src], marker="o", ms=3)
        prof = s[[f"t{z:.0f}" for z in DEPTHS]].loc[s.day.dt.day >= 6].mean()
        axs[2].plot(prof.values, DEPTHS, color=COLOURS[src], marker="o", ms=3)
    axs[0].set_title(f"(a) depth-mean meridional current, {g} (m/s)", loc="left", fontsize=9)
    axs[1].set_title("(b) temperature at the top minus at 50 m (°C)", loc="left", fontsize=9)
    axs[2].set_title("(c) temperature, 6 to 10 July (°C)", loc="left", fontsize=9)
    axs[2].invert_yaxis()
    axs[2].set_ylabel("depth below the surface (m)")
    axs[0].legend(fontsize=7.5, frameon=False)
    for ax in axs:
        ax.grid(alpha=0.3)
        ax.tick_params(labelsize=7.5)
    for ax in axs[:2]:
        ax.tick_params(axis="x", rotation=30)
    fig.savefig(ROOT / "figures" / "column_state_2026_jul.png", dpi=150)
    print("wrote", out)
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--extract", action="store_true")
    p.add_argument("--hindcast", type=Path, default=ROOT / "model" / "hindcast")
    p.add_argument("--runs", nargs="+", choices=tuple(RUNS), default=list(RUNS),
                   help="runs to extract, by default all")
    a = p.parse_args(argv)
    if a.extract:
        extract(a.hindcast, a.runs)
        return 0
    return analyse()


if __name__ == "__main__":
    raise SystemExit(main())
