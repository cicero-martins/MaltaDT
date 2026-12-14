"""Area-weighted mean temperature of the top layer over domain B, from partitioned FM maps.

Each partition contributes the faces it owns, weighted by their area
(mesh2d_flowelem_ba), so that the refined faces of the harbours do not dominate
the mean. The temperature of each listed day is that of the map output nearest
to 00 UTC. A run continued from a restart is given as a second case and joins
the first where its maps begin.

    python top_temperature_2026.py <case> [<case> ...] --days 2026-06-16 2026-06-21 \\
        --out top_temperature_2026.csv

Cases are directories under model/hindcast. Run on the server that holds the
partitioned maps.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

HIND = Path(__file__).resolve().parents[1] / "model" / "hindcast"


def domain_mean(case: str, days: pd.DatetimeIndex) -> pd.Series:
    """Area-weighted mean of the top-layer temperature on each day held by the maps of a case."""
    files = sorted((HIND / case / "output").glob(f"{case}_[0-9][0-9][0-9][0-9]_map.nc"))
    if not files:
        raise FileNotFoundError(f"no partitioned maps for {case}")
    num = np.zeros(len(days))
    area = 0.0
    held = np.zeros(len(days), bool)
    for f in files:
        part = int(f.stem.split("_")[-2])
        with xr.open_dataset(f) as ds:
            if "mesh2d_flowelem_domain" in ds:
                own = ds["mesh2d_flowelem_domain"].values == part
            else:
                own = np.ones(ds.sizes["mesh2d_nFaces"], bool)
            ba = ds["mesh2d_flowelem_ba"].values[own]
            times = pd.to_datetime(ds.time.values)
            for i, d in enumerate(days):
                if d < times[0] or d > times[-1]:
                    continue
                k = int(np.argmin(np.abs(times - d)))
                top = ds["mesh2d_tem1"].isel(time=k).values[..., -1][own]   # last layer at the surface
                num[i] += np.nansum(top * ba)
                held[i] = True
            area += ba.sum()
    return pd.Series(np.where(held, num / area, np.nan), index=days, name=case)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--days", nargs="+", required=True, help="dates, YYYY-MM-DD")
    ap.add_argument("--out", type=Path, default=Path("top_temperature_2026.csv"))
    args = ap.parse_args(argv)
    days = pd.DatetimeIndex([pd.Timestamp(d) for d in args.days])
    table = pd.concat([domain_mean(c, days) for c in args.cases], axis=1)
    table.index.name = "day"
    table.to_csv(args.out, float_format="%.2f")
    print(table.round(2).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
