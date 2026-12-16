"""Origin of the cooling of the top layer in the summer run of 2026.

The summer run (Riemann boundary, stretched sigma layers) cools its top layer
by 4 to 6 degC against CMEMS within three weeks, while the run with the level
prescribed at the boundary on the same layers and the run with the Riemann
boundary on z-sigma layers do not (docs/drifters_2026_dataset.md, Section 6).
Two diagnostics separate the candidate causes.

1. Heat content. The volume-weighted mean temperature over domain B, over the
   whole column and split at 30 m below the surface. If the summer run holds
   the same heat as the other two and only its upper water is colder, the
   cooling is a redistribution within the column. If it holds less, heat
   leaves the domain laterally or through the surface.
2. Origin in space. The top-layer temperature of each face at 00 UTC on each
   day, so that the difference between the summer run and the run with the
   prescribed level can be mapped as it forms, over the whole domain (mixing),
   along the coast (upwelling) or over the slope (error of the sigma pressure
   gradient).

--extract (on simit) reads the partitioned maps at 00 UTC from 15 June to
11 July and writes outputs/cooling_origin_2026/<label>.nc. The layer
thickness is the water depth times the sigma step on sigma layers, and the
difference of the interface levels mesh2d_flowelem_zw on z-sigma layers.

Without --extract the series and the maps are drawn,
figures/cooling_origin_heat_2026.png and figures/cooling_origin_map_2026.png,
and the table goes to data/processed/cooling_origin_2026.csv.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "cooling_origin_2026"
SPLIT = 30.0                       # m below the surface
DAYS = pd.date_range("2026-06-15", "2026-07-11", freq="1D")
# label: cases in time order, a later case taking over from its first map
RUNS = {
    "summer": ("v03_3d20s_0615_0915_uv_thd_ren1_2026", "v03_3d20s_0615_0915_uv_thd_ren2_2026"),
    "wlb": ("v03_3d20s_0615_0711_uv_thd_wlb_2026",),
    "zsigma": ("v03_3d20z_0615_0711_uv_thd_tsens_bs_2026",),
}
TITLES = {"summer": "Riemann boundary, stretched σ (summer run)", "wlb": "prescribed level, stretched σ",
          "zsigma": "Riemann boundary, z-σ"}
COLOURS = {"summer": "#257de0", "wlb": "#f47230", "zsigma": "#7a5195"}


def layer_geometry(m: xr.Dataset, k: int, own: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Thickness and depth below the surface of the centre of each layer, (face, layer)."""
    s1 = m["mesh2d_s1"].isel(time=k).values[own]
    if "mesh2d_flowelem_zw" in m:
        zw = m["mesh2d_flowelem_zw"].isel(time=k).transpose("mesh2d_nFaces", ...).values[own]
        dz = np.nan_to_num(np.diff(zw, axis=1), nan=0.0)
        centre = s1[:, None] - 0.5 * (zw[:, 1:] + zw[:, :-1])
    else:
        h = m["mesh2d_waterdepth"].isel(time=k).values[own]
        sig = m["mesh2d_interface_sigma"].values          # -1 at the bed, 0 at the surface
        dz = h[:, None] * np.diff(sig)[None, :]
        centre = -h[:, None] * 0.5 * (sig[1:] + sig[:-1])[None, :]
    return dz, centre


def extract(hindcast: Path) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for label, cases in RUNS.items():
        # day -> (case, file list) of the case whose maps hold that day, the later case taking over
        rows = {k: np.full(len(DAYS), np.nan) for k in ("t_all", "t_upper", "t_lower", "vol_all", "vol_upper")}
        tops, xs, ys = None, None, None
        sums = {k: np.zeros(len(DAYS)) for k in ("tv", "v", "tvu", "vu", "tvl", "vl")}
        for ci, case in enumerate(cases):
            files = sorted((hindcast / case / "output").glob(f"{case}_[0-9][0-9][0-9][0-9]_map.nc"))
            later = cases[ci + 1] if ci + 1 < len(cases) else None
            if later:
                with xr.open_dataset(hindcast / later / "output" / f"{later}_0000_map.nc") as m:
                    takeover = pd.Timestamp(m.time.values[0])
            else:
                takeover = DAYS[-1] + pd.Timedelta("1D")
            face_x, face_y, face_top = [], [], []
            for part, f in enumerate(files):
                with xr.open_dataset(f) as m:
                    own = m["mesh2d_flowelem_domain"].values == part
                    ba = m["mesh2d_flowelem_ba"].values[own]
                    times = pd.DatetimeIndex(m.time.values)
                    top = np.full((len(DAYS), own.sum()), np.nan)
                    for i, d in enumerate(DAYS):
                        if d >= takeover or d < times[0] or d > times[-1]:
                            continue
                        k = int(np.argmin(np.abs(times - d)))
                        t = m["mesh2d_tem1"].isel(time=k).transpose("mesh2d_nFaces", ...).values[own]
                        dz, centre = layer_geometry(m, k, own)
                        vol = dz * ba[:, None]
                        ok = np.isfinite(t) & (vol > 0)
                        up = ok & (centre <= SPLIT)
                        lo = ok & (centre > SPLIT)
                        tt = np.where(ok, t, 0.0)
                        sums["tv"][i] += (tt * vol)[ok].sum(); sums["v"][i] += vol[ok].sum()
                        sums["tvu"][i] += (tt * vol)[up].sum(); sums["vu"][i] += vol[up].sum()
                        sums["tvl"][i] += (tt * vol)[lo].sum(); sums["vl"][i] += vol[lo].sum()
                        # top layer: the last finite layer of each face
                        fin = np.isfinite(t)
                        idx = fin.shape[1] - 1 - np.argmax(fin[:, ::-1], axis=1)
                        top[i] = np.where(fin.any(axis=1), t[np.arange(len(t)), idx], np.nan)
                    face_x.append(m["mesh2d_face_x"].values[own])
                    face_y.append(m["mesh2d_face_y"].values[own])
                    face_top.append(top)
                print(label, case, f.name, flush=True)
            top_all = np.concatenate(face_top, axis=1)
            if tops is None:
                tops, xs, ys = top_all, np.concatenate(face_x), np.concatenate(face_y)
            else:
                # the restart keeps the partitioning, so the faces come in the same order
                tops = np.where(np.isfinite(tops), tops, top_all)
        with np.errstate(invalid="ignore", divide="ignore"):
            rows["t_all"] = sums["tv"] / sums["v"]
            rows["t_upper"] = sums["tvu"] / sums["vu"]
            rows["t_lower"] = sums["tvl"] / sums["vl"]
        rows["vol_all"], rows["vol_upper"] = sums["v"], sums["vu"]
        ds = xr.Dataset({k: ("day", np.where(sums["v"] > 0, v, np.nan)) for k, v in rows.items()} |
                        dict(t_top=(("day", "face"), tops), x=("face", xs), y=("face", ys)),
                        coords=dict(day=DAYS))
        ds.to_netcdf(OUT / f"{label}.nc")
        print("wrote", OUT / f"{label}.nc", flush=True)


def analyse() -> int:
    import matplotlib.pyplot as plt
    import geopandas as gpd

    runs = {k: xr.open_dataset(OUT / f"{k}.nc") for k in RUNS}
    table = pd.DataFrame({f"{k}_{v}": runs[k][v].to_series() for k in RUNS
                          for v in ("t_all", "t_upper", "t_lower")})
    table.to_csv(ROOT / "data" / "processed" / "cooling_origin_2026.csv", float_format="%.3f")
    pd.set_option("display.width", 200)
    print(table.iloc[::3].round(2).to_string())

    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.0), layout="constrained")
    for ax, var, title in zip(axs, ("t_upper", "t_lower", "t_all"),
                              (f"(a) upper {SPLIT:.0f} m", f"(b) below {SPLIT:.0f} m", "(c) whole column")):
        for k in RUNS:
            s = runs[k][var].to_series().dropna()
            ax.plot(s.index, s.values, color=COLOURS[k], lw=1.6, marker="o", ms=2.5, label=TITLES[k])
        ax.set_title(f"{title}, volume mean over domain B (°C)", loc="left", fontsize=9)
        ax.grid(alpha=0.3)
        ax.tick_params(labelsize=7.5)
        ax.axvline(pd.Timestamp("2026-06-25"), color="0.5", lw=0.8, ls=":")
    axs[0].legend(fontsize=7.5, frameon=False, loc="lower left")
    fig.autofmt_xdate()
    fig.savefig(ROOT / "figures" / "cooling_origin_heat_2026.png", dpi=150)
    plt.close(fig)

    coast = gpd.read_file(ROOT / "data" / "processed" / "malta_coastline_wgs84.gpkg")
    show = [pd.Timestamp(d) for d in ("2026-06-18", "2026-06-21", "2026-06-24", "2026-06-27", "2026-06-30",
                                      "2026-07-06")]
    s, w = runs["summer"], runs["wlb"]
    fig, axs = plt.subplots(2, 3, figsize=(13.5, 8.0), layout="constrained", sharex=True, sharey=True)
    for ax, d in zip(axs.flat, show):
        diff = s.t_top.sel(day=d).values - w.t_top.sel(day=d).values
        sc = ax.scatter(s.x, s.y, c=diff, s=4, cmap="RdBu_r", vmin=-6, vmax=6, lw=0, rasterized=True)
        coast.plot(ax=ax, color="#d9d4c7", edgecolor="#8c8678", linewidth=0.4)
        ax.set_title(f"{d:%d %B}, median {np.nanmedian(diff):+.1f} °C", loc="left", fontsize=9)
        ax.set(xlim=(float(s.x.min()), float(s.x.max())), ylim=(float(s.y.min()), float(s.y.max())),
               aspect=1 / np.cos(np.radians(36.0)))
        ax.tick_params(labelsize=7)
    cb = fig.colorbar(sc, ax=axs, shrink=0.6)
    cb.set_label("top layer, summer run minus prescribed level (°C)", fontsize=8.5)
    fig.savefig(ROOT / "figures" / "cooling_origin_map_2026.png", dpi=150)
    plt.close(fig)
    print("wrote figures")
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
