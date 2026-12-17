# Nested SWAN grids for the coupling with D-Flow FM

The wave model enters the Valletta configuration through the Delft3D DIMR coupling ("Online with FLOW"), in which SWAN is solved on structured grids and exchanges fields with the unstructured flow mesh at a fixed interval. The flow mesh is v03f (38 175 faces over domain B, 15 m over both harbour basins), whose time step under winter wind is not limited by transition triangles inside the basins. The grids are sized by `scripts/size_swan_nests.py`, which writes the table of Section 2 and the figure.

## 1. Role of the waves in the study

The principal question of the study is the renewal and circulation of the harbours. Waves bear on it through three terms that the uncoupled runs omit, namely the wave-induced radiation stress and its gradient where waves dissipate on the coast and at the breakwaters, the enhancement of the bottom stress under waves in the shallow parts of the basins, and the wind-sea roughness, which the flow model at present represents by a wind drag coefficient alone. The first two act mainly along the exposed coast between St Elmo and Tigné and at the entrances, so the question the coupling has to answer is whether the exchange across the mouths changes under storm waves, and by how much.

The sizing exercise of [domain_and_discretisation.md](domain_and_discretisation.md), Section 3, proposed two grids at 1200 and 250 m for the storm case study and the comparison at the BLUE buoy, and recorded that the penetration of waves into the basins, which is governed by diffraction at the breakwaters, is represented only approximately by a phase-averaged spectral model. The arrangement below keeps those two grids and adds a third at 50 m over the harbours as a test grid, whose purpose is to establish whether the wave forces inside the basins are large enough to matter for the circulation. If they are not, the third grid is dropped and the coupled configuration stays at two levels.

## 2. Grids

All three grids are regular in spherical coordinates (WGS84), as the flow mesh, with cells of equal size in metres at 35.9° N. Each is nested in the previous one (`NestedInDomain`), the ratio between successive levels being 4.8 and 5. The bed level of each grid is the bed level of the v03f nodes, interpolated linearly, so that the two models see the same bathymetry. The open boundary of the flow mesh, built in UTM, is not straight in longitude and latitude, so the nodes of the outer grid that fall outside it take the bed level of the nearest node, which keeps the whole boundary of the outer grid wet. Cells inside the coastline used for v03f, with the passage under the Manoel Island bridge open, are land.

| Grid | Extent | Cell | Nodes | Wet | Depth p10, p50, p90 (m) | Cells across the Grand Harbour and Marsamxett entrances | Relative cost |
|---|---|---|---|---|---|---|---|
| outer | 88 × 69 km, 14.030 to 15.010 E, 35.690 to 36.310 N | 1200 m | 75 × 59 = 4 425 | 4 201 | 85, 139, 554 | 0.3, 0.5 | 1.0 |
| coastal | 30 × 24 km, 14.360 to 14.690 E, 35.800 to 36.020 N | 250 m | 120 × 99 = 11 880 | 8 321 | 32, 102, 136 | 1.6, 2.2 | 2.0 |
| harbour | 8 × 8 km, 14.478 to 14.565 E, 35.868 to 35.940 N | 50 m | 158 × 161 = 25 438 | 13 639 | 12, 62, 111 | 8.0, 11.2 | 3.2 |

The entrance widths are 400 m for the Grand Harbour, the unobstructed mouth of the sizing exercise, and 560 m for Marsamxett, the inner section line of `estimate_basin_modes.py`. The relative cost is the number of wet cells against the outer grid, taking the iterations of a stationary computation as equal between grids. The BLUE buoy lies on the three grids at 102, 104 and 103 m of depth.

![Nested SWAN grids](figures/swan_nests.png)

*The three grids over the bed level of mesh v03f, with the outer grid over domain B (left), the coastal grid (centre) and the harbour grid (right), each on its own depth scale. Grey is land.*

The outer grid covers the whole flow domain, so that every flow cell receives wave forces from SWAN and the boundary of the wave model lies where the CMEMS wave product is prescribed. At 1200 m it holds 3.5 cells per cell of that product (4.2 km) and represents refraction over the plateau and the sheltering of the north-east coast by Malta and Gozo for the westerly and north-westerly sectors.

The coastal grid spans the north-east coast from St Paul's Bay to beyond Marsaskala, holding BLUE, both harbour mouths and the coast of Sliema and St Julian's, which faces the north-easterly and easterly sectors that carry the severe storms (Mazas and Farrugia, NW 45 per cent of sea states off Valletta, NE 19, E 15 and SE 20 per cent, with significant wave heights of 7 to 8 m in the north-easterly and easterly storms). At 250 m it matches the 1/500° (about 200 m) of the SWAN downscaling run by the group (Drago, 2018) and places 1.6 and 2.2 cells across the entrances, which resolves the approach but not the penetration.

The harbour grid covers both basins, their approaches and the BLUE buoy, its northern edge lying 4 km off the mouth of the Grand Harbour. The buoy is thereby an interior point of the grid that carries the waves into the mouths, so that the comparison at the buoy bears on the same field that reaches the harbours, and the boundary of the nest, where the spectra of the coastal grid are interpolated, lies seaward of the buoy rather than between the buoy and the mouths. For the wave height at the buoy itself, in 103 m of water, the coastal grid at 250 m would suffice. At 50 m it places 8 and 11 cells across the entrances and 2 to 4 cells across the inner creeks, which are 100 to 200 m wide. It resolves the planform of the basins, the refraction over their slopes and the sheltering by the breakwaters and headlands. It does not resolve diffraction, since the phase-decoupled approximation of SWAN requires cells of a fifth to a tenth of the wavelength, of order 10 m for a wave of 8 s in 10 m of water, so diffraction stays off on all grids. The penetration past the breakwaters is therefore represented by refraction and directional spreading alone, which is the limitation recorded in the sizing exercise, and the harbour grid gives the order of magnitude of the wave forces inside the basins rather than the agitation.

## 3. Forcing and exchange

| Item | Working value | Source |
|---|---|---|
| Boundary of the outer grid | TPAR series of significant wave height, peak period and mean direction on segments of the four sides, hourly | CMEMS MED waves, `cmems_mod_med_wav_anfc_4.2km_PT1H-i` (analysis-forecast) and `med-hcmr-wav-rean-h` (reanalysis), as in `../StagnoneDT/scripts/download_cmems_waves.py` |
| Directional spreading at the boundary | to be set from the CMEMS spectra where available, otherwise a working value | not yet established for this coast |
| Wind | the wind of the flow model (`FlowWind = 2`), ERA5 in the hindcasts and IFS in the forecast | as the flow model |
| Water level, current and bed from FM | `FlowWaterLevel`, `FlowVelocity`, `FlowBedLevel = 1` on all grids | the bed of the flow model where its mesh covers the SWAN cell and that of the `.dep` file elsewhere, so that the islands stay dry (below); the Stagnone configuration uses 2 |
| Return to FM | wave forces from dissipation (`WaveForces = dissipation 3d`) and the wave parameters for the bottom stress | as the Stagnone configuration |
| Mode | `SimMode = stationary`, a sequence of stationary solutions at each coupling | required by DIMR, see the StagnoneDT gotchas |
| Coupling interval | 600 s (`COMWriteInterval`, DIMR time step) | as the Stagnone configuration |
| Spectral resolution | 36 directions (10°), 32 frequencies from 0.04 to 1.0 Hz | 0.04 Hz holds peak periods up to 25 s, beyond the 15 s reached at BLUE, where sea states above 3 m have a median peak period of 11.9 s |
| Physics | third generation, Komen whitecapping, depth-induced breaking (α 1, γ 0.73), JONSWAP bottom friction, quadruplets, triads on the harbour grid | as the Stagnone configuration, with triads added where the depth falls below 10 m |
| Breakwaters | obstacles on the coastal and harbour grids, along the polylines of `malta_v03f_thd.pli` | the polylines that close the breakwaters on the flow mesh as thin dams |

The St Elmo breakwater is some 15 m wide and stands 42 m from the shore, and the Ricasoli breakwater is of similar width, both narrower than a cell of the harbour grid. Entered as land, each would either vanish or close a whole cell, together with the gap under the St Elmo bridge. A SWAN obstacle is a line independent of the grid, with a transmission and a reflection coefficient, so the two breakwaters are entered as obstacles on the polylines already used for the thin dams, which keeps the two models on the same geometry and leaves the gap open.

The spectral resolution departs from the 24 directions and 24 frequencies of the Stagnone configuration, which was dimensioned for the fetch-limited sea of a lagoon. The directional resolution matters off Valletta because the coast is sheltered from the dominant north-westerly sector and exposed to the north-easterly one, so the energy that reaches the mouths is the tail of a directional distribution.

The configuration constraints recorded for the Stagnone coupling transfer unchanged and are listed in `../StagnoneDT/docs/fm_2026_gotchas.md`. These are an explicit `ComInterval` in every MDU, `ncFormat = 3`, since the reopening of the communication file by SWAN fails under NetCDF4, the `TMP_ESMF_*.nc` regridding weights as inputs copied with the case, the exclusion of `hot_*.nc` files from any cloned case, and on simit the launch of SWAN under `taskset` without per-rank pinning, so that its threads are not confined to a single core.

The bed that SWAN receives from FM is selected by `FlowBedLevel`, where 1 takes the bed of the flow model on the SWAN cells that the flow mesh covers and keeps the bed of the `.dep` file on the others, and 2 extends the bed of the flow model over the cells it does not cover. Malta and Gozo are holes in the flow mesh, so under 2 they are filled with the bed of the surrounding water, 54 m at the centre of Gozo and 140 m at that of Malta on the outer grid, and no cell of the outer and coastal grids falls dry against 357 and 3771 land nodes in their `.dep` files. Under 1 the two grids hold 222 and 3548 dry cells and the significant height is zero over the islands. The grids therefore take `FlowBedLevel = 1`, the value written by `build_swan_case.py`.

The directions of the D-Waves map, `dir` and `pdir` in `wavm-*.nc`, are Cartesian, the direction towards which the waves travel measured anticlockwise from east, whatever the nautical convention declared in the `.mdw` file. At the northern boundary of the outer grid the map gives 330 to 331° where the TPAR files impose 298 to 302° nautical, the two related by nautical = 270° − Cartesian, and `swan_skill_blue.py` converts the map accordingly.

## 4. Cost

The cost of a stationary SWAN computation scales with the wet cells times the spectral bins. The three grids hold 26 200 wet cells and 1 152 bins, against some 30 000 cells and 576 bins in the two Stagnone grids (3 700 at 400 m and 26 700 at 100 m), a ratio of 1.7, and 0.8 without the harbour grid. On simit, with eight SWAN threads, the Stagnone coupling costs some 250 s of SWAN per model day at a coupling interval of 600 s, so the Valletta grids are expected to cost some 430 s per model day with the harbour grid and 200 s without it. The three-dimensional flow on v03 took 87 minutes of execution per model day in the forecast cycle of 1 December 2026 under winter wind, a figure that v03f is expected to reduce, so the coupling adds of the order of 5 to 10 per cent. These are estimates scaled on the Stagnone benchmark.

In the first coupled run (T1, Section 5), 48 hours of summer conditions on v03f with the outer and coastal grids and twelve SWAN threads, DIMR assigns 3212 s to the flow and 1661 s to the wave component, some 830 s of waves per model day and 34 per cent of the execution, four times the estimate without the harbour grid. The wave component includes the interpolation of the fields between the flow partitions and the SWAN grids, and whether the interpolation weights are computed once or at every exchange is not yet established. A coupling interval of 1800 s would divide the wave cost by three, and its effect on the waves at BLUE is a question for T2.

Over the seven days of T2 on v03m the wave component costs 5746 s under the default time-step criterion and 5436 s under mode 3 (`autoTimeStep = 3` with `vertAdvTypMom = 3`, [autotimestep_level_spikes.md](autotimestep_level_spikes.md)), some 800 s per model day as in T1, while the flow costs 22 101 s and 6227 s. The coupled week takes 7.7 h of wall time under the default criterion, the wave component being 21 per cent of it, and 3.2 h under mode 3, where the waves reach 47 per cent. Under mode 3 the coupled configuration costs some 28 minutes of execution per model day, so the wave component becomes the larger part of any further saving, and the coupling interval of 1800 s would bring the day to some 19 minutes.

## 5. Tests

| Test | Window | Grids | Measure |
|---|---|---|---|
| T1, coupling chain | 25 to 27 July 2025, cold start on v03f | outer, coastal | Run completes, wave fields vary at each coupling, no HDF errors, wall time per day |
| T2, offshore skill | 25 July to 1 August 2025 | outer, coastal | Significant wave height, peak period and direction at BLUE against the buoy and against CMEMS |
| T3, storm | 15 to 22 January 2026, Storm Harry, 8.6 m at BLUE on 20 January | outer, coastal, harbour | The same at BLUE, wave forces and set-up at the mouths and inside the basins |
| T4, effect on the circulation | the window of T3 | coupled against uncoupled | Depth-mean current at the stations of the mouths and of Senglea, exchange across the mouths, temperature |

T1 and T2 are run in the summer window of the first hindcast week, for which the uncoupled run, CMEMS and the buoy are all available.

T1 (case `v03f_3d20s_0725_0727_swan_t1`, water-level boundary of Section 6, 12 partitions on simit) completed the 48 hours in 81 minutes on 1 December 2026, with no HDF or MPI error. The wave height at the stations of the flow model changes 288 times, once per coupling interval of 600 s, and the average flow time step is 8.8 s. The period that FM receives (`twav` in the history file) is the mean period Tm−1,0 of SWAN (4.22 s against 4.19 s on the coastal grid at BLUE at 06:00 on 26 July) and not the peak period, which bears on any comparison with the peak period recorded at the buoy. The interval of the SWAN map output in the `.mdw` file is read in minutes, so the value of 1800 written by the case builder produced two maps in 48 hours, and the builder now writes 60 minutes for the maps and the coupling interval converted to minutes for the communication file.

| Significant wave height at BLUE, 25 July 06:00 to 27 July 00:00, hourly | Bias (m) | RMSE (m) | R |
|---|---|---|---|
| Coupled model against the buoy | +0.15 | 0.27 | 0.94 |
| CMEMS against the buoy | −0.17 | 0.29 | 0.96 |

The window holds one event, a north-westerly sea raised by a wind of 10 to 12 m/s at the buoy from the afternoon of 26 July. Over its last six hours the buoy records a mean significant height of 1.80 m, the coupled model 2.05 m and CMEMS 1.21 m, the model rising about one hour ahead of the buoy and arriving from 315 to 320°, against 320 to 333° at the buoy. In the calm before the event the model exceeds the buoy by 0.1 to 0.2 m. Two days with a single event are not a skill assessment, which is left to T2, and the comparison suggests only that the coupled waves at BLUE are of the right size and direction under a local wind sea. T3 places the harbour grid under the largest sea state of the record, and T4 decides whether the harbour grid stays. The criterion for keeping it is a change in the exchange across the mouths or in the current at the stations exceeding the difference between the uncoupled run and the observations it is compared with.

T2 was run on v03m, the mesh of the daily forecast, cold-started on 25 July 2025 with the configuration of T1, in five cases that differ in one element each. The hourly map of the coastal grid is read at the node nearest the buoy, 107 m deep, and compared with the buoy averaged over the hour centred on each map time and with CMEMS at the same point (`swan_skill_blue.py`), the first six hours being excluded.

| Case | Bed from FM | Element changed |
|---|---|---|
| `v03m_3d20s_0725_0801_swan_t2` | `FlowBedLevel = 2`, islands absent | none, default time-step criterion |
| `v03m_3d20s_0725_0801_swan_t2_at3` | 2 | time-step criterion of mode 3 (`autoTimeStep = 3` with `vertAdvTypMom = 3`) |
| `v03m_3d20s_0725_0801_swan_t2_rot9` | 2 | ERA5 wind turned by 9° anticlockwise over the whole domain, from 306 to 297° at BLUE |
| `v03m_3d20s_0725_0801_swan_t2_westh` | 2 | whitecapping of Van der Westhuysen in place of that of Komen |
| `v03m_3d20s_0725_0801_swan_t2_fbl1` | `FlowBedLevel = 1`, islands present | none, default time-step criterion |

| 25 July 06:00 to 31 July 23:00 2025, 162 hours | Hs bias (m) | Hs RMSE (m) | Hs R | Tp bias (s) | Direction bias (°) | Direction RMSE (°) |
|---|---|---|---|---|---|---|
| Islands absent, default criterion | +0.36 | 0.44 | 0.94 | −0.77 | −30 | 59 |
| Islands absent, mode 3 | +0.34 | 0.42 | 0.95 | −0.73 | −33 | 60 |
| Islands absent, wind turned by 9° | +0.36 | 0.43 | 0.95 | −0.76 | −31 | 59 |
| Islands absent, Van der Westhuysen | +0.32 | 0.40 | 0.95 | −0.76 | −30 | 59 |
| Islands present | +0.19 | 0.30 | 0.95 | −0.80 | −33 | 61 |
| CMEMS | −0.12 | 0.22 | 0.94 | −0.78 | −20 | 63 |
| Hours with Hs ≥ 1 m at the buoy, 86 hours | | | | | | |
| Islands absent, default criterion | +0.50 | 0.55 | 0.47 | +0.36 | −18 | 32 |
| Islands absent, wind turned by 9° | +0.49 | 0.54 | 0.48 | +0.37 | −19 | 33 |
| Islands absent, Van der Westhuysen | +0.44 | 0.50 | 0.47 | +0.38 | −18 | 32 |
| Islands present | +0.32 | 0.39 | 0.54 | +0.35 | −19 | 33 |
| CMEMS | −0.11 | 0.27 | 0.39 | +0.23 | −11 | 30 |

![Significant wave height, peak period and peak direction at BLUE, 25 to 31 July 2025, for the buoy, CMEMS and the coupled cases with the islands absent and present on the SWAN grids](figures/swan_skill_blue.png)

*Significant wave height (top), peak period (middle) and peak direction (bottom) at BLUE for the buoy, CMEMS and the cases `v03m_3d20s_0725_0801_swan_t2` (islands absent) and `v03m_3d20s_0725_0801_swan_t2_fbl1` (islands present). The buoy is averaged over the hour centred on each map time, the direction as a vector mean. The model peak direction is quantised by the 10° directional bins.*

Over the 43 hours shared with T1 the default case gives a bias of +0.15 m, an RMSE of 0.24 m and R 0.96 against the buoy, the values of T1 on v03f, so the mesh of the flow does not alter the waves at BLUE. The two time-step criteria differ by 0.02 m in bias and by at most 0.1 m at any hour, the wave field depending on the flow through the level and the current alone. With the islands absent from the SWAN grids the overestimate found in T1 persists through the week. The north-westerly sea that sets in on the afternoon of 26 July and lasts to 30 July holds 1.2 to 1.7 m at the buoy from 27 July and 1.9 to 2.3 m in the model, a median ratio of 1.36 over the hours above 1 m, while CMEMS stays at 0.95 of the buoy. The peak period of the wind sea is reproduced within 0.4 s, and the model peak direction lies 18 to 19° west of that of the buoy over the hours above 1 m. Under the calm of 25 July the buoy records a swell of 8 to 15 s that neither the model nor CMEMS holds, and after 30 July the buoy peak direction scatters between north and north-east while both models remain north-westerly, which accounts for most of the direction RMSE over the whole window.

The wind of the coupled runs is ERA5, and over the same week it is set against the anemometer of BLUE and the PORTO stations (`compare_wind_events.py`).

| 27 to 30 July 2025, 96 hours, wind from (°) and mean speed (m/s) | Observed | ERA5 | ICON-2I |
|---|---|---|---|
| BLUE | 297, 10.3 | 306, 10.1 | 306, 9.6 |
| Ċirkewwa, north-west end of Malta, 0 m | 297, 9.9 | 307, 10.3 | 301, 7.7 |
| Mġarr, Gozo, 5 m | 308, 7.0 | 307, 10.3 | 307, 7.0 |
| Elmo, 36 m | 296, 7.6 | 306, 10.1 | 309, 6.5 |
| Kordin, 62 m | 291, 9.1 | 307, 10.1 | 304, 4.9 |
| Open sea north-west of Malta, 14.20 E, 36.20 N | | 305, 10.4 | 305, 10.4 |

*Vector-mean direction and mean speed of the hourly wind over the north-westerly sea of 27 to 30 July 2025, at the anemometers and in the 10 m wind of ERA5 and ICON-2I. The anemometer of Qammieħ records some 3 m/s from scattered directions over the week, against 10 m/s at Ċirkewwa 2 km away, and is set aside.*

![Wind over the week of T2](figures/wind_events_jul2025.png)

*Hourly wind speed (left) and direction from which it blows (right) from 25 to 31 July 2025 at the BLUE buoy and the PORTO stations, observed and in ERA5 and ICON-2I, and at a point of the fetch north-west of Malta where the two models alone are compared. The shaded band marks 27 to 30 July.*

ERA5 holds the speed at BLUE within 1 per cent over the four days, at a correlation of 0.84 of the hourly speeds, and at Ċirkewwa, the exposed station upwind, within 4 per cent, while over the open sea north-west of Malta ERA5 and ICON-2I agree within 1 per cent and 1°. The speed of the forcing wind therefore does not account for the overestimate. The direction departs consistently, ERA5 blowing from 305 to 307° where BLUE, Ċirkewwa and Elmo record 296 to 297° and Kordin 291°, a rotation of some 9° towards the north that Mġarr on Gozo alone does not show. At BLUE that rotation bears on the fetch. A line from the buoy towards 290 to 305° meets the north-east coast of Malta within 17 to 25 km, whereas from 310° northward it crosses open sea to Sicily, some 90 km and more, so the recorded wind of 297° blows over a fetch limited by the coast and that of ERA5 lies at the edge of the open sector. The buoy records the waves from 330 to 350°, from within the open sector.

The wind turned to the recorded direction and the whitecapping of Van der Westhuysen lower the bias over 27 to 30 July from +0.48 m to +0.47 and +0.43 m, and the restoration of the islands lowers it to +0.30 m.

| 27 to 30 July 2025, 96 hours | Mean Hs (m) | Hs bias (m) | Hs RMSE (m) | Hs R | Median ratio to the buoy |
|---|---|---|---|---|---|
| Buoy | 1.39 | | | | |
| Islands absent, default criterion | 1.87 | +0.48 | 0.53 | 0.80 | 1.35 |
| Islands absent, wind turned by 9° | 1.86 | +0.47 | 0.52 | 0.80 | 1.34 |
| Islands absent, Van der Westhuysen | 1.82 | +0.43 | 0.48 | 0.80 | 1.31 |
| Islands present | 1.69 | +0.30 | 0.37 | 0.82 | 1.21 |
| CMEMS | 1.31 | −0.08 | 0.20 | 0.82 | 0.95 |

| Point, 27 to 30 July 2025 | Mean Hs, islands absent (m) | Mean Hs, islands present (m) | Mean direction from, islands absent (°) | Mean direction from, islands present (°) |
|---|---|---|---|---|
| Northern boundary, 14.30 E, 36.29 N, outer grid | 2.31 | 2.34 | 299 | 298 |
| North-west of Gozo, 14.20 E, 36.20 N, outer grid | 2.32 | 2.32 | 302 | 302 |
| North-east of Gozo, 14.35 E, 36.08 N, outer grid | 2.30 | 2.12 | 303 | 311 |
| Off St Paul's Bay, 14.45 E, 36.00 N, coastal grid | 1.97 | 1.81 | 311 | 320 |
| BLUE, coastal grid | 1.87 | 1.69 | 313 | 325 |
| East, 14.80 E, 36.05 N, outer grid | 2.27 | 2.17 | 299 | 304 |

*Mean significant height and vector-mean direction from which the waves travel, converted from the Cartesian map, along a line from the northern boundary to BLUE.*

The rotation of the wind leaves the sea at BLUE almost unchanged, which suggests that the sea there is raised over the open fetch to the north-west rather than along the coast, and the whitecapping of Van der Westhuysen removes a tenth of the overestimate. With the islands present the height at BLUE falls by 0.18 m and the mean direction turns from 313 to 325°, towards the 330 to 350° of the buoy, the sea from the north-west reaching the buoy around Gozo and Malta rather than across them. The remaining overestimate, +0.30 m over the event and a median ratio of 1.21, is not accounted for by the wind or the whitecapping tested, and the departure from CMEMS appears already north-east of Gozo, where SWAN holds 2.12 m against 1.51 m, while at the northern boundary the two agree within 0.05 m. The directional spreading at the boundary and the wind growth of SWAN remain to be tested against the week, before T3 places the grids under the storm.

## 6. Open boundary under the coupling

FM 2026.01 (kernel 1.2.184) stops at the initialisation of a coupled run whose open boundary is of the Riemann type. The fault lies in `setwavmubnd`, which sets the wave-induced mass flux at the open boundaries, and is raised by `waveModelNr = 3` alone, without the SWAN component, on 1 and on 12 partitions, with or without thin dams and with uniform or stretched layers. With 4 partitions and no thin dams the initialisation once passed, so the routine appears to read outside its arrays rather than to reject the boundary type. With the CMEMS height prescribed as the water level (`build_hindcast_v02.py --water-level-boundary`, the whole height rather than the half used as the Riemann signal) the coupled case initialises and runs.

The coupled runs therefore use a water-level boundary until the fault is resolved. A prescribed level reflects outgoing long waves ([open_boundary_pulse_test.md](open_boundary_pulse_test.md)), which bears on the long-wave response and on the oscillations of the harbours but little on the wave field at BLUE and on the renewal over days, so tests T1 to T3 are unaffected in what they measure, and T4 compares coupled and uncoupled runs under the same boundary. The fault is to be reported to Deltares with the case.

## 7. Open items

- The directional spreading at the boundary, which CMEMS does not supply in the integrated parameters, and which sets how much north-westerly energy turns around the coast towards the mouths.
- The overestimate of the wind sea at BLUE by a fifth in T2 with the islands present, +0.30 m over the north-westerly sea of 27 to 30 July, whose departure from CMEMS appears between the northern boundary and the north-east of Gozo, against the directional spreading at the boundary and the wind growth of SWAN.
- The use of the forecast IFS wind for SWAN in the daily cycle, and whether the coupled forecast fits within the daily window.
- The coefficients of the breakwater obstacles. Transmission depends on the type of structure and on the crest level above the water, from which the `DAM` option of SWAN computes it by the formulation of Goda, and reflection is high on a vertical wall and some 0.3 to 0.5 on a rubble mound. Neither the type nor the crest level of the two breakwaters is established. The cross-sections are expected in the work of Mazas and Farrugia on the Grand Harbour or from the group and Infrastructure Malta, and in their absence an emerged breakwater is entered with a transmission near zero as a working value.
