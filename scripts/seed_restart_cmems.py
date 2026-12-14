"""Write the CMEMS level and three-dimensional current into the restart files of a run.

FM accepts an initial velocity that is uniform over the column alone
(initialvelocityx, initialvelocityy), so a start from the full CMEMS state goes
through a restart. A seed run of the same configuration, built with
--rst-interval, writes partitioned restart files at its start time, holding the
CMEMS salinity and temperature initialised from the nudging file, a level
uniform at waterLevIni and no current. This script overwrites in each of them

  s1, s0        the CMEMS sea surface height at that time, less the uniform
                offset that build_hindcast_v02.py removes at the boundary;
  unorm, u0     the CMEMS current interpolated to the centre of each layer at
                each flow link and projected on the link, positive from its
                first flow element to its second;
  ucx, ucy, ucxq, ucyq
                the CMEMS current at the centre of each layer of each element;
  unorm_averaged
                the mean of unorm over the layers, weighted by their thickness;

and leaves the vertical velocity, the fluxes and the turbulence at the state
of rest, which FM recomputes from the level and the horizontal velocity within
the first steps. Layer centres follow the sigma fractions of the map of the
seed run. The CMEMS fields are filled downward below the deepest wet level of
each column and then sideways into land cells from the nearest sea cell, as
for the boundary and initial fields of the builder.

With --check the convention of the link velocity is tested on a restart file
of a run in motion, by projecting the mean of the element velocities of the
two sides of each link on the link and correlating it with unorm.

    python seed_restart_cmems.py --check <rst file of a run in motion>
    python seed_restart_cmems.py <seed case dir> --time "2026-07-03 00:00" \\
        --currents <cmems-currents-1h file> --zos <cmems_zos file>
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import xarray as xr
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import distance_transform_edt

M_PER_DEG_LAT = 111_320.0


def fill_field(a: np.ndarray) -> np.ndarray:
    """Fill a (depth, lat, lon) or (lat, lon) field downward, then from the nearest sea cell."""
    a = a.astype(float).copy()
    if a.ndim == 3:
        for k in range(1, a.shape[0]):
            m = np.isnan(a[k])
            a[k][m] = a[k - 1][m]
        for k in range(a.shape[0]):
            ok = np.isfinite(a[k])
            _, (iy, ix) = distance_transform_edt(~ok, return_indices=True)
            a[k] = a[k][iy, ix]
    else:
        ok = np.isfinite(a)
        _, (iy, ix) = distance_transform_edt(~ok, return_indices=True)
        a = a[iy, ix]
    return a


def link_normals(xe, ye, xu, yu, links, n_elem):
    """Unit vector of each flow link, from its first element towards its second, in metres."""
    e1, e2 = links[:, 0] - 1, links[:, 1] - 1
    v1, v2 = (e1 >= 0) & (e1 < n_elem), (e2 >= 0) & (e2 < n_elem)
    x1 = np.where(v1, xe[np.clip(e1, 0, n_elem - 1)], xu)
    y1 = np.where(v1, ye[np.clip(e1, 0, n_elem - 1)], yu)
    x2 = np.where(v2, xe[np.clip(e2, 0, n_elem - 1)], xu)
    y2 = np.where(v2, ye[np.clip(e2, 0, n_elem - 1)], yu)
    kx = M_PER_DEG_LAT * np.cos(np.radians(yu))
    dx, dy = (x2 - x1) * kx, (y2 - y1) * M_PER_DEG_LAT
    n = np.hypot(dx, dy)
    return dx / n, dy / n, e1, e2, v1, v2


def check(rst: Path) -> int:
    ds = xr.open_dataset(rst)
    ne = ds.sizes["nFlowElem"]
    nx, ny, e1, e2, v1, v2 = link_normals(ds.FlowElem_xzw.values, ds.FlowElem_yzw.values,
                                          ds.FlowLink_xu.values, ds.FlowLink_yu.values,
                                          ds.FlowLink.values.astype(int), ne)
    both = v1 & v2
    ucx, ucy = ds.ucx.values[0], ds.ucy.values[0]
    u = 0.5 * (ucx[e1[both]] + ucx[e2[both]])
    v = 0.5 * (ucy[e1[both]] + ucy[e2[both]])
    proj = u * nx[both, None] + v * ny[both, None]
    un = ds.unorm.values[0][both]
    ok = (np.abs(un) > 1e-4) & np.isfinite(proj)
    r = np.corrcoef(proj[ok], un[ok])[0, 1]
    slope = np.polyfit(proj[ok], un[ok], 1)[0]
    print(f"{rst.name}: {ok.sum()} link layers, correlation {r:+.3f}, slope {slope:+.3f}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("case", type=Path, nargs="?")
    ap.add_argument("--check", type=Path, default=None)
    ap.add_argument("--time", default=None)
    ap.add_argument("--currents", type=Path, default=None)
    ap.add_argument("--zos", type=Path, default=None)
    a = ap.parse_args(argv)
    if a.check:
        return check(a.check)

    name = a.case.resolve().name
    offset = json.loads((a.case / "case.json").read_text())["zos_offset"]
    t = np.datetime64(a.time)
    stamp = str(np.datetime_as_string(t, unit="s")).replace("-", "").replace(":", "").replace("T", "_")
    rsts = sorted((a.case / "output").glob(f"{name}_*_{stamp}_rst.nc"))
    if not rsts:
        sys.exit(f"no restart files of {stamp} in {a.case / 'output'}")
    mp = xr.open_dataset(sorted((a.case / "output").glob(f"{name}_0000_map.nc"))[0])
    sigma = mp.mesh2d_layer_sigma.values
    dsig = np.diff(mp.mesh2d_interface_sigma.values)
    print(f"{len(rsts)} restart files, layer sigma {sigma[0]:.3f} to {sigma[-1]:.3f}, offset {offset:+.4f} m")

    cur = xr.open_dataset(a.currents).sel(time=t)
    depth, lat, lon = cur.depth.values, cur.latitude.values, cur.longitude.values
    fu = RegularGridInterpolator((depth, lat, lon), fill_field(cur.uo.values))
    fv = RegularGridInterpolator((depth, lat, lon), fill_field(cur.vo.values))
    zz = xr.open_dataset(a.zos).zos.sel(time=t)
    fz = RegularGridInterpolator((zz.latitude.values, zz.longitude.values), fill_field(zz.values),
                                 bounds_error=False, fill_value=None)

    def current(x, y, h):
        """CMEMS current at the layer centres of points of water depth h; (points, layers)."""
        d = np.clip(-sigma[None, :] * h[:, None], depth[0], depth[-1])
        pts = np.c_[d.ravel(), np.repeat(np.clip(y, lat[0], lat[-1]), sigma.size),
                    np.repeat(np.clip(x, lon[0], lon[-1]), sigma.size)]
        return fu(pts).reshape(d.shape), fv(pts).reshape(d.shape)

    for rst in rsts:
        backup = rst.with_suffix(".rest.nc")
        if not backup.exists():
            shutil.copy2(rst, backup)
        ds = xr.load_dataset(backup)
        ne = ds.sizes["nFlowElem"]
        xe, ye = ds.FlowElem_xzw.values, ds.FlowElem_yzw.values
        xu, yu = ds.FlowLink_xu.values, ds.FlowLink_yu.values
        bl = ds.FlowElem_bl.values[0]
        eta = fz(np.c_[ye, xe]) - offset
        h = np.maximum(eta - bl, 0.1)
        ue, ve = current(xe, ye, h)
        nx, ny, e1, e2, v1, v2 = link_normals(xe, ye, xu, yu, ds.FlowLink.values.astype(int), ne)
        hl = np.where(v1 & v2, 0.5 * (h[np.clip(e1, 0, ne - 1)] + h[np.clip(e2, 0, ne - 1)]),
                      np.where(v1, h[np.clip(e1, 0, ne - 1)], h[np.clip(e2, 0, ne - 1)]))
        ul, vl = current(xu, yu, hl)
        un = ul * nx[:, None] + vl * ny[:, None]
        for var, val in (("s1", eta), ("s0", eta)):
            ds[var].values[0] = val
        for var in ("unorm", "u0"):
            ds[var].values[0] = un
        for var, val in (("ucx", ue), ("ucxq", ue), ("ucy", ve), ("ucyq", ve)):
            ds[var].values[0] = val
        ds["unorm_averaged"].values[0] = un @ dsig
        ds.attrs["seed_restart_cmems"] = (f"level and current of CMEMS at {a.time} from "
                                          f"{a.currents.name} and {a.zos.name}, offset {offset:+.4f} m")
        ds.to_netcdf(rst)
        print(f"{rst.name}: {ne} elements, level {eta.min():+.3f} to {eta.max():+.3f} m, "
              f"top-layer speed mean {np.hypot(ue[:, -1], ve[:, -1]).mean():.3f} m/s, "
              f"|unorm| max {np.abs(un).max():.2f} m/s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
