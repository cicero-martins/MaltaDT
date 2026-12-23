"""Build and run a hindcast on mesh v02 forced by CMEMS and ERA5.

The open boundary is weakly reflective (Riemann), forced by the CMEMS sea
surface height of the analysis-forecast product at 15 minutes, which carries the
tide. The sea surface height is interpolated to the nodes of the boundary
polyline and shifted by one uniform offset, its mean over the run along the
boundary, since the CMEMS height is referred to the state of rest of NEMO and
the bathymetry to a surface near mean sea level, and no tide gauge records the
window to fix the relation between the two. In three dimensions salinity and
temperature enter at the boundary from the daily CMEMS fields, of the
reanalysis to 2025 and of the analysis-forecast product in 2026, and the
initial three-dimensional fields are those of the first day, read through the
nudging file with iniWithNudge = 2, which initialises without nudging.

The surface is forced by hourly ERA5, wind at 10 m and mean sea level pressure,
and in three dimensions dew point, air temperature, cloud cover, net solar and
downward thermal radiation for the composite heat flux model. With
--boundary-velocity the daily CMEMS current enters as advection velocity at the
boundary, written by write_uv_boundary, since dfm_tools.cmems_nc_to_bc fails on
the vector quantity against hydrolib-core 1.0.

With
--viscosity-velocity C the horizontal eddy viscosity of momentum is set face by
face to C times the face size, the square root of its area, and no less than
the uniform vicouv (write_viscosity), so that the 1920 m faces offshore, where
the uniform value of 0.1 m2/s damps little at the scale of the face, take
some 20 m2/s for C = 0.01 m/s while the 15 m faces of the harbours keep 0.15.
--momentum-filter sets the HorizontalMomentumFilter of FM, which the user
manual of FM 2026.01 (Section 10.8.4) gives against oscillations from face to
face of the vertical and horizontal velocity, --anti-creep the approximation of
the horizontal gradients of Stelling and van Kester (1994) on sigma layers
(Section 10.8.3), and --checkerboard-monitor writes the indicator of such
oscillations to the history file.

With --tracers one passive tracer per harbour is released at the start, at a
concentration of 1 inside the polygons of renewal_polygons.py and 0 elsewhere
and at the open boundary, the Eulerian counterpart of the particles of
renewal_opendrift.py. --map-turbulence adds the vertical eddy viscosity and
diffusivity of the k-epsilon model to the map, --rst-interval writes restart
files, and --waq-interval the hydrodynamics read by D-Water Quality offline.

A run is divided in two with --stop-at and --restart-from. Both cases are built
over the same --start and --stop, so that the forcing and the offset of the sea
surface height are the same. The first ends at --stop-at, and the second
starts there from the restart file of the first, with the smoothing of the
boundary signal set to zero and without the initial fields of CMEMS. Both
cases take the same --waq-interval, zero or not, since that output changes the
numbering of the flow nodes and a partitioned run refuses a restart file whose
numbering differs. Tracers declared in the second case alone are released at
the restart, after the spin-up of the first.

The cycles of the daily forecast (build_forecast_forcing.py) restart one from
another, so they share a reference date (--refdate) and the offset of the sea
surface height of the cycle they start from (--zos-offset), and their cases
are written under model/forecast (--out-root).

Stations are the points of build_longwave_scenario.py inside domain B,
together with the BLUE buoy, each in the nearest cell whose nodes all lie below
MIN_STATION_DEPTH.

Usage:
    python build_hindcast_v02.py --kmx 0 --start 2025-07-22 --stop 2025-07-24 --tag tf0
    python build_hindcast_v02.py --kmx 20 --start 2025-07-22 --stop 2025-08-01
    python build_hindcast_v02.py --kmx 20 --vertical sigma_stretched --boundary-velocity \\
        --start 2026-05-17 --stop 2026-05-22 --forcing 2026-05 --tag _uv_thd_2026
    python build_hindcast_v02.py --kmx 20 --vertical sigma_stretched --boundary-velocity \\
        --start 2026-06-15 --stop 2026-09-15 --forcing 2026-summer --tag _renewal \\
        --map-interval 1800 --map-turbulence --tracers --rst-interval 864000 \\
        --waq-interval 1800 --no-run
"""

from __future__ import annotations

try:
    import pip_system_certs.wrapt_requests  # noqa: F401
except ImportError:
    pass

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_longwave_scenario as bl  # noqa: E402
from renewal_polygons import HARBOURS, TRACERS  # noqa: E402

ROOT = bl.ROOT
MESH_VERSION = "v03"
MESH = ROOT / "data" / "processed" / f"mesh_{MESH_VERSION}"
NAME = f"malta_{MESH_VERSION}"
CMEMS = ROOT / "data" / "raw" / "cmems_2025-07"
ERA5 = ROOT / "data" / "raw" / "era5_2025-07"
OUT = ROOT / "model" / "hindcast"
REFDATE = pd.Timestamp("2025-07-01")
BLUE = (14.5388, 35.9294)
DROP_POINTS = ("shelf_60km_up", "shelf_30km_up", "sicily_coast")
# Vertical discretisation, working values
STRETCH_TOP_PERCENT = 1.0     # top sigma layer, per cent of the column
NUM_TOP_SIG = 5               # z-sigma: sigma layers on top
DZ_TOP = 1.0                  # m, z-layer thickness near the surface
DZ_UNIFORM_ABOVE = -10.0      # m, level above which z-layers are uniform
SIGMA_GROWTH = 1.2            # growth of z-layer thickness below that level

# ERA5 short name, FM quantity, needed in 2D
METEO = [
    ("u10", "windx", True), ("v10", "windy", True), ("msl", "airpressure", True),
    ("d2m", "dewpoint", False), ("t2m", "airtemperature", False),
    ("tcc", "cloudiness", False), ("ssr", "solarradiation", False),
    ("strd", "longwaveradiation", False),
]


def sec(t: pd.Timestamp) -> float:
    return (t - REFDATE).total_seconds()


def boundary_geometry(d: Path, pts: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Depth of the nearest network node (at least 5 m) and inward unit normal at each boundary node.

    The inward normal is the perpendicular to the local tangent of the polyline
    turned towards its centroid, in a frame scaled by the cosine of the latitude.
    """
    net = xr.open_dataset(d / f"{NAME}_net.nc")
    nx, ny, nz = net.mesh2d_node_x.values, net.mesh2d_node_y.values, net.mesh2d_node_z.values
    scale = np.cos(np.radians(pts[:, 1].mean()))
    near = (((pts[:, :1] - nx[None]) * scale) ** 2 + (pts[:, 1:2] - ny[None]) ** 2).argmin(1)
    depth = np.maximum(-nz[near], 5.0)
    x, y = pts[:, 0] * scale, pts[:, 1]
    tx, ty = np.gradient(x), np.gradient(y)
    norm = np.hypot(tx, ty)
    nxn, nyn = -ty / norm, tx / norm
    flip = nxn * (x.mean() - x) + nyn * (y.mean() - y) < 0
    return depth, np.where(flip, -nxn, nxn), np.where(flip, -nyn, nyn)


def normal_current(d: Path, pts: np.ndarray, times, hourly: bool = False) -> np.ndarray:
    """Depth-mean CMEMS current normal to the boundary, inward, times sqrt(H/g); (time, node), m.

    FM closes the Riemann boundary as zeta = 2 zeta_b - zeta_0 - sqrt(H/g) u_n, with
    u_n the inward normal velocity, so that a level zeta beside a steady current
    u_n through the boundary asks for zeta_b = (zeta + sqrt(H/g) u_n) / 2. The term
    returned is that addition to the level, to be scaled by the same factor. The
    current is averaged over the CMEMS levels above the bed of the model at the
    node, H being the depth of the nearest node of the network, and the inward
    normal is the perpendicular to the polyline that points to its centroid.
    """
    if hourly:
        cur = xr.open_dataset(next(CMEMS.glob("cmems-currents-1h_*.nc")))
        uo, vo = cur.uo, cur.vo
    else:
        uo = xr.open_dataset(next(CMEMS.glob("cmems_uo_*.nc"))).uo
        vo = xr.open_dataset(next(CMEMS.glob("cmems_vo_*.nc"))).vo
    depth, nxn, nyn = boundary_geometry(d, pts)
    nodes = dict(longitude=xr.DataArray(pts[:, 0], dims="p"), latitude=xr.DataArray(pts[:, 1], dims="p"))
    z = uo.depth.values
    edges = np.r_[0.0, 0.5 * (z[1:] + z[:-1]), z[-1]]
    # thickness of each CMEMS level above the bed of the model, by node
    thick = np.clip(np.minimum(edges[None, 1:], depth[:, None]) - edges[None, :-1], 0, None)
    mean = []
    for da in (uo, vo):
        da = da.interpolate_na("longitude", fill_value="extrapolate").interpolate_na(
            "latitude", fill_value="extrapolate")
        a = da.interp(**nodes).transpose("time", "p", "depth").values
        w = np.where(np.isfinite(a), thick[None], 0.0)
        mean.append(np.nansum(a * w, 2) / w.sum(2))
    un = mean[0] * nxn[None] + mean[1] * nyn[None]
    if np.isnan(un).any():
        raise RuntimeError("current missing at boundary nodes")
    un = xr.DataArray(un, dims=("time", "p"), coords=dict(time=uo.time.values)).interp(
        time=times, kwargs=dict(fill_value="extrapolate")).values
    return un * np.sqrt(depth / 9.81)[None]


def write_riemann(d: Path, start: pd.Timestamp, stop: pd.Timestamp, factor: float = 0.5,
                  current: bool = False, hourly: bool = False, offset: float | None = None,
                  tilt: tuple[float, float] = (0.0, 0.0),
                  uniform: tuple[float, float] = (0.0, 0.0)) -> float:
    """Riemann boundary from the CMEMS sea surface height; returns the offset removed.

    With current set, the depth-mean CMEMS current normal to the boundary enters
    the value through normal_current, so that the transport through the boundary
    is prescribed beside the level.

    The two perturbations serve the estimation of boundary parameters from the
    radar currents (Green's functions). tilt adds a plane to the level, in metres
    per 100 km towards the north and towards the east, zero at the centroid of
    the boundary nodes. uniform adds to the value the term of a steady eastward
    and northward depth-mean current, in m/s, through the boundary, as
    normal_current does for the CMEMS current.
    """
    pts = np.loadtxt(d / f"{NAME}_bnd.pli", skiprows=2)
    ds = xr.open_dataset(next(CMEMS.glob("cmems_zos_*.nc")))
    zos = ds.zos.sel(time=slice(start - pd.Timedelta(hours=1), stop + pd.Timedelta(hours=1)))
    # fill the land cells of the 4.2 km grid along each row and column before interpolating
    zos = zos.interpolate_na("longitude", fill_value="extrapolate").interpolate_na(
        "latitude", fill_value="extrapolate")
    zb = zos.interp(longitude=xr.DataArray(pts[:, 0], dims="p"),
                    latitude=xr.DataArray(pts[:, 1], dims="p")).load()
    if np.isnan(zb.values).any():
        raise RuntimeError("sea surface height missing at boundary nodes")
    if offset is None:
        offset = float(zb.sel(time=slice(start, stop)).mean())
    zb = zb - offset
    if any(tilt):
        lat0, lon0 = pts[:, 1].mean(), pts[:, 0].mean()
        ykm = (pts[:, 1] - lat0) * 111.32
        xkm = (pts[:, 0] - lon0) * 111.32 * np.cos(np.radians(lat0))
        plane = (tilt[0] * ykm + tilt[1] * xkm) / 100.0
        zb = zb + xr.DataArray(plane, dims="p")
        print(f"level tilted by {tilt[0]:+.3f} m/100 km northward and {tilt[1]:+.3f} m/100 km eastward, "
              f"{plane.min():+.3f} to {plane.max():+.3f} m along the boundary")
    zb = factor * zb
    if any(uniform):
        depth, nxn, nyn = boundary_geometry(d, pts)
        add = factor * (uniform[0] * nxn + uniform[1] * nyn) * np.sqrt(depth / 9.81)
        print(f"Riemann value, term of a uniform current {uniform[0]:+.3f}, {uniform[1]:+.3f} m/s: "
              f"{add.min():+.3f} to {add.max():+.3f} m")
        zb = zb + xr.DataArray(add, dims="p")
    if current:
        add = factor * normal_current(d, pts, zb.time.values, hourly)
        print(f"Riemann value, term of the normal current: mean {add.mean():+.3f} m, "
              f"std {add.std():.3f} m, range {add.min():+.3f} to {add.max():+.3f} m")
        zb = zb + add
    minutes = (pd.to_datetime(zb.time.values) - REFDATE).total_seconds() / 60.0
    with open(d / f"{NAME}_bnd.bc", "w") as f:
        f.write("[General]\nfileVersion = 1.01\nfileType    = boundConds\n\n")
        for p in range(pts.shape[0]):
            f.write(f"[Forcing]\nname              = {NAME}_bnd_{p + 1:04d}\n"
                    "function          = timeseries\ntimeInterpolation = linear\n"
                    "quantity          = time\n"
                    f"unit              = minutes since {REFDATE:%Y-%m-%d %H:%M:%S}\n"
                    "quantity          = riemannbnd\nunit              = m\n")
            for t, v in zip(minutes, zb.values[:, p]):
                f.write(f"{t:.1f} {v:.4f}\n")
            f.write("\n")
    return offset


def write_ts_boundary(d: Path, start: pd.Timestamp, stop: pd.Timestamp) -> list[str]:
    """Salinity and temperature at the boundary through dfm_tools; returns ext blocks."""
    import dfm_tools as dfmt
    import hydrolib.core.dflowfm as hcdfm

    ext = hcdfm.ExtModel()
    dfmt.cmems_nc_to_bc(ext_new=ext, list_quantities=["salinitybnd", "temperaturebnd"],
                        tstart=start.floor("D"), tstop=stop.ceil("D"),
                        file_pli=str(d / f"{NAME}_bnd.pli"),
                        dir_pattern=str(CMEMS / "cmems_{ncvarname}_*.nc"), dir_output=str(d),
                        refdate_str=f"minutes since {REFDATE:%Y-%m-%d %H:%M:%S} +00:00")
    blocks = []
    for quantity in ("salinitybnd", "temperaturebnd"):
        bc = next(d.glob(f"{quantity}_*.bc"))
        if "nan" in bc.read_text().lower():
            raise RuntimeError(f"missing values in {bc.name}")
        blocks.append(f"[Boundary]\nquantity     = {quantity}\n"
                      f"locationFile = {NAME}_bnd.pli\nforcingFile  = {bc.name}\n")
    return blocks


def write_uv_boundary(d: Path, start: pd.Timestamp, stop: pd.Timestamp, hourly: bool = False) -> str:
    """Advection velocity at the boundary from the CMEMS currents; returns the ext block.

    The daily means are read by default. With hourly set, the hourly means of
    the analysis-forecast product (download_cmems_hindcast.py --currents-hourly)
    are read instead, since a daily mean smooths current maxima lasting hours.

    The vector part of dfmt.cmems_nc_to_bc fails against hydrolib-core 1.0, so
    the t3d file is written here in the layout of the scalar files, with the
    two components interleaved by level. Land and bed gaps of the 4.2 km grid
    are filled as for the initial fields, downward from the deepest value and
    then horizontally, before the bilinear interpolation to the nodes.
    """
    from dfm_tools.xarray_helpers import interpolate_na_multidim

    pts = np.loadtxt(d / f"{NAME}_bnd.pli", skiprows=2)
    if hourly:
        cur = xr.open_dataset(next(CMEMS.glob("cmems-currents-1h_*.nc")))
        uo, vo = cur.uo, cur.vo
    else:
        uo = xr.open_dataset(next(CMEMS.glob("cmems_uo_*.nc"))).uo
        vo = xr.open_dataset(next(CMEMS.glob("cmems_vo_*.nc"))).vo
    window = slice(start.floor("D"), stop.ceil("D"))
    nodes = dict(longitude=xr.DataArray(pts[:, 0], dims="p"),
                 latitude=xr.DataArray(pts[:, 1], dims="p"))
    comp = []
    for da in (uo, vo):
        da = da.sel(time=window)
        da = interpolate_na_multidim(da, ["depth"])
        da = interpolate_na_multidim(da, ["latitude", "longitude"])
        comp.append(da.interp(**nodes).transpose("p", "time", "depth").values)
    u, v = comp
    if np.isnan(u).any() or np.isnan(v).any():
        raise RuntimeError("current missing at boundary nodes")
    times = pd.to_datetime(uo.sel(time=window).time.values)
    minutes = (times - REFDATE).total_seconds() / 60.0
    levels = " ".join(f"{-z:.4f}" for z in uo.depth.values)
    nz = uo.sizes["depth"]
    header = "".join(f"quantity          = {c}\nunit              = m s-1\n"
                     f"vertPositionIndex = {k}\n" for k in range(1, nz + 1) for c in ("ux", "uy"))
    name = f"uxuyadvectionvelocitybnd_CMEMS_{NAME}_bnd.bc"
    with open(d / name, "w") as f:
        f.write("[General]\nfileVersion = 1.01\nfileType    = boundConds\n\n")
        for p in range(pts.shape[0]):
            f.write(f"[Forcing]\nname              = {NAME}_bnd_{p + 1:04d}\n"
                    "function          = t3d\noffset            = 0.0\nfactor            = 1.0\n"
                    f"vertPositions     = {levels}\nvertInterpolation = linear\n"
                    "vertPositionType  = ZDatum\ntimeInterpolation = linear\n"
                    "quantity          = time\n"
                    f"unit              = minutes since {REFDATE:%Y-%m-%d %H:%M:%S} +00:00\n"
                    "vector            = uxuyadvectionvelocitybnd:ux,uy\n" + header)
            for it, t in enumerate(minutes):
                row = np.empty(2 * nz)
                row[0::2], row[1::2] = u[p, it], v[p, it]
                f.write(f"{t:.1f} " + " ".join(f"{x:.4f}" for x in row) + "\n")
            f.write("\n")
    return (f"[Boundary]\nquantity     = uxuyadvectionvelocitybnd\n"
            f"locationFile = {NAME}_bnd.pli\nforcingFile  = {name}\n")


def write_initial_ts(d: Path, start: pd.Timestamp) -> str:
    """Three-dimensional initial salinity and temperature, as in dfmt.cmems_nc_to_ini."""
    from dfm_tools.xarray_helpers import interpolate_na_multidim

    so = xr.open_dataset(next(CMEMS.glob("cmems_so_*.nc")))
    th = xr.open_dataset(next(CMEMS.glob("cmems_thetao_*.nc")))
    ds = so[["so"]].assign(thetao=th["thetao"])
    t0 = ds.time.sel(time=start, method="pad").values
    ds = ds.sel(time=slice(t0, None)).isel(time=slice(0, 2))
    for v in ds.data_vars:
        ds[v] = interpolate_na_multidim(ds[v], ["depth"])
        ds[v] = interpolate_na_multidim(ds[v], ["latitude", "longitude"])
    name = f"nudge_salinity_temperature_{start:%Y-%m-%d}.nc"
    ds.to_netcdf(d / name)
    return ("QUANTITY=nudge_salinity_temperature\n"
            f"FILENAME={name}\nFILETYPE=11\nMETHOD=3\nOPERAND=O\n")


def write_viscosity(d: Path, velocity: float, floor: float = 0.1) -> str:
    """Horizontal eddy viscosity proportional to the size of each face, as samples
    at the face centres, interpolated by FM to the links (old external forcing)."""
    import xugrid as xu

    grid = xu.open_dataset(d / f"{NAME}_net.nc").ugrid.grid
    xy = grid.face_node_coordinates                      # (face, node, 2), NaN where absent
    lat0 = np.nanmean(xy[:, :, 1])
    x = xy[:, :, 0] * 111320.0 * np.cos(np.radians(lat0))
    y = xy[:, :, 1] * 111320.0
    ok = np.isfinite(x)
    n = ok.sum(axis=1)
    rows = np.arange(len(n))
    # the shoelace formula over the nodes present, the last node closing on the first
    xn, yn = np.roll(x, -1, axis=1), np.roll(y, -1, axis=1)
    xn[rows, n - 1], yn[rows, n - 1] = x[rows, 0], y[rows, 0]
    area = 0.5 * np.abs(np.nansum(np.where(ok, x * yn - xn * y, 0.0), axis=1))
    nu = np.maximum(velocity * np.sqrt(area), floor)
    cx, cy = grid.face_x, grid.face_y
    np.savetxt(d / "viscosity.xyz", np.c_[cx, cy, nu], fmt="%.6f %.6f %.3f")
    print(f"viscosity {velocity} m/s times the face size: {nu.min():.2f} to {nu.max():.1f} m2/s, "
          f"median {np.median(nu):.2f}")
    return ("QUANTITY=horizontaleddyviscositycoefficient\n"
            "FILENAME=viscosity.xyz\nFILETYPE=7\nMETHOD=5\nOPERAND=O\n")


def write_tracers(d: Path, start: pd.Timestamp, stop: pd.Timestamp) -> tuple[str, list[str]]:
    """Passive tracers of the harbours; returns the initial blocks and the boundary blocks.

    Each tracer starts at 1 inside its polygon over the whole column and at 0
    elsewhere, and enters at 0 through the open boundary, so that the mass left
    inside the polygon measures the renewal of the water present at the start.
    """
    pts = np.loadtxt(d / f"{NAME}_bnd.pli", skiprows=2)
    minutes = [(t - REFDATE).total_seconds() / 60.0
               for t in (start - pd.Timedelta(days=1), stop + pd.Timedelta(days=1))]
    initial, boundary = [], []
    for key, harbour in TRACERS.items():
        poly = HARBOURS[harbour]
        with open(d / f"tracer_{key}.pol", "w") as f:
            f.write(f"{key}\n{len(poly)} 2\n")
            for lon, lat in poly:
                f.write(f"{lon:.6f} {lat:.6f}\n")
        initial.append(f"QUANTITY=initialtracer{key}\nFILENAME=tracer_{key}.pol\n"
                       "FILETYPE=10\nMETHOD=4\nOPERAND=O\nVALUE=1.0\n")
        with open(d / f"tracerbnd{key}.bc", "w") as f:
            f.write("[General]\nfileVersion = 1.01\nfileType    = boundConds\n\n")
            for p in range(pts.shape[0]):
                f.write(f"[Forcing]\nname              = {NAME}_bnd_{p + 1:04d}\n"
                        "function          = timeseries\ntimeInterpolation = linear\n"
                        "quantity          = time\n"
                        f"unit              = minutes since {REFDATE:%Y-%m-%d %H:%M:%S}\n"
                        f"quantity          = tracerbnd{key}\nunit              = -\n"
                        f"{minutes[0]:.1f} 0.0\n{minutes[1]:.1f} 0.0\n\n")
        boundary.append(f"[Boundary]\nquantity     = tracerbnd{key}\n"
                        f"locationFile = {NAME}_bnd.pli\nforcingFile  = tracerbnd{key}.bc\n")
    return "\n".join(initial), boundary


def write_meteo(d: Path, start: pd.Timestamp, stop: pd.Timestamp, three_d: bool,
                wind_scale: float = 1.0, wind_rotate: float = 0.0) -> list[str]:
    """ERA5 surface forcing; returns the ext blocks.

    wind_scale multiplies the wind at 10 m and wind_rotate turns it
    anticlockwise by that many degrees, the perturbations used to estimate a
    correction of the wind from the radar currents (Green's functions).
    """
    blocks = []
    wind = {}
    window = slice(start - pd.Timedelta(hours=2), stop + pd.Timedelta(hours=2))
    for key, quantity, in_2d in METEO:
        if not (in_2d or three_d):
            continue
        files = sorted(ERA5.glob(f"era5_{key}_*.nc"))
        if not files:
            raise FileNotFoundError(f"no ERA5 file for {key}")
        ds = xr.open_mfdataset(files, combine="by_coords") if len(files) > 1 else xr.open_dataset(files[0])
        if "valid_time" in ds.dims:
            ds = ds.rename(valid_time="time")
        ds = ds.drop_vars([c for c in ("number", "expver") if c in ds.variables])
        ds = ds.sel(time=window).sortby("latitude")
        da = ds[key].load()
        if key in ("d2m", "t2m"):
            da, units = da - 273.15, "C"
        elif key == "tcc":
            da, units = da * 100.0, "%"
        elif key in ("ssr", "strd"):
            # hourly accumulation to a mean flux; net solar raised by the 6 per
            # cent that D-Flow FM subtracts for reflection, as dfm_tools does
            da, units = da / 3600.0, "W m-2"
            if key == "ssr":
                da = da / 0.94
        else:
            units = da.attrs.get("units", "")
        if key in ("u10", "v10") and (wind_scale != 1.0 or wind_rotate != 0.0):
            wind[key] = da
            if len(wind) < 2:
                other = "v10" if key == "u10" else "u10"
                f2 = sorted(ERA5.glob(f"era5_{other}_*.nc"))
                o = xr.open_mfdataset(f2, combine="by_coords") if len(f2) > 1 else xr.open_dataset(f2[0])
                if "valid_time" in o.dims:
                    o = o.rename(valid_time="time")
                wind[other] = o.sel(time=window).sortby("latitude")[other].load()
            th = np.radians(wind_rotate)
            u, v = wind["u10"], wind["v10"]
            da = wind_scale * (u * np.cos(th) - v * np.sin(th) if key == "u10" else u * np.sin(th) + v * np.cos(th))
            print(f"{key} scaled by {wind_scale} and turned {wind_rotate:+.1f} degrees anticlockwise")
        da.attrs = dict(long_name=ds[key].attrs.get("long_name", key), units=units)
        out = xr.Dataset({key: da.astype("float32")})
        out["time"].attrs.update(standard_name="time")
        out["latitude"].attrs.update(standard_name="latitude", units="degrees_north", axis="Y")
        out["longitude"].attrs.update(standard_name="longitude", units="degrees_east", axis="X")
        name = f"era5_{key}.nc"
        out.to_netcdf(d / name, encoding={"time": {"units": f"hours since {REFDATE:%Y-%m-%d %H:%M:%S}"},
                                          key: {"_FillValue": None}})
        blocks.append(f"[Meteo]\nquantity            = {quantity}\nforcingFile         = {name}\n"
                      f"forcingVariableName = {key}\nforcingFileType     = netcdf\n"
                      "interpolationMethod = linearSpaceTime\noperand             = O\n")
    return blocks


def write_stations(d: Path) -> dict:
    # stations() also places the two points on the track of a heading, dropped here
    saved = dict(bl.POINTS)
    bl.POINTS = {"blue_buoy": BLUE, **saved}
    try:
        st, _ = bl.stations(d / f"{NAME}_net.nc", 0.0)
    finally:
        bl.POINTS = saved
    for k in DROP_POINTS:
        st.pop(k, None)
    with open(d / "stations_obs.xyn", "w") as f:
        for key, (lon, lat, moved) in st.items():
            f.write(f"{lon:.6f} {lat:.6f} '{key}'\n")
            print(f"  station {key:15s} {lon:.4f} E {lat:.4f} N, {moved:6.0f} m from the point")
    return st


def vertical_keys(args) -> tuple[str, str]:
    """Geometry and numerics keys of the vertical discretisation.

    sigma: kmx sigma layers of equal thickness.
    sigma_stretched: kmx sigma layers whose thickness grows geometrically from
    STRETCH_TOP_PERCENT of the column at the surface toward the bed.
    zsigma: NumTopSig sigma layers above z-layers of DZ_TOP down to
    DZ_UNIFORM_ABOVE, growing by SIGMA_GROWTH below it, as recommended in the
    D-Flow FM manual (Section 10.4) for water deeper than about a kilometre;
    the number of layers is recounted by FM from the deepest cell.
    """
    if args.vertical == "sigma":
        return f"kmx                   = {args.kmx}\nlayerType             = 1\n", ""
    if args.vertical == "sigma_stretched":
        import numpy as np
        from scipy.optimize import brentq
        n, top = args.kmx, STRETCH_TOP_PERCENT
        r = brentq(lambda q: top * (q ** n - 1) / (q - 1) - 100.0, 1.0001, 2.0)
        pct = top * r ** np.arange(n)[::-1]          # listed from the bed to the surface
        # FM requires the percentages to add up to 100 as written, so the
        # rounding residual goes into the bed layer, the thickest
        pct = np.round(pct * 100.0 / pct.sum(), 3)
        pct[0] = round(100.0 - pct[1:].sum(), 3)
        coef = " ".join(f"{x:.3f}" for x in pct)
        return (f"kmx                   = {n}\nlayerType             = 1\n"
                f"stretchType           = 1\nstretchCoef           = {coef}\n"), ""
    if args.vertical == "zsigma":
        geom = (f"kmx                   = {args.kmx}\nlayerType             = 2\n"
                f"numTopSig             = {NUM_TOP_SIG}\nnumTopSigUniform      = 0\n"
                f"dzTop                 = {DZ_TOP}\nfloorLevTopLay        = {-DZ_TOP}\n"
                f"dzTopUniAboveZ        = {DZ_UNIFORM_ABOVE}\n"
                f"sigmaGrowthFactor     = {SIGMA_GROWTH}\n")
        return geom, "keepZLayeringAtBed    = 2\nzlayercenterbedvel    = 1\n"
    raise ValueError(args.vertical)


def write_mdu(d: Path, case: str, args, start, stop, three_d: bool, ext_old: bool) -> None:
    run_start, run_stop, restart = start, stop, ""
    if args.stop_at:
        run_stop = pd.Timestamp(args.stop_at)
    if args.restart_from:
        run_start = pd.Timestamp(args.restart_time)
        # FM inserts the rank of each partition before the date of the name
        restart = ("\n[Restart]\n"
                   f"restartFile           = ../{args.restart_from}/output/"
                   f"{args.restart_from}_{run_start:%Y%m%d_%H%M%S}_rst.nc\n"
                   f"restartDateTime       = {run_start:%Y%m%d%H%M%S}\n")
    tlfsmo = 0.0 if args.restart_from else args.tlfsmo
    vert_geom, vert_num = vertical_keys(args) if three_d else ("kmx                   = 0\n", "")
    thd_line = (f"thinDamFile           = {NAME}_thd.pli\n"
                if (d / f"{NAME}_thd.pli").exists() else "")
    physics_3d = f"""salinity              = 1
temperature           = 5
iniWithNudge          = {0 if args.restart_from else 2}
backgroundSalinity    = 38.0
backgroundWaterTemperature = 25.0
secchiDepth           = {args.secchi:.1f}
idensform             = 2
""" if three_d else "salinity              = 0\ntemperature           = 0\n"
    numerics_3d = """turbulenceModel       = 3
turbulenceAdvection   = 3
vertAdvTypSal         = 4
vertAdvTypTem         = 4
""" + (f"vertAdvTypMom         = {args.vert_adv_mom}\n" if args.vert_adv_mom is not None else "") \
        + (f"HorizontalMomentumFilter = {args.momentum_filter}\n" if args.momentum_filter else "") \
        + ("AntiCreep             = 1\n" if args.anti_creep else "") \
        + ("CheckerboardMonitor   = 1\n" if args.checkerboard_monitor else "") \
        + vert_num if three_d else ""
    (d / f"{case}.mdu").write_text(f"""# Hindcast {case}, written by build_hindcast_v02.py.
[General]
fileVersion           = 1.09
fileType              = modelDef
program               = D-Flow FM
autoStart             = 2
pathsRelativeToParent = 0

[Geometry]
netFile               = {NAME}_net.nc
{thd_line}bedLevType           = 3
waterLevIni           = 0.0
{vert_geom}angLat                = 36.0
angLon                = 14.5

[Numerics]
CFLMax                = {args.cfl_max}
advecType             = 33
timeStepType          = 2
tlfSmo                = {tlfsmo:.1f}
{numerics_3d}
[Physics]
unifFrictCoef         = 0.023
unifFrictType         = 1
vicouv                = 0.1
dicouv                = 0.1
smagorinsky           = 0.2
rhomean               = 1025.0
ag                    = 9.81
tidalForcing          = {args.tidal_forcing}
{physics_3d}
[Wind]
iCdTyp                = 2
CdBreakpoints         = 0.00063 0.00723
windSpeedBreakpoints  = 0.0 100.0
rhoAir                = 1.2
pavBnd                = {args.pavbnd:.1f}
pavIni                = 0.0
Wind_eachstep         = 1

[Time]
refDate               = {REFDATE:%Y%m%d}
tUnit                 = S
dtUser                = 60.0
dtMax                 = {args.dt_max:.1f}
{f"autoTimeStep          = {args.auto_timestep}{chr(10)}" if args.auto_timestep is not None else ""}dtInit                = 1.0
tStart                = {sec(run_start):.1f}
tStop                 = {sec(run_stop):.1f}
{restart}
[External Forcing]
extForceFile          = {"initial.ext" if ext_old else ""}
extForceFileNew       = forcing.ext

[Output]
outputDir             = output
obsFile               = stations_obs.xyn
hisInterval           = 60.0
mapInterval           = {args.map_interval:.1f}
wrimap_velocity_vector = 1
wrimap_upward_velocity_component = 0
wrimap_taucurrent     = 0
wrimap_chezy          = 0
# Fields on the edges and of turbulence make two thirds of a three-dimensional
# map and are not used by the analysis or the portal. The fields of turbulence
# return with --map-turbulence, for the vertical diffusivity of the renewal
wrimap_velocity_component_u0 = 0
wrimap_velocity_component_u1 = 0
wrimap_flow_flux_q1   = 0
wrimap_horizontal_viscosity_viu = 0
wrimap_horizontal_diffusivity_diu = 0
wrimap_turbulence     = {int(args.map_turbulence)}
wrimap_velocity_magnitude = 0
wrimap_waterlevel_s0  = 0
wrimap_numlimdt       = 0
rstInterval           = {args.rst_interval:.1f}
# Volumes, fluxes and vertical diffusivity for D-Water Quality run offline,
# averaged over the interval, so that the transport conserves mass
waqInterval           = {args.waq_interval:.1f}
""")


def main(argv=None) -> int:
    global MESH_VERSION, MESH, NAME, CMEMS, ERA5, REFDATE
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mesh", default=MESH_VERSION, help="v02 or v03")
    ap.add_argument("--kmx", type=int, default=0, help="number of layers, 0 for 2D")
    ap.add_argument("--vertical", default="sigma", choices=("sigma", "sigma_stretched", "zsigma"))
    ap.add_argument("--start", default="2025-07-22")
    ap.add_argument("--stop", default="2025-07-24")
    ap.add_argument("--tag", default="")
    ap.add_argument("--forcing", default="2025-07",
                    help="label of the forcing directories, data/raw/cmems_<label> and era5_<label>")
    ap.add_argument("--tidal-forcing", type=int, default=0)
    ap.add_argument("--riemann-factor", type=float, default=0.5,
                    help="factor on the CMEMS height prescribed as the incoming Riemann signal")
    ap.add_argument("--water-level-boundary", action="store_true",
                    help="prescribe the CMEMS height as the level instead of the Riemann signal")
    ap.add_argument("--pavbnd", type=float, default=0.0,
                    help="reference pressure at the boundary, Pa, 0 for none")
    ap.add_argument("--tlfsmo", type=float, default=3600.0,
                    help="smoothing time of the boundary signal at the start, s")
    ap.add_argument("--dt-max", type=float, default=30.0)
    ap.add_argument("--auto-timestep", type=int, default=None,
                    help="autoTimeStep of FM, unset for the default (5 in 3D: horizontal and "
                         "vertical, inflow and outflow); 3 limits by horizontal outflow alone")
    ap.add_argument("--cfl-max", type=float, default=0.7, help="CFLMax of FM, default 0.7")
    ap.add_argument("--vert-adv-mom", type=int, default=None,
                    help="vertAdvTypMom of FM, unset for the default (6, explicit); 3 is upwind "
                         "implicit, required for stability once the vertical Courant number "
                         "no longer limits the step")
    ap.add_argument("--map-interval", type=float, default=3600.0)
    ap.add_argument("--stop-at", default="",
                    help="end the run at this time, the forcing covering --start to --stop")
    ap.add_argument("--restart-from", default="",
                    help="case whose restart file starts this run at --restart-time")
    ap.add_argument("--restart-time", default="",
                    help="time of the restart file, with --restart-from")
    ap.add_argument("--map-turbulence", action="store_true",
                    help="write the vertical eddy viscosity and diffusivity to the map")
    ap.add_argument("--rst-interval", type=float, default=0.0,
                    help="interval of the restart files, s, 0 for none")
    ap.add_argument("--tracers", action="store_true",
                    help="release one passive tracer per harbour at the start (3D)")
    ap.add_argument("--waq-interval", type=float, default=0.0,
                    help="interval of the hydrodynamics written for D-WAQ, s, 0 for none")
    ap.add_argument("--viscosity-velocity", type=float, default=0.0,
                    help="m/s; horizontal eddy viscosity of momentum set to this velocity times "
                         "the face size, at least vicouv (0 keeps the uniform vicouv)")
    ap.add_argument("--momentum-filter", type=int, default=0, choices=(0, 1, 2, 3),
                    help="HorizontalMomentumFilter of FM against checkerboarding (1 explicit, "
                         "2 and 3 implicit; 0 leaves it off)")
    ap.add_argument("--anti-creep", action="store_true",
                    help="AntiCreep = 1, horizontal gradients of the baroclinic pressure and of "
                         "the diffusion interpolated in z (Stelling and van Kester, 1994)")
    ap.add_argument("--checkerboard-monitor", action="store_true",
                    help="CheckerboardMonitor = 1, the checkerboard indicator in the history file")
    ap.add_argument("--secchi", type=float, default=10.0, help="working value, m")
    ap.add_argument("--parallel", type=int, default=1, help="number of MPI domains")
    ap.add_argument("--boundary-velocity", action="store_true",
                    help="prescribe the CMEMS current as advection velocity at the boundary (3D)")
    ap.add_argument("--boundary-velocity-hourly", action="store_true",
                    help="as --boundary-velocity, from the hourly CMEMS currents")
    ap.add_argument("--riemann-current", action="store_true",
                    help="add the depth-mean CMEMS current normal to the boundary to the Riemann value")
    ap.add_argument("--no-thin-dams", action="store_true",
                    help="leave the breakwaters open even where a thin dam file exists")
    ap.add_argument("--refdate", default="",
                    help="reference date of the model time, by default the first day of the month of the start")
    ap.add_argument("--zos-offset", type=float, default=None,
                    help="offset removed from the CMEMS height, m, by default its mean over the run")
    ap.add_argument("--level-tilt", type=float, nargs=2, default=(0.0, 0.0), metavar=("NORTH", "EAST"),
                    help="plane added to the boundary level, m per 100 km towards the north and the east")
    ap.add_argument("--boundary-uniform-current", type=float, nargs=2, default=(0.0, 0.0), metavar=("U", "V"),
                    help="steady eastward and northward depth-mean current added to the Riemann value, m/s")
    ap.add_argument("--wind-scale", type=float, default=1.0, help="factor on the ERA5 wind at 10 m")
    ap.add_argument("--wind-rotate", type=float, default=0.0,
                    help="anticlockwise rotation of the ERA5 wind at 10 m, degrees")
    ap.add_argument("--out-root", default="", help="directory of the case, by default model/hindcast")
    ap.add_argument("--no-run", action="store_true")
    args = ap.parse_args(argv)
    args.boundary_velocity = args.boundary_velocity or args.boundary_velocity_hourly
    if bool(args.restart_from) != bool(args.restart_time):
        ap.error("--restart-from and --restart-time go together")
    if args.restart_from and not args.waq_interval:
        # FM numbers the flow nodes differently when waqInterval is set, and a
        # restart file is read only under the numbering that wrote it
        src = (Path(args.out_root) if args.out_root else OUT) / args.restart_from / "case.json"
        if src.exists():
            inherited = float(json.loads(src.read_text()).get("waq_interval") or 0.0)
            if inherited:
                args.waq_interval = inherited
                print(f"waqInterval {inherited:.0f} s inherited from {args.restart_from}, "
                      "whose flow node numbering the restart requires")
    CMEMS = ROOT / "data" / "raw" / f"cmems_{args.forcing}"
    ERA5 = ROOT / "data" / "raw" / f"era5_{args.forcing}"
    # the first day of the month of the start, 2025-07-01 for the cases of July 2025
    REFDATE = (pd.Timestamp(args.refdate) if args.refdate
               else pd.Timestamp(args.start).to_period("M").start_time)
    MESH_VERSION = args.mesh
    MESH = ROOT / "data" / "processed" / f"mesh_{MESH_VERSION}"
    NAME = f"malta_{MESH_VERSION}"

    start, stop = pd.Timestamp(args.start), pd.Timestamp(args.stop)
    three_d = args.kmx > 0
    vtag = {"sigma": "", "sigma_stretched": "s", "zsigma": "z"}[args.vertical]
    case = f"{MESH_VERSION}_{'3d' if three_d else '2d'}{args.kmx if three_d else ''}{vtag if three_d else ''}_{start:%m%d}_{stop:%m%d}{args.tag}"
    d = (Path(args.out_root) if args.out_root else OUT) / case
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    for f in (f"{NAME}_net.nc", f"{NAME}_bnd.pli"):
        shutil.copy(MESH / f, d)
    # thin dams of build_breakwater_thindams.py, closing the links through the breakwaters
    thin_dams = (MESH / f"{NAME}_thd.pli").exists() and not args.no_thin_dams
    if thin_dams:
        shutil.copy(MESH / f"{NAME}_thd.pli", d)

    bnd_quantity = "waterlevelbnd" if args.water_level_boundary else "riemannbnd"
    factor = 1.0 if args.water_level_boundary else args.riemann_factor
    offset = write_riemann(d, start, stop, factor, args.riemann_current,
                           args.boundary_velocity_hourly, args.zos_offset,
                           tuple(args.level_tilt), tuple(args.boundary_uniform_current))
    if args.water_level_boundary:
        # the whole CMEMS height prescribed as the level, which FM 2026.01
        # accepts together with SWAN, where a Riemann boundary fails in
        # setwavmubnd at the initialisation (docs/swan_nested_grids.md)
        bc = d / f"{NAME}_bnd.bc"
        bc.write_text(bc.read_text().replace("riemannbnd", "waterlevelbnd"))
    print(f"{bnd_quantity} from CMEMS zos, factor {factor}, offset removed {offset:+.3f} m")
    blocks = [f"[Boundary]\nquantity     = {bnd_quantity}\nlocationFile = {NAME}_bnd.pli\n"
              f"forcingFile  = {NAME}_bnd.bc\n"]
    if three_d:
        blocks += write_ts_boundary(d, start, stop)
        if args.boundary_velocity:
            blocks.append(write_uv_boundary(d, start, stop, args.boundary_velocity_hourly))
        # In a restarted run the initial fields of CMEMS are left out, since FM
        # applies them after reading the restart file and would replace the
        # salinity and temperature of the run by those of its first day
        initial = "" if args.restart_from else write_initial_ts(d, start)
        if args.viscosity_velocity:
            initial += "\n" + write_viscosity(d, args.viscosity_velocity)
        if args.tracers:
            tracer_initial, tracer_boundary = write_tracers(d, start, stop)
            initial += "\n" + tracer_initial
            blocks += tracer_boundary
        (d / "initial.ext").write_text(initial)
    blocks += write_meteo(d, start, stop, three_d, args.wind_scale, args.wind_rotate)
    (d / "forcing.ext").write_text("[General]\nfileVersion = 2.01\nfileType    = extForce\n\n"
                                   + "\n".join(blocks))
    st = write_stations(d)
    write_mdu(d, case, args, start, stop, three_d,
              three_d and (d / "initial.ext").read_text().strip() != "")
    (d / "case.json").write_text(json.dumps(dict(
        case=case, start=str(start), stop=str(stop), kmx=args.kmx, vertical=args.vertical,
        zos_offset=offset, boundary_velocity=args.boundary_velocity,
        boundary_velocity_hourly=args.boundary_velocity_hourly, thin_dams=thin_dams,
        tidal_forcing=args.tidal_forcing, pavbnd=args.pavbnd, riemann_factor=args.riemann_factor,
        riemann_current=args.riemann_current, level_tilt=list(args.level_tilt),
        boundary_uniform_current=list(args.boundary_uniform_current),
        wind_scale=args.wind_scale, wind_rotate=args.wind_rotate, viscosity_velocity=args.viscosity_velocity,
        momentum_filter=args.momentum_filter, anti_creep=args.anti_creep,
        checkerboard_monitor=args.checkerboard_monitor,
        waq_interval=args.waq_interval, refdate=str(REFDATE),
        map_turbulence=args.map_turbulence, rst_interval=args.rst_interval,
        stop_at=args.stop_at, restart_from=args.restart_from, restart_time=args.restart_time,
        tracers=list(TRACERS) if args.tracers and three_d else [],
        stations={k: v[:2] for k, v in st.items()}), indent=2))
    print(f"written {d}")
    if args.no_run:
        return 0
    rc = run_parallel(d, case, args.parallel) if args.parallel > 1 else bl.run(d, case)
    print(f"exit {rc}")
    return rc


def run_parallel(d: Path, case: str, n: int) -> int:
    """Partition the mesh into n domains and run them through DIMR under MPI."""
    bindir = Path(bl.FM_LAUNCHER).parent
    with open(d / "run.log", "w") as log:
        rc = subprocess.call(["cmd", "/c", str(bindir / "run_dflowfm.bat"),
                              f"--partition:ndomains={n}:icgsolver=6", f"{case}.mdu"],
                             cwd=d, stdout=log, stderr=subprocess.STDOUT)
        if rc:
            return rc
        procs = " ".join(str(k) for k in range(n))
        (d / "dimr_config.xml").write_text(f"""<?xml version="1.0" encoding="utf-8"?>
<dimrConfig xmlns="http://schemas.deltares.nl/dimr">
  <documentation><fileVersion>1.3</fileVersion><createdBy>build_hindcast_v02.py</createdBy></documentation>
  <control><start name="DFlowFM"/></control>
  <component name="DFlowFM">
    <library>dflowfm</library>
    <process>{procs}</process>
    <workingDir>.</workingDir>
    <inputFile>{case}.mdu</inputFile>
    <mpiCommunicator>DFM_COMM_DFMWORLD</mpiCommunicator>
  </component>
</dimrConfig>
""")
        rc = subprocess.call(["cmd", "/c", str(bindir / "run_dimr_parallel.bat"), str(n),
                              "dimr_config.xml"], cwd=d, stdout=log, stderr=subprocess.STDOUT)
    for dia in sorted((d / "output").glob(f"{case}_0000.dia")):
        for line in dia.read_text(errors="replace").splitlines():
            if any(k in line.lower() for k in ("** error", "total time in timeloop",
                                               "average timestep")):
                print("  " + line.strip())
    return rc


if __name__ == "__main__":
    sys.exit(main())
