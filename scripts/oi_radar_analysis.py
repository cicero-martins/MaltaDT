"""Ensemble optimal interpolation of CALYPSO HF radar currents into the state of domain B.

First step of the assimilation test set out in docs/hfr_assimilation_requirements.md. The
background error covariance is estimated, as in ensemble optimal interpolation, from a
stationary library of states of a long run, namely the anomalies of the horizontal current at
every face and layer about the mean of the library. The analysis is formed offline on map states
of a run, hour by hour, and is not written into restart files at this step, so each hour is an
independent analysis and no increment is carried forward.

Observation operator. A total enters as its two components, compared with the mean top-layer
current of the faces inside its cell of about 3 by 3 km. A radial enters as the projection of
the mean top-layer current of the faces within RADIAL_KM of the bin on the azimuth pointing away
from the antenna, the convention established in hfr_skill.py.

Localisation. Covariances are multiplied by the fifth-order function of Gaspari and Cohn
(1999, Q. J. R. Meteorol. Soc. 125, 723) with half-width --loc-km, and the increment is tapered
linearly to zero within --taper-km of the open boundary, where the CMEMS forcing carries no
radar information.

Library, on simit, where the partitioned maps are held:

    python oi_radar_analysis.py library <case dir> --start 2026-06-25 --stop 2026-09-15 \\
        --every 6h --out <library.nc>

Analysis of every hour of a window, with the drifters as independent check:

    python oi_radar_analysis.py analyse <case dir> --library <library.nc> \\
        --start "2026-07-06 00:00" --stop "2026-07-09 00:00" --window jul26 --out <dir>
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
HFR = ROOT / "data" / "raw" / "hfr_calypso"
DRIFTERS = ROOT / "data" / "processed" / "drifters_2026.csv"
SITES = ("BARK", "CENC", "LAPS")
RADIAL_TESTS = ("OWTR_QC", "CSPD_QC", "MDFL_QC", "RDCT_QC", "POSITION_QC")
RADIAL_KM = 1.5
LON0, LAT0 = 14.5, 35.9
KX, KY = 111.32 * np.cos(np.radians(LAT0)), 110.57


def km(lon, lat):
    return (np.asarray(lon) - LON0) * KX, (np.asarray(lat) - LAT0) * KY


def map_files(case: Path) -> list[Path]:
    name = case.name
    return sorted((case / "output").glob(f"{name}_[0-9][0-9][0-9][0-9]_map.nc"))


# -- library ------------------------------------------------------------------

def library(case: Path, start: str, stop: str, every: str, out: Path) -> None:
    want = pd.date_range(start, stop, freq=every)
    parts = []
    for part, f in enumerate(map_files(case)):
        with xr.open_dataset(f) as m:
            own = (m["mesh2d_flowelem_domain"].values == part) if "mesh2d_flowelem_domain" in m else \
                np.ones(m.sizes["mesh2d_nFaces"], bool)
            times = pd.DatetimeIndex(m.time.values)
            idx = times.get_indexer(want)
            idx = idx[idx >= 0]
            u = m["mesh2d_ucx"].isel(time=idx).values[:, own].astype("f4")
            v = m["mesh2d_ucy"].isel(time=idx).values[:, own].astype("f4")
            parts.append(xr.Dataset(
                dict(u=(("state", "face", "layer"), u), v=(("state", "face", "layer"), v),
                     x=("face", m["mesh2d_face_x"].values[own]), y=("face", m["mesh2d_face_y"].values[own]),
                     bl=("face", m["mesh2d_flowelem_bl"].values[own])),
                coords=dict(state=times[idx])))
            sigma = m["mesh2d_interface_sigma"].values
        print("library", f.name, len(idx), "states", flush=True)
    ds = xr.concat(parts, dim="face", data_vars="minimal", coords="minimal")
    ds["sigma_interface"] = ("interface", sigma)
    ds.attrs.update(case=case.name, every=every)
    ds.to_netcdf(out)
    print("written", out, dict(ds.sizes), flush=True)


# -- observations -------------------------------------------------------------

def gc(r: np.ndarray, c: float) -> np.ndarray:
    """Gaspari-Cohn fifth-order correlation, half-width c, zero beyond 2c."""
    z = np.abs(r) / c
    out = np.zeros_like(z)
    a = z <= 1
    za = z[a]
    out[a] = -0.25 * za**5 + 0.5 * za**4 + 0.625 * za**3 - 5 / 3 * za**2 + 1
    b = (z > 1) & (z < 2)
    zb = z[b]
    out[b] = zb**5 / 12 - 0.5 * zb**4 + 0.625 * zb**3 + 5 / 3 * zb**2 - 5 * zb + 4 - 2 / (3 * zb)
    return out


def bin_positions(lon0, lat0, rng_km, bear_deg):
    """Position of each bin and the azimuth there pointing away from the antenna, on a sphere."""
    R = 6371.0
    p1, l1 = np.radians(lat0), np.radians(lon0)
    d, th = rng_km / R, np.radians(bear_deg)
    p2 = np.arcsin(np.sin(p1) * np.cos(d) + np.cos(p1) * np.sin(d) * np.cos(th))
    l2 = l1 + np.arctan2(np.sin(th) * np.sin(d) * np.cos(p1), np.cos(d) - np.sin(p1) * np.sin(p2))
    dl = l1 - l2
    back = np.degrees(np.arctan2(np.sin(dl) * np.cos(p1), np.cos(p2) * np.sin(p1) - np.sin(p2) * np.cos(p1) * np.cos(dl)))
    return np.degrees(l2), np.degrees(p2), (back + 180.0) % 360.0


class Radar:
    def __init__(self, window: str, sites=SITES):
        self.tot = xr.open_dataset(HFR / f"calypso_total_{window}.nc").squeeze("depth", drop=True)
        dlon = float(np.diff(self.tot.longitude.values).mean())
        dlat = float(np.diff(self.tot.latitude.values).mean())
        self.half = (abs(dlon) / 2 * KX, abs(dlat) / 2 * KY)
        self.rad = {}
        for s in sites:
            f = HFR / f"calypso_radial_{s}_{window}.nc"
            if not f.exists():
                continue
            ds = xr.open_dataset(f).squeeze("depth", drop=True)
            R, B = np.meshgrid(ds.RNGE.values, ds.BEAR.values, indexing="ij")
            lon, lat, away = bin_positions(float(ds.attrs["site_lon"]), float(ds.attrs["site_lat"]), R.ravel(), B.ravel())
            self.rad[s] = (ds, lon, lat, away)

    def at(self, t: pd.Timestamp) -> pd.DataFrame:
        rows = []
        if t.to_datetime64() in self.tot.time.values:
            g = self.tot.sel(time=t)
            L, A = np.meshgrid(g.longitude.values, g.latitude.values)
            ok = (g.QCflag.values == 1) & np.isfinite(g.EWCT.values) & np.isfinite(g.NSCT.values)
            for comp, var, az in (("u", "EWCT", 90.0), ("v", "NSCT", 0.0)):
                rows.append(pd.DataFrame(dict(kind="total", site="", comp=comp, lon=L[ok], lat=A[ok],
                                              az=az, y=g[var].values[ok])))
        for s, (ds, lon, lat, away) in self.rad.items():
            if t.to_datetime64() not in ds.time.values:
                continue
            g = ds.sel(time=t)
            r = g.RDVA.values.ravel()
            ok = np.isfinite(r)
            for test in RADIAL_TESTS:
                ok &= g[test].values.ravel() == 1
            ok &= np.isin(g.VART_QC.values.ravel(), (0, 1))
            rows.append(pd.DataFrame(dict(kind="radial", site=s, comp="r", lon=lon[ok], lat=lat[ok],
                                          az=away[ok], y=r[ok])))
        return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def operator(obs: pd.DataFrame, fx, fy, half) -> tuple:
    """Sparse weights of the top-layer u and v of the faces for each observation."""
    from scipy.sparse import csr_matrix
    from scipy.spatial import cKDTree
    ox, oy = km(obs.lon.values, obs.lat.values)
    tree = cKDTree(np.c_[fx, fy])
    rows, cols, wu, wv, keep = [], [], [], [], []
    for i, (x, y, kind, az) in enumerate(zip(ox, oy, obs.kind.values, np.radians(obs.az.values))):
        if kind == "total":
            cand = tree.query_ball_point([x, y], np.hypot(*half))
            cand = [j for j in cand if abs(fx[j] - x) <= half[0] and abs(fy[j] - y) <= half[1]]
        else:
            cand = tree.query_ball_point([x, y], RADIAL_KM)
        if not cand:
            continue
        w = 1.0 / len(cand)
        n = len(keep)
        keep.append(i)
        rows += [n] * len(cand)
        cols += cand
        wu += [w * np.sin(az)] * len(cand)
        wv += [w * np.cos(az)] * len(cand)
    shape = (len(keep), len(fx))
    return (csr_matrix((wu, (rows, cols)), shape=shape), csr_matrix((wv, (rows, cols)), shape=shape),
            np.asarray(keep, int))


# -- analysis -----------------------------------------------------------------

def boundary_distance(case: Path, fx, fy) -> np.ndarray:
    from scipy.spatial import cKDTree
    pli = next(case.glob("*_bnd.pli"))
    pts = np.loadtxt(pli, skiprows=2)
    # densify to some 100 m so that the distance does not depend on the spacing of the vertices
    dense = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(2, int(np.hypot(*((b - a) * [KX, KY])) / 0.1))
        dense.append(np.linspace(a, b, n))
    bx, by = km(*np.vstack(dense).T)
    return cKDTree(np.c_[bx, by]).query(np.c_[fx, fy])[0]


def background(case: Path, lib: xr.Dataset):
    """Readers of the top-layer and full state of a run, in the face order of the library."""
    from scipy.spatial import cKDTree
    files, order = [], []
    lx, ly = lib.x.values, lib.y.values
    tree = cKDTree(np.c_[lx, ly])
    for part, f in enumerate(map_files(case)):
        m = xr.open_dataset(f)
        own = (m["mesh2d_flowelem_domain"].values == part) if "mesh2d_flowelem_domain" in m else \
            np.ones(m.sizes["mesh2d_nFaces"], bool)
        d, j = tree.query(np.c_[m["mesh2d_face_x"].values[own], m["mesh2d_face_y"].values[own]])
        if d.max() > 1e-6:
            sys.exit(f"faces of {f.name} do not match the library")
        files.append((m, own))
        order.append(j)

    def state(t):
        u = np.full((lib.sizes["face"], lib.sizes["layer"]), np.nan, "f4")
        v = u.copy()
        for (m, own), j in zip(files, order):
            g = m.sel(time=t)
            u[j] = g["mesh2d_ucx"].values[own]
            v[j] = g["mesh2d_ucy"].values[own]
        return u, v
    return state


def analyse(case: Path, lib_path: Path, start: str, stop: str, window: str, out: Path,
            loc_km: float, taper_km: float, sig_tot: float, sig_rad: float, save_3d: list[str],
            check_k: float = 3.0) -> None:
    out.mkdir(parents=True, exist_ok=True)
    lib = xr.open_dataset(lib_path)
    U, V = lib.u.values, lib.v.values                       # state, face, layer
    U = U - U.mean(0)
    V = V - V.mean(0)
    N = U.shape[0]
    fx, fy = km(lib.x.values, lib.y.values)
    taper = np.clip(boundary_distance(case, fx, fy) / taper_km, 0, 1) if taper_km > 0 else np.ones_like(fx)
    radar = Radar(window)
    state = background(case, lib)
    dr = drifters(window)
    rows, prof, tops = [], [], []
    for t in pd.date_range(start, stop, freq="1h"):
        obs = radar.at(t)
        if obs.empty:
            continue
        Hu, Hv, keep = operator(obs, fx, fy, radar.half)
        obs = obs.iloc[keep].reset_index(drop=True)
        if len(obs) < 5:
            continue
        ub, vb = state(t)
        hx = Hu @ ub[:, -1] + Hv @ vb[:, -1]
        HA = (Hu @ U[:, :, -1].T + Hv @ V[:, :, -1].T)        # obs, state
        R = np.where(obs.kind.values == "total", sig_tot, sig_rad) ** 2
        d = obs.y.values - hx
        n_read = len(obs)
        if check_k > 0:
            # background check, an observation departing from the background by more than
            # check_k times the spread expected from the background and observation errors is set aside
            ok = np.abs(d) <= check_k * np.sqrt((HA**2).sum(1) / (N - 1) + R)
            obs, Hu, Hv, HA, hx, R, d = (obs[ok].reset_index(drop=True), Hu[ok], Hv[ok], HA[ok],
                                         hx[ok], R[ok], d[ok])
        ox, oy = km(obs.lon.values, obs.lat.values)
        rho_oo = gc(np.hypot(ox[:, None] - ox[None], oy[:, None] - oy[None]), loc_km)
        S = (HA @ HA.T) / (N - 1) * rho_oo + np.diag(R)
        w = np.linalg.solve(S, d)
        rho_fo = gc(np.hypot(fx[:, None] - ox[None], fy[:, None] - oy[None]), loc_km)   # face, obs
        M = (rho_fo * w[None]) @ HA / (N - 1)                   # face, state
        du = np.einsum("nfl,fn->fl", U, M) * taper[:, None]
        dv = np.einsum("nfl,fn->fl", V, M) * taper[:, None]
        ua, va = ub + du, vb + dv
        res = obs.y.values - (Hu @ ua[:, -1] + Hv @ va[:, -1])
        row = dict(time=t, n_obs=len(obs), n_rejected=n_read - len(obs), n_total=int((obs.kind == "total").sum()),
                   n_radial=int((obs.kind == "radial").sum()),
                   rms_innovation=float(np.sqrt(np.mean(d**2))), rms_residual=float(np.sqrt(np.mean(res**2))),
                   rms_inc_top=float(np.sqrt(np.nanmean(du[:, -1]**2 + dv[:, -1]**2))),
                   p99_inc_top=float(np.nanpercentile(np.hypot(du[:, -1], dv[:, -1]), 99)),
                   max_inc_top=float(np.nanmax(np.hypot(du[:, -1], dv[:, -1]))),
                   max_speed_a=float(np.nanmax(np.hypot(ua[:, -1], va[:, -1]))))
        for k, g in dr[dr.time == t].iterrows():
            j = int(np.argmin(np.hypot(fx - km(g.lon, g.lat)[0], fy - km(g.lon, g.lat)[1])))
            rows.append(row | dict(deployment=g.deployment, lon=g.lon, lat=g.lat, u_obs=g.u, v_obs=g.v,
                                   u_b=ub[j, -1], v_b=vb[j, -1], u_a=ua[j, -1], v_a=va[j, -1]))
        if not (dr.time == t).any():
            rows.append(row)
        prof.append(dict(time=t) | {f"rms_inc_l{k:02d}": float(np.sqrt(np.nanmean(du[:, k]**2 + dv[:, k]**2)))
                                    for k in range(du.shape[1])})
        tops.append((t, ub[:, -1], vb[:, -1], du[:, -1], dv[:, -1]))
        if str(t) in save_3d:
            xr.Dataset(dict(u_b=(("face", "layer"), ub), v_b=(("face", "layer"), vb),
                            du=(("face", "layer"), du), dv=(("face", "layer"), dv),
                            x=("face", lib.x.values), y=("face", lib.y.values), bl=("face", lib.bl.values))
                       ).to_netcdf(out / f"increment_3d_{t:%Y%m%d_%H%M}.nc")
            obs.to_csv(out / f"obs_{t:%Y%m%d_%H%M}.csv", index=False)
        print(t, row, flush=True)
    pd.DataFrame(rows).to_csv(out / "analysis_hours.csv", index=False)
    pd.DataFrame(prof).to_csv(out / "increment_profile.csv", index=False)
    ts = [a[0] for a in tops]
    xr.Dataset(dict(u_b=(("time", "face"), np.stack([a[1] for a in tops])),
                    v_b=(("time", "face"), np.stack([a[2] for a in tops])),
                    du=(("time", "face"), np.stack([a[3] for a in tops])),
                    dv=(("time", "face"), np.stack([a[4] for a in tops])),
                    x=("face", lib.x.values), y=("face", lib.y.values)),
               coords=dict(time=ts)).to_netcdf(out / "increment_top.nc")


def write_restart(case: Path, time: str, increment: Path, out_case: str) -> None:
    """Add an analysis increment to the horizontal velocity of the partitioned restart files.

    The increment of each element is that of the nearest face of the analysis, and that of each
    flow link the mean of the increments of the elements on its two sides, projected on the link
    as in seed_restart_cmems.py. unorm, u0, ucx, ucy, ucxq, ucyq and unorm_averaged change, and the
    level, the vertical velocity and the turbulence are left as the run wrote them. The files are
    written under a new case directory, so that the run of the background keeps its own.
    """
    import json
    from scipy.spatial import cKDTree
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from seed_restart_cmems import link_normals
    name = case.resolve().name
    stamp = pd.Timestamp(time).strftime("%Y%m%d_%H%M%S")
    rsts = sorted((case / "output").glob(f"{name}_[0-9][0-9][0-9][0-9]_{stamp}_rst.nc"))
    if not rsts:
        sys.exit(f"no restart files of {stamp} in {case / 'output'}")
    inc = xr.open_dataset(increment)
    ix, iy = km(inc.x.values, inc.y.values)
    tree = cKDTree(np.c_[ix, iy])
    du, dv = inc.du.values, inc.dv.values
    mp = xr.open_dataset(case / "output" / f"{name}_0000_map.nc")
    dsig = np.diff(mp.mesh2d_interface_sigma.values)
    dest = case.parent / out_case / "output"
    dest.mkdir(parents=True, exist_ok=True)
    meta = json.loads((case / "case.json").read_text())
    (case.parent / out_case / "case.json").write_text(json.dumps(meta | dict(case=out_case, analysis=str(increment)), indent=2))
    for rst in rsts:
        ds = xr.load_dataset(rst)
        ne = ds.sizes["nFlowElem"]
        xe, ye = ds.FlowElem_xzw.values, ds.FlowElem_yzw.values
        je = tree.query(np.c_[km(xe, ye)])[1]
        due, dve = du[je], dv[je]                              # element, layer
        nx, ny, e1, e2, v1, v2 = link_normals(xe, ye, ds.FlowLink_xu.values, ds.FlowLink_yu.values,
                                              ds.FlowLink.values.astype(int), ne)
        c1, c2 = np.clip(e1, 0, ne - 1), np.clip(e2, 0, ne - 1)
        w1, w2 = v1.astype(float)[:, None], v2.astype(float)[:, None]
        n = np.maximum(w1 + w2, 1)
        dul = (due[c1] * w1 + due[c2] * w2) / n
        dvl = (dve[c1] * w1 + dve[c2] * w2) / n
        dun = dul * nx[:, None] + dvl * ny[:, None]
        for var in ("unorm", "u0"):
            ds[var].values[0] = ds[var].values[0] + dun
        for var, val in (("ucx", due), ("ucxq", due), ("ucy", dve), ("ucyq", dve)):
            ds[var].values[0] = ds[var].values[0] + val
        ds["unorm_averaged"].values[0] = ds["unorm"].values[0] @ dsig
        ds.attrs["oi_radar_analysis"] = f"increment of {increment.name} added at {time}"
        target = dest / rst.name.replace(name, out_case)
        ds.to_netcdf(target)
        print(f"{target.name}: {ne} elements, top-layer increment rms "
              f"{np.sqrt(np.mean(due[:, -1]**2 + dve[:, -1]**2)):.3f} m/s, link |du| max {np.abs(dun).max():.2f} m/s",
              flush=True)


def drifters(window: str) -> pd.DataFrame:
    """Hourly drifter velocity from the positions half an hour either side, as in hfr_drifter_collocation.py."""
    month = {"jul26": "jul", "may26": "may"}[window]
    rec = pd.read_csv(DRIFTERS, parse_dates=["time"])
    rec = rec[(rec.status == "drifting") & rec.in_domain_b & rec.deployment.fillna("").str.endswith(month)]
    rows = []
    for dep, g in rec.groupby("deployment"):
        g = g.sort_values("time")
        t = g.time.values.astype("datetime64[s]").astype(float)
        for h in pd.date_range(g.time.min().ceil("h"), g.time.max().floor("h"), freq="h"):
            th = h.to_datetime64().astype("datetime64[s]").astype(float)
            if th - 1800 < t[0] or th + 1800 > t[-1]:
                continue
            lon = np.interp([th - 1800, th, th + 1800], t, g.lon.values)
            lat = np.interp([th - 1800, th, th + 1800], t, g.lat.values)
            rows.append(dict(deployment=dep, time=h, lon=lon[1], lat=lat[1],
                             u=(lon[2] - lon[0]) * 111320 * np.cos(np.radians(lat[1])) / 3600,
                             v=(lat[2] - lat[0]) * 110540 / 3600))
    return pd.DataFrame(rows)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("library")
    a.add_argument("case", type=Path)
    a.add_argument("--start", required=True)
    a.add_argument("--stop", required=True)
    a.add_argument("--every", default="6h")
    a.add_argument("--out", type=Path, required=True)
    b = sub.add_parser("analyse")
    b.add_argument("case", type=Path)
    b.add_argument("--library", type=Path, required=True)
    b.add_argument("--start", required=True)
    b.add_argument("--stop", required=True)
    b.add_argument("--window", default="jul26")
    b.add_argument("--out", type=Path, required=True)
    b.add_argument("--loc-km", type=float, default=15.0, help="half-width of the Gaspari-Cohn localisation")
    b.add_argument("--taper-km", type=float, default=10.0, help="width of the taper inside the open boundary")
    b.add_argument("--sigma-total", type=float, default=0.08, help="error of a total component (m/s)")
    b.add_argument("--sigma-radial", type=float, default=0.06, help="error of a radial (m/s)")
    b.add_argument("--save-3d", nargs="*", default=[], help="hours whose full increment is written")
    b.add_argument("--check-k", type=float, default=3.0,
                   help="background check, in units of the expected spread of the departure (0 for none)")
    c = sub.add_parser("restart")
    c.add_argument("case", type=Path, help="case whose restart files hold the background")
    c.add_argument("--time", required=True)
    c.add_argument("--increment", type=Path, required=True, help="increment_3d file of the analysis")
    c.add_argument("--out-case", required=True, help="name of the case directory that receives the files")
    args = p.parse_args(argv)
    if args.cmd == "restart":
        write_restart(args.case, args.time, args.increment, args.out_case)
    elif args.cmd == "library":
        library(args.case, args.start, args.stop, args.every, args.out)
    else:
        analyse(args.case, args.library, args.start, args.stop, args.window, args.out, args.loc_km,
                args.taper_km, args.sigma_total, args.sigma_radial, args.save_3d, args.check_k)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
