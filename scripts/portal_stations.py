"""Station charts of the hindcast and forecast pages: water level and surface current speed.

The page of the Stagnone portal plots the water level alone at each station.
This module rewrites the station charts of a page already built so that each
holds two panels, the water level on top and the speed of the surface current
below, and adds the series against which the model is compared at the BLUE
buoy:

  CMEMS        hourly level and surface current of the Mediterranean
               analysis-forecast product (2D hourly datasets) at the wet cell
               nearest the buoy, interpolated to the frames of the page; the
               level as an anomaly about its own mean, as the model level is
               shown;
  BLUE buoy    current speed of the buoy (data/processed/blue_buoy_10min.csv),
               30 min means centred on the frames, where the record covers the
               page.

The model speed is the speed of the top layer at the station, sampled from the
regridded caches of the page (demo_fine.nc, else demo_coarse.nc) as the level
is. The station "Offshore, 4 km", 1 km from the BLUE buoy, is removed. The
CMEMS series are cached under data/raw/cmems_portal/. The page is patched
between comments named station-panels, so that a page patched once is patched
again without duplication.

    python portal_stations.py outputs/hindcast_portal/<case> --page hindcast.html
    python portal_stations.py outputs/hindcast_portal/<case>/forecast
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "raw" / "cmems_portal"
BLUE_CSV = ROOT / "data" / "processed" / "blue_buoy_10min.csv"
BLUE = (14.5388, 35.9294)
BLUE_NAME = "BLUE buoy"
DROPPED = ("Offshore, 4 km",)
SSH_HOURLY = ("cmems_mod_med_phy-ssh_anfc_4.2km-2D_PT1H-m", ("zos",))
CUR_HOURLY = ("cmems_mod_med_phy-cur_anfc_4.2km-2D_PT1H-m", ("uo", "vo"))
BOX = 0.08            # degrees about the buoy in the CMEMS request

JS = r"""/* station-panels */
/* Two panels per station, the water level on top and the speed of the
   surface current below, with the series of comparison where they exist. */
const STA_COL={'Model':['#c05a17','#e8a860'],'Observed':['#0b7c8c','#58c8d9'],
  'BLUE buoy':['#0b7c8c','#58c8d9'],'CMEMS':['#6a4fc2','#b39cf2']};
function staSeries(name){
  const c=(META.sta_cmp&&META.sta_cmp[name])||{}, wl=[], sp=[];
  if(META.sta_obs&&META.sta_obs[name])wl.push({label:'Observed',y:META.sta_obs[name]});
  (c.wl||[]).forEach(s=>wl.push(s));
  if(META.sta_model&&META.sta_model[name])wl.push({label:'Model',y:META.sta_model[name]});
  (c.spd||[]).forEach(s=>sp.push(s));
  if(META.sta_spd&&META.sta_spd[name])sp.push({label:'Model',y:META.sta_spd[name]});
  return {wl,sp};
}
function staTraces(name,big){
  const light=baseTheme==='light', S=staSeries(name), seen={}, tr=[];
  const add=(s,ax)=>{
    const col=(STA_COL[s.label]||['#4c5966','#9aa7b4'])[light?0:1];
    tr.push({x:TIMES,y:s.y,type:'scatter',mode:'lines',name:s.label,legendgroup:s.label,
      showlegend:!seen[s.label],yaxis:ax,
      line:{color:col,width:big?1.7:1.3,dash:s.label==='Model'?'dot':'solid'}});
    seen[s.label]=1;
  };
  S.wl.forEach(s=>add(s,'y'));
  S.sp.forEach(s=>add(s,'y2'));
  return tr;
}
/* Vertical range without the first 12 hours of a hindcast, where the model
   leaves its initial state with a transient that flattens the rest; the
   forecast starts from a restart and keeps them. */
function staRangeOf(list,zero){
  const skip=META.fc_start?0:Math.round(META.frames_per_day/2);
  let lo=Infinity, hi=-Infinity;
  for(const s of list){
    for(let i=skip;i<s.y.length;i++){const v=s.y[i];
      if(v===null||!isFinite(v))continue; if(v<lo)lo=v; if(v>hi)hi=v;}
  }
  if(!isFinite(lo))return null;
  if(zero)return [0,Math.max(hi*1.08,0.05)];
  const pad=Math.max((hi-lo)*0.08,0.5);
  return [lo-pad,hi+pad];
}
function staLayout(name,t,big){
  const th=plotTheme(), S=staSeries(name);
  const ax={color:big?th.ink:th.tick,gridcolor:th.grid,zerolinecolor:th.grid,
            tickfont:{size:big?11:9},showgrid:true};
  const f={size:big?11:9}, r1=staRangeOf(S.wl,false), r2=staRangeOf(S.sp,true);
  const y1={...ax,domain:[0.55,1],
    title:{text:big?(META.sta_anom?'anomaly of water level (cm)':'water level (cm)'):'cm',font:f}};
  const y2={...ax,domain:[0,0.43],title:{text:big?'surface current speed (m/s)':'m/s',font:f}};
  if(r1)y1.range=r1;
  if(r2)y2.range=r2;
  return {
    margin:big?{l:60,r:18,t:10,b:44}:{l:38,r:8,t:16,b:22},
    paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{color:th.ink,size:big?11:9},
    showlegend:true,
    legend:big?{orientation:'h',y:1.08}:{orientation:'h',x:1,xanchor:'right',y:1.02,yanchor:'bottom',font:{size:9}},
    xaxis:{...ax,anchor:'y2'},yaxis:y1,yaxis2:y2,
    shapes:[{type:'line',x0:TIMES[t],x1:TIMES[t],y0:0,y1:1,yref:'paper',
             line:{color:th.cursor,width:big?1.2:1,dash:'dot'}}],
  };
}
function drawStaBig(name,t){
  Plotly.react('modal-plot',staTraces(name,true),staLayout(name,t,true),
    {displayModeBar:true,responsive:true,modeBarButtonsToRemove:['lasso2d','select2d']});
}
function drawSta(name,t){
  Plotly.react('sta-plot',staTraces(name,false),staLayout(name,t,false),
    {displayModeBar:false,responsive:true});
}
/* /station-panels */
"""

# CSS and wording of the page, each pair applied where the left text is present
PAGE_EDITS = (
    ("#sta-plot{height:150px;margin-top:4px}", "#sta-plot{height:240px;margin-top:4px}"),
    ("  #sta-plot{height:120px}", "  #sta-plot{height:190px}"),
    ("staLabel(name)+' - water level'+staAnomNote(name)",
     "staLabel(name)+' - water level and surface current speed'+staAnomNote(name)"),
    ("return ' anomaly (means removed: observed '+f(mu.obs)+' m, model '+f(mu.model)+' m)';",
     "return ' (level as anomaly, own means removed: '+(mu.obs===null||mu.obs===undefined?''"
     ":'observed '+f(mu.obs)+' cm, ')+'model '+f(mu.model)+' cm)';"),
    ("return ' anomaly (means removed: observed '+f(mu.obs)+' cm, model '+f(mu.model)+' cm)';",
     "return ' (level as anomaly, own means removed: '+(mu.obs===null||mu.obs===undefined?''"
     ":'observed '+f(mu.obs)+' cm, ')+'model '+f(mu.model)+' cm)';"),
    ('<span class="ttl">Water level</span>', '<span class="ttl">Level and current</span>'),
)


def load_env() -> None:
    env = ROOT.parent / "StagnoneDT" / ".env"
    for raw in env.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def cmems_hourly(dataset: str, variables: tuple, t0: pd.Timestamp, t1: pd.Timestamp) -> xr.Dataset | None:
    name = f"{dataset.split('_')[3]}_{'-'.join(variables)}_{t0:%Y%m%d%H}_{t1:%Y%m%d%H}.nc"
    path = CACHE / name
    if not path.exists():
        try:
            load_env()
            import copernicusmarine
            CACHE.mkdir(parents=True, exist_ok=True)
            copernicusmarine.subset(
                dataset_id=dataset, variables=list(variables),
                start_datetime=f"{t0:%Y-%m-%dT%H:%M:%S}", end_datetime=f"{t1:%Y-%m-%dT%H:%M:%S}",
                minimum_longitude=BLUE[0] - BOX, maximum_longitude=BLUE[0] + BOX,
                minimum_latitude=BLUE[1] - BOX, maximum_latitude=BLUE[1] + BOX,
                output_directory=str(CACHE), output_filename=name,
                username=os.environ["CMEMS_USERNAME"], password=os.environ["CMEMS_PASSWORD"],
                disable_progress_bar=True,
            )
        except Exception as e:      # the page is still written without the series
            print(f"  CMEMS {dataset} not available: {type(e).__name__}: {str(e)[:160]}")
            return None
    return xr.open_dataset(path)


def nearest_wet(ds: xr.Dataset, var: str) -> xr.Dataset:
    ok = np.isfinite(ds[var].isel(time=0)).values
    lon, lat = np.meshgrid(ds.longitude.values, ds.latitude.values)
    d = np.where(ok, np.hypot((lon - BLUE[0]) * np.cos(np.radians(BLUE[1])), lat - BLUE[1]), np.inf)
    j, i = np.unravel_index(np.argmin(d), d.shape)
    return ds.isel(latitude=j, longitude=i)


def to_frames(s: pd.Series, times: pd.DatetimeIndex) -> pd.Series:
    """Hourly means, centred on their time stamp in the CMEMS files
    (hourly_mean_centered_at_time_field), interpolated linearly to the frames."""
    s = s.copy()
    s.index = pd.DatetimeIndex(s.index).tz_localize(None) if s.index.tz is not None else s.index
    full = s.reindex(s.index.union(times)).interpolate("time", limit_area="inside")
    return full.reindex(times)


def as_list(values, nd=3) -> list:
    return [None if not np.isfinite(x) else round(float(x), nd) for x in np.asarray(values, dtype=float)]


def blue_speed(times: pd.DatetimeIndex) -> list | None:
    if not BLUE_CSV.exists():
        return None
    b = pd.read_csv(BLUE_CSV, index_col=0, parse_dates=True)["current_abs_speed"] / 100.0
    half = pd.Timedelta("15min")
    b = b.loc[times[0] - half:times[-1] + half].dropna()
    if b.empty:
        return None
    m = b.resample("30min", offset="15min").mean()
    m.index = m.index + half
    m = m.reindex(times)
    return as_list(m.values) if np.isfinite(m.values).sum() > 4 else None


def comparison(times: pd.DatetimeIndex, skip: int) -> dict:
    t0, t1 = times[0].floor("h") - pd.Timedelta("1h"), times[-1].ceil("h") + pd.Timedelta("1h")
    out = {"wl": [], "spd": []}
    ssh = cmems_hourly(*SSH_HOURLY, t0, t1)
    if ssh is not None:
        z = nearest_wet(ssh, "zos")["zos"].to_series() * 100.0         # cm
        z = to_frames(z, times)
        z = z - z.iloc[skip:].mean()
        if z.notna().any():
            out["wl"].append({"label": "CMEMS", "y": as_list(z.values)})
    cur = cmems_hourly(*CUR_HOURLY, t0, t1)
    if cur is not None:
        c = nearest_wet(cur, "uo")
        spd = np.hypot(c["uo"], c["vo"]).to_series()
        spd = to_frames(spd, times)
        if spd.notna().any():
            out["spd"].append({"label": "CMEMS", "y": as_list(spd.values)})
    obs = blue_speed(times)
    if obs is not None:
        out["spd"].insert(0, {"label": "BLUE buoy", "y": obs})
    return out


def model_speed(page_dir: Path, info: dict) -> dict:
    grids = [xr.open_dataset(page_dir / f"demo_{g}.nc") for g in ("fine", "coarse")
             if (page_dir / f"demo_{g}.nc").exists()]
    out = {}
    for name, s in info.items():
        series = None
        for ds in grids:
            lons, lats = ds["lon"].values, ds["lat"].values
            if not (lons[0] <= s["lon"] <= lons[-1] and lats[0] <= s["lat"] <= lats[-1]):
                continue
            i = int(np.abs(lons - s["lon"]).argmin())
            j = int(np.abs(lats - s["lat"]).argmin())
            u = ds["mesh2d_ucx"].isel(lat=j, lon=i).values
            v = ds["mesh2d_ucy"].isel(lat=j, lon=i).values
            if np.isfinite(u).any():
                series = np.hypot(u, v)
                break
        out[name] = None if series is None else as_list(series)
    for ds in grids:
        ds.close()
    return out


def patch_html(html: str) -> str:
    if "/* station-panels */" in html:
        html = re.sub(r"/\* station-panels \*/.*?/\* /station-panels \*/\n", lambda m: JS, html, flags=re.S)
    else:
        start = html.index("function staTraces(name){")
        end = html.index("// Moving the cursor is a relayout")
        html = html[:start] + JS + html[end:]
    for a, b in PAGE_EDITS:
        html = html.replace(a, b)
    return html


def apply(page_dir: Path, page: str = "index.html") -> None:
    meta_path = page_dir / "data" / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    for key in ("sta_info", "sta_model", "sta_obs", "sta_label", "sta_mean"):
        if isinstance(meta.get(key), dict):
            for name in DROPPED:
                meta[key].pop(name, None)
    times = pd.DatetimeIndex(pd.to_datetime(meta["times"]))
    meta["sta_spd"] = model_speed(page_dir, meta["sta_info"])
    meta["sta_cmp"] = {BLUE_NAME: comparison(times, int(meta["frames_per_day"]))} \
        if BLUE_NAME in meta["sta_info"] else {}
    meta_path.write_text(json.dumps(meta), encoding="utf-8")
    html_path = page_dir / page
    html_path.write_text(patch_html(html_path.read_text(encoding="utf-8")), encoding="utf-8")
    got = {k: [s["label"] for s in v] for k, v in meta["sta_cmp"].get(BLUE_NAME, {}).items()}
    print(f"stations of {html_path}: {', '.join(meta['sta_info'])}; comparison at {BLUE_NAME}: {got}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("page_dir", type=Path)
    ap.add_argument("--page", default="index.html")
    a = ap.parse_args(argv)
    apply(a.page_dir, a.page)
    return 0


if __name__ == "__main__":
    sys.exit(main())
