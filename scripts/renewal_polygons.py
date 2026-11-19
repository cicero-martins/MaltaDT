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

# Inlets of each harbour. A boundary between two adjacent inlets follows the
# spine of the peninsula between them, Senglea between French Creek and
# Dockyard Creek and Birgu between Dockyard Creek and Kalkara Creek, and the
# mouth of each inlet is the line between the tips of its two shores. In
# Marsamxett, Msida Creek is the head west of 14.4995 E with the yacht marina
# and the narrow arm to the south, Pieta Creek the bay between the shores of
# Ta' Xbiex and Pieta, and Manoel Island the water around the island west of
# its eastern tip, Lazzaretto Creek included. The rest of each harbour, its
# main channel and outer basin with Sliema Creek and Rinella, is not an inlet.
# Local usage at the University of Malta names French Creek the Dockyard, after
# the drydocks it holds, and Dockyard Creek the Cospicua arm, after the town at
# its head; the nautical names are kept here with the local ones alongside.
INLETS = {
    "Msida Creek": [(14.4860, 35.8920), (14.4995, 35.8920), (14.4995, 35.8995),
                    (14.4860, 35.8998)],
    "Pieta Creek": [(14.4995, 35.8920), (14.5100, 35.8920), (14.5100, 35.9000),
                    (14.5070, 35.9010), (14.4995, 35.8995)],
    "Manoel Island": [(14.4900, 35.8995), (14.4995, 35.8995), (14.5070, 35.9010),
                      (14.5085, 35.9040), (14.5085, 35.9095), (14.4900, 35.9095)],
    "Marsa": [(14.4900, 35.8740), (14.5065, 35.8740), (14.5065, 35.8875),
              (14.4900, 35.8875)],
    "French Creek": [(14.5125, 35.8866), (14.5145, 35.8912), (14.5180, 35.8830),
                     (14.5180, 35.8790), (14.5125, 35.8790)],
    "Dockyard Creek": [(14.5145, 35.8912), (14.5177, 35.8928), (14.5205, 35.8895),
                       (14.5235, 35.8860), (14.5235, 35.8790), (14.5180, 35.8790),
                       (14.5180, 35.8830)],
    "Kalkara Creek": [(14.5177, 35.8928), (14.5225, 35.8936), (14.5280, 35.8880),
                      (14.5260, 35.8850), (14.5235, 35.8860), (14.5205, 35.8895)],
}
INLET_HARBOUR = {"Msida Creek": "Marsamxett", "Pieta Creek": "Marsamxett",
                 "Manoel Island": "Marsamxett", "Marsa": "Grand Harbour",
                 "French Creek": "Grand Harbour", "Dockyard Creek": "Grand Harbour",
                 "Kalkara Creek": "Grand Harbour"}

# Name of the D-Flow FM tracer released in each polygon
TRACERS = {"gh": "Grand Harbour", "mx": "Marsamxett"}
