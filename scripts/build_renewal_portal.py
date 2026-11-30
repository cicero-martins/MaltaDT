"""Renewal page of the hindcast portal, from the fields of extract_renewal_fields.py.

The page is written to renewal/ beside the index of a hindcast portal and is
reached from its side panel. It shows, for the summer and the winter release
of 2026,

    the local renewal time of the FM tracers by harbour and of the offline
    D-Water Quality tracers by inlet, on the faces of the model;
    the FM tracers of the two harbours, mean over the column or in the top
    layer, hour by hour;
    a sample of the OpenDrift particles of the same release, hour by hour;
    the ERA5 wind of the forcing at the BLUE buoy, hour by hour;
    the fraction of each harbour and inlet still in place over the first
    15 days, from the FM tracers, the offline tracers and the particles.

The fields are drawn on the faces and extended to the coastline of the land
polygons, which the page receives with them. Faces whose tracer does not change
over the animation (enclosed by the thin dams of the breakwaters) and faces of a
harbour outside the release carry no renewal time.

The times by inlet rest on a horizontal dispersion that remains to be chosen
(docs/harbour_renewal_2026.md, Section 8) and the page labels them as
preliminary. The values by region are those of waq_renewal_summary.py.

Usage:
    python build_renewal_portal.py [--portal outputs/hindcast_portal/v03_3d20s_0722_0801_uv_thd]
        [--serve 8766]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parent))
import waq_renewal_summary as ws  # noqa: E402
from portal_nav import add_nav  # noqa: E402
from renewal_polygons import HARBOURS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "outputs" / "renewal_portal"
COAST = ROOT / "data" / "processed" / "malta_coastline_wgs84_open.gpkg"
INSIDE_M = 50.0         # m, a particle nearer than this to a face of its harbour is inside
SEASONS = {"summer": ("v03_3d20s_0615_0915_uv_thd_ren2_2026", "Summer 2026, release 25 June"),
           "winter": ("v03_3d20s_0101_0301_uv_thd_ren2_2026", "Winter 2026, release 11 January")}
BLUE = (14.5388, 35.9294)
REGION_KEYS = ["cMsida", "cPieta", "cManoel", "cMarsa", "cFrench", "cDockyard", "cKalkara",
               "cGHrest", "cMXrest"]        # order of REGIONS["inlets"] in build_renewal_waq.py


def season_wind(case: str, times) -> dict:
    """ERA5 wind of the forcing of a renewal run at the BLUE buoy, at the frames
    of the page (unix seconds), linear in time as the model reads it."""
    import xarray as xr

    t = pd.to_datetime(np.asarray(times), unit="s")
    out = {}
    for key, name in (("u10", "u"), ("v10", "v")):
        with xr.open_dataset(ROOT / "model" / "hindcast" / case / f"era5_{key}.nc") as ds:
            da = ds[key].interp(longitude=BLUE[0], latitude=BLUE[1]).interp(time=t)
            out[name] = [None if not np.isfinite(x) else round(float(x), 2) for x in da.values]
    return out


def region_table() -> dict:
    out = {}
    for s, (case, _) in SEASONS.items():
        w = pd.read_csv(ws.BASE / "waq_inlets" / f"{case}_regions.csv", index_col=0, parse_dates=True)
        fm = ws.fm_curves(case)
        out[s] = {"regions": {k: [round(ws.tau(w[f"{k}_own"]), 2), round(ws.tau(w[f"{k}_harbour"]), 2)]
                              for k in REGION_KEYS},
                  "harbours": {"gh": [round(ws.tau(fm.gh.dropna()), 2), round(ws.tau(w.gh_total), 2)],
                               "mx": [round(ws.tau(fm.mx.dropna()), 2), round(ws.tau(w.mx_total), 2)]}}
    return out


def tau_list(a: np.ndarray, skip: np.ndarray) -> list:
    return [None if s or not np.isfinite(v) else round(float(v), 2) for v, s in zip(a, skip)]


def skipped(z) -> np.ndarray:
    """Faces of a harbour enclosed by thin dams or outside the release of its tracer."""
    h = z["harbour"]
    own = np.where(h == 0, z["fm_gh_mean"], z["fm_mx_mean"])            # (frames, faces)
    still = (own.min(axis=0) == own.max(axis=0)) & (own[0] < 255)
    outside = own[0] < 125
    return (h >= 0) & (still | outside)


def land_rings(bbox, tol: float = 1e-5) -> list:
    """Exterior rings of the land polygons over the box, flat lon, lat lists."""
    x0, x1, y0, y1 = bbox
    land = gpd.read_file(COAST).to_crs(4326).clip(box(x0 - 0.01, y0 - 0.01, x1 + 0.01, y1 + 0.01))
    rings = []
    for geom in land.geometry:
        for poly in getattr(geom, "geoms", [geom]):
            if poly.geom_type != "Polygon":
                continue
            xy = np.asarray(poly.simplify(tol).exterior.coords)
            if len(xy) >= 4:
                rings.append([round(float(v), 6) for v in xy.ravel()])
    return rings


def outlines(geom: dict, tol: float = 2e-6) -> dict:
    """Rings of the union of the faces of each region and of each harbour, flat lon, lat lists."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    polys = []
    for x, y in zip(geom["nx"], geom["ny"]):
        ok = np.isfinite(x)
        polys.append(Polygon(np.c_[x[ok], y[ok]]))
    groups = {f"r{k}": geom["region"] == k for k in range(len(REGION_KEYS))}
    groups.update({"gh": geom["harbour"] == 0, "mx": geom["harbour"] == 1})
    out = {}
    for name, sel in groups.items():
        u = unary_union([polys[i].buffer(1e-7) for i in np.flatnonzero(sel)]).simplify(tol)
        rings = []
        for p in getattr(u, "geoms", [u]):
            for r in [p.exterior, *p.interiors]:
                if len(r.coords) >= 4:
                    rings.append([round(float(v), 6) for v in np.asarray(r.coords).ravel()])
        out[name] = rings
    return out


def curves(key: str, case: str, z) -> dict:
    """Fractions in place over the frames of the animation, three decimals."""
    t = pd.to_datetime(z["anim_time"], unit="s")
    out = {}

    def on_frames(s: pd.Series) -> list:
        x = (s.index - t[0]).total_seconds().values
        v = np.interp((t - t[0]).total_seconds().values, x, s.values, left=np.nan, right=np.nan)
        return [None if not np.isfinite(a) else round(float(a), 3) for a in v]

    fm = ws.fm_curves(case)
    out["fm_gh"], out["fm_mx"] = on_frames(fm.gh.dropna()), on_frames(fm.mx.dropna())
    w = pd.read_csv(ws.BASE / "waq_inlets" / f"{case}_regions.csv", index_col=0, parse_dates=True)
    for k in REGION_KEYS:
        out["waq_" + k] = on_frames(w[f"{k}_own"])
    # particles inside the harbour of their release, by the nearest face of the box
    bx = z["box"]
    lat0 = np.deg2rad(0.5 * (bx[2] + bx[3]))
    fx, fy = z["face_x"] * np.cos(lat0) * 111320.0, z["face_y"] * 111320.0
    tree = cKDTree(np.c_[fx, fy])
    h, ph = z["harbour"], z["pt_harbour"]
    for hk, hv in (("gh", 0), ("mx", 1)):
        sel = ph == hv
        frac = []
        for f in range(z["pt_x"].shape[0]):
            ix, iy = z["pt_x"][f, sel], z["pt_y"][f, sel]
            ok = ix != 65535
            lon = bx[0] + (bx[1] - bx[0]) * ix[ok] / 65534.0
            lat = bx[2] + (bx[3] - bx[2]) * iy[ok] / 65534.0
            d, j = tree.query(np.c_[lon * np.cos(lat0) * 111320.0, lat * 111320.0])
            frac.append(round(float(np.sum((d < INSIDE_M) & (h[j] == hv)) / sel.sum()), 3))
        out["pt_" + hk] = frac
    print(f"{key}: particles in place after 1, 3 and 7 days, "
          f"GH {out['pt_gh'][24]}, {out['pt_gh'][72]}, {out['pt_gh'][168]}, "
          f"MX {out['pt_mx'][24]}, {out['pt_mx'][72]}, {out['pt_mx'][168]}")
    return out


def write_season(key: str, case: str, data_dir: Path, geom_ref: dict | None) -> tuple[dict, dict]:
    z = np.load(SRC / f"{case}.npz")
    if geom_ref is not None:
        same = (z["face_x"].size == geom_ref["n"] and
                np.allclose(z["face_x"], geom_ref["fx"]) and np.allclose(z["face_y"], geom_ref["fy"]))
        if not same:
            raise SystemExit(f"faces of {case} differ from those of the other season")
    d = data_dir / key
    d.mkdir(parents=True, exist_ok=True)
    for name in ("fm_gh_mean", "fm_mx_mean", "fm_gh_top", "fm_mx_top", "pt_x", "pt_y", "pt_depth"):
        np.ascontiguousarray(z[name]).tofile(d / f"{name}.bin")
    np.ascontiguousarray(z["pt_harbour"]).tofile(d / "pt_harbour.bin")
    n_pt = int(z["pt_harbour"].size)
    skip = skipped(z)
    print(f"{key}: {int(skip.sum())} faces of the harbours without a renewal time, "
          f"{np.flatnonzero(skip).tolist()}")
    meta = {"frames": int(z["anim_time"].size), "time": [int(t) for t in z["anim_time"]],
            "pt_frames": int(z["pt_time"].size), "n_particles": n_pt,
            "skip": [int(i) for i in np.flatnonzero(skip)],
            "fm_tau": tau_list(z["fm_tau"], skip), "fm_tau_end": round(float(z["fm_tau_end"]), 1),
            "waq_tau_own": tau_list(z["waq_tau_own"], skip),
            "waq_tau_harbour": tau_list(z["waq_tau_harbour"], skip),
            "waq_tau_end": round(float(z["waq_tau_end"]), 1),
            "curves": curves(key, case, z)}
    geom = {"n": int(z["face_x"].size), "fx": z["face_x"], "fy": z["face_y"],
            "nx": z["node_x"], "ny": z["node_y"], "harbour": z["harbour"], "region": z["region"],
            "box": z["box"]}
    return meta, geom


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--portal", type=Path,
                    default=ROOT / "outputs" / "hindcast_portal" / "v03_3d20s_0722_0801_uv_thd")
    ap.add_argument("--serve", type=int, default=0, metavar="PORT")
    ap.add_argument("--page-only", action="store_true",
                    help="rewrite the page alone, the data written earlier being kept")
    args = ap.parse_args(argv)

    out = args.portal / "renewal"
    data = out / "data"
    if args.page_only:
        # the wind is added to the data written earlier
        meta = json.loads((data / "meta.json").read_text(encoding="utf-8"))
        for key, (case, _) in SEASONS.items():
            meta["seasons"][key]["wind"] = season_wind(case, meta["seasons"][key]["time"])
        (data / "meta.json").write_text(json.dumps(meta, separators=(",", ":")), encoding="utf-8")
        page = (Path(__file__).resolve().parent / "renewal_portal_page.html").read_text(encoding="utf-8")
        (out / "index.html").write_text(add_nav(page, "renewal", "../"), encoding="utf-8")
        print(f"wrote {out / 'index.html'}")
        return 0
    data.mkdir(parents=True, exist_ok=True)
    seasons, geom = {}, None
    for key, (case, label) in SEASONS.items():
        meta, g = write_season(key, case, data, geom)
        meta["label"] = label
        meta["wind"] = season_wind(case, meta["time"])
        seasons[key] = meta
        geom = geom or g
    # nodes of each face as float32 pairs, four per face, NaN for an absent fourth
    nodes = np.stack([geom["nx"], geom["ny"]], axis=-1).astype(np.float32)
    nodes.tofile(data / "nodes.bin")
    meta = {"n_faces": geom["n"], "nodes_per_face": int(nodes.shape[1]),
            "box": [float(v) for v in geom["box"]],
            "face_x": [round(float(v), 6) for v in geom["fx"]],
            "face_y": [round(float(v), 6) for v in geom["fy"]],
            "harbour": [int(v) for v in geom["harbour"]],
            "region": [int(v) for v in geom["region"]],
            "region_keys": REGION_KEYS + ["sea"],
            "region_labels": [ws.LABELS[k] for k in REGION_KEYS] + ["Open sea"],
            "harbours": {k: v for k, v in zip(("gh", "mx"), HARBOURS)},
            "land": land_rings(geom["box"]),
            "outlines": outlines(geom),
            "table": region_table(), "seasons": seasons}
    (data / "meta.json").write_text(json.dumps(meta, separators=(",", ":")), encoding="utf-8")
    page = (Path(__file__).resolve().parent / "renewal_portal_page.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(add_nav(page, "renewal", "../"), encoding="utf-8")
    size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) / 1e6
    print(f"wrote {out / 'index.html'}, {size:.1f} MB in all")
    if args.serve:
        from functools import partial
        from http.server import HTTPServer, SimpleHTTPRequestHandler
        handler = partial(SimpleHTTPRequestHandler, directory=str(args.portal))
        print(f"serving at http://localhost:{args.serve}/renewal/index.html")
        HTTPServer(("127.0.0.1", args.serve), handler).serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
