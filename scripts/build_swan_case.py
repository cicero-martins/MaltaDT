"""SWAN coupling added to a D-Flow FM case written by build_hindcast_v02.py.

The case directory receives a wave/ directory with the nested SWAN grids of
size_swan_nests.py (outer at 1200 m, coastal at 250 m and, with --harbour,
harbour at 50 m), their bed levels from the nodes of the flow mesh, the MDW
file, the TPAR boundary files of the outer grid from the CMEMS Mediterranean
wave product and a locations file at the BLUE buoy and the harbour mouths.
The MDU receives the [Waves] block, the communication interval and the
classic NetCDF format. The coupled DIMR configuration is written on simit by
run_fm_simit.sh, which recognises a case with a wave/ directory, since the
list of processes depends on the partitioning made there.

The MDW follows the coupled configuration of StagnoneDT (stationary mode
under DIMR, Komen whitecapping, JONSWAP bed friction, dissipation-based 3D
wave forces) with 36 directions and 32 frequencies from 0.04 Hz, as stated in
docs/swan_nested_grids.md. The directional spreading of the boundary spectra
is the power 4 of the StagnoneDT boundaries, a working value.

    python build_swan_case.py <case dir> [--harbour] [--interval 600]
"""
from __future__ import annotations

try:
    import pip_system_certs.wrapt_requests  # noqa: F401
except ImportError:
    pass

import argparse
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import size_swan_nests as sn  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ENV = ROOT.parent / "StagnoneDT" / ".env"
WAVE_RAW = ROOT / "data" / "raw" / "cmems_waves"
REANALYSIS_ID = "med-hcmr-wav-rean-h"
FORECAST_ID = "cmems_mod_med_wav_anfc_4.2km_PT1H-i"
DIR_SPREAD = 4.0            # power of the cosine spreading, working value
LAND_DEPTH = -99.0          # value of a dry point in the .dep files
SEGMENTS = 4                # boundary segments per side of the outer grid
LOCATIONS = {"BLUE": sn.BLUE, "gh_mouth_off": (14.5300, 35.9060),
             "mx_mouth_off": (14.5180, 35.9090), "sliema_off": (14.5080, 35.9180),
             "outer_ne": (14.6500, 35.9700)}


def load_env(path: Path) -> None:
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def download_waves(t0: pd.Timestamp, t1: pd.Timestamp) -> Path:
    """Hourly VHM0, VTPK and VMDR over the outer grid, reanalysis first."""
    lo0, lo1, la0, la1, _ = sn.GRIDS["outer"]
    out = WAVE_RAW / f"medsea_wav_{t0:%Y%m%d}_{t1:%Y%m%d}.nc"
    if out.exists():
        return out
    import copernicusmarine
    load_env(ENV)
    WAVE_RAW.mkdir(parents=True, exist_ok=True)
    kw = dict(variables=["VHM0", "VTPK", "VMDR"], minimum_longitude=lo0 - 0.1,
              maximum_longitude=lo1 + 0.1, minimum_latitude=la0 - 0.1, maximum_latitude=la1 + 0.1,
              start_datetime=f"{t0:%Y-%m-%dT%H:%M:%S}", end_datetime=f"{t1:%Y-%m-%dT%H:%M:%S}",
              output_directory=str(WAVE_RAW), output_filename=out.name,
              username=os.environ["CMEMS_USERNAME"], password=os.environ["CMEMS_PASSWORD"])
    for ds_id in (REANALYSIS_ID, FORECAST_ID):
        try:
            copernicusmarine.subset(dataset_id=ds_id, **kw)
            ds = xr.open_dataset(out)
            t = pd.to_datetime(ds.time.values)
            ds.close()
            if t[0] <= t0 and t[-1] >= t1:
                print(f"waves from {ds_id}: {t[0]} to {t[-1]}")
                return out
            print(f"{ds_id} covers {t[0]} to {t[-1]} only")
            out.unlink()
        except Exception as exc:  # noqa: BLE001
            print(f"{ds_id} failed: {exc}")
    sys.exit("no CMEMS wave product covers the run")


def write_grd(path: Path, lon: np.ndarray, lat: np.ndarray) -> None:
    """Delft3D RGF grid in spherical coordinates, nodes in rows of constant latitude."""
    def rows(values):
        out = []
        for n, row in enumerate(values, start=1):
            chunks = [row[i:i + 5] for i in range(0, row.size, 5)]
            for k, ch in enumerate(chunks):
                head = f" ETA={n:5d}" if k == 0 else " " * 10
                out.append(head + "".join(f"{v:18.10e}" for v in ch))
        return out
    LON, LAT = np.meshgrid(lon, lat)
    lines = ["Coordinate System = Spherical", f"{lon.size:8d}{lat.size:8d}", " 0 0 0"]
    path.write_text("\n".join(lines + rows(LON) + rows(LAT)) + "\n")


def write_dep(path: Path, depth: np.ndarray) -> None:
    """Depth at the grid nodes, positive down, with the extra row and column
    of the Delft3D format; dry points carry LAND_DEPTH."""
    d = np.full((depth.shape[0] + 1, depth.shape[1] + 1), LAND_DEPTH)
    d[:-1, :-1] = np.where(np.isfinite(depth), depth, LAND_DEPTH)
    lines = []
    for row in d:
        for i in range(0, row.size, 12):
            lines.append("".join(f"{v:17.7e}" for v in row[i:i + 12]))
    path.write_text("\n".join(lines) + "\n")


def boundary_segments(nx: int, ny: int):
    """Segments of the four sides in grid indices (0-based), with their side."""
    segs = []
    def split(n):
        edges = np.linspace(0, n - 1, SEGMENTS + 1).round().astype(int)
        return list(zip(edges[:-1], edges[1:]))
    for k, (a, b) in enumerate(split(ny)):
        segs.append((f"west_{k + 1}", 0, a, 0, b))
        segs.append((f"east_{k + 1}", nx - 1, a, nx - 1, b))
    for k, (a, b) in enumerate(split(nx)):
        segs.append((f"south_{k + 1}", a, 0, b, 0))
        segs.append((f"north_{k + 1}", a, ny - 1, b, ny - 1))
    return segs


def tpar_series(ds: xr.Dataset, lon: float, lat: float) -> pd.DataFrame:
    """Series at the nearest sea cell of the wave product."""
    lon_name = "longitude" if "longitude" in ds.dims else "lon"
    lat_name = "latitude" if "latitude" in ds.dims else "lat"
    hs = ds["VHM0"]
    valid = hs.notnull().mean("time") > 0.9
    LON, LAT = np.meshgrid(ds[lon_name].values, ds[lat_name].values)
    dist = np.hypot((LON - lon) * np.cos(np.radians(lat)), LAT - lat)
    dist[~valid.values] = np.inf
    j, i = np.unravel_index(np.argmin(dist), dist.shape)
    pt = ds.isel({lat_name: j, lon_name: i})
    df = pd.DataFrame({"hs": pt["VHM0"].values, "tp": pt["VTPK"].values, "dir": pt["VMDR"].values},
                      index=pd.to_datetime(pt.time.values)).dropna()
    return df


def write_tpar(path: Path, df: pd.DataFrame) -> None:
    lines = ["TPAR"] + [f"{t:%Y%m%d.%H%M} {r.hs:7.3f} {r.tp:6.2f} {r.dir:7.2f} {DIR_SPREAD:5.2f}"
                        for t, r in df.iterrows()]
    path.write_text("\n".join(lines) + "\n")


def mdw_text(case: str, refdate: pd.Timestamp, grids: list, segs: list, interval: float) -> str:
    # FlowBedLevel = 1 takes the bed of FM where its mesh lies and keeps the .dep of
    # the SWAN grid elsewhere. With 2 the bed of FM is extended over the points it
    # does not cover, the islands being holes of the FM mesh, so that Malta and Gozo
    # become water on every SWAN grid and the waves from the north-west cross them.
    domains = []
    for k, name in enumerate(grids):
        nest = f"   NestedInDomain        = {k}\n" if k else ""
        domains.append(f"""[Domain]
   Grid                  = swan_{name}.grd
   BedLevel              = swan_{name}.dep
   DirSpace              = circle
   NDir                  = 36
   StartDir              = 0.0
   EndDir                = 0.0
   FreqMin               = 0.04
   FreqMax               = 1.0
   NFreq                 = 32
{nest}   Output                = true
   FlowBedLevel          = 1
   FlowWaterLevel        = 2
   FlowVelocity          = 2
   FlowWind              = 2
""")
    bounds = [f"""[Boundary]
   Name             = {name}
   Definition       = grid-coordinates
   StartCoordM      = {m0}
   EndCoordM        = {m1}
   StartCoordN      = {n0}
   EndCoordN        = {n1}
   SpectrumSpec     = from file
   Spectrum         = {name}.bnd
""" for name, m0, n0, m1, n1 in segs]
    return f"""[WaveFileInformation]
   FileVersion           = 02.00

[General]
   ProjectName           = valletta
   ProjectNr             = 01
   Description           = Valletta nested SWAN, {", ".join(grids)}, coupled to {case}
   OnlyInputVerify       = false
   SimMode               = stationary
   DirConvention         = nautical
   ReferenceDate         = {refdate:%Y-%m-%d}
   WindSpeed             = 0.00
   WindDir               = 0.00

[TimePoint]
   Time                  = 0.0000000e+000
   WaterLevel            = 0.0000000e+000
   VelocityX             = 0.0000000e+000
   VelocityY             = 0.0000000e+000

[Constants]
   WaterLevelCorrection  = 0.0
   Gravity               = 9.81
   WaterDensity          = 1025.0
   NorthDir              = 90.0
   MinimumDepth          = 0.05

[Processes]
   GenModePhys           = 3
   Breaking              = true
   BreakAlpha            = 1.0
   BreakGamma            = 0.73
   Triads                = false
   TriadsAlpha           = 0.1
   TriadsBeta            = 2.2
   WaveSetup             = false
   BedFriction           = jonswap
   BedFricCoef           = 0.067
   Diffraction           = false
   DiffracCoef           = 0.2
   DiffracSteps          = 5
   DiffracProp           = true
   WindGrowth            = true
   WhiteCapping          = Komen
   Quadruplets           = true
   Refraction            = true
   FreqShift             = true
   WaveForces            = dissipation 3d

[Numerics]
   DirSpaceCDD           = 0.5
   FreqSpaceCSS          = 0.5
   RChHsTm01             = 0.02
   RChMeanHs             = 0.02
   RChMeanTm01           = 0.02
   PercWet               = 98.0
   MaxIter               = 15

[Output]
   TestOutputLevel       = 0
   TraceCalls            = false
   UseHotFile            = true
   WriteCOM              = true
   MapWriteInterval      = 60.0
   COMWriteInterval      = {interval / 60.0:.1f}
   MapWriteNetCDF        = true
   COMFile               = ../output/{case}_com.nc
   LocationFile          = valletta_wave_locs.loc
   WriteTable            = true

""" + "\n".join(domains) + "\n" + "".join(bounds)


def patch_mdu(mdu: Path, interval: float) -> None:
    s = mdu.read_text()
    if "[Waves]" not in s:
        s = s.replace("[Time]", "[Waves]\nwaveModelNr           = 3\nhminlw                = 0.1\n"
                                "rouWav                = FR84\ngammaX                = 1.0\n\n[Time]", 1)
    s = re.sub(r"(?mi)^(comInterval|ncFormat|wrihis_waves)\s*=.*\n", "", s)
    s = s.replace("[Output]\n", f"[Output]\ncomInterval           = {interval:.1f}\nncFormat              = 3\n"
                                "wrihis_waves          = 1\n", 1)
    mdu.write_text(s)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("case_dir", type=Path)
    ap.add_argument("--harbour", action="store_true", help="add the harbour grid at 50 m")
    ap.add_argument("--interval", type=float, default=600.0, help="coupling interval, s")
    a = ap.parse_args(argv)
    d = a.case_dir.resolve()
    case = d.name
    mdu = d / f"{case}.mdu"
    s = mdu.read_text()
    refdate = pd.Timestamp(re.search(r"(?m)^refDate\s*=\s*(\d{8})", s).group(1))
    tstart = float(re.search(r"(?m)^tStart\s*=\s*([\d.]+)", s).group(1))
    tstop = float(re.search(r"(?m)^tStop\s*=\s*([\d.]+)", s).group(1))
    if tstart != 0.0:
        sys.exit("the coupled case needs tStart = 0, build it with --refdate at its start")
    t0, t1 = refdate - pd.Timedelta("1h"), refdate + pd.Timedelta(seconds=tstop) + pd.Timedelta("1h")

    grids = ["outer", "coastal"] + (["harbour"] if a.harbour else [])
    w = d / "wave"
    w.mkdir(exist_ok=True)
    import geopandas as gpd
    from shapely.ops import unary_union
    sn.COAST = unary_union(list(gpd.read_file(sn.COASTLINE).geometry))
    interp, _ = sn.bed_level_sampler(d / re.search(r"(?m)^netFile\s*=\s*(\S+)", s).group(1))
    shapes = {}
    for name in grids:
        lo0, lo1, la0, la1, dx = sn.GRIDS[name]
        lon, lat = sn.grid_axes(lo0, lo1, la0, la1, dx)
        LON, LAT = np.meshgrid(lon, lat)
        bl = interp(LON, LAT)
        wet = sn.wet_mask(LON, LAT, bl)
        write_grd(w / f"swan_{name}.grd", lon, lat)
        write_dep(w / f"swan_{name}.dep", np.where(wet, -bl, np.nan))
        shapes[name] = (lon.size, lat.size)
        print(f"{name}: {lon.size} x {lat.size} nodes, {int(wet.sum())} wet")

    nx, ny = shapes["outer"]
    segs = boundary_segments(nx, ny)
    ds = xr.open_dataset(download_waves(t0, t1))
    lo0, lo1, la0, la1, _ = sn.GRIDS["outer"]
    lon, lat = sn.grid_axes(lo0, lo1, la0, la1, sn.GRIDS["outer"][4])
    for name, m0, n0, m1, n1 in segs:
        df = tpar_series(ds, float(lon[(m0 + m1) // 2]), float(lat[(n0 + n1) // 2]))
        df = df[(df.index >= t0) & (df.index <= t1)]
        write_tpar(w / f"{name}.bnd", df)
        print(f"  {name:8s} Hs {df.hs.min():.2f} to {df.hs.max():.2f} m, Tp {df.tp.median():.1f} s, "
              f"dir {df.dir.median():.0f}, {len(df)} h")
    ds.close()
    (w / "valletta_wave_locs.loc").write_text(
        "".join(f"{x:12.6f} {y:12.6f} {n}\n" for n, (x, y) in LOCATIONS.items()))
    (w / "valletta.mdw").write_text(mdw_text(case, refdate, grids, segs, a.interval))
    patch_mdu(mdu, a.interval)
    (w / "COUPLING").write_text(f"interval {a.interval:.0f}\ntstop {tstop:.0f}\n")
    print(f"wave directory written in {w}, coupling every {a.interval:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
