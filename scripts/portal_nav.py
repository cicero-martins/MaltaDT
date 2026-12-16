"""Navigation between the pages of the hindcast portal and the play button they share.

The portal of a hindcast holds four pages, the map of the hindcast (hindcast.html),
the map of the latest forecast cycle (forecast/index.html), the renewal of the
harbours (renewal/index.html) and the vertical sections in three dimensions
(sections/particles.html and sections/index.html). Each page receives, in the
top right corner of its map or scene, a row of buttons leading to the others
and to the portal of the long-wave scenarios, and a larger play button marked
in the accent colour. The index.html at the root of the portal sends the visitor
to the forecast page, the landing page, as in the Stagnone portal.

The blocks are delimited by comments, so that a page patched once is patched
again without duplication. The builders of the pages call add_nav(), and the
pages already written are patched in place with

    python portal_nav.py outputs/hindcast_portal/<case>
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# the scenarios of the long wave form a portal of their own, under another prefix
LONGWAVE_URL = "https://minio.dive.edito.eu/oidc-cmartinsjr/malta-longwave/index.html"
# prefix of the hindcast portal in the pages of the long-wave portal
HINDCAST_ROOT = "https://minio.dive.edito.eu/oidc-cmartinsjr/malta-hindcast/"
TARGETS = (("hindcast", "Hindcast", "hindcast.html"),
           ("forecast", "Forecast", "forecast/index.html"),
           ("renewal", "Renewal", "renewal/index.html"),
           ("sections", "3D sections", "sections/particles.html"),
           ("longwave", "Meteotsunami", LONGWAVE_URL))

CSS = """/* portal-nav */
.pnav{position:absolute;top:10px;right:10px;z-index:1100;display:flex;gap:6px;
  font:600 12.5px/1 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.pnav a{padding:8px 14px;border-radius:8px;text-decoration:none;color:#e6edf3;
  background:rgba(13,17,23,.86);border:1px solid #58c8d9;box-shadow:0 2px 10px rgba(0,0,0,.35)}
.pnav a:hover{background:#0e2b33}
.pnav a.on{background:#58c8d9;color:#0d1117;cursor:default}
body.light .pnav a{background:rgba(255,255,255,.92);color:#16202c;border-color:#0b7c8c}
body.light .pnav a.on{background:#0b7c8c;color:#fff}
.playbig{min-width:96px;padding:9px 18px!important;border-radius:9px!important;font-weight:700!important;
  font-size:14px!important;background:#58c8d9!important;color:#0d1117!important;border:0!important;
  box-shadow:0 2px 10px rgba(88,200,217,.35);cursor:pointer}
.playbig:hover{filter:brightness(1.1)}
body.light .playbig{background:#0b7c8c!important;color:#fff!important}
@media (max-width:760px){.pnav{top:8px;right:8px;gap:4px}.pnav a{padding:7px 9px;font-size:11.5px}}
/* /portal-nav */"""

# where the row of buttons goes in each page, and the id of its play button
PAGES = {
    "hindcast": ('<div id="map-wrap"><div id="map"></div>', "play-btn"),
    "forecast": ('<div id="map-wrap"><div id="map"></div>', "play-btn"),
    "renewal": ('<div id="map-wrap"><div id="map"></div>', "play"),
    "sections": ('<div id="stage">', "play"),
    "longwave": ('<div id="map-wrap"><div id="map"></div>', "play-btn"),
}
# the scene of the sections starts below the row, which would otherwise cover
# the top of its colour bars and the modebar of plotly
SECTIONS_CSS = "\n#stage #scene{top:48px}"


def nav_html(current: str, prefix: str) -> str:
    links = "".join(f'<a href="{"" if path.startswith("http") else prefix}{path}"'
                    f'{" class=\"on\"" if key == current else ""}>{label}</a>'
                    for key, label, path in TARGETS)
    return f'<!-- portal-nav --><nav class="pnav">{links}</nav><!-- /portal-nav -->'


def add_nav(html: str, current: str, prefix: str) -> str:
    """The page with the row of buttons and the play button, replacing earlier ones."""
    html = re.sub(r"/\* portal-nav \*/.*?/\* /portal-nav \*/\n?", "", html, flags=re.S)
    html = re.sub(r"<!-- portal-nav -->.*?<!-- /portal-nav -->", "", html, flags=re.S)
    anchor, play_id = PAGES[current]
    if anchor not in html or "</style>" not in html:
        raise ValueError(f"anchor of the {current} page not found")
    css = CSS + (SECTIONS_CSS if current == "sections" else "")
    html = html.replace("</style>", css + "\n</style>", 1)
    html = html.replace(anchor, anchor + nav_html(current, prefix), 1)
    # the play button takes the class once, whatever its other attributes
    html = re.sub(rf'<button id="{play_id}"(?![^>]*playbig)', f'<button id="{play_id}" class="playbig"',
                  html, count=1)
    return html


LANDING = "forecast/index.html"
# landing page of the portal; query and hash are carried over to the target
REDIRECT = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Valletta harbours portal</title>
<meta http-equiv="refresh" content="0; url={to}">
<script>location.replace('{to}'+location.search+location.hash)</script>
</head><body><p><a href="{to}">Valletta forecast</a> &middot;
<a href="hindcast.html">Valletta hindcast</a></p></body></html>
"""


def write_landing(portal: Path) -> None:
    """index.html at the root redirecting to the forecast page. A hindcast page
    written as index.html by an earlier builder is moved to hindcast.html."""
    index = portal / "index.html"
    if index.exists() and 'id="map-wrap"' in index.read_text(encoding="utf-8"):
        index.replace(portal / "hindcast.html")
        print(f"moved the hindcast page to {portal / 'hindcast.html'}")
    index.write_text(REDIRECT.format(to=LANDING), encoding="utf-8")


def patch_portal(portal: Path) -> None:
    write_landing(portal)
    back = portal / "sections" / "particles.html"
    if back.exists():
        back.write_text(back.read_text(encoding="utf-8").replace(
            '<a href="../index.html">&larr; Valletta hindcast map</a>',
            '<a href="../hindcast.html">&larr; Valletta hindcast map</a>'), encoding="utf-8")
    pages = (("hindcast", portal / "hindcast.html", ""),
             ("forecast", portal / "forecast" / "index.html", "../"),
             ("renewal", portal / "renewal" / "index.html", "../"),
             ("sections", portal / "sections" / "particles.html", "../"),
             ("sections", portal / "sections" / "index.html", "../"))
    for current, path, prefix in pages:
        if not path.exists():
            print(f"absent, left as it is: {path}")
            continue
        path.write_text(add_nav(path.read_text(encoding="utf-8"), current, prefix), encoding="utf-8")
        print(f"patched {path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    patch_portal(Path(sys.argv[1]))
