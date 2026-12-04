"""Wind of ERA5 against ICON-2I, ICON-EU and IFS over the drifter windows of 2026.

The hourly 10 m wind of the forcing in use (ERA5, from data/raw/era5_<month>)
is set beside the archived forecasts of three models, retrieved from the
historical forecast archive of Open-Meteo (CC BY 4.0), which stitches the first
hours of each run into a continuous series:

  ICON-2I   ItaliaMeteo, about 2 km, archived from 13 April 2025;
  ICON-EU   Deutscher Wetterdienst, 0.0625 degree, about 7 km;
  IFS       ECMWF, 0.25 degree.

The comparison is made at the BLUE buoy against its anemometer, at the PORTO
stations of Kordin and Msida against their one-minute records averaged to the
hour, and along the drifter tracks inside domain B, where no wind is observed
and the models are compared with ERA5 alone. Sea points take the nearest sea
cell of each model (cell_selection=sea), since the nearest cell of ICON-EU at
BLUE is a coastal cell that returns some 60 per cent of the offshore wind. The
stations take the nearest cell of any kind. No correction is applied for the
height of the anemometers.

    python compare_wind_models_2026.py
"""
from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import figure_porto_stations as fp  # noqa: E402

API = "https://historical-forecast-api.open-meteo.com/v1/forecast"
MODELS = {"ICON-2I": "italia_meteo_arpae_icon_2i", "ICON-EU": "icon_eu", "IFS": "ecmwf_ifs025"}
BLUE = (14.5388, 35.9294)
WINDOWS = {"May 2026": ("2026-05", "2026-05-17", "2026-05-22", "may"),
           "Jul 2026": ("2026-07", "2026-07-03", "2026-07-09", "jul")}
CACHE = ROOT / "data" / "raw" / "openmeteo_wind"
OUT = ROOT / "data" / "processed" / "wind_models_2026.csv"


def fetch(model: str, lats, lons, t0: str, t1: str, cell: str) -> list[pd.DataFrame]:
    """Hourly u, v at 10 m for a list of points, one frame per point."""
    CACHE.mkdir(parents=True, exist_ok=True)
    key = f"{model}_{t0}_{t1}_{cell}_{abs(hash((tuple(np.round(lats, 4)), tuple(np.round(lons, 4))))) % 10**10}.json"
    f = CACHE / key
    if not f.exists():
        q = {"latitude": ",".join(f"{x:.4f}" for x in lats), "longitude": ",".join(f"{x:.4f}" for x in lons),
             "start_date": t0, "end_date": t1, "hourly": "wind_speed_10m,wind_direction_10m",
             "wind_speed_unit": "ms", "models": model, "timezone": "UTC", "cell_selection": cell}
        with urllib.request.urlopen(f"{API}?{urllib.parse.urlencode(q)}", timeout=120) as r:
            f.write_bytes(r.read())
        time.sleep(1.0)
    data = json.loads(f.read_text())
    data = data if isinstance(data, list) else [data]
    out = []
    for d in data:
        h = d["hourly"]
        s = np.array(h["wind_speed_10m"], dtype=float)
        th = np.radians(np.array(h["wind_direction_10m"], dtype=float))
        out.append(pd.DataFrame({"u": -s * np.sin(th), "v": -s * np.cos(th)},
                                index=pd.to_datetime(h["time"])))
    return out


def era5(month: str, lats, lons) -> list[pd.DataFrame]:
    d = ROOT / "data" / "raw" / f"era5_{month}"
    comp = {}
    for var in ("u10", "v10"):
        ds = xr.open_dataset(d / f"era5_{var}_{month}.nc")
        tn = "valid_time" if "valid_time" in ds.dims else "time"
        da = ds[var].sortby("latitude")
        comp[var] = da.interp(longitude=xr.DataArray(lons, dims="p"), latitude=xr.DataArray(lats, dims="p"))
        comp[var] = comp[var].rename({tn: "time"}) if tn != "time" else comp[var]
    t = pd.to_datetime(comp["u10"].time.values)
    return [pd.DataFrame({"u": comp["u10"].values[:, k], "v": comp["v10"].values[:, k]}, index=t)
            for k in range(len(lats))]


def stats(obs: pd.DataFrame, mod: pd.DataFrame) -> dict:
    j = obs.join(mod, lsuffix="_o", rsuffix="_m", how="inner").dropna()
    so, sm = np.hypot(j.u_o, j.v_o), np.hypot(j.u_m, j.v_m)
    return {"hours": len(j), "obs": so.mean(), "model": sm.mean(), "ratio": sm.mean() / so.mean(),
            "r_speed": np.corrcoef(so, sm)[0, 1],
            "rmse_vector": np.sqrt(((j.u_m - j.u_o) ** 2 + (j.v_m - j.v_o) ** 2).mean())}


def main() -> int:
    rows = []
    b = pd.read_csv(ROOT / "data/processed/blue_buoy_10min.csv", parse_dates=["timestamp"], index_col="timestamp")
    th = np.radians(b.wind_direction)
    blue_obs = pd.DataFrame({"u": -b.wind_speed * np.sin(th), "v": -b.wind_speed * np.cos(th)}).resample("1h").mean()
    dr = pd.read_csv(ROOT / "data/processed/drifters_2026.csv", parse_dates=["time"])
    dr = dr[(dr.status == "drifting") & dr.in_domain_b]

    for wname, (month, t0, t1, tag) in WINDOWS.items():
        sites = {"BLUE": (BLUE[0], BLUE[1], "sea", blue_obs.loc[t0:t1])}
        for ref in ("MetKord", "MetMsida"):
            name, lon, lat, _ = fp.STATIONS[ref]
            w = fp.wind_hourly(ref, t0, t1)
            sites[name] = (lon, lat, "nearest", w[["u", "v"]].dropna())
        e5 = era5(month, [s[1] for s in sites.values()], [s[0] for s in sites.values()])
        for k, (name, (lon, lat, cell, obs)) in enumerate(sites.items()):
            rows.append({"window": wname, "site": name, "source": "ERA5", **stats(obs, e5[k].loc[t0:t1])})
            for mname, mid in MODELS.items():
                m = fetch(mid, [lat], [lon], t0, t1, cell)[0]
                rows.append({"window": wname, "site": name, "source": mname, **stats(obs, m)})

        # along the tracks: hourly positions of both units inside domain B
        trk = (dr[dr.deployment.str.endswith(tag)].set_index("time").groupby("buoy")[["lon", "lat"]]
               .resample("1h").mean().dropna().reset_index())
        if len(trk):
            lats, lons = trk.lat.to_numpy(), trk.lon.to_numpy()
            d0, d1 = f"{trk.time.min():%Y-%m-%d}", f"{trk.time.max():%Y-%m-%d}"
            e5t = era5(month, lats, lons)
            ref = pd.DataFrame([e5t[k].reindex([trk.time[k]]).iloc[0] for k in range(len(trk))])
            s_e5 = np.hypot(ref.u, ref.v)
            for mname, mid in MODELS.items():
                vals = []
                for i0 in range(0, len(trk), 50):
                    part = fetch(mid, lats[i0:i0 + 50], lons[i0:i0 + 50], d0, d1, "sea")
                    vals += [p.reindex([trk.time[i0 + k].floor("h")]).iloc[0] for k, p in enumerate(part)]
                m = pd.DataFrame(vals)
                sm = np.hypot(m.u.to_numpy(), m.v.to_numpy())
                du = m.u.to_numpy() - ref.u.to_numpy()
                dv = m.v.to_numpy() - ref.v.to_numpy()
                rows.append({"window": wname, "site": "drifter tracks", "source": f"{mname} vs ERA5",
                             "hours": int(np.isfinite(sm).sum()), "obs": float(np.nanmean(s_e5)),
                             "model": float(np.nanmean(sm)), "ratio": float(np.nanmean(sm) / np.nanmean(s_e5)),
                             "r_speed": float(pd.Series(sm).corr(pd.Series(s_e5.to_numpy()))),
                             "rmse_vector": float(np.sqrt(np.nanmean(du ** 2 + dv ** 2))),
                             "mean_du": float(np.nanmean(du)), "mean_dv": float(np.nanmean(dv))})

    res = pd.DataFrame(rows)
    res.to_csv(OUT, index=False, float_format="%.3f")
    pd.set_option("display.width", 200)
    print(res.round(2).to_string(index=False))
    print(f"\nwritten {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
