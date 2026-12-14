"""Mean current of the summer renewal run of 2026 against CMEMS over domain B, by period.

At the BLUE buoy the summer run carries a north-westward mean flow from 21 July
to 17 August against the south-eastward flow of the buoy (blue_currents_2026.py).
The maps here show whether that departure is local or extends over the domain.

--extract (on simit) averages the top-layer and depth-mean velocity and the
top-layer temperature of each face over each period, reading the map files of
all partitions of the run, and writes outputs/summer_drift_2026/model_means.nc.

Without --extract, the CMEMS field at its shallowest level and its depth mean
are averaged over the same periods, the model is interpolated onto the CMEMS
grid, and the figure figures/summer_drift_map_2026.png shows both fields, their
difference and the mean surface current of the CALYPSO HF radar for each
period, the radar at the points valid in half of the hours or more, with
domain means printed.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "summer_drift_2026"
CASE = "v03_3d20s_0615_0915_uv_thd_ren2_2026"
CMEMS = ROOT / "data" / "raw" / "cmems_2026-summer"
BLUE = (14.5388, 35.9294)
PERIODS = {"early": ("2026-06-25", "2026-07-21"), "middle": ("2026-07-21", "2026-08-18"),
           "late": ("2026-08-18", "2026-09-15")}
LABELS = {"early": "25 June to 20 July", "middle": "21 July to 17 August", "late": "18 August to 14 September"}
EXTENT = (14.03, 15.01, 35.69, 36.31)
HFR = ROOT / "data" / "raw" / "hfr_calypso" / "calypso_total_sum26.nc"


def extract(hindcast: Path) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted((hindcast / CASE / "output").glob(f"{CASE}_[0-9][0-9][0-9][0-9]_map.nc"))
    parts = []
    for part, f in enumerate(files):
        with xr.open_dataset(f) as m:
            own = (m["mesh2d_flowelem_domain"].values == part) if "mesh2d_flowelem_domain" in m else \
                np.ones(m.sizes["mesh2d_nFaces"], bool)
            dsig = np.diff(m["mesh2d_interface_sigma"].values)
            times = pd.DatetimeIndex(m.time.values)
            rec = dict(x=m["mesh2d_face_x"].values[own], y=m["mesh2d_face_y"].values[own])
            for name, (t0, t1) in PERIODS.items():
                idx = np.where((times >= t0) & (times < t1))[0]
                acc = {k: np.zeros(own.sum()) for k in ("u_top", "v_top", "u_dav", "v_dav", "t_top")}
                for i in idx:
                    u = m["mesh2d_ucx"][i].values[own]
                    v = m["mesh2d_ucy"][i].values[own]
                    t = m["mesh2d_tem1"][i, :, -1].values[own]
                    acc["u_top"] += u[:, -1]
                    acc["v_top"] += v[:, -1]
                    acc["u_dav"] += (u * dsig).sum(axis=1)
                    acc["v_dav"] += (v * dsig).sum(axis=1)
                    acc["t_top"] += t
                for k, a in acc.items():
                    rec[f"{k}_{name}"] = a / len(idx)
            parts.append(pd.DataFrame(rec))
            print(f.name, own.sum(), flush=True)
    df = pd.concat(parts, ignore_index=True)
    df.to_xarray().rename(index="face").to_netcdf(OUT / "model_means.nc")


def cmems_means() -> dict:
    ds = {k: xr.open_dataset(next(CMEMS.glob(f"cmems_{k}_*.nc")))[k] for k in ("uo", "vo", "thetao")}
    out = {}
    dz = np.gradient(ds["uo"].depth.values)
    for name, (t0, t1) in PERIODS.items():
        sel = {k: da.sel(time=slice(t0, pd.Timestamp(t1) - pd.Timedelta("1s"))).mean("time") for k, da in ds.items()}
        w = xr.DataArray(dz, dims="depth", coords={"depth": ds["uo"].depth}).where(sel["uo"].notnull())
        out[name] = dict(u_top=sel["uo"].isel(depth=0), v_top=sel["vo"].isel(depth=0),
                         t_top=sel["thetao"].isel(depth=0),
                         u_dav=(sel["uo"] * w).sum("depth") / w.sum("depth"),
                         v_dav=(sel["vo"] * w).sum("depth") / w.sum("depth"))
    return out


def radar_means() -> dict:
    """Mean of the totals of quality flag 1 over each period, where valid in half of the hours or more."""
    ds = xr.open_dataset(HFR).squeeze("depth", drop=True)
    good = ds.QCflag == 1
    out = {}
    for name, (t0, t1) in PERIODS.items():
        win = slice(t0, pd.Timestamp(t1) - pd.Timedelta("1s"))
        g = good.sel(time=win)
        keep = g.mean("time") >= 0.5
        out[name] = dict(u=ds.EWCT.sel(time=win).where(g).mean("time").where(keep),
                         v=ds.NSCT.sel(time=win).where(g).mean("time").where(keep))
    return out


def to_grid(df: pd.DataFrame, col: str, ref: xr.DataArray) -> xr.DataArray:
    """Mean of the model faces inside each CMEMS cell."""
    lon, lat = ref.longitude.values, ref.latitude.values
    dlon, dlat = np.diff(lon).mean(), np.diff(lat).mean()
    i = np.round((df.y.values - lat[0]) / dlat).astype(int)
    k = np.round((df.x.values - lon[0]) / dlon).astype(int)
    ok = (i >= 0) & (i < len(lat)) & (k >= 0) & (k < len(lon))
    s = np.zeros(ref.shape)
    n = np.zeros(ref.shape)
    np.add.at(s, (i[ok], k[ok]), df[col].values[ok])
    np.add.at(n, (i[ok], k[ok]), 1)
    return xr.DataArray(np.where(n > 0, s / np.maximum(n, 1), np.nan), coords=ref.coords, dims=ref.dims)


def analyse() -> int:
    import geopandas as gpd
    import matplotlib.pyplot as plt
    coast = gpd.read_file(ROOT / "data" / "processed" / "malta_coastline_wgs84.gpkg")
    df = xr.open_dataset(OUT / "model_means.nc").to_dataframe()
    cm = cmems_means()
    hf = radar_means()
    fig, axes = plt.subplots(3, 4, figsize=(17, 9.6), sharex=True, sharey=True)
    rows = []
    for r, name in enumerate(PERIODS):
        c = cm[name]
        g = {k: to_grid(df, f"{k}_{name}", c["u_top"]) for k in ("u_top", "v_top", "u_dav", "v_dav", "t_top")}
        box = (g["u_top"].longitude >= EXTENT[0]) & (g["u_top"].longitude <= EXTENT[1]) & \
              (g["u_top"].latitude >= EXTENT[2]) & (g["u_top"].latitude <= EXTENT[3])
        both = g["u_top"].notnull() & c["u_top"].notnull() & box
        row = dict(period=LABELS[name])
        for k in ("u_top", "v_top", "u_dav", "v_dav", "t_top"):
            row[f"model_{k}"] = float(g[k].where(both).mean())
            row[f"cmems_{k}"] = float(c[k].where(both).mean())
        dv = (g["v_top"] - c["v_top"]).where(both)
        row["share_v_top_diff_above_0.05"] = float((dv > 0.05).sum() / both.sum())
        # the three surface fields over the cells that the radar covers in the period
        hu = hf[name]["u"].interp(longitude=c["u_top"].longitude, latitude=c["u_top"].latitude)
        hv = hf[name]["v"].interp(longitude=c["u_top"].longitude, latitude=c["u_top"].latitude)
        cov = both & hu.notnull()
        row["radar_cells"] = int(cov.sum())
        for lab, uu, vv in (("model", g["u_top"], g["v_top"]), ("cmems", c["u_top"], c["v_top"]),
                            ("radar", hu, hv)):
            row[f"{lab}_u_radar_area"] = float(uu.where(cov).mean())
            row[f"{lab}_v_radar_area"] = float(vv.where(cov).mean())
        rows.append(row)
        for col, (title, uu, vv) in enumerate((("model, top layer", g["u_top"], g["v_top"]),
                                               ("CMEMS, 1 m", c["u_top"], c["v_top"]),
                                               ("model minus CMEMS", g["u_top"] - c["u_top"],
                                                g["v_top"] - c["v_top"]),
                                               ("HF radar, surface", hf[name]["u"], hf[name]["v"]))):
            ax = axes[r, col]
            if col < 3:
                uu, vv = uu.where(box), vv.where(box)
            sp = np.hypot(uu, vv)
            pcm = ax.pcolormesh(uu.longitude, uu.latitude, sp, vmin=0, vmax=0.3, cmap="Blues", shading="auto")
            q = 2
            ax.quiver(uu.longitude[::q], uu.latitude[::q], uu.values[::q, ::q], vv.values[::q, ::q],
                      scale=3, width=0.003, color="k")
            coast.plot(ax=ax, color="0.8", edgecolor="0.4", lw=0.4)
            ax.plot(*BLUE, marker="*", color="#f47230", ms=11, mec="k", mew=0.5)
            ax.set_xlim(EXTENT[:2])
            ax.set_ylim(EXTENT[2:])
            ax.set_aspect(1 / np.cos(np.radians(36)))
            ax.set_title(f"{title}\n{LABELS[name]}", fontsize=9, loc="left")
    fig.colorbar(pcm, ax=axes, shrink=0.5, label="speed (m/s)")
    fig.supxlabel("Longitude (°E)")
    fig.supylabel("Latitude (°N)")
    fig.savefig(ROOT / "figures" / "summer_drift_map_2026.png", dpi=150, bbox_inches="tight")
    res = pd.DataFrame(rows)
    res.to_csv(ROOT / "data" / "processed" / "summer_drift_map_2026.csv", index=False)
    pd.set_option("display.width", 250)
    print(res.round(3).T.to_string())
    return 0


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
