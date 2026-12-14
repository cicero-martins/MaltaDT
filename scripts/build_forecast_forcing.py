"""Forcing and case of one daily forecast cycle, from CMEMS analysis-forecast and ECMWF open data.

A cycle of date D runs from S to E (set by run_forecast_cycle.py) in the
working three-dimensional configuration of the hindcasts, 20 stretched sigma
layers with the daily CMEMS current at the boundary, on mesh v03 by default.
Under westerly wind the transition triangles of v03 inside the harbours limit
the time step to about 1.2 s (docs/harbour_renewal_particles.md, item 7). On
v03f, with 15 m cells over both basins, the cycle of 2 December 2026 fell from
2.5 s to 0.8 s over three days under north-westerly wind, with vertical
velocities up to 1.1 m/s at the edge of the fine zone off the Grand Harbour
mouth, so that the forecast stays on the cells of v03. From the cycle of
9 December 2026 it runs on v03m, the same cells with the bed level of each
node as the median of the 10 m grid over its area, which removes the water
level spikes of autoTimeStep = 3 at the coastal cliffs and the sonar pits off
Qawra (docs/autotimestep_level_spikes.md, Section 8). The case is written
by build_hindcast_v02.py over forcing directories that keep the layout of the
hindcasts:

  data/raw/cmems_fc<D>   zos at 15 min and daily uo, vo, so, thetao of the
                         analysis-forecast product, from S - 1 day to E + 1 day,
                         through download_cmems_hindcast.py;
  data/raw/era5_fc<D>    the ECMWF IFS 0.25 degree open data written as the
                         hourly ERA5 files that build_hindcast_v02.py reads,
                         under the same names, variables and units.

The IFS fields are the 00 UTC run of each past day (steps 0 to 24 h) and the
00 UTC run of D from D onwards, every 3 h. The instantaneous fields (wind at
10 m, mean sea level pressure, air and dew point temperature at 2 m, total
cloud cover) are interpolated linearly in time to the hour. The net solar and
the downward thermal radiation are accumulated from the start of each run, and
the mean flux over each 3 h interval is written as the hourly accumulation of
each of its three hours, labelled at the end of the hour as in ERA5, so that
the conversion of build_hindcast_v02.py to a mean flux applies unchanged.

All cycles share the reference date REFDATE, since the restart of one cycle
starts the next. A cold cycle removes from the CMEMS height its mean over the
run, as the hindcasts do, and a restarted cycle removes the offset of the
cycle it starts from, so that the level carries no step at the restart. The
offset passes from cycle to cycle through case.json.

data.ecmwf.int keeps a few days of runs only, so older days come from the
Azure or Google mirror of the open data, which keep an archive. The CMEMS
credentials are read from the .env of the StagnoneDT repository.

Usage:
    python build_forecast_forcing.py --start 2026-11-25 --stop 2026-12-02 --cycle 2026-11-30 \\
        [--restart-from <case of an earlier cycle> --zos-offset <m>]
"""

from __future__ import annotations

try:
    import pip_system_certs.wrapt_requests  # noqa: F401
except ImportError:
    pass

import argparse
import shutil
import socket
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
OUT = ROOT / "model" / "forecast"
REFDATE = "2026-01-01"
# grid of the ERA5 files of the hindcasts, which the IFS 0.25 degree grid shares
MET_LON = (13.5, 15.5)
MET_LAT = (35.25, 36.75)
IFS_SOURCES = ("ecmwf", "azure", "google")
# the open data client sets no timeout, and a mirror that stops sending holds the cycle
socket.setdefaulttimeout(120)
# IFS open data short name, name in the GRIB file, name of the ERA5 file
INSTANT = (("10u", "u10", "u10"), ("10v", "v10", "v10"), ("msl", "msl", "msl"),
           ("2t", "t2m", "t2m"), ("2d", "d2m", "d2m"), ("tcc", "tcc", "tcc"))
ACCUM = (("ssr", "ssr", "ssr"), ("strd", "strd", "strd"))
ATTRS = {"u10": ("10 metre U wind component", "m s**-1"), "v10": ("10 metre V wind component", "m s**-1"),
         "msl": ("Mean sea level pressure", "Pa"), "t2m": ("2 metre temperature", "K"),
         "d2m": ("2 metre dewpoint temperature", "K"), "tcc": ("Total cloud cover", "(0 - 1)"),
         "ssr": ("Surface net short-wave (solar) radiation", "J m**-2"),
         "strd": ("Surface long-wave (thermal) radiation downwards", "J m**-2")}
# working three-dimensional configuration of the hindcasts, with the time step
# limited by the horizontal outflow alone and the vertical advection of
# momentum implicit; over 28 to 30 November 2026 the pair raised the mean step
# on v03 from 1.3 to 1.9 s to 13.3 s, departing from the default by at most
# 1.6 cm in level, 5 to 7 cm/s in current and 0.13 degC at the stations
CASE_ARGS = ["--kmx", "20", "--vertical", "sigma_stretched", "--boundary-velocity",
             "--auto-timestep", "3", "--vert-adv-mom", "3",
             "--parallel", "1", "--no-run"]


def ifs_run(date: pd.Timestamp, steps, raw: Path) -> xr.Dataset:
    """The 00 UTC run of `date` at `steps` h over the meteo grid, time along valid time."""
    from ecmwf.opendata import Client
    f = raw / f"ifs_{date:%Y%m%d}00_{steps[0]}-{steps[-1]}.grib2"
    params = [p for p, _, _ in INSTANT + ACCUM]
    if not f.exists():
        err = None
        for src in IFS_SOURCES:
            try:
                Client(source=src).retrieve(date=f"{date:%Y-%m-%d}", time=0, type="fc", stream="oper",
                                            step=list(steps), param=params, target=str(f))
                break
            except Exception as e:  # next mirror
                err = e
                print(f"IFS {date:%Y-%m-%d} from {src}: {str(e)[:120]}", flush=True)
                f.unlink(missing_ok=True)
        else:
            sys.exit(f"IFS {date:%Y-%m-%d} unavailable: {err}")
    out = {}
    for short, name, _ in INSTANT + ACCUM:
        d = xr.open_dataset(f, engine="cfgrib", backend_kwargs={
            "filter_by_keys": {"shortName": short}, "indexpath": ""})
        a = d[name].sel(latitude=slice(MET_LAT[1], MET_LAT[0]), longitude=slice(MET_LON[0], MET_LON[1]))
        a = a.assign_coords(time=("step", pd.to_datetime(d.valid_time.values))).swap_dims({"step": "time"})
        out[name] = a.drop_vars([c for c in a.coords if c not in ("time", "latitude", "longitude")]).load()
    return xr.Dataset(out)


def hourly(d: xr.Dataset, first: pd.Timestamp, last: pd.Timestamp) -> xr.Dataset:
    """Hourly fields of one run from `first` to `last`, accumulations as in ERA5."""
    hours = pd.date_range(first, last, freq="h")
    t = pd.to_datetime(d.time.values)
    res = {}
    for _, name, _ in INSTANT:
        res[name] = d[name].interp(time=hours)
    for _, name, _ in ACCUM:
        # mean accumulation per hour over each 3 h interval, given to the hours ending in it
        per_hour = d[name].diff("time", label="upper") / 3.0
        end = pd.to_datetime(per_hour.time.values)
        idx = np.searchsorted(end, hours)      # interval whose end is at or after the hour
        idx = np.clip(idx, 0, end.size - 1)
        a = per_hour.isel(time=xr.DataArray(idx, dims="time")).assign_coords(time=hours)
        res[name] = a.clip(min=0)
    if hours[0] < t[0] or hours[-1] > t[-1]:
        sys.exit(f"IFS run {t[0]} does not cover {first} to {last}")
    return xr.Dataset(res)


def ifs(cycle: pd.Timestamp, f0: pd.Timestamp, f1: pd.Timestamp, raw: Path, out: Path) -> None:
    raw.mkdir(parents=True, exist_ok=True)
    inst, acc = [], []
    instant, accum = [n for _, n, _ in INSTANT], [n for _, n, _ in ACCUM]
    h1 = pd.Timedelta("1h")
    for day in pd.date_range(f0, cycle - pd.Timedelta("1D"), freq="D"):
        # hours 0 to 23 of the day, and 1 to 24 of the accumulations, from its own run
        h = hourly(ifs_run(day, range(0, 25, 3), raw), day, day + 24 * h1)
        inst.append(h[instant].sel(time=slice(day, day + 23 * h1)))
        acc.append(h[accum].sel(time=slice(day + h1, day + 24 * h1)))
    n = int(np.ceil((f1 - cycle) / pd.Timedelta("3h")))
    h = hourly(ifs_run(cycle, range(0, 3 * n + 1, 3), raw), cycle, f1)
    inst.append(h[instant])
    acc.append(h[accum].sel(time=slice(cycle + h1, f1)))
    hours = pd.date_range(f0, f1, freq="h")
    # the accumulation of the first hour, which no run ends, repeats the next
    ds = xr.merge([xr.concat(inst, "time").reindex(time=hours),
                   xr.concat(acc, "time").reindex(time=hours).bfill("time")])
    if not all(np.isfinite(ds[v].values).all() for v in ds.data_vars):
        sys.exit("IFS series with gaps")
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("era5_*.nc"):
        f.unlink()
    for _, name, era5 in INSTANT + ACCUM:
        da = ds[name].astype("float32").rename(era5)
        da.attrs = {"long_name": ATTRS[era5][0], "units": ATTRS[era5][1]}
        x = da.rename(time="valid_time").to_dataset()
        x.attrs = {"source": f"ECMWF IFS open data 0.25 deg, 00 UTC runs, cycle {cycle:%Y-%m-%d}",
                   "history": "scripts/build_forecast_forcing.py"}
        x.to_netcdf(out / f"era5_{era5}_{f0:%Y%m%d}_{f1:%Y%m%d}.nc")
    c = ds.sel(latitude=35.9, longitude=14.5, method="nearest")
    print(f"IFS {f0} to {f1}, {ds.sizes['time']} hours; off the harbours wind "
          f"{float(np.hypot(c.u10, c.v10).mean()):.1f} m/s, t2m {float(c.t2m.mean()) - 273.15:.1f} C, "
          f"ssr {float(c.ssr.mean()) / 3600:.0f} W/m2", flush=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start", required=True, help="start of the run")
    ap.add_argument("--stop", required=True, help="end of the run")
    ap.add_argument("--cycle", required=True, help="date of the cycle, the latest IFS run")
    ap.add_argument("--mesh", default="v03", help="mesh of the case, as in build_hindcast_v02.py")
    ap.add_argument("--restart-from", default="", help="case of the earlier cycle")
    ap.add_argument("--zos-offset", type=float, default=None, help="offset of the earlier cycle, m")
    ap.add_argument("--steps", nargs="*", default=["cmems", "ifs", "case"])
    ap.add_argument("--keep-raw", action="store_true",
                    help="keep the forcing directories once the case is written")
    a = ap.parse_args(argv)
    s, e, cycle = pd.Timestamp(a.start), pd.Timestamp(a.stop), pd.Timestamp(a.cycle)
    f0, f1 = s - pd.Timedelta("1D"), e + pd.Timedelta("1D")
    label = f"fc{cycle:%Y%m%d}"
    cm, met = ROOT / "data" / "raw" / f"cmems_{label}", ROOT / "data" / "raw" / f"era5_{label}"
    if "cmems" in a.steps:
        # files of another window (an earlier attempt of the same cycle) would be read beside these
        keep = f"_{f0:%Y-%m-%d}_{f1:%Y-%m-%d}.nc"
        for old in cm.glob("cmems_*.nc"):
            if not old.name.endswith(keep):
                old.unlink()
        r = subprocess.run([PY, "-u", str(ROOT / "scripts" / "download_cmems_hindcast.py"),
                            "--start", f"{f0:%Y-%m-%d}", "--end", f"{f1:%Y-%m-%d}",
                            "--out", str(cm), "--product", "anfc"], cwd=ROOT)
        if r.returncode:
            sys.exit("CMEMS download failed")
        for var in ("zos", "uo", "so", "thetao"):
            fp = next(cm.glob(f"cmems_{var}_*.nc"))
            with xr.open_dataset(fp) as ds:
                t = pd.to_datetime(ds.time.values)
            print(f"cmems {var}: {t[0]} to {t[-1]}", flush=True)
            if t[0] > f0 or t[-1] < e:
                # the download skips files already present, so a short file is
                # removed for the retry to fetch it again
                fp.unlink()
                sys.exit(f"CMEMS {var} does not cover {f0} to {e}")
    if "ifs" in a.steps:
        ifs(cycle, f0, f1, met / "raw", met)
    if "case" in a.steps:
        args = CASE_ARGS + ["--mesh", a.mesh, "--start", f"{s:%Y-%m-%d}", "--stop", f"{e:%Y-%m-%d}",
                            "--forcing", label, "--tag", f"_{label}", "--refdate", REFDATE,
                            "--out-root", str(OUT), "--rst-interval", "86400",
                            "--map-interval", "1800"]
        if a.restart_from:
            args += ["--restart-from", a.restart_from, "--restart-time", f"{s:%Y-%m-%d}"]
        if a.zos_offset is not None:
            args += ["--zos-offset", f"{a.zos_offset}"]
        r = subprocess.run([PY, "-u", str(ROOT / "scripts" / "build_hindcast_v02.py")] + args, cwd=ROOT)
        if r.returncode:
            sys.exit("case not written")
        # the case holds its own copy of the forcing, and the downloads of a
        # cycle, some 300 MB, are not read again
        if not a.keep_raw:
            for d in (cm, met):
                shutil.rmtree(d, ignore_errors=True)
            print(f"forcing directories of {label} removed", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
