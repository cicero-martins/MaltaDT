"""Wind and pressure of ICON-2I on a regular grid over domain B, in the layout of ERA5.

The 10 m wind and the mean sea level pressure of ICON-2I (ItaliaMeteo, about
2 km) are retrieved from the historical forecast archive of Open-Meteo
(CC BY 4.0), which stitches the first hours of each run into a continuous
hourly series, at the nodes of a regular grid of GRID_STEP degrees covering
mesh v03. Each node takes the nearest model cell of any kind, so that nodes in
the harbours carry the sheltered wind of the coastal cells. The fields are
written as era5_u10, era5_v10 and era5_msl files into a new forcing directory,
data/raw/era5_<label>, and the other variables (heat fluxes, temperature,
humidity, cloud) are copied from the ERA5 directory named by --base, so that
build_hindcast_v02.py --forcing <label> reads the pair without change.

    python build_icon2i_forcing.py --start 2026-01-11 --stop 2026-01-25 \\
        --base 2026-winter --label 2026-harry-icon2i
"""
from __future__ import annotations

import argparse
import json
import shutil
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parent.parent
API = "https://historical-forecast-api.open-meteo.com/v1/forecast"
MODEL = "italia_meteo_arpae_icon_2i"
LON = (14.0, 15.05)          # mesh v03 spans 14.03 to 15.01 E
LAT = (35.65, 36.35)         # and 35.69 to 36.31 N
GRID_STEP = 0.025
BATCH = 100
REPLACED = ("u10", "v10", "msl")
ATTRS = {"u10": ("10 metre U wind component", "m s**-1"),
         "v10": ("10 metre V wind component", "m s**-1"),
         "msl": ("Mean sea level pressure", "Pa")}


def fetch(lats, lons, t0: str, t1: str, cache: Path) -> list[dict]:
    f = cache / f"icon2i_{t0}_{t1}_{lats[0]:.3f}_{lons[0]:.3f}_{len(lats)}.json"
    if not f.exists():
        q = {"latitude": ",".join(f"{x:.4f}" for x in lats), "longitude": ",".join(f"{x:.4f}" for x in lons),
             "start_date": t0, "end_date": t1, "hourly": "wind_speed_10m,wind_direction_10m,pressure_msl",
             "wind_speed_unit": "ms", "models": MODEL, "timezone": "UTC", "cell_selection": "nearest"}
        for attempt in range(4):
            try:
                with urllib.request.urlopen(f"{API}?{urllib.parse.urlencode(q)}", timeout=180) as r:
                    f.write_bytes(r.read())
                break
            except Exception as e:  # rate limit or transient failure
                print(f"  request failed ({str(e)[:80]}), retrying", flush=True)
                time.sleep(30 * (attempt + 1))
        else:
            raise SystemExit("Open-Meteo unavailable")
        time.sleep(2.0)
    data = json.loads(f.read_text())
    return data if isinstance(data, list) else [data]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", required=True)
    ap.add_argument("--stop", required=True)
    ap.add_argument("--base", required=True, help="label of the ERA5 directory supplying the other variables")
    ap.add_argument("--label", required=True, help="label of the new forcing directory")
    a = ap.parse_args()
    t0, t1 = pd.Timestamp(a.start), pd.Timestamp(a.stop)
    # one day either side, since the builder reads two hours beyond the window
    d0, d1 = f"{t0 - pd.Timedelta('1D'):%Y-%m-%d}", f"{t1 + pd.Timedelta('1D'):%Y-%m-%d}"
    base, out = ROOT / "data/raw" / f"era5_{a.base}", ROOT / "data/raw" / f"era5_{a.label}"
    cache = ROOT / "data/raw/openmeteo_icon2i"
    cache.mkdir(parents=True, exist_ok=True)

    lon = np.round(np.arange(LON[0], LON[1] + 1e-9, GRID_STEP), 4)
    lat = np.round(np.arange(LAT[0], LAT[1] + 1e-9, GRID_STEP), 4)
    gy, gx = np.meshgrid(lat, lon, indexing="ij")
    py, px = gy.ravel(), gx.ravel()
    print(f"grid {lon.size} x {lat.size} = {py.size} nodes, {d0} to {d1}", flush=True)
    recs = []
    for i in range(0, py.size, BATCH):
        recs += fetch(py[i:i + BATCH], px[i:i + BATCH], d0, d1, cache)
        print(f"  {min(i + BATCH, py.size)} / {py.size}", flush=True)
    times = pd.to_datetime(recs[0]["hourly"]["time"])
    s = np.array([r["hourly"]["wind_speed_10m"] for r in recs], dtype=float).T
    th = np.radians(np.array([r["hourly"]["wind_direction_10m"] for r in recs], dtype=float).T)
    p = np.array([r["hourly"]["pressure_msl"] for r in recs], dtype=float).T * 100.0
    fields = {"u10": -s * np.sin(th), "v10": -s * np.cos(th), "msl": p}
    for k, v in fields.items():
        bad = ~np.isfinite(v)
        if bad.any():
            # isolated missing hours filled in time at each node
            v = pd.DataFrame(v).interpolate(limit_direction="both").to_numpy()
            print(f"  {k}: {bad.sum()} missing values filled in time", flush=True)
        fields[k] = v.reshape(times.size, lat.size, lon.size)

    out.mkdir(parents=True, exist_ok=True)
    for f in base.glob("era5_*.nc"):
        if f.name.split("_")[1] not in REPLACED:
            shutil.copy2(f, out / f.name)
    for k, v in fields.items():
        # latitude descending, as in the ERA5 files
        da = xr.DataArray(v[:, ::-1].astype("float32"), dims=("valid_time", "latitude", "longitude"),
                          coords={"valid_time": times, "latitude": lat[::-1], "longitude": lon},
                          name=k, attrs={"long_name": ATTRS[k][0], "units": ATTRS[k][1]})
        ds = da.to_dataset()
        ds.attrs = {"source": "ICON-2I (ItaliaMeteo) from the historical forecast archive of Open-Meteo, "
                              "CC BY 4.0, nearest cell at each node",
                    "history": "scripts/build_icon2i_forcing.py"}
        ds.to_netcdf(out / f"era5_{k}_{d0.replace('-', '')}_{d1.replace('-', '')}.nc")

    blue = np.hypot(fields["u10"], fields["v10"])[:, np.abs(lat - 35.925).argmin(), np.abs(lon - 14.55).argmin()]
    print(f"written {out.relative_to(ROOT)}; wind near BLUE mean {blue.mean():.1f}, max {blue.max():.1f} m/s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
