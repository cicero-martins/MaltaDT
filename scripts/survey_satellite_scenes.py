"""Survey of Sentinel-2 and Landsat 8/9 scenes over the Valletta harbours.

For every Sentinel-2 L2A scene (Earth Search, element84) and every Landsat 8/9
Collection 2 Level-2 scene (Microsoft Planetary Computer) over the harbours, the
cloud mask is read over a window holding the Grand Harbour and Marsamxett, and
the fraction of the window flagged as cloud, cirrus or cloud shadow is
recorded. The scene-level cloud cover of the catalogues refers to a tile of
110 km (Sentinel-2) or 185 km (Landsat) and says little about a window of
4 by 3 km, which is the reason for reading the mask.

Sentinel-2 classes counted as obstructed in the scene classification (SCL):
3 cloud shadow, 8 and 9 cloud of medium and high probability, 10 thin cirrus.
Landsat bits of QA_PIXEL counted as obstructed: 1 dilated cloud, 2 cirrus,
3 cloud, 4 cloud shadow.

Output: data/processed/satellite_scenes_harbours.csv, one row per acquisition.

Usage:
    python survey_satellite_scenes.py --start 2024-10-01 --end 2026-12-01
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from rasterio.io import MemoryFile
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parents[1]
# window over the Grand Harbour and Marsamxett, lon/lat WGS84
BBOX = (14.488, 35.875, 14.535, 35.906)
POINT = [14.51, 35.89]
EARTH_SEARCH = "https://earth-search.aws.element84.com/v1/search"
PC_SEARCH = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
PC_TOKEN = "https://planetarycomputer.microsoft.com/api/sas/v1/token/{account}/{container}"
SCL_OBSTRUCTED = (3, 8, 9, 10)
SCL_NODATA = (0,)
QA_OBSTRUCTED = (1 << 1) | (1 << 2) | (1 << 3) | (1 << 4)


def post(url: str, body: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())


def get(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.loads(r.read().decode())


def search(url: str, collection: str, start: str, end: str) -> list[dict]:
    body = {"collections": [collection],
            "intersects": {"type": "Point", "coordinates": POINT},
            "datetime": f"{start}T00:00:00Z/{end}T23:59:59Z", "limit": 100}
    items = []
    while True:
        d = post(url, body)
        items += d["features"]
        nxt = [l for l in d.get("links", []) if l.get("rel") == "next"]
        if not nxt or "body" not in nxt[0]:
            if nxt:
                print("  next page without a POST body, listing truncated", file=sys.stderr)
            return items
        body = {**body, **nxt[0]["body"]}


def window_read(href: str):
    # GDAL under Windows (schannel) rejects the certificate chain of the
    # buckets, so the mask file, of a few MB, is fetched whole by Python
    with urllib.request.urlopen(href, timeout=300) as r:
        data = r.read()
    with MemoryFile(data) as mem, mem.open() as src:
        tr = Transformer.from_crs("EPSG:4326", src.crs, always_xy=True)
        x0, y0 = tr.transform(BBOX[0], BBOX[1])
        x1, y1 = tr.transform(BBOX[2], BBOX[3])
        win = from_bounds(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), src.transform)
        return src.read(1, window=win)


def sentinel2(start: str, end: str) -> pd.DataFrame:
    items = search(EARTH_SEARCH, "sentinel-2-l2a", start, end)
    # several processings of one acquisition share a datetime; keep the latest
    by_time: dict[str, dict] = {}
    for it in items:
        t = it["properties"]["datetime"][:19]
        if t not in by_time or it["id"] > by_time[t]["id"]:
            by_time[t] = it
    rows = []
    for t, it in sorted(by_time.items()):
        try:
            scl = window_read(it["assets"]["scl"]["href"])
        except Exception as e:  # noqa: BLE001
            print(f"  {it['id']}: {e}", file=sys.stderr)
            continue
        valid = ~np.isin(scl, SCL_NODATA)
        if valid.sum() == 0:
            continue
        obstructed = np.isin(scl, SCL_OBSTRUCTED) & valid
        rows.append(dict(time=t, sensor="Sentinel-2", platform=it["properties"]["platform"],
                         id=it["id"], tile_cloud=it["properties"].get("eo:cloud_cover"),
                         obstructed=obstructed.sum() / valid.sum(),
                         water=(scl == 6).sum() / valid.sum()))
        print(f"  {it['id']} {rows[-1]['obstructed']:.2f}")
    return pd.DataFrame(rows)


def landsat(start: str, end: str) -> pd.DataFrame:
    items = search(PC_SEARCH, "landsat-c2-l2", start, end)
    tokens: dict[tuple, str] = {}
    rows = []
    for it in items:
        if it["properties"].get("platform") not in ("landsat-8", "landsat-9"):
            continue
        try:
            href = it["assets"]["qa_pixel"]["href"]
            # blob storage of the Planetary Computer is read with a SAS token
            # issued per storage account and container
            host, container = href.split("/")[2], href.split("/")[3]
            key = (host.split(".")[0], container)
            if key not in tokens:
                tokens[key] = get(PC_TOKEN.format(account=key[0], container=key[1]))["token"]
            qa = window_read(href + "?" + tokens[key])
        except Exception as e:  # noqa: BLE001
            print(f"  {it['id']}: {e}", file=sys.stderr)
            continue
        valid = qa != 1                     # fill
        if valid.sum() == 0:
            continue
        obstructed = ((qa & QA_OBSTRUCTED) > 0) & valid
        water = ((qa & (1 << 7)) > 0) & valid
        rows.append(dict(time=it["properties"]["datetime"][:19], sensor="Landsat",
                         platform=it["properties"]["platform"], id=it["id"],
                         tile_cloud=it["properties"].get("eo:cloud_cover"),
                         obstructed=obstructed.sum() / valid.sum(),
                         water=water.sum() / valid.sum()))
        print(f"  {it['id']} {rows[-1]['obstructed']:.2f}")
    return pd.DataFrame(rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--out", type=Path,
                    default=ROOT / "data" / "processed" / "satellite_scenes_harbours.csv")
    args = ap.parse_args(argv)
    df = pd.concat([sentinel2(args.start, args.end), landsat(args.start, args.end)])
    df["time"] = pd.to_datetime(df["time"])
    df = df.sort_values("time")
    df.to_csv(args.out, index=False)
    print(df.groupby("sensor")["obstructed"].describe())
    return 0


if __name__ == "__main__":
    sys.exit(main())
