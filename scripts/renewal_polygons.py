"""Polygons of the harbours used by the renewal estimates.

The same polygons seed the particles of renewal_opendrift.py and delimit the
initial patches of the passive tracers of build_hindcast_v02.py --tracers, so
that the Lagrangian and the Eulerian estimates refer to the same volumes.

Each polygon closes its harbour at the mouth and runs over land elsewhere, the
Valletta and Floriana ridge dividing the two. Only wet points are seeded or
initialised, so the course of a polygon over land is immaterial.
"""

from __future__ import annotations

HARBOURS = {
    "Grand Harbour": [(14.5195, 35.9022), (14.5262, 35.8990), (14.5300, 35.8900),
                      (14.5200, 35.8760), (14.4950, 35.8740), (14.4880, 35.8830),
                      (14.4930, 35.8875), (14.5030, 35.8925), (14.5110, 35.8975)],
    "Marsamxett": [(14.5195, 35.9022), (14.5160, 35.9080), (14.5100, 35.9110),
                   (14.4950, 35.9080), (14.4860, 35.9000), (14.4880, 35.8900),
                   (14.4930, 35.8875), (14.5030, 35.8925), (14.5110, 35.8975)],
}

# Name of the D-Flow FM tracer released in each polygon
TRACERS = {"gh": "Grand Harbour", "mx": "Marsamxett"}
