"""Fields of the renewal of the harbours for the renewal page of the hindcast portal.

For one season the script gathers, on the faces of the merged geometry whose
centre lies in the box of extract_harbour_currents_3d.py,

    the concentration of the FM tracers gh and mx, mean over the column and in
    the top layer, hour by hour over the first days of the release;
    the local renewal time of the FM tracers, the time at which the column mean
    of the tracer of its own harbour first falls below 1/e at each face of a
    harbour, over the whole run;
    the local renewal time of the offline D-Water Quality tracers by inlet,
    for the tracer of the region of each face and for the sum of the region
    tracers of its harbour;
    the positions of a sample of the OpenDrift particles of the same release,
    hour by hour over the same days.

The partitioned FM map is matched to the merged geometry of the D-Water
Quality output by the centres of the faces, each partition contributing the
faces it owns. Concentrations are stored as bytes, 0 to 250 for 0 to 1 and 255
for a dry face, and particle positions as 16-bit fractions of the box.

Usage, on simit-server, from ~/MaltaDT:
    python scripts/extract_renewal_fields.py v03_3d20s_0615_0915_uv_thd_ren2_2026
        [--days 15] [--particles 8000]
which writes outputs/renewal_portal/<case>.npz.
"""

from __future__ import annotations

import argparse
import glob
import sys
from pathlib import Path

import netCDF4
import numpy as np
import pandas as pd
import xarray as xr
from matplotlib.path import Path as MplPath
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_renewal_waq import REGIONS, read_hyd  # noqa: E402
from extract_harbour_currents_3d import BOX_LAT, BOX_LON  # noqa: E402
from renewal_polygons import HARBOURS  # noqa: E402
from renewal_waq_inlets import HARBOUR_OF, labels  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "model" / "hindcast"
E = np.exp(-1)
DRY = 255


def epoch(t: pd.DatetimeIndex) -> np.ndarray:
    """Seconds since 1970, whatever the resolution of the index."""
    return np.asarray((t - pd.Timestamp("1970-01-01")) // pd.Timedelta("1s"), dtype=np.int64)


def to_bytes(c: np.ndarray) -> np.ndarray:
    b = np.round(np.clip(c, 0.0, 1.0) * 250.0)
    return np.where(np.isfinite(c), b, DRY).astype(np.uint8)


class Crossing:
    """First time at which each series falls below 1/e, linearly interpolated."""

    def __init__(self, n: int):
        self.tau = np.full(n, np.nan)
        self.prev = None
        self.tprev = None

    def update(self, t: float, c: np.ndarray) -> None:
        if self.prev is not None:
            hit = np.isnan(self.tau) & (self.prev >= E) & (c < E)
            f = (self.prev[hit] - E) / (self.prev[hit] - c[hit])
            self.tau[hit] = self.tprev + f * (t - self.tprev)
        self.prev, self.tprev = c, t


def geometry(hyd_path: Path):
    hyd = read_hyd(hyd_path)
    with xr.open_dataset(hyd_path.parent / hyd["waqgeom-file"]) as g:
        x, y = g.mesh2d_face_x.values, g.mesh2d_face_y.values
        nodes = g["mesh2d_face_nodes"]
        start = int(nodes.attrs.get("start_index", 0))
        fn = nodes.values
        nx, ny = g.mesh2d_node_x.values, g.mesh2d_node_y.values
    box = (x >= BOX_LON[0]) & (x <= BOX_LON[1]) & (y >= BOX_LAT[0]) & (y <= BOX_LAT[1])
    sel = np.flatnonzero(box)
    fn = fn[sel]
    ok = np.isfinite(fn) & (fn >= start)
    idx = np.where(ok, fn, start).astype(np.int64) - start
    px = np.where(ok, nx[idx], np.nan)
    py = np.where(ok, ny[idx], np.nan)
    return hyd, sel, x[sel], y[sel], px, py


def fm_fields(case: str, fx, px, py, harbour, days: float):
    """Column-mean and top-layer tracers over the first days, and the local renewal time."""
    files = sorted(glob.glob(str(CASES / case / "output" / f"{case}_0*_map.nc")))
    # faces are matched by the centroid of their nodes, since the centre that FM
    # writes for a triangle is its circumcentre, up to 100 m from the centroid
    # on the transition triangles
    tree = cKDTree(np.c_[np.nanmean(px, axis=1), np.nanmean(py, axis=1)])
    parts = []
    for f in files:
        rank = int(f.split("_")[-2])
        with netCDF4.Dataset(f) as nc:
            v = nc.variables
            own = np.flatnonzero(np.asarray(v["mesh2d_flowelem_domain"][:]) == rank)
            x = np.nanmean(np.ma.filled(v["mesh2d_face_x_bnd"][:], np.nan), axis=1)[own]
            y = np.nanmean(np.ma.filled(v["mesh2d_face_y_bnd"][:], np.nan), axis=1)[own]
            d, k = tree.query(np.c_[x, y])
            m = d < 1e-6
            if m.any():
                parts.append((f, own[m], k[m]))
                if len(parts) == 1:
                    tv = v["time"]
                    times = pd.to_datetime([str(t) for t in netCDF4.num2date(
                        tv[:], tv.units, only_use_cftime_datetimes=False)])
                    dsig = np.diff(np.asarray(v["mesh2d_interface_sigma"][:]))
    matched = np.zeros(fx.size, bool)
    for _, _, k in parts:
        matched[k] = True
    print(f"FM faces matched in the box: {int(matched.sum())} of {fx.size}")

    step = pd.Timedelta(times[1] - times[0])
    stride = max(1, int(round(pd.Timedelta("1h") / step)))
    idx = np.arange(0, len(times), stride)
    t_days = np.asarray((times[idx] - times[0]).total_seconds() / 86400.0)
    nanim = int(np.searchsorted(t_days, days, side="right"))
    out = {f"fm_{k}_{w}": np.full((nanim, fx.size), DRY, np.uint8)
           for k in ("gh", "mx") for w in ("mean", "top")}
    cross = Crossing(fx.size)
    ncs = [(netCDF4.Dataset(f), o, k) for f, o, k in parts]
    try:
        for n, it in enumerate(idx):
            col = {"gh": np.full(fx.size, np.nan), "mx": np.full(fx.size, np.nan)}
            top = {"gh": np.full(fx.size, np.nan), "mx": np.full(fx.size, np.nan)}
            for nc, o, k in ncs:
                v = nc.variables
                wet = np.asarray(v["mesh2d_waterdepth"][it, :])[o] > 0.05
                for tr in ("gh", "mx"):
                    c = np.asarray(v[f"mesh2d_{tr}"][it, :, :])[o]          # (face, layer from the bottom)
                    col[tr][k] = np.where(wet, (c * dsig[None, :]).sum(1), np.nan)
                    top[tr][k] = np.where(wet, c[:, -1], np.nan)
            own = np.where(harbour == 0, col["gh"], np.where(harbour == 1, col["mx"], np.nan))
            cross.update(t_days[n], own)
            if n < nanim:
                for tr in ("gh", "mx"):
                    out[f"fm_{tr}_mean"][n] = to_bytes(col[tr])
                    out[f"fm_{tr}_top"][n] = to_bytes(top[tr])
            if n % 48 == 0:
                print(f"  FM {times[it]}", flush=True)
    finally:
        for nc, _, _ in ncs:
            nc.close()
    out["fm_tau"] = cross.tau.astype(np.float32)
    out["fm_tau_end"] = np.float32(t_days[-1])
    out["anim_time"] = epoch(times[idx[:nanim]])
    return out


def waq_fields(hyd: dict, hyd_path: Path, run: Path, sel, fx, fy):
    """Local renewal time of the offline tracers by region and by harbour."""
    regions = REGIONS["inlets"]
    names = list(regions)
    d = hyd_path.parent
    nper = int(hyd["number-water-quality-segments-per-layer"])
    nlay = int(hyd["number-water-quality-layers"])
    ref = pd.Timestamp(hyd["reference-time"][:8])
    lab = labels(fx, fy, regions)
    hb = np.array([HARBOUR_OF[n] for n in names] + ["sea"])[lab]
    vol = np.memmap(d / hyd["volumes-file"], mode="r",
                    dtype=np.dtype([("t", "<i4"), ("v", "<f4", nper * nlay)]))
    vt = np.asarray(vol["t"])
    nc = netCDF4.Dataset(run / "renewal_map.nc")
    tv = nc.variables["nTimesDlwq"]
    times = pd.to_datetime(netCDF4.num2date(tv[:], tv.units, only_use_cftime_datetimes=False)
                           .astype("datetime64[s]"))[:-1]
    t_days = np.asarray((times - times[0]).total_seconds() / 86400.0)
    own_x = Crossing(fx.size)
    hb_x = Crossing(fx.size)
    for i, t in enumerate(times):
        k = int(np.searchsorted(vt, int((t - ref).total_seconds())))
        v = np.asarray(vol["v"][k]).reshape(nlay, nper)[:, sel]
        vs = v.sum(0)
        good = vs > 0
        conc = {}
        for s in names:
            c = np.asarray(nc.variables[f"mesh2d_{s}"][i])[:, sel]
            c = np.where(np.abs(c) > 1e9, 0.0, c)
            conc[s] = np.where(good, (c * v).sum(0) / np.where(good, vs, 1), np.nan)
        own = np.full(fx.size, np.nan)
        harb = np.full(fx.size, np.nan)
        for j, s in enumerate(names):
            own[lab == j] = conc[s][lab == j]
        for h in HARBOURS:
            tot = sum(conc[s] for s in names if HARBOUR_OF[s] == h)
            harb[hb == h] = tot[hb == h]
        own_x.update(t_days[i], own)
        hb_x.update(t_days[i], harb)
        if i % 48 == 0:
            print(f"  WAQ {t}", flush=True)
    nc.close()
    return {"waq_tau_own": own_x.tau.astype(np.float32),
            "waq_tau_harbour": hb_x.tau.astype(np.float32),
            "waq_tau_end": np.float32(t_days[-1]), "region": lab.astype(np.int8)}


def particle_fields(case: str, anim_time: np.ndarray, n_keep: int, seed: int = 1):
    pdir = ROOT / "outputs" / "renewal" / case
    s = np.load(pdir / "seeds.npz")
    with xr.open_dataset(pdir / "particles_kzmap.nc") as ds:
        pt = epoch(pd.to_datetime(ds.time.values))
        it = np.searchsorted(pt, anim_time)
        it = it[(it < pt.size)]
        it = it[pt[it] == anim_time[:it.size]]
        rng = np.random.default_rng(seed)
        keep = np.sort(rng.choice(ds.sizes["trajectory"], size=min(n_keep, ds.sizes["trajectory"]),
                                  replace=False))
        lon = ds.lon.values[keep][:, it]
        lat = ds.lat.values[keep][:, it]
        z = ds.z.values[keep][:, it]
    fx_ = (lon - BOX_LON[0]) / (BOX_LON[1] - BOX_LON[0])
    fy_ = (lat - BOX_LAT[0]) / (BOX_LAT[1] - BOX_LAT[0])
    bad = ~(np.isfinite(fx_) & np.isfinite(fy_) & (fx_ >= 0) & (fx_ <= 1) & (fy_ >= 0) & (fy_ <= 1))
    q = lambda a: np.where(bad, 65535, np.round(np.clip(a, 0, 1) * 65534)).astype(np.uint16)
    depth = np.where(bad | ~np.isfinite(z), 255, np.clip(np.round(-z * 4), 0, 254)).astype(np.uint8)
    print(f"particles: {keep.size} of the release over {it.size} hours")
    return {"pt_x": q(fx_).T.copy(), "pt_y": q(fy_).T.copy(), "pt_depth": depth.T.copy(),
            "pt_harbour": s["harbour"][keep].astype(np.uint8), "pt_time": pt[it]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--days", type=float, default=15.0, help="length of the animations, days")
    ap.add_argument("--particles", type=int, default=8000, help="particles kept for the animation")
    ap.add_argument("--waq-run", default="waq_inlets", help="folder of the run by inlet in the case")
    args = ap.parse_args(argv)

    case_dir = CASES / args.case
    hyd_path = case_dir / f"DFM_DELWAQ_{args.case}" / f"{args.case}.hyd"
    hyd, sel, fx, fy, px, py = geometry(hyd_path)
    harbour = np.full(fx.size, -1, np.int8)
    for n, poly in enumerate(HARBOURS.values()):
        harbour[MplPath(poly).contains_points(np.c_[fx, fy]) & (harbour < 0)] = n
    print(f"{fx.size} faces in the box, {int((harbour >= 0).sum())} in the harbours")

    out = {"face_x": fx.astype(np.float32), "face_y": fy.astype(np.float32),
           "node_x": px.astype(np.float32), "node_y": py.astype(np.float32),
           "harbour": harbour, "box": np.array([*BOX_LON, *BOX_LAT])}
    out.update(fm_fields(args.case, fx, px, py, harbour, args.days))
    out.update(waq_fields(hyd, hyd_path, case_dir / args.waq_run, sel, fx, fy))
    out.update(particle_fields(args.case, out["anim_time"], args.particles))
    dest = ROOT / "outputs" / "renewal_portal" / f"{args.case}.npz"
    dest.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(dest, **out)
    print(f"wrote {dest}, {dest.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
