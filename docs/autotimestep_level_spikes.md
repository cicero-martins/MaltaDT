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

- **Qawra.** A checkerboard of alternating cells of ±3 to ±6 m spreads over some 600 m around a small islet and is gone 30 minutes later. The cells carry bed levels of −79 m beside −36 m (Section 4).
- **Żonqor.** Two triangles of a refinement transition between 120 m and 240 m cells take opposite levels of ±2 to 3 m in a single snapshot. The same site holds the larger of the two spikes of the winter renewal run under the default, ±0.8 m on 11 February 2026, so the transition is marginal under either criterion and the larger step brings it out more often.
- **Dwejra.** A cell at the cliff of the west coast of Gozo, its bed at −60 m beside −81 m, lies 3 m below its neighbours for hours in the ICON-2I case and in one episode of the summer case with a prescribed level, while the ERA5 case under the same numerics keeps it clean.

## 4. Bed levels at the sites

Mesh v03 takes its bed level at the nodes, sampled bilinearly from the 10 m grid of the MEPA survey (CDI `4036_MEPA`, sonar given precedence over LiDAR, `mepa_4036_merged_10m_wgs84_mesh_sampling.tif`) and from the EMODnet DTM where that grid has no data, and FM interpolates the cell and link levels from the nodes (`bedLevType = 3`). A node therefore carries the value of the 10 m pixels around it and no average over the cell, so that a single anomalous pixel enters the mesh unchanged. The 10 m grid is itself a nearest-neighbour resample of 2 m mosaics, left unfiltered because a despiking criterion tested on it flagged the coastal cliffs rather than artefacts ([mepa_4036_dataset.md](mepa_4036_dataset.md), Section 8).

The cells that carried a spike in at least half as many snapshots as the most frequent cell of their site are compared with the grid beneath them.

| Site | Cell | Node bed levels (m) | 10 m grid in the cell, min / median / max (m) | Source in the cell | EMODnet at the centre (m) | Snapshots with a spike |
|---|---|---|---|---|---|---|
| Qawra | 9120 | −23, −10, **−79**, −28 | −91 / −20 / −7 | sonar | −17 | 7 |
| Qawra | 13813 | −31, −28, **−79**, −9 | −146 / −26 / −8 | sonar | −20 | 7 |
| Qawra | 18124 | −5, −9, **−79**, +1 | −71 / −2 / +2 | sonar 56 %, LiDAR 43 % | +1 | 7 |
| Dwejra | 10863 | −81, −72, −4, −60 | −80 / −61 / −4 | sonar | −63 | 46 |
| Dwejra | 14707 | 0, −60, −4, +13 | −62 / −21 / −1 | sonar 69 %, LiDAR 31 % | −45 | 58 |
| Żonqor | 1740 | −29, −30, −2 | −33 / −11 / 0 | sonar | −19 | 4 |
| Żonqor | 2249 | −2, −30, −17 | −33 / −13 / 0 | sonar | −17 | 4 |

![Bed levels at the three sites](figures/level_spikes_bathymetry.png)

*The 10 m grid sampled by the mesh with the cells of v03 (white) and the recurrent spike cells (red), the source of each 10 m pixel, and a zonal profile through the spike cells comparing the 10 m grid, the EMODnet DTM and the node bed levels (red for the spike cells).*

The three sites differ in the nature of the bed beneath the spike cells.

- **Qawra.** The three cells with seven snapshots each share one node at −79 m, while the median of the grid in each is −2 to −26 m and EMODnet gives +1 to −20 m. The node falls on a line of isolated sonar pixels of −70 to −156 m some 300 m long, north-south across a shelf of 15 to 30 m, which rises back to the surrounding depth within one pixel on either side. A pit of that form has no counterpart in EMODnet and is taken as an artefact of the sonar mosaic. Over the whole mesh, two wet nodes depart from the median of the grid within 90 m by more than 40 m, this one and a second 1.8 km to the west (14.387 E, 35.972 N, −124 m against a median of −64 m), where no spike has been recorded.
- **Dwejra.** The two cells straddle the cliff of the west coast of Gozo, the nodes spanning +13 to −81 m over 120 m, and EMODnet shows the same descent at coarser scale. The bed is genuine, and one cell holds a node on land and a wet node 60 m deep.
- **Żonqor.** The two triangles of the refinement transition lie on a rocky bottom whose grid ranges from 0 to −33 m within each, the nodes taking −2 and −30 m, and EMODnet gives a smoothed −17 to −19 m. The relief is consistent across neighbouring pixels and is taken as genuine.

## 5. Reading

Under `autoTimeStep = 3` with implicit vertical momentum the run stays bounded and the harbours are free of spikes, while a few coastal cells depart by metres. Under the default the same sites are quiet or nearly so, a single departure of 0.8 m in 2353 snapshots. The spike cells share one property, nodes that differ by 30 to 90 m within a cell of 120 m, which arises from an artefact of the survey at Qawra and from genuine relief at Dwejra and Żonqor. A step limited by the horizontal outflow alone ignores the vertical exchange, which is largest where the bed is steep, and the larger step lets these cells cross a limit that the default keeps them below. The difference between the ERA5 and ICON-2I winter cases, 3 against 71 snapshots, indicates that the forcing decides whether a marginal cell is crossed, which makes the comparison of the two wind fields depend on the numerics rather than the wind.

## 6. Settings in reference models

The time step criterion of the models available locally was tallied over their MDU files. The production model of the Adelaide Receiving Environment shared by Deltares (AREM-FM, z-layers, 50 layers, maximum step 120 s) uses `autoTimeStep = 3` with explicit vertical momentum (`vertAdvTypMom = 6`) and `CFLMax = 0.7`. The Vietnam tutorial model of the EDITO course (sigma, 10 layers) uses `autoTimeStep = 1` with explicit vertical momentum. The three-dimensional test cases of the Delft3D FM Suite 2025.01 that declare the criterion use 5 in eight cases, 1 in seven, 3 in two and 4 in two, with `vertAdvTypMom = 3` in most of them and `CFLMax = 0.5` in many. The comment written by FM beside the keyword reads "1 = 2D (hor. out), 3 = 3D (hor. out), 5 = 3D (hor. inout + ver. inout)", so that modes 1 and 3 both limit by the horizontal outflow, by depth-averaged and layer velocities respectively.

## 7. Variants of the time step

The ICON-2I winter case, the one with the most spikes, was repeated with three variants, each differing from it in one key. The first two bound the step below the values reached at the spikes, the third applies the depth-averaged form of the same criterion.

| Case | Change | Snapshots with a spike | Largest departure (m) | Mean step (s) | Wall time (h) |
|---|---|---|---|---|---|
| `..._icon2i_at3_2026` | none | 71 of 673 | 5.4 | 20.8 | 1.85 |
| `..._icon2i_at3cfl05_2026` | `CFLMax = 0.5` | 47 of 673 | 6.7 | 16.3 | 3.4 |
| `..._icon2i_at3dt10_2026` | `dtMax = 10` s | 15 of 673 | 7.2 | 8.6 | 4.9 |
| `..._icon2i_at1_2026` | `autoTimeStep = 1` | 464 of 673 | | 28.7 | 2.0 |

The wall time of the case with `dtMax = 10` s is inflated by a placement of its ranks across both sockets of the server. A smaller step reduces the spikes at Dwejra and leaves those at Qawra in place or larger, and under `dtMax = 10` s the largest departure falls at the second pit of the sonar mosaic, 14.387 E, 35.972 N, where the case without the bound has none. The criterion on the depth-averaged velocity spikes in most snapshots. None of the variants removes the departures, which follow the bed of the cells rather than the length of the step.

## 8. Bed level as the median over the area of the node

Mesh v03m (`scripts/resample_mesh_bed.py --mesh v03 --out v03m`) keeps the nodes and faces of v03 and replaces the bed level of each node by the median of the 10 m grid within a square centred on the node, its side the median length of the edges meeting there. Pixels above 0 m, emerged land of the LiDAR survey, enter the median as 0 m, so that a node on the shore takes the level of the shoreline rather than of the cliff behind it. A node whose square is less than half covered by the 10 m grid keeps its EMODnet value, and the minimum depth of 0.5 m inside the harbours is applied again. The median replaces the value at 86 per cent of the nodes. Of the wet nodes, 171 change by more than 5 m and 49 by more than 10 m, the largest changes at nodes at the top of the cliffs of the south coast and of Gozo that carried land levels of +100 to +120 m and now carry −33 to −43 m. The node of Qawra moves from −79 to −17 m and that of the second pit from −124 to −20 m, the node at Dwejra from −4 to −31 m, and the nodes at Żonqor by less than 4 m. Inside the harbours the median change is 0.12 m, and the stations move by 0.0 to 0.5 m (Senglea −10.90 to −11.45 m, the head of Msida Creek −2.13 to −2.59 m).

Two runs under `autoTimeStep = 3` with `vertAdvTypMom = 3` were made on v03m. The first, with ICON-2I forcing from a cold start on 1 January 2026 to 25 January, holds no snapshot beyond 0.5 m in 1153, its largest departure 0.31 m on the south coast. The second repeats the ERA5 winter case, restarted on 11 January from the state of the winter renewal run on v03 (`ren1`), so that the mesh is its only difference from the case on v03 under the same numerics and from the renewal run `ren2` under the default criterion by the mesh and the criterion. It holds one snapshot with a spike in 673, at the triangles of Żonqor whose nodes the median leaves nearly unchanged, against three on v03, at a mean step of 15.1 s and 2.5 h of wall time.

| Run, 11 to 25 January 2026, ERA5 | Mesh | autoTimeStep | Snapshots with a spike | Mean step (s) |
|---|---|---|---|---|
| `ren2` | v03 | 5 | 0 | 1.3 to 2.5 |
| `..._0111_0125_uv_thd_at3_2026` | v03 | 3 | 3 | 15.4 |
| `..._0111_0125_uv_thd_rst_at3_2026` | v03m | 3 | 1 | 15.1 |

The water level at the stations differs between v03 and v03m under the same criterion by 0.03 to 0.05 cm rms in the Grand Harbour and offshore and by 0.1 to 0.2 cm at the heads of Marsamxett. Both depart from `ren2` by the same 1.5 to 2.2 cm, a mean offset of 0.9 cm with the rest spread over the record. The standard deviation of the level in four period bands separates the effect of the mesh from that of the criterion.

| Station | `ren2`, v03, mode 5, 12–30 min | v03, mode 3, 12–30 min | v03m, mode 3, 12–30 min | `ren2` 30–120 min | v03, mode 3, 30–120 min | v03m, mode 3, 30–120 min |
|---|---|---|---|---|---|---|
| BLUE buoy | 0.09 | 0.07 | 0.06 | 0.20 | 0.14 | 0.14 |
| Senglea | 0.20 | 0.18 | 0.18 | 0.22 | 0.16 | 0.16 |
| Head of Marsa | 0.28 | 0.25 | 0.25 | 0.22 | 0.16 | 0.16 |
| Sliema Creek | 0.11 | 0.14 | 0.09 | 0.20 | 0.15 | 0.15 |
| Head of Msida Creek | 0.13 | 0.21 | 0.11 | 0.20 | 0.14 | 0.14 |
| Pietà Creek | 0.12 | 0.18 | 0.10 | 0.20 | 0.15 | 0.15 |

*Standard deviation of the water level (cm) within each period band, 11 to 25 January 2026. The bands of 4 to 12 and 120 to 300 minutes differ by less than 0.02 cm between the two meshes.*

In the band of 12 to 30 minutes, which holds the fundamental mode of the Grand Harbour, the two meshes give the same value in the Grand Harbour, while at the heads of Marsamxett v03 under mode 3 carries 25 to 60 per cent more than `ren2` and v03m returns to within 0.02 cm of it. The excess on v03 lies in bursts of oscillation of some 4 cm at the head of Msida Creek, the largest on 13 January, which v03m does not reproduce. In the band of 30 to 120 minutes both meshes under mode 3 carry some 30 per cent less than `ren2` at every station, offshore as in the harbours, so that this reduction belongs to the criterion and not to the bed.

![Water level at four stations](figures/mesh_v03m_stations.png)

*Water level at the BLUE buoy, Senglea, the head of Marsa and the head of Msida Creek, 11 to 25 January 2026, and its spectrum, for the renewal run under the default criterion and for v03 and v03m under autoTimeStep = 3. The band of the milgħuba, 0.2 to 2 cph, is shaded.*

The depth-averaged current shows the same separation. Against `ren2`, v03 and v03m under mode 3 depart by a median rms of 4.2 and 4.3 cm/s over domain B and of 0.8 cm/s in the harbours, some 40 to 60 per cent of the mean speed, and their maps of departure coincide, the largest along the west coast of Gozo, off Żonqor and the south coast and on the shelf north-east of Malta. At the stations the two meshes depart from `ren2` by the same amount within 0.3 cm/s, except at the head of Msida Creek (0.44 against 0.72 cm/s), where the bed of the station has moved by 0.46 m. Temperature differs by less than 0.2 °C in every case. At the BLUE buoy the top layer of all three runs correlates with the recorded current at 0.10 to 0.11 in complex correlation and carries 23 to 27 cm/s against 7.5 cm/s recorded, a departure common to the three runs and within the period in which the buoy record of currents carries noise ([blue_buoy_dataset.md](blue_buoy_dataset.md)).

![Bed change and departure of the depth-averaged current](figures/mesh_v03m_map.png)

*Change of the bed level from v03 to v03m (left) and rms vector difference of the depth-averaged current from the renewal run under the default criterion, for v03 (centre) and v03m (right) under autoTimeStep = 3, over domain B (top) and the harbours (bottom), 11 to 25 January 2026.*

## 9. Sea level at Portomaso

The PORTO station at Portomaso, St Julian's (14.493 E, 35.922 N), records the level every 10 s and covers 11 to 25 January 2026 with 4.2 per cent of the minutes missing, the longest gap 213 minutes. Senglea has been offline since December 2024 ([senglea_spectrum.md](senglea_spectrum.md)) and does not enter. The record was averaged to one minute after removing departures beyond 0.15 m from a five-minute running median, and compared with the model level at the stations nearest to it on the same stretch of coast, the mouths of Marsamxett and of the Grand Harbour, the station 4 km offshore and the BLUE buoy, 3 to 5 km away (`scripts/portomaso_band_skill.py`).

| Band (min) | Portomaso | `ren2`, v03, mode 5 | v03, mode 3 | v03m, mode 3 | Correlation, all runs |
|---|---|---|---|---|---|
| 4–12 | 0.56 | 0.06 | 0.05 | 0.05 | 0.00 |
| 12–30 | 0.55 | 0.10 | 0.09 | 0.08 | 0.01 to 0.02 |
| 30–120 | 0.76 | 0.21 | 0.15 | 0.15 | −0.05 to −0.04 |
| 120–300 | 0.47 | 0.31 | 0.32 | 0.32 | 0.07 to 0.11 |

*Standard deviation of the water level (cm) within each period band at Portomaso and at the mouth of Marsamxett in the three runs of Section 8, and the range of the correlation of the band-passed model level at the four stations with the band-passed record, 11 to 25 January 2026.*

![Water level at Portomaso and in the runs](figures/portomaso_band_skill.png)

*Water level in the band of 30 to 120 minutes at Portomaso and at the mouth of Marsamxett in the three runs, 12 to 25 January 2026 (top) and 19 to 21 January (centre), and the spectrum of the unfiltered level (bottom), with the band of 30 to 120 minutes shaded.*

The spectra of the record and of the runs coincide at periods longer than some 5 hours, where the tide and the response to the synoptic pressure lie. At shorter periods the record carries 5 to 10 times the standard deviation of the runs, 25 to 100 times the variance, and none of the runs correlates with it in any band below 2 hours. The largest recorded oscillations, up to 7 cm in the band of 30 to 120 minutes on 19 and 20 January, have no counterpart in the model. The forcing of the runs, ERA5 at hourly and 0.25° resolution, holds no pressure disturbance at the scale of the milgħuba, so the energy of the model in these bands is a free response of the shelf rather than a forced one, and the 30 per cent separating mode 3 from the default lies within a signal that is a fifth to a quarter of the recorded one. The record does not distinguish the two criteria, and a test of the band would require forcing that resolves the disturbances, such as the one-minute pressure of the PORTO stations.

## 10. Surface current against the HF radar

The surface current of the top layer was compared with the CALYPSO HF radar ([hfr_calypso_validation.md](hfr_calypso_validation.md)) in two windows (`scripts/hfr_skill_cases.py`), the totals of the network with flag 1 over domain B and the radial velocities of Ta' Barkat (BARK), 2 km east of the mouth of the Grand Harbour, over the same hours. The corridor is the set of radar cells within 5 km of the drifter tracks of July 2026, where the radials of BARK match the drifters at a correlation of 0.93. Vector agreement is given as the modulus of the complex correlation |ρ| and the rms of the vector difference, the radials as their correlation r and the ratio of standard deviations.

The first window is 11 to 25 January 2026, with the three runs of Section 8.

| Run, January 2026 | Totals, domain B: rms (m/s), \|ρ\| | Totals, corridor mean: rms, \|ρ\| | Radials BARK, domain B: r, std ratio |
|---|---|---|---|
| `ren2`, v03, mode 5 | 0.389, 0.15 | 0.254, 0.29 | −0.17, 0.39 |
| v03, mode 3 | 0.435, 0.07 | 0.245, 0.34 | −0.12, 0.42 |
| v03m, mode 3 | 0.435, 0.07 | 0.245, 0.35 | −0.13, 0.41 |

Cell by cell, over the 293 cells with good totals in at least half of the hours, the median complex correlation of `ren2` and of v03m under mode 3 is 0.46 and 0.45 west of Malta and Gozo, 0.29 and 0.29 on the shelf north-east of Malta and 0.18 and 0.17 to the east and south-east, and the median rms difference is 4 to 11 per cent larger under mode 3. The radials of BARK hold 5550 good values in the window against 41 649 in July, and neither run correlates with them. In winter the radar ranks the two criteria within the spread of its own agreement with the model, and v03 and v03m under the same criterion are indistinguishable.

![Surface current against the HF radar, January 2026](figures/hfr_skill_cases.png)

*Surface current averaged over the radar cells of the corridor, eastward and northward components of the totals (top two), and the radial velocity of BARK averaged over the bins of the corridor (bottom), 11 to 25 January 2026, for the HF radar and the three runs.*

The second window is 2 to 9 July 2026, which holds the drifter release and the departure of the southward current described in [hfr_calypso_validation.md](hfr_calypso_validation.md). The run under mode 3 (`v03_3d20s_0625_0709_uv_thd_at3_2026`) is restarted on 25 June from the summer renewal run, and it is compared with the continuation of that run under the default criterion (`v03_3d20s_0615_0915_uv_thd_ren2_2026`), so that the two share the state of 25 June and differ in the criterion alone.

| Run, July 2026 | Radials BARK, corridor: r, std ratio, rms (m/s) | Radials BARK, domain B: r, std ratio | Totals, corridor: mean northward (m/s) | Totals, corridor mean: rms, \|ρ\| |
|---|---|---|---|---|
| HF radar | | | −0.217 | |
| `ren2`, mode 5 | 0.77, 0.88, 0.129 | 0.63, 0.85 | −0.233 | 0.235, 0.22 |
| v03, mode 3 | 0.66, 0.70, 0.144 | 0.57, 0.69 | −0.152 | 0.221, 0.39 |

Under the default criterion the radials of BARK along the corridor are followed in phase and amplitude closer than under mode 3, and the mean northward component of the totals over the corridor, −0.217 m/s recorded, is −0.233 m/s under the default and −0.152 m/s under mode 3. Mode 3 weakens the southward current on the shelf east of Malta by some 0.08 m/s, the current whose deficit sets the drifter skill of July. The vector correlation of the mean over the corridor favours mode 3, 0.39 against 0.22, on hourly totals whose eastward component departs from both runs by 0.15 m/s in the mean.

![Surface current against the HF radar, July 2026](figures/hfr_skill_cases_jul26.png)

*Surface current averaged over the radar cells of the corridor, eastward and northward components of the totals (top two), and the radial velocity of BARK averaged over the bins of the corridor, positive away from the antenna (bottom), 2 to 9 July 2026, for the HF radar and the two runs of the same initial state under the default criterion and under autoTimeStep = 3.*

## 11. Reading of the tests

The spikes under `autoTimeStep = 3` follow the bed sampled at the nodes, not the length of the step. The median of the 10 m grid over the area of each node removes them at Qawra and Dwejra and with them the oscillation they set up at the heads of Marsamxett, and leaves the circulation and the response of the Grand Harbour as they are on v03, with a single marginal departure at the refinement transition of Żonqor. What remains between mode 3 and the default is a property of the criterion and does not depend on the mesh, namely a depth-averaged current that departs by some half of its mean speed over the shelf and a variance some 30 per cent lower in the band of 30 to 120 minutes.

The level at Portomaso does not separate the two criteria, since under ERA5 forcing both runs hold a fifth to a quarter of the recorded energy below 2 hours and no correlation with it. The HF radar separates them in summer, when the radials of BARK, the observation that best matches the drifters, favour the default in correlation and amplitude, and mode 3 weakens the southward current on the shelf east of Malta, already short in the model in July. In winter the radar does not rank them. The default is retained for the hindcasts, the renewal runs and the drifter comparisons. On v03m, mode 3 runs the forecast without spikes at a sixth of the wall time, with the summer current on the shelf weaker than under the default as a recorded limitation of the forecast product.
