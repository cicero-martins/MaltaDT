"""Runs that differ in the bed level of the mesh or in the time step criterion, compared at the stations and over the map.

The first case is the reference. Each other case is compared with it over the
common window at the stations of the history file (water level at 1 minute,
by period band, depth-averaged and top-layer current, temperature) and, face
by face, over the map (rms vector difference of the depth-averaged current).
The top-layer current at the BLUE buoy is also compared with the current
recorded by the buoy. The step `extract` runs beside the model output and
writes a compact archive, the step `figure` draws the comparison and prints
the statistics.

    python compare_mesh_bed_runs.py extract --cases <ref> <case> ... --labels <ref> <label> ... --out cmp.nc
    python compare_mesh_bed_runs.py figure --archive cmp.nc --tag v03m
"""
from __future__ import annotations

import argparse
import glob
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parent.parent
T0, T1 = "2026-01-11T00:00", "2026-01-25T00:00"
FIG = ROOT / "docs/figures"
BANDS = [(4, 12), (12, 30), (30, 120), (120, 300)]     # minutes


def station_series(case: str) -> xr.Dataset:
    f = glob.glob(f"{case}/output/*_0000_his.nc")[0]
    ds = xr.open_dataset(f).sel(time=slice(T0, T1))
    names = [s.decode() if isinstance(s, bytes) else str(s) for s in ds.station_name.values]
    top = ds.sizes["laydim"] - 1
    sub = ds.isel(time=slice(None, None, 10))
    out = xr.Dataset(coords={"time": ds.time.values, "time10": sub.time.values, "station": names})
    out["level"] = (("time", "station"), ds.waterlevel.values)
    out["ua"] = (("time10", "station"), sub["depth-averaged_x_velocity"].values)
    out["va"] = (("time10", "station"), sub["depth-averaged_y_velocity"].values)
    out["us"] = (("time10", "station"), sub.x_velocity.isel(laydim=top).values)
    out["vs"] = (("time10", "station"), sub.y_velocity.isel(laydim=top).values)
    out["ts"] = (("time10", "station"), sub.temperature.isel(laydim=top).values)
    out["tb"] = (("time10", "station"), sub.temperature.isel(laydim=0).values)
    out["bedlevel"] = (("station",), ds.bedlevel.values)
    return out


def map_fields(case: str, times) -> tuple[pd.Index, np.ndarray, np.ndarray, np.ndarray]:
    parts = []
    for f in sorted(glob.glob(f"{case}/output/*_00[0-9][0-9]_map.nc")):
        ds = xr.open_dataset(f)
        ds = ds.sel(time=ds.time.isin(times))
        idx = pd.MultiIndex.from_arrays([ds.mesh2d_face_x.values.round(6), ds.mesh2d_face_y.values.round(6)])
        parts.append((idx, ds.mesh2d_flowelem_bl.values, ds.mesh2d_ucxa.values.T, ds.mesh2d_ucya.values.T))
    idx = parts[0][0].append([p[0] for p in parts[1:]])
    bl = np.concatenate([p[1] for p in parts])
    u = np.concatenate([p[2] for p in parts]); v = np.concatenate([p[3] for p in parts])
    keep = ~idx.duplicated()
    return idx[keep], bl[keep], u[keep], v[keep]


def extract(a: argparse.Namespace) -> None:
    st = xr.concat([station_series(c) for c in a.cases], dim=pd.Index(a.labels, name="case"))
    times = None
    for c in a.cases:
        t = xr.open_dataset(glob.glob(f"{c}/output/*_0000_map.nc")[0]).time.values
        times = t if times is None else np.intersect1d(times, t)
    times = times[(times >= np.datetime64(T0)) & (times <= np.datetime64(T1))]
    ref_idx, ref_bl, ref_u, ref_v = map_fields(a.cases[0], times)
    st["face_x"] = (("face",), ref_idx.get_level_values(0).to_numpy())
    st["face_y"] = (("face",), ref_idx.get_level_values(1).to_numpy())
    bl, speed, rms = [], [], []
    for c in a.cases:
        idx, b, u, v = (ref_idx, ref_bl, ref_u, ref_v) if c == a.cases[0] else map_fields(c, times)
        pos = idx.get_indexer(ref_idx)
        ok = pos >= 0
        bb = np.full(ref_idx.size, np.nan); ss = bb.copy(); rr = bb.copy()
        bb[ok] = b[pos[ok]]
        ss[ok] = np.nanmean(np.hypot(u[pos[ok]], v[pos[ok]]), axis=1)
        rr[ok] = np.sqrt(np.nanmean((u[pos[ok]] - ref_u[ok]) ** 2 + (v[pos[ok]] - ref_v[ok]) ** 2, axis=1))
        bl.append(bb); speed.append(ss); rms.append(rr)
    st["bl"] = (("case", "face"), np.array(bl))
    st["speed"] = (("case", "face"), np.array(speed))
    st["rms_diff"] = (("case", "face"), np.array(rms))
    st.attrs = {"cases": " ".join(a.cases), "map_snapshots": int(times.size)}
    st.to_netcdf(a.out)
    print(f"written {a.out}, {ref_idx.size} faces, {times.size} map snapshots")


def band_std(x: np.ndarray, lo_min: float, hi_min: float) -> float:
    """Standard deviation of a 1-minute series between periods lo_min and hi_min, by FFT masking."""
    x = np.nan_to_num(x - np.nanmean(x))
    f = np.fft.rfftfreq(x.size, 1.0)
    X = np.fft.rfft(x)
    return float(np.std(np.fft.irfft(np.where((f >= 1 / hi_min) & (f <= 1 / lo_min), X, 0), x.size)))


def ccorr(p: np.ndarray, q: np.ndarray) -> float:
    ok = np.isfinite(p) & np.isfinite(q)
    p, q = p[ok] - p[ok].mean(), q[ok] - q[ok].mean()
    return float(abs(np.mean(p * np.conj(q))) / (p.std() * q.std()))


def figure(a: argparse.Namespace) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import TwoSlopeNorm
    from scipy.signal import welch
    import geopandas as gpd

    ds = xr.open_dataset(a.archive)
    labels = [str(c) for c in ds.case.values]
    ref = labels[0]
    st = [str(s) for s in ds.station.values]

    # level by band
    rows = []
    for s in st:
        r = {"station": s}
        for c in labels:
            x = ds.level.sel(case=c, station=s).values
            for lo, hi in BANDS:
                r[f"{c} {lo}-{hi}"] = 100 * band_std(x, lo, hi)
        rows.append(r)
    bands = pd.DataFrame(rows).set_index("station")
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print("level, standard deviation by period band (cm)")
    print(bands.round(2).to_string())

    # differences against the reference
    rows = []
    for c in labels[1:]:
        for s in st:
            sel = lambda v, k: ds[v].sel(case=k, station=s).values  # noqa: E731
            wa, wb = sel("ua", ref) + 1j * sel("va", ref), sel("ua", c) + 1j * sel("va", c)
            sa, sb = sel("us", ref) + 1j * sel("vs", ref), sel("us", c) + 1j * sel("vs", c)
            rows.append({
                "case": c, "station": s,
                "bed ref": float(ds.bedlevel.sel(case=ref, station=s)), "bed": float(ds.bedlevel.sel(case=c, station=s)),
                "level rmsd cm": 100 * np.sqrt(np.nanmean((sel("level", ref) - sel("level", c)) ** 2)),
                "depth-mean |u| ref": 100 * np.nanmean(abs(wa)), "depth-mean |u|": 100 * np.nanmean(abs(wb)),
                "depth-mean rmsd": 100 * np.sqrt(np.nanmean(abs(wa - wb) ** 2)), "depth-mean cc": ccorr(wa, wb),
                "top rmsd": 100 * np.sqrt(np.nanmean(abs(sa - sb) ** 2)), "top cc": ccorr(sa, sb),
                "T top diff": float(np.nanmean(sel("ts", c) - sel("ts", ref))),
                "T bottom diff": float(np.nanmean(sel("tb", c) - sel("tb", ref))),
            })
    diff = pd.DataFrame(rows)
    print("\ndifferences against", ref, "(cm, cm/s, degC)")
    print(diff.round(2).to_string(index=False))
    diff.round(3).to_csv(Path(a.archive).with_name(Path(a.archive).stem + "_diff.csv"), index=False)
    bands.round(3).to_csv(Path(a.archive).with_name(Path(a.archive).stem + "_bands.csv"))

    # BLUE: top layer against the recorded current
    obs = pd.read_csv(ROOT / "data/processed/blue_buoy_10min.csv", parse_dates=[0], index_col=0).loc[T0:T1]
    w_obs = (obs.current_u + 1j * obs.current_v) / 100.0      # cm/s in the file (blue_buoy_dataset.md)
    t10 = pd.to_datetime(ds.time10.values)
    print("\nBLUE top-layer current against the buoy")
    for c in labels:
        wm = pd.Series(ds.us.sel(case=c, station="blue_buoy").values + 1j * ds.vs.sel(case=c, station="blue_buoy").values,
                       index=t10)
        j = w_obs.dropna().index.intersection(wm.index)
        o, m = w_obs[j].to_numpy(), wm[j].to_numpy()
        print(f"  {c:12s} n {j.size}, complex corr {ccorr(o, m):.2f}, rmsd {100 * np.sqrt(np.mean(abs(o - m) ** 2)):.1f} cm/s, "
              f"mean |u| model {100 * np.mean(abs(m)):.1f} obs {100 * np.mean(abs(o)):.1f} cm/s")

    # station series and spectra
    colours = ["0.25", "#2e86c1", "#c0392b", "#27ae60"]
    show = ["blue_buoy", "senglea", "marsa_head", "msida_head"]
    fig, axs = plt.subplots(len(show), 2, figsize=(15, 2.6 * len(show)), gridspec_kw={"width_ratios": [2.3, 1]})
    t = pd.to_datetime(ds.time.values)
    for ax, s in zip(axs, show):
        for c, col in zip(labels, colours):
            x = ds.level.sel(case=c, station=s).values
            ax[0].plot(t, x, color=col, lw=0.6, label=c)
            f, p = welch(np.nan_to_num(x - np.nanmean(x)), fs=1.0, nperseg=2048)
            ax[1].loglog(f[1:] * 60, p[1:], color=col, lw=0.9, label=c)
        ax[0].set_ylabel(f"{s}\nlevel (m)", fontsize=8)
        ax[1].axvspan(0.2, 2, color="0.9", zorder=0)
        ax[1].set_ylabel("PSD (m$^2$ min)", fontsize=8)
        for x_ in ax:
            x_.tick_params(labelsize=7)
    axs[0, 0].legend(fontsize=8, loc="upper right"); axs[0, 1].legend(fontsize=8)
    axs[-1, 1].set_xlabel("frequency (cph), milgħuba band shaded", fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / f"{a.tag}_stations.png", dpi=110); plt.close(fig)

    # maps: bed change and rms difference of each case against the reference
    coast = gpd.read_file(ROOT / "data/processed/malta_coastline_wgs84.gpkg")
    x, y = ds.face_x.values, ds.face_y.values
    views = {"domain B": (14.05, 14.75, 35.72, 36.15), "harbours": (14.48, 14.545, 35.875, 35.915)}
    others = labels[1:]
    fig, axs = plt.subplots(2, 1 + len(others), figsize=(5.6 * (1 + len(others)), 9.5), squeeze=False)
    rd_max = {name: 0.0 for name in views}
    for name, (x0, x1, y0, y1) in views.items():
        sel = (x > x0) & (x < x1) & (y > y0) & (y < y1)
        rd_max[name] = max(np.nanpercentile(100 * ds.rms_diff.sel(case=c).values[sel], 99) for c in others)
    for row, (name, (x0, x1, y0, y1)) in zip(axs, views.items()):
        sel = (x > x0) & (x < x1) & (y > y0) & (y < y1)
        ms = 3 if name == "domain B" else 9
        dbl = ds.bl.sel(case=others[-1]).values - ds.bl.sel(case=ref).values
        panels = [(dbl, f"bed level {others[-1]} − {ref} (m)", "RdBu_r", TwoSlopeNorm(0, -20, 20), None)]
        panels += [(100 * ds.rms_diff.sel(case=c).values, f"rms difference {c} − {ref} (cm/s)", "magma_r", None,
                    rd_max[name]) for c in others]
        for ax, (val, title, cmap, norm, vmax) in zip(row, panels):
            sc = ax.scatter(x[sel], y[sel], c=val[sel], s=ms, cmap=cmap, norm=norm,
                            vmin=None if norm else 0, vmax=vmax, marker="s", linewidths=0)
            fig.colorbar(sc, ax=ax, fraction=0.04)
            coast.boundary.plot(ax=ax, color="k", lw=0.5)
            ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(1 / np.cos(np.radians(36)))
            ax.set_title(f"{title}, {name}", fontsize=9); ax.tick_params(labelsize=7)
    fig.tight_layout(); fig.savefig(FIG / f"{a.tag}_map.png", dpi=110); plt.close(fig)

    harb = (x > 14.48) & (x < 14.545) & (y > 35.875) & (y < 35.915)
    print("\nmap, depth-averaged current against", ref)
    for c in others:
        for name, sel in (("domain B", np.isfinite(x)), ("harbours", harb)):
            sp = ds.speed.sel(case=ref).values[sel]; rd = ds.rms_diff.sel(case=c).values[sel]
            ok = sp > 0.005
            print(f"  {c:12s} {name:9s} median rms difference {100 * np.nanmedian(rd):.2f} cm/s, "
                  f"p95 {100 * np.nanpercentile(rd, 95):.2f}, median ratio to mean speed {np.nanmedian(rd[ok] / sp[ok]):.2f}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="step", required=True)
    e = sub.add_parser("extract")
    e.add_argument("--cases", nargs="+", required=True); e.add_argument("--labels", nargs="+", required=True)
    e.add_argument("--out", required=True)
    f = sub.add_parser("figure"); f.add_argument("--archive", required=True); f.add_argument("--tag", default="mesh_v03m")
    a = ap.parse_args()
    extract(a) if a.step == "extract" else figure(a)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
