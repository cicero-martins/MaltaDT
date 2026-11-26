"""Renewal page of the hindcast portal, from the fields of extract_renewal_fields.py.

The page is written to renewal/ beside the index of a hindcast portal and is
reached from its side panel. It shows, for the summer and the winter release
of 2026,

    the local renewal time of the FM tracers by harbour and of the offline
    D-Water Quality tracers by inlet, on the faces of the model;
    the FM tracers of the two harbours, mean over the column or in the top
    layer, hour by hour;
    a sample of the OpenDrift particles of the same release, hour by hour.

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

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import waq_renewal_summary as ws  # noqa: E402
from renewal_polygons import HARBOURS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "outputs" / "renewal_portal"
SEASONS = {"summer": ("v03_3d20s_0615_0915_uv_thd_ren2_2026", "Summer 2026, release 25 June"),
           "winter": ("v03_3d20s_0101_0301_uv_thd_ren2_2026", "Winter 2026, release 11 January")}
REGION_KEYS = ["cMsida", "cPieta", "cManoel", "cMarsa", "cFrench", "cDockyard", "cKalkara",
               "cGHrest", "cMXrest"]        # order of REGIONS["inlets"] in build_renewal_waq.py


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


def tau_list(a: np.ndarray) -> list:
    return [None if not np.isfinite(v) else round(float(v), 2) for v in a]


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
    meta = {"frames": int(z["anim_time"].size), "time": [int(t) for t in z["anim_time"]],
            "pt_frames": int(z["pt_time"].size), "n_particles": n_pt,
            "fm_tau": tau_list(z["fm_tau"]), "fm_tau_end": round(float(z["fm_tau_end"]), 1),
            "waq_tau_own": tau_list(z["waq_tau_own"]),
            "waq_tau_harbour": tau_list(z["waq_tau_harbour"]),
            "waq_tau_end": round(float(z["waq_tau_end"]), 1)}
    geom = {"n": int(z["face_x"].size), "fx": z["face_x"], "fy": z["face_y"],
            "nx": z["node_x"], "ny": z["node_y"], "harbour": z["harbour"], "region": z["region"],
            "box": z["box"]}
    return meta, geom


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--portal", type=Path,
                    default=ROOT / "outputs" / "hindcast_portal" / "v03_3d20s_0722_0801_uv_thd")
    ap.add_argument("--serve", type=int, default=0, metavar="PORT")
    args = ap.parse_args(argv)

    out = args.portal / "renewal"
    data = out / "data"
    data.mkdir(parents=True, exist_ok=True)
    seasons, geom = {}, None
    for key, (case, label) in SEASONS.items():
        meta, g = write_season(key, case, data, geom)
        meta["label"] = label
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
            "table": region_table(), "seasons": seasons}
    (data / "meta.json").write_text(json.dumps(meta, separators=(",", ":")), encoding="utf-8")
    page = (Path(__file__).resolve().parent / "renewal_portal_page.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(page, encoding="utf-8")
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
