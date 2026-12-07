"""Local water level spikes under autoTimeStep = 3, extracted and drawn.

A snapshot of the map output holds a spike where the water level of a cell
departs from the median level of the snapshot by more than THR. The
extraction step runs where the map files are (simit-server) and writes a
small archive; the figure step runs locally.

    python level_spikes_autotimestep.py extract --out spikes.npz CASE_DIR [CASE_DIR ...]
    python level_spikes_autotimestep.py figure --npz spikes.npz

The extraction keeps, for every case, the list of spikes (time, cell centre,
level), and for the largest spike at each of the sites in SITES the cells
within ZOOM metres with their level one snapshot before, at and after it.
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from pathlib import Path

import numpy as np

THR = 0.5
ZOOM = 700.0
SITES = {"Qawra": (14.408, 35.968), "west Gozo": (14.189, 36.051), "Zonqor": (14.586, 35.856)}
ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "docs" / "figures"


def site_of(x: float, y: float) -> str:
    d = {k: np.hypot((x - lon) * 90e3, (y - lat) * 111e3) for k, (lon, lat) in SITES.items()}
    k = min(d, key=d.get)
    return k if d[k] < 1500 else "other"


def extract(cases: list[str], out: str) -> None:
    import xarray as xr
    res = {"cases": [], "spikes": [], "zoom": {}}
    for case in cases:
        name = Path(case).name
        res["cases"].append(name)
        best = {}
        files = sorted(glob.glob(f"{case}/output/*_00[0-9][0-9]_map.nc"))
        times = None
        for f in files:
            ds = xr.open_dataset(f)
            s1 = ds.mesh2d_s1.values
            times = [str(t)[:16] for t in ds.time.values]
            dev = s1 - np.nanmedian(s1, axis=1, keepdims=True)
            x, y = ds.mesh2d_face_x.values, ds.mesh2d_face_y.values
            for i, c in zip(*np.where(np.abs(dev) > THR)):
                site = site_of(x[c], y[c])
                res["spikes"].append([name, times[i], float(x[c]), float(y[c]), float(s1[i, c]), site])
                if site not in best or abs(dev[i, c]) > best[site][0]:
                    best[site] = (abs(dev[i, c]), f, i, x[c], y[c])
        res.setdefault("ntimes", {})[name] = len(times or [])
        res.setdefault("times", {})[name] = [times[0], times[-1]] if times else []
        for site, (_, f, i, xc, yc) in best.items():
            ds = xr.open_dataset(f)
            x, y = ds.mesh2d_face_x.values, ds.mesh2d_face_y.values
            near = np.where(np.hypot((x - xc) * 90e3, (y - yc) * 111e3) < ZOOM)[0]
            fn = ds.mesh2d_face_nodes.values[near]
            start = int(ds.mesh2d_face_nodes.attrs.get("start_index", 0))
            nx, ny = ds.mesh2d_node_x.values, ds.mesh2d_node_y.values
            polys = [[(float(nx[int(n) - start]), float(ny[int(n) - start])) for n in row if np.isfinite(n) and n >= start]
                     for row in fn]
            s1 = ds.mesh2d_s1.values
            idx = [max(i - 1, 0), i, min(i + 1, s1.shape[0] - 1)]
            res["zoom"][f"{name}|{site}"] = {
                "times": [str(ds.time.values[k])[:16] for k in idx],
                "s1": [s1[k, near].round(3).tolist() for k in idx],
                "bed": ds.mesh2d_flowelem_bl.values[near].round(1).tolist(),
                "area": ds.mesh2d_flowelem_ba.values[near].round(0).tolist(),
                "polys": polys, "centre": [float(xc), float(yc)]}
        print(f"{name}: {sum(1 for s in res['spikes'] if s[0] == name)} spike cells", flush=True)
    Path(out).write_text(json.dumps(res))
    print(f"written {out}")


def figure(npz: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    from matplotlib.collections import PolyCollection
    import geopandas as gpd

    res = json.loads(Path(npz).read_text())
    sp = pd.DataFrame(res["spikes"], columns=["case", "time", "x", "y", "s1", "site"])
    FIG.mkdir(parents=True, exist_ok=True)
    coast = gpd.read_file(ROOT / "data/processed/malta_coastline_wgs84.gpkg")
    label = {c: c.replace("v03_3d20s_", "") for c in res["cases"]}

    # 1. sites and counts of snapshots with a spike
    fig, ax = plt.subplots(figsize=(8, 6))
    coast.plot(ax=ax, color="0.8", edgecolor="0.4", lw=0.4)
    cnt = sp.groupby("site").apply(lambda g: g[["case", "time"]].drop_duplicates().shape[0])
    for site, (lon, lat) in SITES.items():
        n = int(cnt.get(site, 0))
        ax.scatter(lon, lat, s=40 + 6 * n, color="#c0392b", alpha=0.6, edgecolor="k", zorder=3)
        ax.annotate(f"{site}\n{n} snapshots", (lon, lat), xytext=(8, 8), textcoords="offset points", fontsize=9)
    ax.plot(14.5388, 35.9294, "b^", ms=7)
    ax.annotate("BLUE", (14.5388, 35.9294), xytext=(6, -12), textcoords="offset points", fontsize=8, color="b")
    ax.set_xlim(14.1, 14.65); ax.set_ylim(35.78, 36.1); ax.set_aspect(1 / np.cos(np.radians(36)))
    ax.set_xlabel("longitude"); ax.set_ylabel("latitude")
    ax.set_title(f"Sites of level spikes (|s1 - median| > {THR} m), all runs under autoTimeStep = 3")
    fig.tight_layout(); fig.savefig(FIG / "level_spikes_sites.png", dpi=130); plt.close(fig)

    # 2. timeline of spikes per run
    runs = [c for c in res["cases"] if res["ntimes"].get(c)]
    fig, axs = plt.subplots(len(runs), 1, figsize=(10, 1.1 * len(runs) + 1), squeeze=False)
    colors = {"Qawra": "#c0392b", "west Gozo": "#2471a3", "Zonqor": "#229954", "other": "0.4"}
    for ax, c in zip(axs[:, 0], runs):
        t0, t1 = pd.to_datetime(res["times"][c])
        g = sp[sp.case == c].copy()
        g["t"] = pd.to_datetime(g.time)
        g = g.loc[g.groupby(["t", "site"]).s1.apply(lambda s: s.abs().idxmax())] if len(g) else g
        for site, h in g.groupby("site"):
            ax.vlines(h.t, 0, h.s1.abs(), color=colors[site], lw=1.5, label=site)
        ax.set_xlim(t0, t1); ax.set_ylim(0, 6.5)
        ax.text(0.005, 0.85, f"{label[c]}  ({g.t.nunique() if len(g) else 0} of {res['ntimes'][c]} snapshots)",
                transform=ax.transAxes, fontsize=8, va="top")
        ax.tick_params(labelsize=7); ax.set_yticks([0, 3, 6])
    axs[-1, 0].set_ylabel("|s1| (m)", fontsize=8)
    h, l = [], []
    for ax in axs[:, 0]:
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            if ll not in l:
                h.append(hh); l.append(ll)
    fig.legend(h, l, loc="upper right", fontsize=8, ncol=3)
    fig.suptitle("Spikes by run, largest cell per snapshot and site", fontsize=10, x=0.3)
    fig.tight_layout(); fig.savefig(FIG / "level_spikes_timeline.png", dpi=130); plt.close(fig)

    # 3. the largest spike at each site: before, at, after
    keys = {}
    for k in res["zoom"]:
        c, site = k.split("|")
        if site == "other":
            continue
        v = max(abs(s) for s in res["zoom"][k]["s1"][1])
        if site not in keys or v > keys[site][0]:
            keys[site] = (v, k)
    fig, axs = plt.subplots(len(keys), 4, figsize=(15, 3.9 * len(keys)), squeeze=False,
                            gridspec_kw={"width_ratios": [1, 1, 1, 1]})
    for row, (site, (_, k)) in zip(axs, sorted(keys.items())):
        z = res["zoom"][k]
        polys = [p for p in z["polys"]]
        xc, yc = z["centre"]
        for j in range(3):
            ax = row[j]
            pc = PolyCollection(polys, array=np.array(z["s1"][j]), cmap="RdBu_r", edgecolor="0.3", lw=0.2)
            pc.set_clim(-3, 3)
            ax.add_collection(pc)
            coast.plot(ax=ax, color="0.85", edgecolor="0.4", lw=0.5, zorder=0)
            ax.set_xlim(xc - 0.007, xc + 0.007); ax.set_ylim(yc - 0.0055, yc + 0.0055)
            ax.set_aspect(1 / np.cos(np.radians(36))); ax.tick_params(labelsize=6)
            ax.ticklabel_format(useOffset=False)
            ax.set_title(f"{z['times'][j].replace('T', ' ')}", fontsize=9)
        fig.colorbar(pc, ax=row[2], fraction=0.046, label="water level (m)")
        ax = row[3]
        pc = PolyCollection(polys, array=np.sqrt(np.array(z["area"])), cmap="viridis", edgecolor="0.3", lw=0.2)
        ax.add_collection(pc)
        coast.plot(ax=ax, color="0.85", edgecolor="0.4", lw=0.5, zorder=0)
        for p, b in zip(polys, z["bed"]):
            if len(p) and np.hypot((np.mean([q[0] for q in p]) - xc) * 90e3, (np.mean([q[1] for q in p]) - yc) * 111e3) < 120:
                ax.annotate(f"{b:.0f}", (np.mean([q[0] for q in p]), np.mean([q[1] for q in p])), fontsize=5,
                            ha="center", va="center", color="w")
        ax.set_xlim(xc - 0.007, xc + 0.007); ax.set_ylim(yc - 0.0055, yc + 0.0055)
        ax.set_aspect(1 / np.cos(np.radians(36))); ax.tick_params(labelsize=6)
        ax.ticklabel_format(useOffset=False)
        fig.colorbar(pc, ax=ax, fraction=0.046, label="cell size (m)")
        ax.set_title("cell size, bed level (m) near the spike", fontsize=9)
        row[0].set_ylabel(f"{site}\n{label[k.split('|')[0]]}", fontsize=9)
    fig.tight_layout(); fig.savefig(FIG / "level_spikes_snapshots.png", dpi=120); plt.close(fig)

    tab = (sp.drop_duplicates(["case", "time", "site"]).groupby(["case", "site"]).size().unstack(fill_value=0))
    tab["snapshots"] = [res["ntimes"][c] for c in tab.index]
    print(tab.to_string())
    print("figures in", FIG.relative_to(ROOT))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("extract", "figure"))
    ap.add_argument("cases", nargs="*")
    ap.add_argument("--out", default="level_spikes.json")
    ap.add_argument("--npz", default="level_spikes.json")
    a = ap.parse_intermixed_args()
    extract(a.cases, a.out) if a.step == "extract" else figure(a.npz)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
