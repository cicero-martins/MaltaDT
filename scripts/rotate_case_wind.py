"""Turn the wind of a D-Flow FM case by a fixed angle, for a sensitivity run.

The ERA5 10 m wind written by build_hindcast_v02.py (era5_u10.nc, era5_v10.nc)
is rotated in place by ANGLE degrees, uniformly in space and time, the speed
being left unchanged. A positive angle turns the wind anticlockwise on the map,
so that the direction from which it blows decreases by the same amount, from
306 to 297 degrees for an angle of 9. Under the coupling with SWAN the wave
model takes the wind of the flow model (FlowWind = 2 in the MDW file), so one
rotation applies to both. The original files are kept beside the new ones with
the suffix _unrotated.

    python rotate_case_wind.py <case dir> --angle 9
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import numpy as np
import xarray as xr


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("case_dir", type=Path)
    ap.add_argument("--angle", type=float, required=True,
                    help="degrees, positive anticlockwise (direction from decreases)")
    a = ap.parse_args(argv)
    fu, fv = a.case_dir / "era5_u10.nc", a.case_dir / "era5_v10.nc"
    ku, kv = fu.with_name("era5_u10_unrotated.nc"), fv.with_name("era5_v10_unrotated.nc")
    if ku.exists() or kv.exists():
        raise SystemExit("the case already holds a rotated wind")
    shutil.copy2(fu, ku)
    shutil.copy2(fv, kv)
    with xr.open_dataset(ku) as du, xr.open_dataset(kv) as dv:
        du, dv = du.load(), dv.load()
    th = np.radians(a.angle)
    u, v = du.u10, dv.v10
    du["u10"] = (u * np.cos(th) - v * np.sin(th)).astype("float32").assign_attrs(u.attrs)
    dv["v10"] = (u * np.sin(th) + v * np.cos(th)).astype("float32").assign_attrs(v.attrs)
    for ds, var, path in ((du, "u10", fu), (dv, "v10", fv)):
        enc = {var: {"_FillValue": None},
               "time": {"units": ds.time.encoding.get("units", "hours since 2000-01-01 00:00:00")}}
        ds.to_netcdf(path, encoding=enc)
    s0 = float(np.hypot(u, v).mean())
    s1 = float(np.hypot(du.u10, dv.v10).mean())
    print(f"rotated by {a.angle:+.1f} deg, mean speed {s0:.3f} -> {s1:.3f} m/s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
