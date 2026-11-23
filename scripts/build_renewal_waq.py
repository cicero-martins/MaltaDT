"""D-Water Quality input for the renewal of the harbours, on the hydrodynamics of FM.

Conservative tracers are transported offline on the volumes, flows and vertical
diffusivity written by the renewal runs (waqInterval of 30 minutes) and merged
by waqmerge. Each region of renewal_polygons.py carries one tracer, 1 inside it
at the start and 0 elsewhere, and a last tracer stands for the sea, 1 outside
every region at the start and at the open boundary. The tracers sum to 1
everywhere, which checks the conservation of the transport, and the tracers of
the two harbours, released at the instant of the release of FM, check the
offline transport against the tracers gh and mx of the run.

A segment belongs to the first region whose polygon contains the centre of its
face, so that regions listed before others, the inlets before the harbours
that hold them, take their faces first and the regions remain disjoint.

Horizontal transport uses scheme 24 by default, flux corrected with a locally
varying implicitness, free of the Courant limit on the cells of 15 m. The
vertical dispersion is the eddy diffusivity of FM through the process VertDisp.

Adapted from StagnoneDT/scripts/build_renewal_waq.py, which builds the same
input for the basins of the lagoon.

Usage, on simit-server:
    python build_renewal_waq.py <hyd file> <run dir> --start 2026/06/25-00:00:00
        --stop 2026/09/15-00:00:00 [--regions harbours] [--scheme 24.70]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import xarray as xr
from matplotlib.path import Path as MplPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from renewal_polygons import HARBOURS, INLETS  # noqa: E402

# Substance names of the inlets, at most 20 characters for D-Water Quality
INLET_SUBSTANCES = {"Msida Creek": "cMsida", "Pieta Creek": "cPieta",
                    "Manoel Island": "cManoel", "Marsa": "cMarsa",
                    "French Creek": "cFrench", "Dockyard Creek": "cDockyard",
                    "Kalkara Creek": "cKalkara"}
REGIONS = {
    "harbours": {"cGH": HARBOURS["Grand Harbour"], "cMX": HARBOURS["Marsamxett"]},
    # the inlets first, so that the harbour tracers hold the rest of each harbour
    "inlets": {**{INLET_SUBSTANCES[k]: p for k, p in INLETS.items()},
               "cGHrest": HARBOURS["Grand Harbour"], "cMXrest": HARBOURS["Marsamxett"]},
}
SEA = "cSEA"


def read_hyd(path: Path) -> dict:
    keys = {}
    for line in path.read_text().splitlines():
        p = line.split(None, 1)
        if len(p) == 2:
            keys[p[0]] = p[1].strip().strip("'")
    return keys


def initial_fields(geom: Path, regions: dict, nlay: int) -> np.ndarray:
    """(substance, segment) initial concentrations, segments layer by layer from the top."""
    with xr.open_dataset(geom) as g:
        x, y = g.mesh2d_face_x.values, g.mesh2d_face_y.values
    free = np.ones(x.size, bool)
    face = []
    for name, poly in regions.items():
        inside = MplPath(poly).contains_points(np.c_[x, y]) & free
        free &= ~inside
        face.append(inside)
        print(f"{name}: {int(inside.sum())} faces")
    face.append(free)
    print(f"{SEA}: {int(free.sum())} faces of {x.size}")
    return np.tile(np.stack(face).astype(float), (1, nlay))


def block(values: np.ndarray, per_line: int = 20) -> str:
    return "\n".join(" ".join(f"{v:.0f}" for v in values[i:i + per_line])
                     for i in range(0, values.size, per_line))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("hyd", type=Path)
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--start", required=True, help="yyyy/mm/dd-hh:mm:ss")
    ap.add_argument("--stop", required=True, help="yyyy/mm/dd-hh:mm:ss")
    ap.add_argument("--regions", default="harbours", choices=sorted(REGIONS))
    ap.add_argument("--step", default="0000500", help="ddhhmmss")
    ap.add_argument("--output-step", default="0010000", help="ddhhmmss")
    ap.add_argument("--scheme", default="24.70",
                    help="integration option; 15.70 is implicit upwind of first order")
    ap.add_argument("--dispersion", type=float, default=1.0,
                    help="horizontal dispersion in m2/s; the FM runs use dicouv = 0.1")
    ap.add_argument("--dispersion-file", type=Path,
                    help="dispersion per exchange from build_waq_dispersion.py, applied to "
                         "every substance in place of --dispersion")
    args = ap.parse_args(argv)

    regions = REGIONS[args.regions]
    substances = list(regions) + [SEA]
    hyd = read_hyd(args.hyd)
    d = args.hyd.parent.resolve()
    f = {k: f"'{d / hyd[k]}'" for k in ("volumes-file", "areas-file", "flows-file", "pointers-file",
                                         "lengths-file", "vert-diffusion-file", "attributes-file",
                                         "horizontal-surfaces-file", "waqgeom-file")}
    nper = int(hyd["number-water-quality-segments-per-layer"])
    nlay = int(hyd["number-water-quality-layers"])
    nseg = nper * nlay
    nq1 = int(hyd["number-horizontal-exchanges"])
    nq3 = int(hyd["number-vertical-exchanges"])
    poi = np.fromfile(d / hyd["pointers-file"], dtype=np.int32).reshape(-1, 4)
    nbnd = int(-poi[:, :2].min()) if poi[:, :2].min() < 0 else 0
    print(f"{nseg} segments in {nlay} layers, {nq1} + {nq3} exchanges, {nbnd} boundary segments")
    init = initial_fields(d / hyd["waqgeom-file"], regions, nlay)
    if init.shape[1] != nseg:
        raise SystemExit(f"{init.shape[1]} initial values for {nseg} segments")

    run = args.run_dir
    run.mkdir(parents=True, exist_ok=True)
    with open(run / "initials.inc", "w") as fh:
        for name, v in zip(substances, init):
            fh.write(f"INITIALS\n'{name}'\nALL\nDATA\n{block(v)}\n")
    bnd_lines = "\n".join(f"'{i}' 'bnd{i}' 'sea'" for i in range(1, nbnd + 1))
    sea_values = " ".join(["0.0"] * len(regions) + ["1.0"])
    bnd_data = ("ITEM\n'sea'\nCONCENTRATIONS\n" + " ".join(f"'{s}'" for s in substances)
                + f"\nDATA\n{sea_values}\n") if nbnd else ""
    subs = "\n".join(f"{i:4d}  '{s}'" for i, s in enumerate(substances, 1))
    zmodel = (f"MULTIGRID\n  ZMODEL NOLAY {nlay}\nEND_MULTIGRID\n"
              if any(k.startswith("z-layers") for k in hyd) else "")
    out = f"{args.start} {args.stop} {args.output_step}"
    if args.dispersion_file:
        ndisp = (" 1 ; number of dispersion arrays\n 'HorDisp'\n"
                 + " ".join(["1"] * len(substances)) + " ; array of each substance")
        # the binary file takes the place of the constant dispersions, which
        # D-Water Quality then does not read
        disp_block = f" -2 ; first dispersion option, binary file\n'{args.dispersion_file.resolve()}'"
    else:
        ndisp = " 0 ; number of dispersion arrays"
        disp_block = (" 1  ; first dispersion option nr\n"
                      " 1.0 1.0 1.0   ; scale factors in three directions\n"
                      f" {args.dispersion} 0.0 0.0   ; dispersion in x, y and z directions")

    inp = f"""1000 132 ';'    ; width of input and output, comment
;
; Type of DELWAQ input file:
; DELWAQ_VERSION_4.91
; Option for printing the report: verbose
; PRINT_OUTPUT_OPTION_4
;
; first block: identification
'Renewal of the Valletta harbours'
'Conservative tracers of the regions {args.regions} and of the sea'
'{hyd['hydrodynamic-file']}'
'T0: {hyd['reference-time'][:4]}.{hyd['reference-time'][4:6]}.{hyd['reference-time'][6:8]} 00:00:00  (scu=       1s)'
;
 {len(substances)}  0    ; number of active and inactive substances
{subs}
;
#1 ; delimiter for the first block
;
; second block of model input (timers)
 86400 'ddhhmmss' 'ddhhmmss' ; system clock in sec, aux in days
 {args.scheme}    ; integration option
 {args.start}  ; start time
 {args.stop}  ; stop time
 0        ; constant timestep
 {args.step}  ; time step
;
 1     ; monitoring points/areas used
 0     ; number of monitoring points/areas
 2     ; monitoring transects not used
;
 {out}  ; monitoring
 {out}  ; map, dump
 {out}  ; history
;
#2 ; delimiter for the second block
;
; third block of model input (grid layout)
UGRID {f['waqgeom-file']}
 {nseg}  ; number of segments
{zmodel} 2    ; grid layout not used
;
INCLUDE {f['attributes-file']}  ; attributes file
;
-2  ; first volume option
{f['volumes-file']}  ; volumes file
;
#3 ; delimiter for the third block
;
; fourth block of model input (transport)
 {nq1}  ; exchanges in direction 1
 0  ; exchanges in direction 2
 {nq3}  ; exchanges in direction 3
;
{ndisp}
 0 ; number of velocity arrays
;
 1  ; first form is used for input
 0  ; exchange pointer option
{f['pointers-file']}  ; pointers file
;
{disp_block}
;
 -2  ; first area option
{f['areas-file']}  ; area file
;
 -2  ; first flow option
{f['flows-file']}  ; flow file
;
 1  ; length vary
 0  ; length option
{f['lengths-file']}  ; length file
;
#4 ; delimiter for the fourth block
;
; fifth block of model input (boundary conditions)
{bnd_lines}
;
 0 ; no Thatcher-Harleman time lags
;
{bnd_data}
#5 ; delimiter for the fifth block
;
; sixth block of model input (discharges, withdrawals, waste loads)
 0 ; number of waste loads
#6 ; delimiter for the sixth block
;
; seventh block of model input (process parameters)
CONSTANTS 'ONLY_ACTIVE' DATA 1.0
CONSTANTS 'ACTIVE_VertDisp' DATA 1.0
PARAMETERS 'Surf' ALL BINARY_FILE {f['horizontal-surfaces-file']}
SEG_FUNCTIONS 'VertDisper' LINEAR ALL BINARY_FILE {f['vert-diffusion-file']}
#7 ; delimiter for the seventh block
;
; eighth block of model input (initial conditions)
 MASS/M2 ; unit for inactive substances
INCLUDE 'initials.inc'
#8 ; delimiter for the eighth block
;
; ninth block of model input (output)
 1 ; conditions follow
 2 ; all substances and extra output, monitor
 0 ; number of extra variables
 2 ; all substances and extra output, grid
 0
 2 ; history
 0
 2 ; map
 0
 1 ; binary history file on
 1 ; binary map file on
 1 ; nefis history file on
 1 ; nefis map file on
#9 ; delimiter for the ninth block
;
; tenth block of model input (statistics)
#10 ; delimiter for the tenth block
"""
    (run / "renewal.inp").write_text(inp)
    print(f"wrote {run / 'renewal.inp'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
