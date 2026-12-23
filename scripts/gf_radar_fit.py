"""Estimation of forcing parameters from the radar currents by Green's functions.

Each perturbed run differs from the control in one parameter of the forcing, set to a known
perturbation (build_hindcast_v02.py --level-tilt, --boundary-uniform-current, --wind-scale,
--wind-rotate). The departure of its top layer from that of the control, seen through the
observation operator of oi_radar_analysis.py at every radar observation of the window, is the
response of the observations to one unit of that parameter, a unit being the perturbation
applied. Under a linear response the parameters eta minimise

    J(eta) = (d - G eta)' R^-1 (d - G eta) + eta' P^-1 eta,

with d the departure of the radar from the control, G the responses, R the observation errors
and P a prior of one unit on each parameter, so that

    eta = (G' R^-1 G + P^-1)^-1 G' R^-1 d.

The hourly observations are serially correlated, so the posterior spread computed from R is
too narrow, and it is also given with R inflated by the number of observations per
independent sample (--decorrelation-hours). Observations whose departure from the control
exceeds --check-k times their error are left out, as in the analysis of single states.

The same responses at the hourly drifter positions predict the top-layer velocity of a run
with the fitted parameters, which the drifters, not used in the fit, then score.

    python gf_radar_fit.py <control case> <case>:<label> [<case>:<label> ...] \\
        --library <library.nc> --window jul26 --start "2026-07-06 00:00" \\
        --stop "2026-07-09 00:00" --out <dir>

Writes obs.csv (observations with the control and perturbed values), drifters.csv, fit.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

from oi_radar_analysis import Radar, background, drifters, km, operator


def collect(control: Path, cases: list[tuple[Path, str]], lib, window: str,
            start: pd.Timestamp, stop: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    fx, fy = km(lib.x.values, lib.y.values)
    states = {"control": background(control, lib)} | {lab: background(c, lib) for c, lab in cases}
    radar = Radar(window)
    dr = drifters(window)
    obs_rows, dr_rows = [], []
    for t in pd.date_range(start, stop, freq="1h"):
        top = {k: tuple(x[:, -1] for x in f(t)) for k, f in states.items()}
        obs = radar.at(t)
        if not obs.empty:
            Hu, Hv, keep = operator(obs, fx, fy, radar.half)
            o = obs.iloc[keep].reset_index(drop=True)[["kind", "site", "lon", "lat", "y"]].copy()
            o["time"] = t
            for k, (u, v) in top.items():
                o[f"h_{k}"] = Hu @ u + Hv @ v
            obs_rows.append(o)
        for _, p in dr[dr.time == t].iterrows():
            px, py = km(p.lon, p.lat)
            j = int(np.argmin(np.hypot(fx - px, fy - py)))
            r = dict(time=t, deployment=p.deployment, u_obs=p.u, v_obs=p.v)
            for k, (u, v) in top.items():
                r[f"u_{k}"], r[f"v_{k}"] = float(u[j]), float(v[j])
            dr_rows.append(r)
        print(t, "observations", 0 if obs.empty else len(keep), flush=True)
    return pd.concat(obs_rows, ignore_index=True), pd.DataFrame(dr_rows)


def drifter_stats(uo, vo, um, vm) -> dict:
    o, m = uo + 1j * vo, um + 1j * vm
    a, b = o - o.mean(), m - m.mean()
    rho = abs((a * np.conj(b)).sum()) / np.sqrt((abs(a) ** 2).sum() * (abs(b) ** 2).sum())
    return dict(complex_correlation=float(rho), rms_vector=float(np.sqrt(np.mean(abs(o - m) ** 2))),
                corr_v=float(np.corrcoef(vo, vm)[0, 1]), mean_v=float(np.mean(vm)))


def fit(obs: pd.DataFrame, dr: pd.DataFrame, labels: list[str], sig_tot: float, sig_rad: float,
        check_k: float, decor_h: float) -> dict:
    sig = np.where(obs.kind == "total", sig_tot, sig_rad)
    d = (obs.y - obs.h_control).values
    ok = np.abs(d) <= check_k * sig if check_k > 0 else np.ones(len(d), bool)
    G = np.stack([(obs[f"h_{k}"] - obs.h_control).values for k in labels], 1)[ok]
    d, sig = d[ok], sig[ok]
    w = 1.0 / sig**2
    A = G.T @ (G * w[:, None]) + np.eye(len(labels))
    eta = np.linalg.solve(A, G.T @ (d * w))
    post = np.sqrt(np.diag(np.linalg.inv(A)))
    # inflation of R by the observations of one decorrelation time
    hours = obs.time[ok].nunique()
    infl = max(1.0, decor_h)
    A2 = G.T @ (G * (w / infl)[:, None]) + np.eye(len(labels))
    post2 = np.sqrt(np.diag(np.linalg.inv(A2)))
    eta2 = np.linalg.solve(A2, G.T @ (d * w / infl))
    single = {}
    for i, k in enumerate(labels):
        g = G[:, i]
        e = float((g * w) @ d / ((g * w) @ g + 1.0))
        single[k] = dict(eta=e, rms_after=float(np.sqrt(np.mean((d - e * g) ** 2))),
                         rms_response=float(np.sqrt(np.mean(g**2))))
    out = dict(labels=labels, n_obs=int(ok.sum()), n_rejected=int((~ok).sum()), hours=int(hours),
               rms_before=float(np.sqrt(np.mean(d**2))),
               rms_after=float(np.sqrt(np.mean((d - G @ eta) ** 2))),
               eta=dict(zip(labels, eta.tolist())), posterior_std=dict(zip(labels, post.tolist())),
               eta_inflated=dict(zip(labels, eta2.tolist())),
               posterior_std_inflated=dict(zip(labels, post2.tolist())), inflation=infl,
               single_parameter=single,
               response_correlation=np.corrcoef(G.T).round(3).tolist())
    if not dr.empty:
        gu = np.stack([(dr[f"u_{k}"] - dr.u_control).values for k in labels], 1)
        gv = np.stack([(dr[f"v_{k}"] - dr.v_control).values for k in labels], 1)
        out["drifters"] = dict(
            n=len(dr), observed_mean_v=float(dr.v_obs.mean()),
            control=drifter_stats(dr.u_obs, dr.v_obs, dr.u_control, dr.v_control),
            predicted=drifter_stats(dr.u_obs, dr.v_obs, dr.u_control + gu @ eta, dr.v_control + gv @ eta),
            **{k: drifter_stats(dr.u_obs, dr.v_obs, dr[f"u_{k}"], dr[f"v_{k}"]) for k in labels})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("control", type=Path)
    ap.add_argument("cases", nargs="+", help="perturbed case directory and label, as <dir>:<label>")
    ap.add_argument("--library", type=Path, required=True, help="library of oi_radar_analysis.py, for the faces")
    ap.add_argument("--window", default="jul26")
    ap.add_argument("--start", default="2026-07-06 00:00")
    ap.add_argument("--stop", default="2026-07-09 00:00")
    ap.add_argument("--sigma-total", type=float, default=0.15)
    ap.add_argument("--sigma-radial", type=float, default=0.12)
    ap.add_argument("--check-k", type=float, default=3.0)
    ap.add_argument("--decorrelation-hours", type=float, default=12.0,
                    help="observations of this many hours counted as one independent sample")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--refit", action="store_true", help="fit from the obs.csv and drifters.csv already written")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    cases = [(Path(c.rsplit(":", 1)[0]), c.rsplit(":", 1)[1]) for c in a.cases]
    labels = [lab for _, lab in cases]
    if a.refit:
        obs = pd.read_csv(a.out / "obs.csv", parse_dates=["time"])
        dr = pd.read_csv(a.out / "drifters.csv", parse_dates=["time"])
    else:
        lib = xr.open_dataset(a.library)
        obs, dr = collect(a.control, cases, lib, a.window, pd.Timestamp(a.start), pd.Timestamp(a.stop))
        obs.to_csv(a.out / "obs.csv", index=False)
        dr.to_csv(a.out / "drifters.csv", index=False)
    res = fit(obs, dr, labels, a.sigma_total, a.sigma_radial, a.check_k, a.decorrelation_hours)
    (a.out / "fit.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
