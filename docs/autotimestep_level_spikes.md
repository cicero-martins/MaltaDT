# Local water level spikes under autoTimeStep = 3

*Spikes extracted by `scripts/level_spikes_autotimestep.py extract` on simit-server and drawn by `scripts/level_spikes_autotimestep.py figure`. Cases in `model/hindcast/` and `forecast/` on simit-server; model output not versioned.*

## 1. Setting

D-Flow FM 2026.01 limits the time step in three-dimensional runs by default with `autoTimeStep = 5`, a Courant criterion on the horizontal and vertical fluxes entering and leaving each cell. On mesh v03 the vertical part of that criterion, acting on the vertical velocity of the refinement transitions, holds the mean step at 1.3 to 2.5 s. With `autoTimeStep = 3`, the criterion on the horizontal outflow alone, and `vertAdvTypMom = 3`, upwind implicit vertical advection of momentum in place of the explicit default 6, a run of 57 h restarted on 28 November 2026 kept a mean step of 13.3 s and stayed within 1.6 cm in level, 5 to 7 cm/s in current and 0.13 °C of the default at the stations. The pair was adopted in the daily forecast from the cycle of 5 December 2026 and used in two pairs of hindcasts of 14 days each:

- winter, 11 to 25 January 2026, ERA5 against ICON-2I wind and pressure (`..._0111_0125_uv_thd_at3_2026`, `..._0111_0125_uv_thd_icon2i_at3_2026`);
- summer, 25 June to 9 July 2026, Riemann against a prescribed water level at the open boundary (`..._0625_0709_uv_thd_at3_2026`, `..._0625_0709_uv_thd_wlb_at3_2026`).

## 2. Detection

A snapshot of the map output, written every 30 minutes, holds a spike where the water level of a cell departs from the median level of the domain at that instant by more than 0.5 m. The threshold lies an order of magnitude above the range of the surge and seiche signal of domain B, a few decimetres, so that a cell beyond it is a numerical departure. The renewal runs of 2026 (`ren2`, 2353 and 3937 snapshots) and the forecast cycle of 4 December 2026, all under the default `autoTimeStep = 5`, are scanned with the same criterion as references.

| Run | autoTimeStep | Snapshots | With a spike | Largest departure (m) |
|---|---|---|---|---|
| Winter renewal `ren2`, 11 Jan to 1 Mar 2026 | 5 | 2353 | 2 | 0.8 |
| Summer renewal `ren2`, 25 Jun to 15 Sep 2026 | 5 | 3937 | 0 | |
| Forecast cycle 4 Dec 2026 | 5 | 193 | 0 | |
| Winter, ERA5 | 3 | 673 | 3 | 1.8 |
| Winter, ICON-2I | 3 | 673 | 71 | 5.4 |
| Summer, Riemann | 3 | 673 | 0 | |
| Summer, prescribed level | 3 | 673 | 4 | 6.0 |
| Forecast cycle 5 Dec 2026 | 3 | 193 | 1 | 2.9 |
| Forecast cycle 6 Dec 2026 | 3 | 193 | 2 | 4.2 |
| Forecast cycle 7 Dec 2026 | 3 | 193 | 2 | 2.8 |

The forecast cycle of 7 December 2026 was stopped by the level check of the cycle (2.77 m). The checks of 5 and 6 December covered only the part of the window from which the published fields are drawn and did not see the spikes.

## 3. Sites

All spikes under `autoTimeStep = 3` fall at three coastal sites outside the harbours, on the north coast off Qawra, on the west coast of Gozo at Dwejra, and off Żonqor Point on the south-east coast.

![Sites of the spikes](figures/level_spikes_sites.png)

*Sites of the spikes over all runs under autoTimeStep = 3, with the number of snapshots holding a spike at each. The harbours and the BLUE buoy are free of them.*

The spikes are intermittent at Qawra and Żonqor, a single snapshot or two in a run, and persistent at Dwejra in the ICON-2I case, where one cell stays some 3 m below its neighbours for 6 to 12 hours at a time on 14 and from 21 to 25 January.

![Timeline of the spikes](figures/level_spikes_timeline.png)

*Spikes by run, largest departure per snapshot and site. The first, fourth and seventh rows are under autoTimeStep = 5, the first two over longer windows. The ERA5 and ICON-2I winter cases share initial state, boundary and numerics and differ only in the wind and pressure fields.*

The detail of the largest spike at each site shows the three forms.

![Snapshots around the largest spike at each site](figures/level_spikes_snapshots.png)

*Water level one snapshot before, at and after the largest spike at each site, and cell size with bed level (m) near it.*

- **Qawra.** A checkerboard of alternating cells of ±3 to ±6 m spreads over some 600 m around a small islet and is gone 30 minutes later. The cells carry bed levels of −79 m beside −36 m, and the merged bathymetry within 130 m of the cell centre spans −7 to −146 m, a depth implausible on the shelf off Qawra and likely an artefact of the survey grids.
- **Żonqor.** Two triangles of a refinement transition between 120 m and 240 m cells take opposite levels of ±2 to 3 m in a single snapshot. The same site holds the larger of the two spikes of the winter renewal run under the default, ±0.8 m on 11 February 2026, so the transition is marginal under either criterion and the larger step brings it out more often.
- **Dwejra.** A cell at the cliff of the west coast of Gozo, its bed at −60 m beside −81 m, lies 3 m below its neighbours for hours in the ICON-2I case and in one episode of the summer case with a prescribed level, while the ERA5 case under the same numerics keeps it clean.

## 4. Reading

Under `autoTimeStep = 3` with implicit vertical momentum the run stays bounded and the harbours are free of spikes, while three coastal cells where the bed falls steeply or the mesh changes size depart by metres. Under the default the same sites are quiet or nearly so, a single departure of 0.8 m in 2353 snapshots. The difference between the ERA5 and ICON-2I winter cases, 3 against 71 snapshots, indicates that the forcing decides whether a marginal cell is crossed, which makes the comparison of the two wind fields depend on the numerics rather than the wind. The cause is not established. A step limited by the horizontal outflow alone ignores the vertical exchange, which is largest where the bed is steep, and the sites coincide with the steepest bed of the domain and with a refinement transition.

## 5. Settings in reference models

The time step criterion of the models available locally was tallied over their MDU files. The production model of the Adelaide Receiving Environment shared by Deltares (AREM-FM, z-layers, 50 layers, maximum step 120 s) uses `autoTimeStep = 3` with explicit vertical momentum (`vertAdvTypMom = 6`) and `CFLMax = 0.7`. The Vietnam tutorial model of the EDITO course (sigma, 10 layers) uses `autoTimeStep = 1` with explicit vertical momentum. The three-dimensional test cases of the Delft3D FM Suite 2025.01 that declare the criterion use 5 in eight cases, 1 in seven, 3 in two and 4 in two, with `vertAdvTypMom = 3` in most of them and `CFLMax = 0.5` in many. The comment written by FM beside the keyword reads "1 = 2D (hor. out), 3 = 3D (hor. out), 5 = 3D (hor. inout + ver. inout)", so that modes 1 and 3 both limit by the horizontal outflow, by depth-averaged and layer velocities respectively.

## 6. Variants under test

The ICON-2I winter case, the one with the most spikes, is repeated with three variants, each differing from it in one key:

| Case | Change |
|---|---|
| `..._icon2i_at3dt10_2026` | `dtMax = 10` s |
| `..._icon2i_at3cfl05_2026` | `CFLMax = 0.5` |
| `..._icon2i_at1_2026` | `autoTimeStep = 1` |

The first two bound the step below the values reached at the spikes, the third tests the depth-averaged form of the same criterion. A variant that leaves no snapshot beyond 0.5 m over the 14 days, at a mean step well above the 1.3 to 2.5 s of the default, would replace the pair in the forecast and the hindcasts. The bed levels at Qawra are to be examined independently of the outcome, since a hole of a hundred metres on the shelf bears also on the circulation of the north coast.
