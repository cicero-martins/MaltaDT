"""Model state at the PlanetScope scenes of late summer 2026 over the harbours.

The difference of green reflectance between Marsa and the Grand Harbour
within each PlanetScope scene of 31 August to 11 September 2026
(planet_harbour_contrast.py, tag sep2026) is set against the state of the
summer renewal run at the same times. Profiles at six points along the axes
of the harbours (extract_profiles_map.py --turbulence) give the surface and
depth-mean current, the difference of temperature and salinity between the
top and bottom layers and the vertical eddy viscosity, and the merged surface
fields (extract_surface_map.py) give the maps of the top-layer current and
temperature at the time of each scene.

The vertical eddy viscosity of the k-epsilon closure is reported as written by
FM (mesh2d_vicwws), averaged over the interior interfaces of the column, the
diffusivity being the viscosity divided by the turbulent Prandtl-Schmidt
number of 0.7.

Inputs: model/hindcast/<case>/output/sep2026_profiles.nc and
sep2026_surface_map.nc, data/processed/planet_harbour_contrast_sep2026.csv.
Outputs: data/processed/planet_model_marsa_sep2026.csv,
figures/planet_model_marsa_sep2026.png and figures/planet_model_maps_sep2026.png.

Usage:
    python compare_planet_model_sep2026.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr
from matplotlib.collections import PolyCollection

ROOT = Path(__file__).resolve().parents[1]
CASE = "v03_3d20s_0615_0915_uv_thd_ren2_2026"
OUT = ROOT / "model" / "hindcast" / CASE / "output"
CROP = (14.488, 14.530, 35.872, 35.912)            # lon, lat of the maps
POINTS = ("Marsa", "GH_inner", "GH_mid", "GH_mouth", "MX_mid")


def planet() -> pd.DataFrame:
    c = pd.read_csv(ROOT / "data" / "processed" / "planet_harbour_contrast_sep2026.csv",
                    parse_dates=["time"])
    p = c.pivot(index="time", columns="region", values="green")
    ref = c[c["region"] == "Open sea"].set_index("time")["green"]
    return pd.DataFrame({"marsa_gh": (p["Marsa"] - p["Grand Harbour"]) * 1e3,
                         "gh_sea": (p["Grand Harbour"] - ref) * 1e3})


def profile_metrics(pr: xr.Dataset) -> xr.Dataset:
    u, v = pr["mesh2d_ucx"], pr["mesh2d_ucy"]
    vis = pr["mesh2d_vicwws"].isel(interface=slice(1, -1))
    return xr.Dataset(dict(
        u_top=u.isel(layer=-1), v_top=v.isel(layer=-1),
        speed_top=np.hypot(u.isel(layer=-1), v.isel(layer=-1)),
        u_mean=u.mean("layer"), v_mean=v.mean("layer"),
        dT=pr["mesh2d_tem1"].isel(layer=-1) - pr["mesh2d_tem1"].isel(layer=0),
        dS=pr["mesh2d_sa1"].isel(layer=-1) - pr["mesh2d_sa1"].isel(layer=0),
        T_top=pr["mesh2d_tem1"].isel(layer=-1),
        visc=vis.mean("interface"),
        wind=np.hypot(pr["mesh2d_windx"], pr["mesh2d_windy"]),
        wind_dir=(np.degrees(np.arctan2(-pr["mesh2d_windx"], -pr["mesh2d_windy"])) % 360),
    ))


def series(m: xr.Dataset, pl: pd.DataFrame, path: Path) -> None:
    t = pd.to_datetime(m.time.values)
    fig, axes = plt.subplots(5, 1, figsize=(11, 11), sharex=True)
    cols = {"Marsa": "#2a9d8f", "GH_inner": "#1f5aa6", "GH_mid": "#7a9cc6",
            "GH_mouth": "#333333", "MX_mid": "#d08c00"}
    mi = list(m["name"].values)
    for p in POINTS:
        k = mi.index(p)
        axes[1].plot(t, m["speed_top"][:, k] * 100, lw=0.9, color=cols[p], label=p)
        axes[2].plot(t, m["dT"][:, k], lw=0.9, color=cols[p])
        axes[3].plot(t, m["visc"][:, k] * 1e4, lw=0.9, color=cols[p])
    k = mi.index("Marsa")
    axes[0].plot(t, m["wind"][:, k], color="#333333", lw=0.9)
    ax0b = axes[0].twinx()
    ax0b.plot(t, m["wind_dir"][:, k], ".", ms=1.5, color="#9c2a6b")
    ax0b.set_ylim(0, 360)
    ax0b.set_yticks([0, 90, 180, 270, 360])
    ax0b.set_ylabel("from (deg)")
    axes[0].set_ylabel("wind at Marsa\n(m/s)")
    axes[1].set_ylabel("top-layer speed\n(cm/s)")
    axes[2].set_ylabel("T top minus\nbottom (C)")
    axes[3].set_ylabel("vertical viscosity\n(1e-4 m2/s)")
    axes[3].set_yscale("log")
    axes[1].legend(fontsize=7, ncol=5, frameon=False)
    axes[4].plot(pl.index, pl["marsa_gh"], "o-", color="#2a9d8f", ms=5)
    axes[4].set_ylabel("Marsa minus GH,\ngreen (x1e-3)")
    for ax in axes:
        for ts in pl.index:
            ax.axvline(ts, color="#bbbbbb", lw=0.7, zorder=0)
        ax.spines[["top"]].set_visible(False)
    axes[-1].xaxis.set_major_locator(mdates.DayLocator(interval=2))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    fig.tight_layout()
    fig.savefig(path, dpi=150)


def maps(sf: xr.Dataset, pl: pd.DataFrame, path: Path) -> None:
    x, y = sf["mesh2d_face_x"].values, sf["mesh2d_face_y"].values
    keep = (x > CROP[0]) & (x < CROP[1]) & (y > CROP[2]) & (y < CROP[3])
    xb, yb = sf["mesh2d_face_x_bnd"].values[keep], sf["mesh2d_face_y_bnd"].values[keep]
    polys = [np.column_stack([a[np.isfinite(a)], b[np.isfinite(b)]]) for a, b in zip(xb, yb)]
    times = pd.to_datetime(sf.time.values)
    scenes = [ts for ts in pl.index if times[0] <= ts <= times[-1]]
    n = len(scenes)
    fig, axes = plt.subplots(2, n, figsize=(2.6 * n, 5.6))
    axes = np.atleast_2d(axes).reshape(2, n)
    for j, ts in enumerate(scenes):
        i = int(np.abs(times - ts).argmin())
        s = sf.isel(time=i)
        u, v = s["mesh2d_ucx"].values[keep], s["mesh2d_ucy"].values[keep]
        T = s["mesh2d_tem1"].values[keep]
        for row, (val, cmap, lim) in enumerate(((np.hypot(u, v) * 100, "viridis", (0, 8)),
                                                (T - np.nanmedian(T), "RdBu_r", (-0.6, 0.6)))):
            ax = axes[row, j]
            pc = PolyCollection(polys, array=val, cmap=cmap, edgecolors="none")
            pc.set_clim(*lim)
            ax.add_collection(pc)
            if row == 0:
                step = max(1, keep.sum() // 600)
                ax.quiver(x[keep][::step], y[keep][::step], u[::step], v[::step],
                          scale=1.2, width=0.004, color="white")
                ax.set_title(f"{ts:%d %b %H:%M}\nMarsa-GH {pl.loc[ts, 'marsa_gh']:.1f}", fontsize=8)
            ax.set_xlim(CROP[0], CROP[1])
            ax.set_ylim(CROP[2], CROP[3])
            ax.set_aspect(1 / np.cos(np.radians(35.89)))
            ax.set_facecolor("#d9d9d9")
            ax.set_xticks([])
            ax.set_yticks([])
            if j == n - 1:
                fig.colorbar(pc, ax=axes[row, :], shrink=0.8,
                             label=("top-layer speed (cm/s)" if row == 0
                                    else "top-layer T minus its median (C)"))
    fig.savefig(path, dpi=150, bbox_inches="tight")


def main() -> int:
    pl = planet()
    pr = xr.open_dataset(OUT / "sep2026_profiles.nc")
    m = profile_metrics(pr).assign_coords(name=("point", pr["name"].values))
    rows = []
    times = pd.to_datetime(m.time.values)
    for ts, r in pl.iterrows():
        if not times[0] <= ts <= times[-1]:
            continue
        i = int(np.abs(times - ts).argmin())
        row = dict(time=ts, **r.to_dict())
        for p in POINTS:
            k = list(m["name"].values).index(p)
            for var in ("speed_top", "u_top", "v_top", "u_mean", "v_mean", "dT", "dS", "visc"):
                row[f"{p}_{var}"] = float(m[var][i, k])
        k = list(m["name"].values).index("Marsa")
        # wind and viscosity over the 12 h preceding the scene
        w = slice(max(0, i - 24), i + 1)
        row["wind_12h"] = float(m["wind"][w, k].mean())
        row["Marsa_visc_12h"] = float(m["visc"][w, k].mean())
        row["Marsa_dT_12h"] = float(m["dT"][w, k].mean())
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "data" / "processed" / "planet_model_marsa_sep2026.csv", index=False)
    series(m, pl[pl.index <= times[-1]], ROOT / "figures" / "planet_model_marsa_sep2026.png")
    sf = xr.open_dataset(OUT / "sep2026_surface_map.nc")
    maps(sf, pl, ROOT / "figures" / "planet_model_maps_sep2026.png")
    pd.set_option("display.width", 220, "display.max_columns", 30)
    show = ["time", "marsa_gh", "wind_12h", "Marsa_speed_top", "Marsa_u_top", "Marsa_v_top",
            "Marsa_dT", "Marsa_dT_12h", "Marsa_visc", "Marsa_visc_12h", "GH_mouth_u_top",
            "GH_mouth_v_top", "GH_inner_dT"]
    print(df[show].round(4).to_string(index=False))
    num = df.drop(columns=["time"]).astype(float)
    print("\ncorrelation with Marsa minus GH (n = %d)" % len(df))
    print(num.corr()["marsa_gh"].drop("marsa_gh").round(2).sort_values().to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
