"""Sizing of the nested SWAN grids proposed for the coupling with D-Flow FM.

Three regular spherical grids are laid over domain B of the flow mesh (v03f),
each nested in the previous one:

  outer    the whole flow domain at about 1200 m, forced on its four sides by
           the CMEMS MED wave product;
  coastal  the north-east coast of Malta from St Paul's Bay to Marsaskala at
           about 250 m, holding the BLUE buoy and both harbour mouths;
  harbour  the Grand Harbour, Marsamxett, their approaches and the BLUE buoy at about 50 m,
           a test grid for the penetration of the waves into the basins.

The bed level of each grid is the bed level of the flow mesh at its nodes,
interpolated linearly, so that SWAN and FM see the same bathymetry. For each
grid the script reports the extent, the number of cells and of wet cells, the
depth distribution, the number of cells across the two harbour entrances, and
the cost per stationary computation relative to the outer grid. A map of the
three grids over the bathymetry is written to docs/figures/swan_nests.png.

    python size_swan_nests.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import xarray as xr
from matplotlib.patches import Rectangle
import geopandas as gpd
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from shapely import contains_xy
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
NET = ROOT / "data/processed/mesh_v03f/malta_v03f_net.nc"
# coastline with the passage under the Manoel Island bridge opened, as for v03f
COASTLINE = ROOT / "data/processed/malta_coastline_wgs84_open.gpkg"
COAST = None
FIG = ROOT / "docs/figures/swan_nests.png"
LAT0 = 35.9
M_PER_DEG_LAT = 111_320.0
M_PER_DEG_LON = M_PER_DEG_LAT * np.cos(np.radians(LAT0))
BLUE = (14.5388, 35.9294)
# widths of the entrances, m: the unobstructed mouth of the Grand Harbour of the
# sizing exercise (docs/domain_and_discretisation.md) and the inner section line
# of Marsamxett in estimate_basin_modes.py
ENTRANCES = {"Grand Harbour": 400.0,
             "Marsamxett": float(np.hypot(0.0030 * 111_320.0 * np.cos(np.radians(35.9)),
                                          0.0044 * 111_320.0))}

# name: (lon0, lon1, lat0, lat1, cell size in m)
GRIDS = {
    "outer": (14.03, 15.01, 35.69, 36.31, 1200.0),
    "coastal": (14.36, 14.69, 35.80, 36.02, 250.0),
    "harbour": (14.478, 14.565, 35.868, 35.940, 50.0),
}


def grid_axes(lon0, lon1, lat0, lat1, dx):
    dlon, dlat = dx / M_PER_DEG_LON, dx / M_PER_DEG_LAT
    lon = np.arange(lon0, lon1 + dlon / 2, dlon)
    lat = np.arange(lat0, lat1 + dlat / 2, dlat)
    return lon, lat


def bed_level_sampler(net: Path = NET):
    """Bed level of the flow mesh at any point, linear between the nodes and
    the nearest node outside their hull. The open boundary of the flow mesh,
    built in UTM, is not straight in longitude and latitude, so the edges of a
    regular spherical grid over the whole domain fall partly outside it."""
    ds = xr.open_dataset(net)
    x, y, z = (ds[v].values for v in ("mesh2d_node_x", "mesh2d_node_y", "mesh2d_node_z"))
    lin = LinearNDInterpolator(np.c_[x, y], z)
    near = NearestNDInterpolator(np.c_[x, y], z)

    def sample(LON, LAT):
        bl = lin(LON, LAT)
        out = ~np.isfinite(bl)
        bl[out] = near(LON[out], LAT[out])
        return bl
    return sample, (x, y)


def wet_mask(LON, LAT, bl):
    """Land is inside the coastline of the flow mesh, or where the bed lies
    above -0.5 m; the triangulation of the nodes alone fills the islands."""
    return ~contains_xy(COAST, LON, LAT) & (bl < -0.5)


def main() -> int:
    global COAST
    COAST = unary_union(list(gpd.read_file(COASTLINE).geometry))
    interp, (x, y) = bed_level_sampler()
    print(f"flow mesh {NET.name}: {x.min():.3f} to {x.max():.3f} E, {y.min():.3f} to {y.max():.3f} N, "
          f"{x.size} nodes")

    rows, fields = [], {}
    cost0 = None
    for name, (lo0, lo1, la0, la1, dx) in GRIDS.items():
        lon, lat = grid_axes(lo0, lo1, la0, la1, dx)
        LON, LAT = np.meshgrid(lon, lat)
        bl = interp(LON, LAT)
        wet = wet_mask(LON, LAT, bl)
        depth = -bl[wet]
        n, nw = LON.size, int(wet.sum())
        # a stationary SWAN computation costs in proportion to the wet cells
        # times the iterations, taken equal between grids
        cost = nw
        cost0 = cost0 or cost
        across = {ename: (w, w / dx) for ename, w in ENTRANCES.items()}
        rows.append((name, lo0, lo1, la0, la1, dx, lon.size, lat.size, n, nw,
                     np.percentile(depth, [10, 50, 90]), across, cost / cost0))
        fields[name] = (LON, LAT, np.where(wet, -bl, np.nan))

    print("\n| Grid | Extent | Cell | Nodes | Wet | Depth p10, p50, p90 (m) | "
          "Cells across GH, MX | Relative cost |")
    print("|---|---|---|---|---|---|---|---|")
    for (name, lo0, lo1, la0, la1, dx, nx, ny, n, nw, dp, across, rc) in rows:
        ext = f"{(lo1 - lo0) * M_PER_DEG_LON / 1e3:.0f} x {(la1 - la0) * M_PER_DEG_LAT / 1e3:.0f} km"
        print(f"| {name} | {ext}, {lo0:.3f} to {lo1:.3f} E, {la0:.3f} to {la1:.3f} N | {dx:.0f} m "
              f"| {nx} x {ny} = {n:,} | {nw:,} | {dp[0]:.0f}, {dp[1]:.0f}, {dp[2]:.0f} "
              f"| {across['Grand Harbour'][1]:.1f}, {across['Marsamxett'][1]:.1f} | {rc:.1f} |")
    for ename, (w, _) in rows[0][11].items():
        print(f"entrance {ename}: {w:.0f} m")

    # depth at BLUE on each grid
    for name, (LON, LAT, dep) in fields.items():
        i = np.abs(LAT[:, 0] - BLUE[1]).argmin()
        j = np.abs(LON[0] - BLUE[0]).argmin()
        if LON[0, 0] <= BLUE[0] <= LON[0, -1] and LAT[0, 0] <= BLUE[1] <= LAT[-1, 0]:
            print(f"BLUE on {name}: depth {dep[i, j]:.0f} m")

    FIG.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.0), layout="constrained")
    colours = {"outer": "k", "coastal": "tab:red", "harbour": "tab:orange"}
    panels = (("outer", ("outer", "coastal", "harbour"), 300),
              ("coastal", ("coastal", "harbour"), 150),
              ("harbour", ("harbour",), 30))
    for ax, (base, show, vmax) in zip(axes, panels):
        LON, LAT, dep = fields[base]
        pc = ax.pcolormesh(LON, LAT, dep, cmap="Blues", vmin=0, vmax=vmax, shading="auto")
        fig.colorbar(pc, ax=ax, shrink=0.75, label="Depth (m)")
        for name in show:
            lo0, lo1, la0, la1, dx = GRIDS[name]
            ax.add_patch(Rectangle((lo0, la0), lo1 - lo0, la1 - la0, fill=False, lw=1.6,
                                   ec=colours[name], label=f"{name}, {dx:.0f} m"))
        if LON[0, 0] <= BLUE[0] <= LON[0, -1] and LAT[0, 0] <= BLUE[1] <= LAT[-1, 0]:
            ax.plot(*BLUE, marker="*", ms=11, color="gold", mec="k", ls="", label="BLUE buoy")
        ax.set_aspect(1 / np.cos(np.radians(LAT0)))
        ax.set_xlabel("Longitude (E)")
        ax.set_ylabel("Latitude (N)")
        ax.legend(loc="lower left", fontsize=8)
        ax.set_facecolor("0.85")
        ax.set_title(f"{base.capitalize()} grid, {GRIDS[base][4]:.0f} m")
    fig.savefig(FIG, dpi=150, bbox_inches="tight")
    print(f"\nfigure {FIG.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
