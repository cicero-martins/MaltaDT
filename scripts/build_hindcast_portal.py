"""Build the interactive map of a hindcast, in the form of the Stagnone portal.

The page and the regrid are those of build_longwave_portal.py, which imports
them unchanged from the StagnoneDT repository. A hindcast differs from a
long-wave scenario in four respects, which are set here:

- the source is the merged surface file of extract_surface_map.py, the top
  layer of a three-dimensional run, rather than a two-dimensional map;
- the layer that carries the wave height in the Stagnone portal carries the
  sea surface temperature, the currents being drawn as moving particles;
- the clock is the calendar date of the run, and the coarse grid covers
  domain B rather than the outer domain;
- the BLUE buoy is shown among the stations, and no bar of scenarios is added.

Usage:
    python build_hindcast_portal.py v03_3d20_0722_0801 [--serve 8765]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_longwave_portal as lw  # noqa: E402

# the regrid and the page of the Stagnone portal
sys.path.insert(0, str(lw.STAGNONE))

ROOT = lw.ROOT
OUT = ROOT / "outputs" / "hindcast_portal"
COAST = ROOT / "data" / "processed" / "malta_coastline_wgs84_open.gpkg"
COARSE_LON, COARSE_LAT, COARSE_STEP = (14.05, 15.00), (35.70, 36.30), 0.004
FINE_VELOCITY_RANGE = 0.15      # m/s, scale of the particles at harbour zoom
STATION_LABELS = dict(lw.STATION_LABELS, blue_buoy="BLUE buoy")

PAGE_TEXT = (
    ("<title>Stagnone Hydrodynamics</title>", "<title>Valletta hindcast</title>"),
    ('font-weight:600">Stagnone Hydrodynamics</div>',
     'font-weight:600">Valletta hindcast</div>'),
    ("<h1>WetWise Hydrodynamics</h1>", "<h1>Hindcast</h1>"),
    ("Stagnone di Marsala Digital Twin", "Valletta harbours and Malta Plateau, CMEMS and ERA5 forcing"),
    ("{key:'wl',  label:'Water Level',      unit:'m',   sym:true}",
     "{key:'wl',  label:'Water Level',      unit:'cm',  sym:true}"),
    ("{key:'hwav',label:'Wave Height',      unit:'m',   sym:false}",
     "{key:'hwav',label:'Sea Surface Temperature', unit:'°C', sym:false}"),
    ("setLoad(34,'Wave height...');", "setLoad(34,'Sea surface temperature...');"),
    ("'Lagoon detail - '", "'Harbour detail - '"),
    ("zoom in for lagoon detail", "zoom in for harbour detail"),
    ("water level (m)", "water level (cm)"),
    ("yaxis:{...ax,title:{text:'m',font:{size:9}}}", "yaxis:{...ax,title:{text:'cm',font:{size:9}}}"),
    ("island holes (including Isola della Scuola) and the offshore coverage are ",
     "islands, the breakwaters and the offshore coverage are "),
    # the lagoon page lists a turbidity entry with no tracer; no tracer is run here
    ("'<div class=\"li disabled\"><div class=\"li-row1\">'",
     "'<div class=\"li disabled\" style=\"display:none\"><div class=\"li-row1\">'"),
)


def regrid(case_dir: Path, case: str, out_dir: Path) -> None:
    import regrid_wetwise_source as rw
    import xarray as xr

    ds = xr.open_dataset(case_dir / "output" / f"{case}_surface_map.nc")
    wet = ds["mesh2d_waterdepth"].isel(time=0).values > lw.MIN_DEPTH
    dry = np.where(wet, 1.0, np.nan).astype(np.float32)
    data = {
        "mesh2d_s1": ds["mesh2d_s1"].values.astype(np.float32) * 100.0 * dry,     # cm
        "mesh2d_ucx": ds["mesh2d_ucx"].values.astype(np.float32) * dry,
        "mesh2d_ucy": ds["mesh2d_ucy"].values.astype(np.float32) * dry,
        "mesh2d_hwav": ds["mesh2d_tem1"].values.astype(np.float32) * dry,        # degC
    }
    xb, yb = ds["mesh2d_face_x_bnd"].values, ds["mesh2d_face_y_bnd"].values
    if "mesh2d_face_x" in ds.variables:
        cx, cy = ds["mesh2d_face_x"].values, ds["mesh2d_face_y"].values
    else:
        # mean of the face nodes, for a surface file written without the centres
        cx, cy = np.nanmean(xb, axis=1), np.nanmean(yb, axis=1)
    args = (cx, cy, xb, yb,
            ds["time"].values, data, out_dir)
    rw.regrid("coarse", COARSE_LON, COARSE_LAT, COARSE_STEP, *args)
    rw.regrid("fine", lw.FINE_LON, lw.FINE_LAT, lw.FINE_STEP, *args)


def start_index(times: list, hours: float) -> int:
    """Frame at which the page opens. The first output holds the level and
    temperature of the initial state and no current, a uniform map, so the page
    opens some hours later, once the fields and the particles carry the flow."""
    t = np.array(times, dtype="datetime64[m]")
    return int(min(np.searchsorted(t, t[0] + np.timedelta64(int(round(hours * 60)), "m")), t.size - 1))


def configure(case_dir: Path, out_dir: Path, kind: str = "hindcast"):
    """The builder of the Stagnone portal set for a case of this repository.

    The page of the Stagnone portal carries its own row of buttons between
    comments named portal-nav, of which the styles hold also those of its wind
    panel. Those comments are renamed before portal_nav.add_nav replaces the
    row, so that the panel keeps its styles. No frame is dropped at the start,
    the start being set afterwards by start_index, and no turbidity layer nor
    station record exists here.
    """
    import build_wetwise_hydrodynamics_demo as bw
    from portal_nav import add_nav

    meta_case = json.loads((case_dir / "case.json").read_text())
    page = bw.PAGE.replace("/* portal-nav */", "/* lagoon-nav */").replace("/* /portal-nav */",
                                                                           "/* /lagoon-nav */")
    for a, b in PAGE_TEXT:
        if a not in page:
            raise SystemExit(f"text not found in the page of the portal: {a}")
        page = page.replace(a, b)
    lw.COAST = COAST
    lw.COARSE_LON, lw.COARSE_LAT = COARSE_LON, COARSE_LAT
    lw.STATION_LABELS = STATION_LABELS
    bw.OUT_DIR, bw.DATA_DIR, bw.VEL_DIR = out_dir, out_dir / "data", out_dir / "data" / "vel"
    bw.CACHE = {"coarse": out_dir / "demo_coarse.nc", "fine": out_dir / "demo_fine.nc"}
    bw.TRACER_CACHE = {"coarse": out_dir / "none", "fine": out_dir / "none"}
    bw.HTML = out_dir / "index.html"
    # buttons between the pages of the portal, and the larger play button
    bw.PAGE = add_nav(page, kind, "../" if kind == "forecast" else "")
    bw.PAGE_KIND = kind
    bw.SKIP_FRAMES = 0
    bw.START_AVOID = None
    bw.ZOOM_FINE = lw.ZOOM_FINE
    bw.DEFAULT_CMAP = dict(lw.DEFAULT_CMAP, hwav="thermal")
    bw.LAGOON_STATS_BOX = lw.HARBOUR_STATS_BOX
    bw.STATIONS = lw.stations(case_dir)
    bw.load_station_obs = lambda *a: {name: None for name in bw.STATIONS}
    bw.load_wind = lambda times: None
    bw.build_land_geojson = lw.land_geojson
    bw.SRC_LABEL = meta_case["case"]
    bw.SRC_DESC = (f"{meta_case['start'][:10]} to {meta_case['stop'][:10]}, "
                   f"{meta_case['kmx']} layers, {meta_case.get('vertical', 'sigma').replace('_', ' ')}"
                   + (", CMEMS current at the boundary" if meta_case.get("boundary_velocity") else ""))
    return bw


def finish(out_dir: Path, start_t: int | None) -> dict:
    """Station names, opening frame and range of the particles in meta.json."""
    meta_path = out_dir / "data" / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    for key in ("sta_info", "sta_model", "sta_obs", "sta_label", "sta_mean"):
        if isinstance(meta.get(key), dict):
            meta[key] = {STATION_LABELS.get(k, k): v for k, v in meta[key].items()}
    if start_t is not None:
        meta["start_t"] = start_t
    fine = meta["grids"]["fine"]
    fine["range"]["vel"] = FINE_VELOCITY_RANGE
    fine["range_max"]["vel"] = max(fine["range_max"]["vel"], 4 * FINE_VELOCITY_RANGE)
    meta_path.write_text(json.dumps(meta), encoding="utf-8")
    return meta


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("case")
    ap.add_argument("--root", default="model/hindcast")
    ap.add_argument("--skip-regrid", action="store_true")
    ap.add_argument("--start-hours", type=float, default=12.0,
                    help="hours after the first output at which the page opens")
    ap.add_argument("--serve", type=int, default=0, metavar="PORT")
    args = ap.parse_args(argv)

    root = Path(args.root)
    case_dir = (root if root.is_absolute() else ROOT / root) / args.case
    out_dir = OUT / args.case
    out_dir.mkdir(parents=True, exist_ok=True)
    if not args.skip_regrid:
        regrid(case_dir, args.case, out_dir)
    bw = configure(case_dir, out_dir, "hindcast")
    bw.build()
    meta = json.loads((out_dir / "data" / "meta.json").read_text(encoding="utf-8"))
    finish(out_dir, start_index(meta["times"], args.start_hours))
    print(f"page written to {bw.HTML}")
    if args.serve:
        from functools import partial
        from http.server import HTTPServer

        import serve_wetwise as sv
        handler = partial(sv.NoCacheHandler, directory=str(out_dir))
        print(f"serving {out_dir} at http://localhost:{args.serve}")
        HTTPServer(("127.0.0.1", args.serve), handler).serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
