# The drifter record of 2026

*Received 31 October 2026 from Prof. Adam Gauci of the Oceanography Malta Research Group as three files, `SST_DATA_9.csv`, `SST_DATA_11.csv` and `SST_DATA_12.csv`, held at `data/raw/drifters/` and not versioned. The record of unit 12 to 16 December 2026 was supplied on 16 December, with a copy to 6 December as `SST_SPB.xlsx`, the designation of the group for the mooring off St Paul's Bay, held at `data/raw/st_pauls_bay/`. Classified by `scripts/prepare_drifters_2026.py`, which writes `data/processed/drifters_2026.csv` and the figure `figures/drifters_2026_overview.png`.*

The three units transmit position and the temperature of their sensor at about 30 minutes. Two of them were released twice off the north and northeast coasts of Malta, on 20 May and on 6 July 2026, and are the first observation of Lagrangian transport available in the domain of the model. The third was held at a fixed point off the north coast from 21 July to the end of the record.

## 1. Contents

| | |
|---|---|
| Units | 9, 11 and 12, surface drifters by Satlink acquired by the University of Malta for the TecMAReco project (Ernst 2026), identified from the photograph of that announcement as the OceanWave buoy of Xeos by Satlink (Xeos 2025), a solar-powered hull of 37.4 cm diameter, 22.7 cm height and 6.5 kg without drogue, which measures waves and sea surface temperature; the identification awaits confirmation by the group |
| Variables | latitude, longitude, temperature of the sensor, time in UTC and in local time |
| Sampling | 30 minutes, with about 1 per cent of intervals near 60 minutes |
| Span | unit 11 from 14 April, unit 9 from 14 May and unit 12 from 16 July, all three to the last transmission, 15 September, 22 September and 16 December 2026 |
| Fixes | 3956 for unit 9, 3644 for unit 11 and 7047 for unit 12 |

The files hold every transmission from switch-on to the last one, with no flag. Time stamps are unique, and the local time agrees with UTC under the offset given. Unit 11 transmits from 42.91 N, 2.66 W, in northern Spain, from 14 to 16 April, before it reached Malta. The temperature reaches 44 to 54 °C in fixes on land under the sun and is a reliable sign of a unit out of the water.

## 2. Classification of the fixes

Each fix is assigned one status by the tests below, applied in this order of precedence.

| Status | Test | Unit 9 | Unit 11 | Unit 12 |
|---|---|---|---|---|
| land | inside the coastline of the Maltese Islands ([coastline_dataset.md](coastline_dataset.md)) | 153 | 157 | 32 |
| shore | within 50 m of that coastline | 3 | 3 | 0 |
| stationary | positions over the next 12 h within 200 m, outside the Maltese coastline | 104 | 183 | 0 |
| transport | speed from the previous fix above 1.0 m/s | 24 | 7 | 0 |
| outside | before or after a deployment and passing the tests above | 104 | 62 | 118 |
| drifting | within a deployment and passing every test | 3568 | 3232 | 0 |
| moored | unit 12 from 21 July 08:54 UTC | 0 | 0 | 6897 |

A deployment is a bracket of time within which a unit was at sea, read from the record, and its drifting part runs from the first fix after the last failure of a test in the first six hours of the bracket to the last fix before the next failure. The threshold of 1.0 m/s lies above the largest speed of any drifting fix, 0.86 m/s, and below the 1.1 to 10.6 m/s of the units aboard the vessel. The threshold of 50 m from the coast removes the fixes of a grounding unit, which the cells of about 120 m of mesh v03 along the open coast do not resolve. The stationary test identifies units grounded on the Libyan coast, outside the coastline used for the land test.

![Drifting tracks, domain B and the temperature of the units by status](../figures/drifters_2026_overview.png)

*Drifting parts of the July deployments to their end on the coast of Libya, with domain B outlined (a). Domain B with the drifting parts of both deployments, May dashed, and the other fixes by status (b). Temperature of the sensor of all three units over the record, coloured by the status of each fix (c).*

## 3. Deployments

| Deployment | Drifting from (UTC) | First drifting position | Drifting to (UTC) | In domain B | End |
|---|---|---|---|---|---|
| 9, May | 20 May 07:58 | 36.00 N, 14.38 E | 21 May 09:57 | 26.0 h, 53 fixes | grounding at 35.94 N, 14.46 E |
| 11, May | 20 May 07:58 | 36.00 N, 14.38 E | 21 May 09:57 | 26.0 h, 53 fixes | grounding at 35.94 N, 14.46 E |
| 9, July | 6 July 08:51 | 36.08 N, 14.47 E | 17 September 14:22 | 55.5 h, 112 fixes | recovery off Libya |
| 11, July | 6 July 08:21 | 36.17 N, 14.53 E | 10 September 13:22 | 57.0 h, 115 fixes | stranding on the coast of Libya |

In May the two units were released together some 500 m off the north coast of Malta, drifted eastward away from it to some 3.7 km offshore and then southeastward back to it, at a median of 0.14 m/s, to within 50 m of the shore after 26 hours and some 10 km from the release point. Both then show temperatures rising to 29 to 36 °C and positions moving at road speed, the recovery of the units. The first fix of the deployment follows a gap of 5.7 days in transmission, so the time of release is not known more closely than that fix.

![Deployment of 20 to 21 May 2026 inside domain B](../figures/drifters_2026_may.png)

*Drifting tracks of units 9 and 11 from 20 May 07:58 to 21 May 09:57 UTC over the bed levels of mesh v03, with the elapsed time marked every 6 hours (a), the speed of each unit from fix to fix with the wind at the BLUE buoy (b), and the temperature of the sensors (c). Drawn by `scripts/figure_drifters_2026.py`.*

The two units remain within 50 m of each other in the median and 560 m at most, so that the May deployment amounts to one trajectory sampled twice. Their speed rises from 0.1 to 0.26 m/s overnight as they turn south toward the coast, while the wind at the buoy falls from 9 to 3 m/s.

In July the units left Marsa, at the head of the Grand Harbour, aboard a vessel shortly after 06:20 UTC. Unit 11 drifts from 36.17 N and unit 9 from some 11 km to the south-southwest 30 minutes later. Both drifted southeastward, passed 8 to 13 km east of the harbour mouths and crossed the southern boundary of domain B after 55 to 57 hours, at a median of 0.25 to 0.27 m/s. They continued across the Ionian Sea into the Gulf of Sirte, where unit 11 grounded on 10 September and unit 9 was carried at vessel speed on 18 September. Within domain B the two July tracks run 6 to 12 km apart.

![Deployment of 6 to 8 July 2026 inside domain B](../figures/drifters_2026_jul.png)

*Drifting tracks of units 9 and 11 from 6 July 08:21 UTC to their crossing of the southern boundary of domain B on 8 July, as in the figure of May, with the BLUE buoy.*

The speed of both units varies between 0.1 and 0.56 m/s with maxima some 21 hours apart, on the morning of 7 July and early on 8 July, which coincide with the maxima of the wind at the buoy and lie close to the inertial period of 20.5 hours at this latitude, so that the record alone does not separate the two. The temperature of the sensors rises from 26 to 29 and 30 °C around midday of 6 July under a wind of 1 to 2 m/s and returns to 25.5 °C as the wind rises, a diurnal warming of the surface layer under calm conditions which suggests that the sensor lies within the uppermost decimetres of the water.

Unit 12 transmitted from land and from aboard a vessel between 16 and 19 July and from 21 July held a fixed point at 36.006 N, 14.431 E, some 5 km off the north coast at the entrance of St Paul's Bay. Its positions span 60 to 70 m over five months, consistent with a mooring, and its temperature falls smoothly from 29 °C in August to 22 °C at the end of October and 18 °C in mid-December, with a diurnal range of 0.7 °C in the median over the summer. The unit was moored there by the group as a temperature station (A. Gauci, personal communication), and its record is a series of sea surface temperature at a fixed point rather than a measure of transport.

## 4. Use for the validation of the model

The two deployments test the surface currents of the model in conditions that differ from each other. The May tracks lie along the north coast over one day, where the flow is steered by the coastline and the resolution of the mesh near the shore matters, and the July tracks cross the shelf east of the harbours over more than two days, in the region of the BLUE buoy, where the currents of the hindcast of 2025 were compared against the buoy ([hindcast_v03_first_week.md](hindcast_v03_first_week.md)). Neither enters the harbours. The two units of July, 6 to 12 km apart, also sample the spatial structure of the shelf flow.

The temperature of the drifting units and of unit 12 provides a measure of sea surface temperature in 2026, when the temperature sensor of the BLUE buoy is out of operation, and bears on the cold bias of 1.4 °C of the top layer found in the hindcast of 2025.

### Runs for the deployments

Each deployment is covered by its own three-dimensional run in the working configuration of the hindcast (mesh v03, 20 stretched sigma layers, daily CMEMS current at the boundary, breakwaters closed by thin dams), with three days of spin-up before the first drifting fix.

| Run | Case | Window (UTC) | Simulated days | FM on simit-server, 12 cores |
|---|---|---|---|---|
| May | `v03_3d20s_0517_0522_uv_thd_2026` | 17 May 00:00 to 22 May 00:00, 2026 | 5 | 2.42 h |
| July | `v03_3d20s_0703_0709_uv_thd_2026` | 3 July 00:00 to 9 July 00:00, 2026 | 6 | 1.87 h |

*Wall-clock times of the two runs made side by side on the first socket, with a run of 8 cores of another project on the second, against 0.38 h per simulated day measured on the working configuration with the server otherwise idle. The map output at 30 minutes occupies 7.6 and 9.1 GB.*

Seven runs of the July window repeat the short run with one element changed, the wind and pressure, the condition at the open boundary, the coupling with SWAN, the initial state, the length of the run and the horizontal viscosity (Section 5).

| Variant of the July run | Case | FM on simit-server, 12 cores |
|---|---|---|
| ICON-2I wind and pressure | `v03_3d20s_0703_0709_uv_thd_icon2i_2026` | 1.03 h |
| prescribed level at the boundary | `v03_3d20s_0703_0709_uv_thd_wlb_2026` | 1.50 h |
| prescribed level, coupled with SWAN | `v03_3d20s_0703_0709_uv_thd_wlb_swan_2026` | 2.83 h |
| CMEMS initial state, Riemann boundary | `v03_3d20s_0703_0709_uv_thd_ini_2026` | 1.50 h |
| CMEMS initial state, prescribed level | `v03_3d20s_0703_0709_uv_thd_wlb_ini_2026` | 1.53 h |
| prescribed level, 15 June to 11 July | `v03_3d20s_0615_0711_uv_thd_wlb_2026` | 4.81 h |
| horizontal viscosity proportional to the face size | `v03_3d20s_0703_0709_uv_thd_visc_2026` | 1.75 h |

*Runs made one after the other on the first socket, at mean time steps of 13.0, 9.0, 9.4, 8.9, 8.7, 12.0 and 10.0 s.*

The CMEMS Mediterranean reanalysis does not extend to 2026, so the boundary fields come from the analysis and forecast product, the sea surface height at 15 minutes and the daily currents, salinity and temperature (`cmems_mod_med_phy-{cur,sal,tem}_anfc_4.2km_P1D-m`), selected in `scripts/download_cmems_hindcast.py` by `--product anfc`. The hourly surface currents of the same product (`cmems_mod_med_phy-cur_anfc_4.2km-2D_PT1H-m`) are downloaded with `--surface-hourly` as the reference field of the evaluation. ERA5 covers both windows, and the BLUE record of current, wind, waves and pressure covers both.

The runs of the renewal of the harbours, in winter and in summer, are separate and longer ([harbour_renewal_particles.md](harbour_renewal_particles.md), Section 9).

## 5. Skill of the surface currents

### Method

The evaluation follows the drifter validation of the model of the Stagnone di Marsala lagoon in western Sicily (StagnoneDT), on which the present configuration is built, and is carried out by `scripts/drifter_skill_2026.py`. The top-layer currents of each run, merged from the partitioned map output by `scripts/extract_surface_map.py`, and the hourly surface currents of the CMEMS analysis-forecast product are interpolated onto one regular grid, of 0.001° (about 100 m) for May and 0.002° (about 200 m) over domain B for July, with the land mask of mesh v03 for both, so that the two sources differ in the current alone. The 10 m wind of ERA5 is interpolated onto the same grid.

OpenDrift advects one particle from each release, at an observed fix every 6 hours along each track, for 24 hours, with a fourth-order Runge-Kutta step of 300 s and no random walk. This gives 14 segments, one for each unit in May and six for each unit in July. Each segment is scored on the output times of OpenDrift, at 15 minutes, against the observed fixes interpolated linearly in time, by the separation from the observed position after 6, 12 and 24 hours and by the skill score of Liu and Weisberg (2011). That score is one minus the sum over the segment of the separation divided by the length of the observed track travelled to that time, set to zero where the sum exceeds one, so that 1 is a perfect track and 0 a track that departs as fast as the drifter moves. A fraction of the wind speed (windage) is added to the drift at 0, 1, 2 and 3 per cent. An undrogued hull some 23 cm high with a solar panel on its upper face follows the uppermost decimetres of the sea and carries part of its height above the water, so that the windage is not small a priori and the range of 0 to 3 per cent is retained. The drift of such a hull includes the Stokes drift of the surface waves, which neither field carries. The metrics of every segment are written to `data/processed/drifter_skill_2026.csv`.

### Skill by deployment

| Deployment | Field | Windage 0 | 1 % | 2 % | 3 % | Separation at 24 h, 1 % (km) | Simulated over observed path, 1 % |
|---|---|---|---|---|---|---|---|
| May, 2 segments | model | 0.61 | **0.64** | 0.50 | 0.18 | 3.6 | 0.49 |
| | CMEMS | 0.43 | **0.67** | 0.37 | 0.00 | 2.6 | 0.60 |
| July, 12 segments | model, short run from 3 July | 0.28 | **0.31** | 0.31 | 0.30 | 15.2 | 0.55 |
| | model, summer run from 15 June | 0.46 | **0.47** | 0.44 | 0.38 | 5.1 | 0.86 |
| | model, summer run from 15 June, momentum filter and anti-creep | 0.22 | **0.28** | 0.30 | 0.31 | 15.3 | 0.56 |
| | model, z-sigma run from 15 June | 0.36 | **0.33** | 0.28 | 0.23 | 12.9 | 0.69 |
| | CMEMS | 0.55 | **0.56** | 0.51 | 0.42 | 6.4 | 0.85 |

*Mean Liu-Weisberg skill over the segments of each deployment, with the separation at 24 hours and the ratio of the simulated to the observed path length, both as means over the segments at a windage of 1 per cent. The observed tracks cover 13.3 km in 24 hours in May and 26.9 km in July, in the mean.*

![Segments and skill, May 2026](../figures/drifter_skill_2026_may.png)

*Observed tracks of units 9 and 11 on 20 and 21 May, with the segments of 24 hours simulated in the currents of the model and of CMEMS at the windage of best mean skill for the model (a), and the mean and range of the Liu-Weisberg skill over the segments against the windage (b).*

In May the two fields score alike at 1 per cent, 0.64 for the model and 0.67 for CMEMS. Neither carries the units away from the coast to the north-east and back, and the simulated particles reach the shore 3 to 4 km west of the grounding point of the units. Without wind the model scores 0.61 and CMEMS 0.43. Two segments of one track sampled twice support no more than this comparison.

![Segments and skill, July 2026](../figures/drifter_skill_2026_jul.png)

*As for May, for units 9 and 11 from 6 to 8 July.*

In July the model scores 0.31 at 1 per cent and CMEMS 0.56, the model falling below CMEMS in 10 of the 12 segments and equal to it, at zero, in one, and the separation after 24 hours is 15 km for the model against 6 km for CMEMS. The windage changes the skill of the model by 0.03 at most, so that the departure lies in the current and not in the treatment of the wind.

Three runs started on 15 June bear on the length of the spin-up. The summer renewal run, on the stretched sigma layers of the working configuration ([harbour_renewal_2026.md](harbour_renewal_2026.md)), is three weeks into its course at the July deployment and scores 0.47 at 1 per cent, with a separation of 5.1 km after 24 hours, close to CMEMS. The run of the same start on z-sigma layers (Section 6) scores 0.33 with 12.9 km, close to the short run. Both carry a mean northward velocity of −0.17 to −0.18 m/s along the tracks, against −0.24 m/s observed and −0.19 m/s in CMEMS, and differ in the path of the particles rather than in the mean drift, the z-sigma run covering 0.69 of the observed path against 0.86. The summer run repeated with the horizontal momentum filter and the anti-creep correction of FM, which keep the stratification of the shelf, scores 0.28 with 15.3 km and carries −0.06 m/s along the tracks, as the short run does. The skill of the summer run therefore accompanies a column mixed over three weeks, which carries a depth-mean current above that of CMEMS, rather than a better adjusted state of the shelf (Stratification and depth-mean current of the summer runs, below).

### Velocity along the tracks

| Deployment | Source | Fix intervals | Mean eastward (m/s) | Mean northward (m/s) | Mean speed (m/s) |
|---|---|---|---|---|---|
| May | observed | 104 | 0.08 | −0.07 | 0.15 |
| | model, top layer | 104 | 0.00 | −0.02 | 0.06 |
| | CMEMS | 104 | 0.00 | −0.04 | 0.06 |
| July | observed | 225 | 0.09 | −0.24 | 0.29 |
| | model, top layer | 222 | 0.05 | −0.06 | 0.11 |
| | CMEMS | 222 | 0.06 | −0.19 | 0.24 |
| | Stokes drift, CMEMS waves | 225 | 0.03 | −0.02 | 0.04 |

*Velocity of the units from fix to fix, at 30 minutes, against the current of each field interpolated to the midpoint of each interval in space and time. Three intervals of July lie south of the grid of the currents. The Stokes drift is that of the surface in the hourly wave product of CMEMS, a significant height of 0.56 m in the mean along the tracks in May and 0.47 m in July. In May it is 0.03 m/s eastward and 0.05 m/s southward.*

In July the units drift southward at 0.24 m/s in the mean, which CMEMS reproduces at 0.19 m/s, while the top layer of the model carries 0.06 m/s southward and a mean speed of 0.11 m/s, some two fifths of the observed. In May both fields carry less than half of the observed speed, and a windage of 1 per cent of the mean eastward wind of 3.7 m/s supplies about half of the observed eastward drift.

The excess of the units over CMEMS in July, 0.03 m/s eastward and 0.05 m/s southward, compares with a surface Stokes drift of 0.03 m/s eastward and 0.02 m/s southward along the tracks, so that the waves account for the eastward part of the excess and for about half of the southward part. The southward current of 0.15 m/s in the mean recorded below the surface by the BLUE buoy over the same days places most of the drift in the current.

### Stokes drift of the surface waves

The hourly surface Stokes drift of the Mediterranean wave analysis-forecast product of CMEMS (MEDSEA_ANALYSISFORECAST_WAV_006_017, 4.2 km) is added to the drift of the particles in both fields through a second reader of OpenDrift, the segments and the scoring being otherwise unchanged (`drifter_skill_2026.py --stokes`). The drift of the units includes the Stokes drift, which neither current field carries.

| Deployment | Field | Without Stokes drift, windage 0 | 1 % | With Stokes drift, windage 0 | 1 % | Separation at 24 h, with Stokes drift, windage 0 (km) |
|---|---|---|---|---|---|---|
| May, 2 segments | model | 0.61 | 0.64 | 0.62 | 0.44 | 3.6 |
| | CMEMS | 0.43 | 0.67 | 0.60 | 0.46 | 4.2 |
| July, 12 segments | model | 0.28 | 0.31 | 0.34 | 0.34 | 14.1 |
| | CMEMS | 0.55 | 0.56 | 0.56 | 0.52 | 6.2 |

*Mean Liu-Weisberg skill over the segments, without and with the surface Stokes drift of CMEMS added to the current, at windages of 0 and 1 per cent.*

With the Stokes drift added, the best skill of each field is reached without windage and lies close to the best skill reached before with a windage of 1 per cent, in May 0.62 for the model and 0.60 for CMEMS against 0.64 and 0.67, in July 0.34 and 0.56 against 0.31 and 0.56. The Stokes drift therefore takes the place of the windage in both deployments rather than adding to it, which is consistent with a hull that carries little wind drift beyond that of the waves. In July the model gains 0.06 and the separation after 24 hours falls from 15.2 to 14.1 km, while CMEMS stays at 0.56 and 6.2 km, so that the departure of the model from CMEMS is unchanged by the waves.

![Mean surface current, July 2026](../figures/drifter_skill_2026_jul_field.png)

*Mean surface current from 6 July 08:21 to 8 July 17:21 UTC, the drifting part of the July deployment, in the top layer of the model (a) and in the hourly surface field of CMEMS (b), with the observed tracks in red.*

Over the drifting part of the July deployment CMEMS carries a south-eastward current of 0.3 to 0.4 m/s along the north of Malta and Gozo that turns south east of Malta, where the units drift, and a southward current of similar strength west of Malta. The top layer of the model holds a weaker eastward current north of the islands and less than 0.1 m/s over most of the area east and south-east of Malta. West and south-west of Malta it holds currents above 0.4 m/s in a chequered pattern over the slope, the spurious top-layer currents on refinement transitions found in the hindcast of 2025 ([hindcast_v03_first_week.md](hindcast_v03_first_week.md)).

![Mean surface current, May 2026](../figures/drifter_skill_2026_may_field.png)

*As for July, over the drifting part of the May deployment, 20 May 07:58 to 21 May 09:57 UTC.*

### Windage of the hull and the turn of the May track

The drifting units are identified by the group as SST buoys of the Satlink ECO type (A. Gauci, personal communication, 16 December 2026), a hull of 8 kg, 43.4 cm in diameter and 26.6 cm high on a low-drag base, as given in the user manual of the manufacturer, with little of its height above the water. A windage of 1 per cent of the 10 m wind, the value of the comparisons above, is therefore an upper bound, and the segments are scored again at 0.3 and 0.5 per cent (`drifter_skill_2026.py --windage 0 0.003 0.005 0.01 --label low_windage`).

| Mean Liu-Weisberg skill | Windage 0 | 0.3 % | 0.5 % | 1 % |
|---|---|---|---|---|
| May, 2 segments, model | 0.61 | 0.64 | 0.65 | 0.64 |
| May, CMEMS | 0.43 | 0.55 | 0.62 | 0.67 |
| May, model with Stokes drift | 0.62 | 0.58 | 0.55 | 0.44 |
| May, CMEMS with Stokes drift | 0.60 | 0.63 | 0.59 | 0.46 |
| July, 12 segments, model | 0.28 | 0.29 | 0.30 | 0.31 |
| July, CMEMS | 0.55 | 0.56 | 0.56 | 0.56 |
| July, model with Stokes drift | 0.34 | 0.34 | 0.34 | 0.34 |
| July, CMEMS with Stokes drift | 0.56 | 0.55 | 0.55 | 0.52 |

*Mean Liu-Weisberg skill over the segments of 24 hours at windages up to 1 per cent, without and with the surface Stokes drift of CMEMS.*

In July the skill of both fields changes by 0.03 or less over the range of windage, so the departure of the model from CMEMS does not depend on the windage assumed. In May the model reaches 0.64 to 0.65 at 0.3 to 0.5 per cent, as at 1 per cent, while CMEMS needs the larger windage or the Stokes drift to reach the same score.

The May track runs offshore to the east-north-east along the north coast of Malta until 20:27 UTC on 20 May, when both units stand at 14.422 E, 36.000 N, and then turns south to the north-east coast of Malta. Neither field reproduces the excursion ([figure above](../figures/drifter_skill_2026_may.png)), and a release at the turn isolates the second leg from it, 13.5 hours and 16 km of observed track (`drifter_skill_2026.py --month may --release "2026-05-20 20:27" --label may_turn`).

| From 20 May 20:27 to the end of the record | Windage 0 | 0.3 % | 0.5 % | 1 % | 2 % |
|---|---|---|---|---|---|
| Model | 0.00 | 0.00 | 0.06 | 0.26 | 0.56 |
| CMEMS | 0.19 | 0.28 | 0.34 | 0.46 | 0.56 |
| Model with Stokes drift | 0.30 | 0.40 | 0.46 | 0.58 | 0.64 |
| CMEMS with Stokes drift | 0.39 | 0.44 | 0.47 | 0.49 | 0.42 |

*Mean Liu-Weisberg skill of the two units released at the turn of the May track and followed to the end of the drifting record.*

![Release at the turn of the May track](../figures/drifter_skill_2026_may_may_turn.png)

*Tracks of units 9 and 11 on 20 and 21 May, with the particles released at the turn at 20:27 UTC in the currents of the model and of CMEMS at a windage of 2 per cent, without Stokes drift (a), and the skill against the windage (b).*

From the turn the units drift south at some 0.3 m/s. Without windage the top layer of the model scores zero, and CMEMS carries the particles south over less than half the observed path. Only a windage of 2 per cent, twice the bound set by the hull, or the Stokes drift with a windage of 0.3 to 1 per cent brings either field to 0.4 to 0.6, the model then scoring as well as CMEMS. The wind veers from west-north-west to north at the turn, and the southward leg follows it, so the drift that neither current field holds is supplied by the waves and the wind on the hull rather than by the current of either source.

| 20 May 08:00 to 20:00 UTC, wind from (°) and mean speed (m/s) | Observed | ERA5 | ICON-2I |
|---|---|---|---|
| BLUE | 289, 6.3 | 293, 6.6 | 296, 6.6 |
| Mġarr, Gozo, 5 m | 295, 5.8 | 293, 6.9 | 285, 6.1 |
| Kordin, 62 m | 281, 6.9 | 294, 6.6 | 294, 4.2 |
| Msida, 64 m | 297, 3.9 | 293, 6.6 | 293, 4.6 |
| Track of unit 9 | | 293, 6.7 | 278, 6.8 |

*Vector-mean direction and mean speed of the hourly wind over the excursion of the May track (`compare_wind_events.py`), at the anemometers and in the 10 m wind of ERA5 and ICON-2I. Qammieħ and Ċirkewwa, the stations nearest the track, hold no record in May 2026.*

![Wind over the May deployment](../figures/wind_events_may2026.png)

*Hourly wind speed (left) and direction from which it blows (right) on 19 to 21 May 2026 at the BLUE buoy, the PORTO stations and along the track of unit 9, observed and in ERA5 and ICON-2I. The shaded band marks the excursion and the dashed lines the release, the turn and the end of the record.*

During the excursion the wind blows from 281 to 297° at 6 to 7 m/s over the exposed sites, and ERA5 holds it within 4 per cent in speed and 4 to 13° in direction at BLUE and Kordin, the excess at Mġarr and Msida being of the kind found at the sheltered stations in July ([porto_stations_dataset.md](porto_stations_dataset.md)). Both models follow the veering to the north after 21:00 UTC. ICON-2I places a maximum of 8.6 m/s along the track at 14:00 UTC, an hour or two before and some 1.3 m/s above that of ERA5, the only departure of note between the two. ERA5 therefore holds the wind of the excursion, and the failure of both current fields to carry the units offshore and back is not traced to the speed or the direction of the forcing wind.

### Where the departure lies

| Depth (m) | Model at BLUE | Model, plateau east | CMEMS daily, plateau east |
|---|---|---|---|
| 1 | −0.12 | −0.15 | −0.21 |
| 5 | −0.09 | −0.14 | −0.15 |
| 10 | −0.06 | −0.09 | −0.09 |
| 20 | −0.05 | −0.03 | −0.07 |
| 30 | −0.02 | −0.01 | −0.08 |
| 50 | −0.01 | 0.00 | −0.08 |

*Mean northward current (m/s) from 6 July 08:00 to 8 July 18:00 UTC at the station of the BLUE buoy, 14.536 E, 35.928 N, and at the station plateau east, 14.853 E, 35.905 N, from the one-minute history of the July run, against the daily current of CMEMS interpolated to the second station. The CMEMS cell at the buoy is on land in that product. The buoy records −0.15 m/s over the same hours at the depth of its current meter, which is not known.*

The top layer of the model carries a southward current at both stations, −0.12 m/s at the buoy against −0.15 m/s recorded there and −0.15 m/s on the plateau east of Malta against −0.21 m/s in CMEMS, and the two fields agree at 5 and 10 m. Below 20 m the model holds almost no current, while CMEMS keeps −0.07 to −0.08 m/s to 50 m. Along the tracks the departure is concentrated in space and time. North of 35.90 N, between 14.52 and 14.68 E, the units drift southward at 0.13 to 0.46 m/s and CMEMS at 0.15 to 0.35 m/s, while the model carries between 0.03 m/s northward and 0.03 m/s southward, these fixes falling on 6 and 7 July around the maximum of the wind on the morning of 7 July. South of 35.75 N the model carries 0.09 to 0.13 m/s southward against 0.27 to 0.30 m/s in CMEMS and 0.20 to 0.24 m/s observed. The model therefore reproduces the mean surface current near the mouths and on the outer plateau and does not reproduce the southward surface flow off the north-east coast of Malta during the wind maxima, which the units crossed.

The shelf current of CMEMS enters the model through the sea level, by the weakly reflective (Riemann) boundary, and through the daily current as an advective velocity at the boundary. The wind of ERA5 that forces the model agrees with the wind recorded at the BLUE buoy over the drifting part of each deployment, a ratio of mean speeds of 0.99 in May and 0.96 in July, a correlation of the hourly speeds of 0.63 and 0.85, and mean vectors within 0.6 m/s, before any correction of the buoy anemometer to 10 m, and CMEMS reproduces the drift under an atmospheric forcing of the same origin, so that the offshore wind does not account for the loss. Nor does the horizontal resolution of the model, since the July tracks cross cells of 480 to 1920 m, 1920 m at most fixes, over depths of 67 to 157 m, finer than the 4.2 km of CMEMS, and the top layer of 1 per cent of the column is some 1.3 m thick at the median depth of 132 m, close to the uppermost level of CMEMS near 1 m. The southward current of CMEMS east of Malta is surface-intensified, −0.22 m/s at 1 m on 3 July against −0.03 m/s as a mean over the column, so that the start of the model from rest withholds mainly a surface flow that the wind and the density field may establish within the three days of spin-up, the southward current at the two stations on 6 July showing that it does so in part. Whether the departure off the north-east coast lies in the response of the upper layers to the wind, in the forcing at the boundary, or in a spin-up longer than three days is not resolved by these two runs. The renewal of the harbours rests on the currents inside and next to the harbours rather than on the shelf flow east of Malta, which the drifters sample, so that the result bears on the renewal runs through their exchange with the shelf at the mouths.

### Wind, open boundary and surface waves

Three runs repeat the short run of July, from 3 to 9 July, with one element changed in each, and are scored against the same 12 segments by `drifter_skill_2026.py --case <case> --label <label>`, the particles taking the ERA5 wind for the windage in every case so that the runs differ in the current alone.

1. **ICON-2I.** The 10 m wind and the sea-level pressure of ICON-2I, the limited-area configuration of the ICON model run by ItaliaMeteo at 0.025° by 0.02° (about 2.2 km) over Italy and the central Mediterranean, take the place of ERA5. The fields come from the historical forecast archive of Open-Meteo (CC BY 4.0), which joins the first hours of successive forecasts into a continuous series, and are placed on a grid over domain B by `build_icon2i_forcing.py`. That archive holds no downward longwave radiation, so the heat fluxes remain those of ERA5.
2. **Prescribed level.** The CMEMS level is imposed in full along the open boundary (`build_hindcast_v02.py --water-level-boundary`) in place of the weakly reflective (Riemann) condition, which receives half the CMEMS height as the incoming wave. The daily CMEMS current enters as before. Such a boundary reflects outgoing long waves ([open_boundary_pulse_test.md](open_boundary_pulse_test.md)), which bears on the seiche band and not on currents over days.
3. **Prescribed level with SWAN.** The second run coupled with SWAN every 600 s (`build_swan_case.py`), on nested grids of 1200 and 250 m with spectra from the CMEMS wave product at the outer boundary, Komen whitecapping, JONSWAP bed friction and wave forces in three dimensions, in the configuration of StagnoneDT. The coupled run does not complete in FM 2026.01 with the Riemann boundary, so the waves are tested against the run with the prescribed level and not against the short run.

The wind of ICON-2I, of ICON-EU (Deutscher Wetterdienst, about 7 km) and of IFS (ECMWF, 0.25°), from the same archive, was compared with ERA5 and with the anemometers of the BLUE buoy and of the PORTO stations of Kordin and Msida over the window of each run by `compare_wind_models_2026.py` (`data/processed/wind_models_2026.csv`).

| Window | Site | ERA5 | ICON-2I | ICON-EU | IFS |
|---|---|---|---|---|---|
| May | BLUE | 0.91 | 1.00 | 0.83 | 0.89 |
| | Kordin | 1.00 | 0.58 | 0.58 | 0.94 |
| | Msida | 1.64 | 0.98 | 0.94 | 1.53 |
| | drifter tracks, against ERA5 | 1 | 0.95 | 0.75 | 0.91 |
| July | BLUE | 0.92 | 0.79 | 0.78 | 0.88 |
| | Kordin | 0.92 | 0.49 | 0.59 | 0.88 |
| | Msida | 1.60 | 0.92 | 1.02 | 1.51 |
| | drifter tracks, against ERA5 | 1 | 0.93 | 0.83 | 0.95 |

*Ratio of the mean hourly wind speed of each model to the recorded one, 123 to 168 hours at each site, without correction for the height of the anemometers. Sea points take the nearest sea cell of each model. Along the drifter tracks no wind is recorded and the models are compared with ERA5.*

Offshore, at BLUE, ICON-2I gives 0.79 of the recorded wind in July against 0.92 for ERA5, and along the July tracks it carries a mean eastward component 0.56 m/s weaker than ERA5. At Msida, at the head of Marsamxett, ICON-2I and ICON-EU give 0.92 to 1.02 of the recorded wind against 1.60 to 1.64 for ERA5 and IFS, the two global models resolving neither the sheltering of the inner basins nor the height of the station.

| Run | Windage 0 | 1 % | 2 % | 3 % | Separation at 24 h, 1 % (km) | Simulated over observed path, 1 % | Mean eastward (m/s) | Mean northward (m/s) | Mean speed (m/s) |
|---|---|---|---|---|---|---|---|---|---|
| observed | | | | | | | 0.09 | −0.24 | 0.29 |
| short run, ERA5, Riemann boundary | 0.28 | **0.31** | 0.31 | 0.30 | 15.2 | 0.55 | 0.05 | −0.06 | 0.11 |
| ICON-2I wind and pressure | 0.14 | **0.19** | 0.23 | 0.24 | 18.3 | 0.52 | 0.03 | 0.00 | 0.10 |
| prescribed level at the boundary | 0.40 | **0.40** | 0.37 | 0.33 | 11.0 | 0.70 | 0.08 | −0.11 | 0.17 |
| prescribed level, coupled with SWAN | 0.34 | **0.37** | 0.36 | 0.32 | 12.3 | 0.61 | 0.06 | −0.08 | 0.14 |
| CMEMS | 0.55 | **0.56** | 0.51 | 0.42 | 6.4 | 0.85 | 0.06 | −0.19 | 0.24 |

*Mean Liu-Weisberg skill over the 12 segments of July, separation and path ratio as in the first table of this section, and velocity along the tracks over 222 fix intervals as in the second.*

![Mean surface current and skill of the variants of the July run](../figures/drifter_forcing_variants_2026_jul.png)

*Mean surface current from 6 July 08:21 to 8 July 17:21 UTC in CMEMS (a), the short run (b) and its three variants (c to e), with the observed tracks in red, and the mean Liu-Weisberg skill against the windage (f). Produced by `scripts/drifter_forcing_variants_2026.py`.*

![Simulated and observed tracks under the variants of the forcing, July 2026](../figures/drifter_tracks_forcing_2026_jul.png)

*Observed tracks of units 9 and 11 from 6 to 8 July (grey) and the four segments that do not overlap in time, released on 6 and 7 July, at a windage of 1 per cent, in CMEMS (a), the short run (b), its three variants (c to e) and the surface current of the HF radar filled with CMEMS outside its coverage (f), described under Surface current of the HF radar below. Each segment (dashed, open circle at its end) shares its colour with the observed track over the same 24 hours (solid, filled circle at its end). The skill and separation after 24 hours in each panel are the means over all twelve segments. Produced by `scripts/drifter_tracks_configurations_2026.py`.*

With the wind and pressure of ICON-2I the skill falls from 0.31 to 0.19 and the southward current along the tracks, 0.06 m/s in the short run, vanishes. The weaker offshore wind of ICON-2I is consistent with that loss, and the closer agreement of ICON-2I at Msida bears on the circulation inside the basins rather than on the shelf, so the result supports the retention of ERA5 for the offshore forcing.

With the level prescribed at the boundary the skill rises from 0.31 to 0.40, the separation after 24 hours falls from 15.2 to 11.0 km and the southward current along the tracks nearly doubles, to 0.11 m/s. The mean field (d) carries a stronger south-eastward flow north and east of Malta, closer to CMEMS, while south of 35.85 N, along the southern part of the tracks, it remains weak, and the southward jet west of Malta, stronger than in CMEMS in the short run, is reduced. Under the Riemann condition the model sets the outgoing part of the level at the boundary, and with it the slope of the level along the boundary and the geostrophic flow that this slope carries, whereas a prescribed level imposes that slope from CMEMS. The result suggests that part of the shelf flow which the short run lacks enters through the level at the boundary, in the same direction as the gain of 0.01 to 0.03 m/s in the column east of Malta when the depth-mean CMEMS current was added to the Riemann value ([hfr_calypso_validation.md](hfr_calypso_validation.md)). The gain of 0.09 is smaller than the 0.16 gained by three weeks of spin-up in the summer run.

The coupling with SWAN lowers the skill from 0.40 to 0.37 and the southward current from 0.11 to 0.08 m/s, and cools the top layer at the units by 0.9 °C while the water at 10 m warms by 0.3 °C (Section 6), which suggests that the wave forcing mixes the upper layer deeper and spreads the wind stress over a thicker layer. SWAN gives a mean significant height of 0.40 m and a mean period of 3.9 s east of Malta from 6 to 9 July, against 0.52 m in the CMEMS wave product. The map output of the coupled run is the generalised Lagrangian mean velocity (`EulerVelocities = 0`), which includes the Stokes drift, and the Stokes drift of FM in three dimensions is uniform over the column, the mass flux of the waves divided by the depth, some 0.001 m/s in the mean east of Malta against 0.04 m/s at the surface in CMEMS. The Lagrangian and Eulerian top-layer currents of the run therefore give the same skill within 0.001, and the surface Stokes drift that acts on the units is not represented by the coupled model, the CMEMS product remaining the reference for it.

Of the elements tested on the July window, the condition on the level at the boundary moves the skill most, by 0.09, while the wind of ICON-2I lowers it by 0.12 and the waves by 0.03. None of them closes the departure from CMEMS. The gain of the summer run, started three weeks earlier, accompanies a loss of stratification (Stratification and depth-mean current of the summer runs, below), so that among the elements that keep the column stratified the condition on the level is the largest contribution identified.

### Slope of the level across domain B

The response to the condition at the boundary is examined through the slope of the level that sustains the geostrophic part of the shelf current. A current of 0.05 m/s across the 66 km of domain B corresponds to a difference of level of some 3 cm, within the agreement of 1 to 2 cm of the level of the model with CMEMS at single points, so that agreement at a point does not establish the slope. `scripts/level_slope_2026.py` averages the level over boxes along the four sides of domain B (west 14.05–14.15 E, east 14.90–15.00 E, both over 35.75–36.25 N; north 36.20–36.30 N and south 35.70–35.80 N, both over 14.10–14.95 E) and over a strip off the east coast of Malta crossed by the July units (14.60–14.70 E, 35.80–36.00 N), set against the eastern box over the same latitudes. The model faces are weighted by their area, the level is taken to the hour and filtered by a centred running mean of 25 hours, which removes the tide and the seiches of the plateau, and the difference between two boxes is converted to the geostrophic surface current normal to the line joining them. The runs start from a level uniform at zero (`waterLevIni = 0`), so that the slope inside the domain is built from the boundary.

| Source | East − west, northward (m/s) | Strip off Malta − east, northward (m/s) | North − south, eastward (m/s) |
|---|---|---|---|
| CMEMS | −0.062 | −0.114 | +0.090 |
| short run, Riemann boundary | −0.022 | −0.030 | +0.051 |
| Riemann value with the depth-mean current | −0.026 | −0.039 | +0.066 |
| hourly current at the boundary | −0.024 | −0.027 | +0.053 |
| ICON-2I wind and pressure | −0.020 | −0.046 | +0.050 |
| prescribed level at the boundary | −0.058 | −0.071 | +0.079 |
| prescribed level, coupled with SWAN | −0.055 | −0.076 | +0.077 |
| summer run, from 15 June | −0.013 | −0.009 | +0.048 |
| z-sigma run, from 15 June | −0.023 | −0.046 | +0.086 |
| CMEMS initial state, Riemann boundary | −0.026 | −0.036 | +0.056 |
| CMEMS initial state, prescribed level | −0.061 | −0.082 | +0.080 |
| prescribed level, from 15 June | −0.078 | −0.097 | +0.100 |
| summer run, momentum filter and anti-creep | −0.020 | −0.073 | +0.047 |
| prescribed level from 15 June, momentum filter and anti-creep | −0.065 | −0.102 | +0.072 |

*Geostrophic surface current from the difference of the filtered level between boxes, mean from 6 July 08:00 to 8 July 18:00 UTC. The differences of level for CMEMS are −4.1, −2.7 and +4.4 cm. The runs with the Riemann value carrying the depth-mean current and with the hourly current at the boundary are those of [hfr_calypso_validation.md](hfr_calypso_validation.md).*

![Geostrophic current from the slope of the level, July 2026](../figures/level_slope_2026_jul.png)

*Geostrophic surface current from the slope of the level filtered over 25 hours, for the three pairs of boxes, in CMEMS and in the runs, from 3 to 9 July 2026. The runs from the CMEMS initial state and the run with the level prescribed from 15 June are dashed, in the colour of the run they repeat. The drifting part of the deployment is shaded.*

Under the Riemann condition the slope across the domain reaches some 55 per cent of that of CMEMS within the first day and then weakens, the east–west slope falling from −0.035 m/s on 6 July to −0.015 m/s on 8 July while that of CMEMS strengthens from −0.060 to −0.064 m/s, and the three variants with that condition behave alike. With the level prescribed the east–west slope holds 93 per cent of that of CMEMS, in part by construction since both boxes touch the boundary, and the slope across the interior strip holds 62 per cent, against 26 per cent under the Riemann condition. The boundary that lets outgoing long waves leave the domain therefore also lets the large-scale slope of the level relax, and the geostrophic flow carried by that slope is lost with it, which accounts for the gain in skill of the run with the level prescribed. In CMEMS the geostrophic current across the strip, −0.11 m/s, is some 60 per cent of the surface current along the tracks, −0.19 m/s, so that the remainder lies in the ageostrophic, wind-driven part of the flow.

The summer run, started on 15 June, holds the weakest slope of all runs, −0.009 m/s across the strip, and the best skill at the drifters, with −0.17 to −0.18 m/s along the tracks. The gain of the longer spin-up therefore does not lie in the large-scale slope of the level. The same run with the momentum filter and the anti-creep correction holds a slope of −0.073 m/s across the strip and carries −0.06 m/s along the tracks, and the depth-mean current of the two runs (Stratification and depth-mean current of the summer runs, below) places the southward drift of the summer run in a column whose stratification has been lost. With the level prescribed and the two options the slope across the domain holds 1.05 times that of CMEMS, against 1.25 times without them, and the slope across the strip 89 per cent of it.

### Initial state and length of the run

The short runs start from rest, with a uniform level and the CMEMS salinity and temperature, so that the shelf current of CMEMS at the start is withheld. FM accepts an initial velocity uniform over the column alone, and a start from the full CMEMS state goes through a restart. A seed run of the configuration of the short run, stopped after one hour, writes its partitioned restart files at 3 July 00:00, and `scripts/seed_restart_cmems.py` overwrites in each of them the level with the CMEMS sea surface height, less the offset removed at the boundary, and the velocity at every flow link and element with the hourly three-dimensional CMEMS current, interpolated to the centre of each sigma layer and, at the links, projected on the normal from the first element of the link to the second. That convention was verified on the restart file of a run in motion, where the mean element velocity of the two sides of each link projected on the normal reproduces the link velocity at a correlation of 0.99 and a slope of 1.02. The vertical velocity and the turbulence start from rest and FM recomputes them within the first steps. Three runs follow.

1. **CMEMS initial state, Riemann boundary.** The short run restarted from the seeded state.
2. **CMEMS initial state, prescribed level.** The run with the level prescribed at the boundary restarted from the same state.
3. **Prescribed level from 15 June.** The first part of the summer run, 15 June to 11 July, with the level prescribed at the boundary in place of the Riemann condition, its input files otherwise identical to those of the summer run, without tracers.

| Run | Windage 0 | 1 % | 2 % | 3 % | Separation at 24 h, 1 % (km) | Simulated over observed path, 1 % | Mean eastward (m/s) | Mean northward (m/s) | Mean speed (m/s) |
|---|---|---|---|---|---|---|---|---|---|
| observed | | | | | | | 0.09 | −0.24 | 0.29 |
| short run, Riemann boundary | 0.28 | **0.31** | 0.31 | 0.30 | 15.2 | 0.55 | 0.05 | −0.06 | 0.11 |
| CMEMS initial state, Riemann boundary | 0.30 | **0.34** | 0.34 | 0.31 | 13.5 | 0.65 | 0.06 | −0.07 | 0.14 |
| prescribed level at the boundary | 0.40 | **0.40** | 0.37 | 0.33 | 11.0 | 0.70 | 0.08 | −0.11 | 0.17 |
| CMEMS initial state, prescribed level | 0.48 | **0.47** | 0.42 | 0.35 | 8.4 | 0.78 | 0.09 | −0.14 | 0.20 |
| summer run, Riemann boundary, from 15 June | 0.46 | **0.47** | 0.44 | 0.38 | 5.1 | 0.86 | | −0.17 to −0.18 | |
| prescribed level, from 15 June | 0.44 | **0.40** | 0.32 | 0.24 | 7.6 | 1.08 | 0.12 | −0.30 | 0.36 |
| prescribed level, from 15 June, momentum filter and anti-creep | 0.42 | **0.42** | 0.40 | 0.32 | 10.8 | 0.70 | 0.09 | −0.14 | 0.19 |
| CMEMS | 0.55 | **0.56** | 0.51 | 0.42 | 6.4 | 0.85 | 0.06 | −0.19 | 0.24 |

*Mean Liu-Weisberg skill over the 12 segments of July, separation, path ratio and velocity along the tracks as in the previous table. The velocity of the summer run is that given earlier in this section.*

![Simulated and observed tracks under the initial state, the boundary condition and the length of the run, July 2026](../figures/drifter_tracks_spinup_2026_jul.png)

*As the previous figure of tracks, for CMEMS (a), the runs under the Riemann condition from rest (b), from the CMEMS initial state (c) and from 15 June (d), the runs with the level prescribed from rest (e), from the CMEMS initial state (f) and from 15 June (g), the run on z-sigma layers from 15 June (h), and the surface current of the HF radar filled with CMEMS outside its coverage (i).*

Under the Riemann condition the short runs carry the particles of unit 11 eastward, away from the southward track, and those of unit 9 stop short of it off the north-east coast of Malta. The prescribed level turns the segments of both units southward, and from the CMEMS initial state their ends approach those of CMEMS (f against a). The summer run follows the direction of the tracks over a shorter path, and the run with the level prescribed from 15 June carries the particles of both units farther south in 24 hours than the units travelled, in a path 1.08 times the observed one.

The seeded state is not in balance with the bathymetry and the coastline of the model, onto which the CMEMS current of 4.2 km is interpolated, and its transport converges and diverges at the scale of the mesh. Over the first 1.5 hours the level of the run with the Riemann condition departs from its mean over the domain by 0.15 to 0.21 m in standard deviation, against 0.03 m in the short run, and by 02:00 the departure falls to 0.04 m. The mean speed of the top layer over the domain falls from 0.28 m/s at the start to 0.11 m/s at 18:00 on 3 July, below the 0.16 m/s of the short run at the same hour, and from 4 July the two runs differ by no more than 0.03 m/s. Under the Riemann condition the model therefore loses the CMEMS state within about one day, the skill rising by 0.03 and the slope of the level relaxing as in the short run, and the July departure does not lie in the state at the start.

With the level prescribed the same initial state raises the skill from 0.40 to 0.47, the separation after 24 hours falling from 11.0 to 8.4 km and the southward current along the tracks rising from 0.11 to 0.14 m/s, and the slope across the interior strip reaches 72 per cent of that of CMEMS against 62 per cent from rest. The boundary holds the large-scale slope and the initial state supplies the vertical structure of the current that the run from rest builds over days, and the two together reach in six days the skill that the summer run reaches after three weeks.

Held over three weeks, the prescribed level builds a slope stronger than that of CMEMS, −0.078 m/s across the domain against −0.062 m/s and already −0.049 m/s on 3 July, and a southward current of 0.30 m/s along the tracks against 0.24 m/s observed and 0.19 m/s in CMEMS. The simulated path exceeds the observed one, the skill is highest without windage and falls as the windage is added, and the separation after 24 hours, 7.6 km, lies between those of the summer run and of the short runs. The summer run under the Riemann condition holds the weakest slope and a current below CMEMS, and the run with the level prescribed over the same weeks holds the strongest slope and a current above it. Neither run keeps the stratification of CMEMS over the shelf, the summer run losing 40 to 70 per cent of the difference of temperature between the surface and 50 m and the run with the level prescribed 19 to 27 per cent (Stratification and depth-mean current of the summer runs, below), so that the two conditions bracket the shelf current of July over a run of weeks without either reproducing its vertical structure. The run with the level prescribed from 15 June was repeated with the momentum filter and the anti-creep correction (Momentum filter and anti-creep correction, below), its input files otherwise identical. It scores 0.42 at 1 per cent, with a separation of 10.8 km after 24 hours, and carries 0.14 m/s southward along the tracks, against 0.30 m/s without the two options, so that the excess of the prescribed level over three weeks does not form, and the simulated path, 0.70 of the observed one, falls short of it. The prescribed level reflects outgoing long waves ([open_boundary_pulse_test.md](open_boundary_pulse_test.md)), and the working configuration keeps the Riemann condition, which the seiche band requires.

### Surface current of the HF radar

The hourly totals of the CALYPSO HF radar network, distributed by the European HFR Node on a grid of some 3 km and described with their quality tests in [hfr_calypso_validation.md](hfr_calypso_validation.md), give an observed surface current against which the source of the departure of CMEMS can be placed. `scripts/hfr_drifter_skill_2026.py` keeps the totals whose overall quality flag is 1 (good), interpolates them bilinearly onto the grid of 0.002° of the July readers, a grid point taking a value only where the four surrounding radar cells are valid, and fills each grid point and hour without a radar value with the hourly CMEMS surface current, so that particles leaving the coverage keep moving. The wind and the land mask are those of the CMEMS reader. The twelve segments are simulated and scored as for the other fields, and the share of the positions of each simulated segment that lies inside the valid radar field is recorded (`data/processed/drifter_skill_2026_hfr.csv`).

| Band of latitude, 14.10 to 14.95 E | Radar cells and hours with a value | With a value of good quality |
|---|---|---|
| 36.30–36.40 N | 0.99 | 0.98 |
| 36.20–36.30 N, northern side of domain B | 0.92 | 0.89 |
| 36.10–36.20 N | 0.76 | 0.69 |
| 36.00–36.10 N | 0.47 | 0.40 |
| 35.69–36.00 N | 0.07 | 0.04 |

*Coverage of the CALYPSO totals from 3 to 9 July 2026.*

The radar covers the northern side of domain B and the water between Malta and Sicily, and its coverage ends near 36.0 N, so that of the 227 drifting fixes 17 per cent fall in a valid radar cell, mostly on 6 July in the northern part of the tracks, and of the positions of the simulated segments 6 per cent lie inside the valid field.

| Segment | Share inside the radar | Skill, radar | Skill, CMEMS | Separation at 24 h, radar (km) | Separation at 24 h, CMEMS (km) |
|---|---|---|---|---|---|
| unit 11, 6 July 08:21 | 0.42 | 0.69 | 0.24 | 1.7 | 11.3 |
| unit 11, 6 July 14:21 | 0.18 | 0.79 | 0.55 | 4.4 | 9.3 |
| unit 9, 6 July 08:51 | 0.17 | 0.56 | 0.00 | 2.6 | 5.3 |
| other nine segments | 0.00 to 0.01 | 0.40 to 0.83 | as the radar | 4.0 to 8.4 | as the radar |
| mean of the twelve segments | 0.07 | 0.67 | 0.56 | 4.9 | 6.4 |

*Skill and separation at a windage of 1 per cent. Outside the radar coverage both fields are the CMEMS current, so the nine segments without radar score alike.*

| Source, at the 20 fixes inside the valid radar field | Mean eastward (m/s) | Mean northward (m/s) | Mean speed (m/s) |
|---|---|---|---|
| observed | +0.03 | −0.27 | 0.28 |
| HF radar | −0.09 | −0.17 | 0.22 |
| CMEMS | +0.21 | −0.12 | 0.25 |
| short run, from rest, Riemann boundary | +0.16 | −0.08 | 0.20 |
| CMEMS initial state, prescribed level | +0.25 | −0.10 | 0.28 |

*Velocity of the units from fix to fix against each field at the midpoint of each interval, over the intervals where the radar holds a valid value.*

![Surface current of the HF radar against CMEMS and the model, July 2026](../figures/hfr_drifter_skill_2026_jul.png)

*Mean surface current over the drifting part of the deployment, 6 July 08:21 to 8 July 17:21 UTC, over domain B, in the radar at the grid points valid at half of the hours or more (a), in CMEMS (b), in the short run (c) and in the run from the CMEMS initial state with the level prescribed (d), with the observed tracks in red. Mean Liu-Weisberg skill against the windage (e), the radar field being filled with CMEMS outside its coverage. Segments a day apart in the radar field at a windage of 1 per cent, as in the figures of tracks above (f).*

The three segments that start in the radar coverage on 6 July are those in which CMEMS scores worst, and in the radar field their separation after 24 hours falls from 5 to 11 km to 2 to 4 km. At the fixes inside the coverage the observed, radar, CMEMS and model speeds lie within 0.22 to 0.28 m/s, while the direction differs. The units and the radar move southward, and CMEMS and both runs carry a flow towards the east-south-east, 40 to 50 degrees to the east of the observed drift, which panel (b) shows as a jet along 36.1 N north-east of Gozo. All 20 fixes lie on 6 July between 36.07 and 36.17 N, in totals of quality flag 1 and with no CMEMS value among them. There the radar carries a weaker southward component than the units, −0.07 to −0.15 m/s against −0.26 to −0.29 m/s over the first three hours of unit 11 and −0.21 to −0.26 m/s against −0.29 to −0.36 m/s over the following five, together with a westward component of up to 0.23 m/s that the units do not show. The difference is largest where the geometric dilution of precision of the totals is lowest, 1.3 to 1.5, and not at the southern end of the segment, where it rises to 4.6, so that the geometry of the stations does not account for it. The drag of the wind on the units and the averaging of the radar over 3 km, one hour and the upper metre remain as candidate causes. The comparison suggests that the departure of CMEMS on the first day of the July deployment lies in the position and direction of the shelf jet north of the islands rather than in the strength of the southward flow, which a stronger vertical mixing in the model would weaken without turning it. On 7 and 8 July, south of 36.0 N, the radar holds no data and CMEMS scores 0.40 to 0.83. The northern side of domain B lies inside the coverage of the radar, at 89 per cent of cells and hours, where the radar shows a flow towards the south and south-south-east.

### Grid-scale noise west of the islands and the horizontal viscosity

The level and the top-layer current of the short run, of the runs of the daily forecast and of the hindcast of July 2025 carry, on the faces of 1920 m west and north-west of the islands, a pattern alternating from face to face, in 200 to 450 m of water. `scripts/grid_noise_2026.py` takes the departure of each face from the mean of its neighbours as the grid-scale part of a field and its standard deviation over the faces of 1.5 km and more west of 14.25 E and east of 14.75 E as the noise on either side of the islands. The boundary forcing of a forecast cycle varies smoothly along the western side, by at most 0.0003 m in the Riemann value and 0.01 m/s in the surface current between neighbouring points, so the pattern arises inside the model. With the level prescribed at the boundary it reaches 0.03 to 0.05 m/s against 0.14 m/s under the Riemann condition, and on the eastern faces it stays at 0.01 to 0.02 m/s in every run.

The horizontal eddy viscosity of the working configuration is uniform at 0.1 m²/s, a value that damps a wave of twice the face size, 3840 m, over some 40 days and does not act on the scale of the coarse faces. A run of the July window sets the viscosity on each face to 0.01 m/s times the square root of its area, with a floor of 0.1 m²/s (`build_hindcast_v02.py --viscosity-velocity 0.01`), some 19 m²/s on the faces of 1920 m, 4.8 m²/s on those of 480 m and the floor in the harbours, which damps the same wave in five to six hours.

| Day of July 2026 | Short run, west (m/s) | Viscosity on the face size, west (m/s) | Short run, east (m/s) | Short run, west, level (cm) | Viscosity on the face size, west, level (cm) |
|---|---|---|---|---|---|
| 3 | 0.021 | 0.020 | 0.014 | 0.11 | 0.10 |
| 4 | 0.022 | 0.020 | 0.013 | 0.09 | 0.09 |
| 5 | 0.044 | 0.029 | 0.011 | 0.17 | 0.09 |
| 6 | 0.097 | 0.037 | 0.012 | 0.43 | 0.12 |
| 7 | 0.146 | 0.083 | 0.010 | 0.53 | 0.40 |
| 8 | 0.139 | 0.145 | 0.016 | 0.56 | 0.54 |

*Daily mean of the grid-scale noise of the top-layer speed and of the level on the faces of 1.5 km and more (`data/processed/grid_noise_2026_jul.csv`).*

![Grid-scale noise of the level west of the islands, July 2026](../figures/grid_noise_2026_jul.png)

*Water depth over the western part of domain B (a), departure of the level from the mean of the neighbouring faces on 8 July 12:00 UTC in the short run (b) and with the viscosity proportional to the face size (c), and the grid-scale noise of the top-layer speed on the coarse faces west and east of the islands (d). Produced by `scripts/grid_noise_2026.py`.*

The larger viscosity delays the growth of the noise by about a day and a half and leaves its amplitude unchanged, 0.14 m/s and 0.5 cm from 8 July in both runs, the growth in each case following the onset of the north-westerly wind of 6 and 7 July. The pattern therefore grows faster than a viscosity of this order damps it. The skill at the July drifters is 0.28 at a windage of 1 per cent against 0.31 for the short run (`data/processed/drifter_skill_2026_visc.csv`), the southward current along the tracks 0.04 m/s against 0.06, and the skill against the radials of Ta' Barkat over the corridor of the tracks r = 0.41 against 0.39. The top-layer speed over the slope of 200 to 400 m south-west of Malta, where the spurious jet of the July 2025 hindcast lies, falls from 0.35 to 0.29 m/s in the mean on 6 July and stays within 0.06 m/s of the short run on 7 to 9 July, so the viscosity leaves that jet in place as well. The viscosity is not adopted.

### Momentum filter and anti-creep correction

FM 2026.01 offers two options aimed at this kind of pattern. The horizontal momentum filter (`HorizontalMomentumFilter`) damps the component of the velocity that alternates from face to face, explicitly (1) or implicitly (2), and acts only in three-dimensional runs. The anti-creep correction (`AntiCreep = 1`) treats the horizontal transport on sigma layers over a sloping bed. `build_hindcast_v02.py` sets them through `--momentum-filter` and `--anti-creep`, and four runs of the July window differ from the short run in these options alone. The implicit filter stops at the first step on the 12 partitions with `filter_furu: error` and gives no result.

| Day of July 2026 | Short run (m/s) | Explicit filter (m/s) | Anti-creep (m/s) | Filter and anti-creep (m/s) |
|---|---|---|---|---|
| 3 | 0.021 | 0.019 | 0.020 | 0.018 |
| 4 | 0.022 | 0.020 | 0.024 | 0.019 |
| 5 | 0.044 | 0.027 | 0.035 | 0.022 |
| 6 | 0.097 | 0.020 | 0.041 | 0.024 |
| 7 | 0.146 | 0.020 | 0.090 | 0.032 |
| 8 | 0.139 | 0.022 | 0.120 | 0.035 |
| 9 | 0.136 | 0.024 | 0.122 | 0.035 |

*Daily mean of the grid-scale noise of the top-layer speed on the faces of 1.5 km and more west of the islands (`data/processed/grid_noise_2026_jul_filter.csv`). On the eastern faces all four runs stay at 0.01 to 0.02 m/s.*

![Grid-scale noise of the level west of the islands with the momentum filter and the anti-creep correction, July 2026](../figures/grid_noise_2026_jul_filter.png)

*Water depth over the western part of domain B (a), departure of the level from the mean of the neighbouring faces on 8 July 12:00 UTC in the short run (b), with the explicit momentum filter (c), with the anti-creep correction (d) and with both (e), and the grid-scale noise of the top-layer speed on the coarse faces west and east of the islands (f). Produced by `scripts/grid_noise_2026.py`.*

The explicit filter holds the noise at the level of the first two days, 0.02 m/s and 0.08 to 0.09 cm in the level against 0.14 m/s and 0.56 cm in the short run, through the north-westerly wind of 6 and 7 July. The anti-creep correction alone delays the growth by about a day and leaves 0.12 m/s and 0.54 cm from 8 July, much as the viscosity does. Combined, the two options keep 0.03 to 0.035 m/s and 0.11 to 0.15 cm.

The runs differ at the observations as follows.

- **Drifters.** The Liu-Weisberg skill at the July drifters at a windage of 1 per cent is 0.31 with both options, against 0.31 for the short run, 0.26 with the filter alone and 0.32 with the anti-creep correction alone (`data/processed/drifter_skill_2026_f1.csv`, `_ac.csv`, `_f1ac.csv`). The southward current along the tracks stays at 0.06 m/s against 0.24 m/s observed.
- **HF radar.** Against the radials of Ta' Barkat over the corridor of the tracks the correlation rises from 0.39 to 0.46, with the anti-creep correction alone and with both options.
- **Top layer south-west of Malta.** Over the slope, on 7 to 9 July, the top-layer speed falls from a mean of 0.48 to 0.55 m/s, with maxima of 1.2 to 1.45 m/s, to a mean of 0.27 m/s with maxima of 0.61 to 0.67 m/s.
- **BLUE.** At the buoy the standard deviation of the two components of the current is 0.076 and 0.083 m/s against 0.061 and 0.064 m/s recorded. The mean meridional current is −0.03 m/s against −0.15 m/s recorded and −0.07 m/s with the anti-creep correction alone.

With both options the July window costs 1.57 h on 12 cores, at a mean step of 13.4 s.

In the long-wave scenarios the filter has no effect on a two-dimensional run, so the sweep is unchanged. A three-dimensional scenario on 20 stretched sigma layers (`build_longwave_scenario.py --kmx 20 --momentum-filter 1`, disturbance from the north-east at 130 km/h) changes the peaks at the harbour stations by 0.1 per cent or less and the energy of the band of 20 to 26 minutes in the Grand Harbour by −1.7 per cent, and raises the cost from 0.32 to 0.41 h, so the filter leaves the seiche response in place.

The summer run of 15 June to 11 July, and the run of the same period with the level prescribed at the boundary, were repeated with both options, their input files otherwise identical. Under the Riemann condition the reduction of the noise over the six days of the short run is transient, and over three weeks the noise on the western faces reaches 0.09 to 0.10 m/s in the top-layer speed and 0.6 cm in the level, against 0.12 m/s and 0.6 cm in the summer run without them. With the level prescribed the noise grows without the options from 0.01 to 0.03 m/s over its first ten days to 0.08 to 0.09 m/s in July, as under the Riemann condition, and with them it stays at 0.02 to 0.04 m/s and 0.10 to 0.16 cm over 1 to 11 July. The two options therefore keep the pattern at a third of its size or less when the level is prescribed and only slow its growth under the Riemann condition, and its origin remains open.

| Run | Field | 1 July | 3 July | 5 July | 7 July | 9 July |
|---|---|---|---|---|---|---|
| Summer run, Riemann | speed (m/s) | | 0.127 | 0.122 | 0.126 | 0.122 |
| | level (cm) | | 0.55 | 0.58 | 0.60 | 0.61 |
| Riemann, filter and anti-creep | speed (m/s) | 0.065 | 0.086 | 0.095 | 0.099 | 0.093 |
| | level (cm) | 0.27 | 0.40 | 0.61 | 0.65 | 0.64 |
| Prescribed level | speed (m/s) | 0.067 | 0.074 | 0.083 | 0.089 | 0.083 |
| | level (cm) | 0.33 | 0.36 | 0.45 | 0.49 | 0.52 |
| Prescribed level, filter and anti-creep | speed (m/s) | 0.022 | 0.025 | 0.038 | 0.040 | 0.038 |
| | level (cm) | 0.10 | 0.10 | 0.16 | 0.14 | 0.13 |

*Daily mean of the grid-scale noise on the faces of 1.5 km and more west of the islands in the four runs from 15 June (`data/processed/grid_noise_2026_jul_summer.csv`). The surface map of the summer run is held from 3 July, and those of the two runs with the options from 1 July.*

![Grid-scale noise west of the islands in the summer runs, July 2026](../figures/grid_noise_2026_jul_summer.png)

*Water depth over the western part of domain B (a), departure of the level from the mean of the neighbouring faces on 8 July 12:00 UTC in the summer run (b), in its repetition with the momentum filter and the anti-creep correction (c), in the run with the level prescribed from 15 June (d) and in its repetition with the two options (e), and the grid-scale noise of the top-layer speed on the coarse faces west and east of the islands (f). Produced by `scripts/grid_noise_2026.py`.*

The two options bear more on the temperature than on the noise. At the station of BLUE the top layer of the repeated run holds 24.4 to 25.3 °C from 7 to 10 July, against 20.8 to 21.6 °C in the summer run and 26.0 to 26.8 °C in the daily CMEMS field at 1 m, so that the cooling of 4 to 6 °C of the summer run (Section 6) does not form. With the level prescribed the top layer holds 24.0 to 24.4 °C with the two options and 23.9 to 24.4 °C without them over the same days, so that at BLUE the options leave the temperature of that run unchanged. The repeated runs cost 6.7 h under the Riemann condition and 5.5 h with the level prescribed, on 12 cores at mean steps of 13.0 and 14.0 s, and their skill at the July drifters and its depth-mean current are given in the next subsection.

### Stratification and depth-mean current of the summer runs

The summer run and the run with the level prescribed at the boundary from 15 June, each with and without the two options, were compared with the daily CMEMS fields over 1 to 10 July by `scripts/column_state_2026.py`, after the comparison made for the model of the Stagnone di Marsala, where a column mixed offshore carries a depth-mean current five times that of CMEMS. The partitioned maps are read every three hours, and the daily means of the depth-mean velocity and of the temperature at 0 (top layer), 10, 20, 30, 50, 75 and 100 m below the surface are averaged, weighted by the area of the faces, inside each cell of 1/24° of CMEMS. The cells retained lie over water deeper than 50 m in CMEMS and are covered by model faces over 90 per cent of their area, and they are grouped over the plateau of 50 to 200 m, beyond 200 m, and over the shelf east of Malta crossed by the July units (14.55–15.00 E, 35.75–36.10 N). The CMEMS depth-mean velocity integrates its levels to the local bed, and the temperature is compared in cells deeper than 110 m.

| Group | Source | Top minus 50 m (°C) | Depth-mean speed (m/s) | Depth-mean northward (m/s) | Vector RMS difference from CMEMS (m/s) |
|---|---|---|---|---|---|
| Shelf east of Malta | CMEMS | 9.5 | 0.064 | −0.041 | |
| | summer run | 5.4 | 0.097 | −0.056 | 0.087 |
| | filter and anti-creep | 9.0 | 0.048 | −0.013 | 0.077 |
| | prescribed level | 7.7 | 0.074 | −0.058 | 0.050 |
| | prescribed level, filter and anti-creep | 8.3 | 0.060 | −0.048 | 0.064 |
| Plateau, 50 to 200 m | CMEMS | 9.5 | 0.053 | −0.024 | |
| | summer run | 4.7 | 0.091 | −0.014 | 0.100 |
| | filter and anti-creep | 8.3 | 0.049 | −0.004 | 0.069 |
| | prescribed level | 7.2 | 0.081 | −0.046 | 0.071 |
| | prescribed level, filter and anti-creep | 8.0 | 0.071 | −0.032 | 0.069 |
| Beyond 200 m | CMEMS | 9.6 | 0.033 | −0.003 | |
| | summer run | 3.0 | 0.094 | +0.016 | 0.123 |
| | filter and anti-creep | 7.7 | 0.081 | +0.039 | 0.094 |
| | prescribed level | 7.0 | 0.077 | +0.016 | 0.071 |
| | prescribed level, filter and anti-creep | 8.4 | 0.081 | −0.016 | 0.082 |

*Mean over 1 to 10 July 2026 of the daily values over the cells of each group (`data/processed/column_state_2026.csv`). The depth-mean speed is the mean over the cells of the magnitude of the daily depth-mean vector, and the vector RMS difference is taken cell by cell against CMEMS.*

![Depth-mean current and stratification of the summer runs against CMEMS, July 2026](../figures/column_state_2026_jul.png)

*Depth-mean northward current over the shelf east of Malta (a), temperature at the top less that at 50 m over the same cells (b), and the mean temperature profile of 6 to 10 July (c), for CMEMS, the summer run, its repetition with the momentum filter and the anti-creep correction, the run with the level prescribed from 15 June and its repetition with the two options. Produced by `scripts/column_state_2026.py`.*

The summer run keeps less than 60 per cent of the difference of temperature between the surface and 50 m over the shelf and some 30 per cent beyond 200 m, its top 3 to 5 °C colder and its water at 50 m 1.3 to 2.0 °C warmer than in CMEMS, and it carries a depth-mean current of 0.09 to 0.10 m/s in every group, 1.5 to 3 times that of CMEMS. Over the shelf east of Malta that current is directed southward, −0.056 m/s against −0.041 m/s, and becomes stronger from 4 July, which accounts for the southward drift of the summer run at the July units. Its slope of the level across the strip is the weakest of all runs (Slope of the level across domain B, above), so the excess depth-mean current of the summer run does not arise at the boundary and follows the loss of stratification inside the domain.

With the filter and the anti-creep correction the profile over the shelf stays within 0.7 °C of CMEMS at the top and from 20 m down, the water at 10 m being 1.9 °C warmer, and the vector difference from CMEMS falls in every group, while the depth-mean flow over the shelf east of Malta falls to −0.013 m/s, some 0.03 m/s less southward than CMEMS. That deficit, uniform over the column, is the one found in the short runs ([hfr_calypso_validation.md](hfr_calypso_validation.md)). Beyond 200 m the run still carries 0.08 m/s, northward where CMEMS has almost no depth-mean flow.

The run with the level prescribed keeps 73 to 81 per cent of the stratification and gives the smallest vector difference from CMEMS in every group, 0.050 to 0.071 m/s. Over the shelf east of Malta its depth-mean flow follows CMEMS to 6 July, −0.050 against −0.041 m/s, and then exceeds it, −0.094 against −0.035 m/s on 10 July, in step with the slope of the level that grows beyond that of CMEMS over the same weeks.

With the level prescribed and the two options the run keeps 84 to 87 per cent of the stratification, between the 73 to 81 per cent of the prescribed level alone and the 80 to 95 per cent of the two options under the Riemann condition. Over the shelf east of Malta its depth-mean flow is −0.048 m/s against −0.041 m/s in CMEMS and stays within 0.03 m/s of it on every day, −0.064 against −0.035 m/s on 10 July, so that the excess of the prescribed level alone after 7 July is reduced to half. Its vector difference from CMEMS, 0.064 to 0.082 m/s, lies slightly above that of the prescribed level alone, 0.050 to 0.071 m/s, and beyond 200 m it still carries 0.08 m/s, as the other runs do.

The four runs therefore separate the two parts of the July departure. The stratification is kept by the momentum filter and the anti-creep correction, and the southward flow uniform over the column is supplied by the large-scale slope of the level, which the prescribed level holds and the Riemann condition lets relax. The run that combines the two keeps most of the stratification and a depth-mean flow over the shelf near that of CMEMS, and scores 0.42 at the July drifters, below the 0.56 of CMEMS, with a surface current of 0.14 m/s along the tracks against 0.19 m/s in CMEMS and 0.24 m/s observed. The southward drift of the summer run arises in neither way and is not a reference for the configuration.

## 6. Temperature of the sensors

The temperature recorded by the units is compared with the model and with CMEMS by `scripts/drifter_temperature_2026.py`. Units 9 and 11 enter fix by fix over their drifting parts inside domain B, 106 fixes on 20 and 21 May and 227 from 6 to 8 July, and unit 12 enters as an hourly series at its mooring, 36.006 N, 14.431 E, in 50 m of water, from 21 July to 31 October. The model temperature is read from the partitioned maps of four runs by `extract_profiles_map.py`, namely the short runs of the deployments, started cold from the CMEMS fields on 17 May and on 3 July, the summer renewal run, started on 15 June and continued from its restart of 25 June ([harbour_renewal_2026.md](harbour_renewal_2026.md)), which covers the July deployment and unit 12 up to 15 September, and a run of 15 June to 11 July on z-sigma layers, described at the end of this section, together with the variants of the short run of July and the run with the level prescribed from 15 June (Section 5). The top layer, whose centre lies some 0.25 m below the surface at the mooring, is taken together with the temperature interpolated to 1, 2, 5 and 10 m, since the depth of the sensor is not established. The CMEMS reference is the hourly mean of the surface level, at about 1 m, of the Mediterranean analysis-forecast product (`cmems_mod_med_phy-tem_anfc_4.2km-2D_PT1H-m`, downloaded by `download_cmems_hindcast.py --temperature-hourly`), interpolated to the fixes. Along the May track the product is masked near the coast and covers 26 of the fixes.

| Window | Source | Level | Fixes or hours | Bias (°C) | RMSE (°C) | R |
|---|---|---|---|---|---|---|
| 20–21 May, units 9 and 11 | CMEMS | surface level | 26 | +0.19 | 0.22 | 0.06 |
| | short run, from 17 May | top layer | 106 | −0.24 | 0.44 | 0.05 |
| 6–8 July, units 9 and 11 | CMEMS | surface level | 227 | +0.57 | 1.01 | 0.41 |
| | short run, from 3 July | top layer | 227 | −0.94 | 1.36 | −0.12 |
| | summer run, from 15 June | top layer | 227 | −4.28 | 4.75 | −0.20 |
| | z-sigma run, from 15 June | top layer | 227 | −1.46 | 1.99 | −0.30 |
| | short run, ICON-2I wind and pressure | top layer | 227 | −0.59 | 1.20 | −0.30 |
| | short run, prescribed level at the boundary | top layer | 227 | −0.89 | 1.31 | +0.04 |
| | short run, prescribed level, coupled with SWAN | top layer | 227 | −1.78 | 2.43 | −0.57 |
| | short run, CMEMS initial state | top layer | 227 | −1.05 | 1.41 | +0.08 |
| | short run, prescribed level, CMEMS initial state | top layer | 227 | −1.03 | 1.34 | +0.35 |
| | prescribed level, from 15 June | top layer | 227 | −1.31 | 1.52 | +0.55 |
| 21 July–15 September, unit 12, hourly | CMEMS | surface level | 1336 | +0.70 | 0.81 | 0.91 |
| | summer run, from 15 June | top layer | 1336 | −4.24 | 4.28 | 0.72 |
| | summer run, from 15 June | 5 m | 1336 | −4.95 | 4.99 | 0.67 |
| 21 July–31 October, unit 12, hourly | CMEMS | surface level | 2437 | +0.56 | 0.67 | 0.99 |

*Temperature of the sensors against CMEMS and the model. Bias is the source minus the sensor. The model at 1 and 2 m departs from the top layer by less than 0.05 °C, and at 5 and 10 m it is colder.*

![Temperature of the sensors against the model and CMEMS](../figures/drifter_temperature_2026.png)

*Daily mean temperature of unit 12 with its hourly record, CMEMS and the summer run in the top layer and at 5 m (a). Temperature of units 9 and 11 at their fixes on 20 and 21 May (b) and from 6 to 8 July (c), with CMEMS and the top layer of the runs. Mean daily cycle at unit 12 over 21 July to 15 September, as the departure of each hour from the mean of its day (d).*

The record of unit 12 follows CMEMS closely over its three months, at a correlation of 0.99 over the whole record and 0.91 within the period of the model, with CMEMS warmer by 0.6 to 0.7 °C. The mean daily cycle of the sensor has a range of 0.70 °C with its maximum at 13 to 14 UTC, against 0.71 °C at 15 UTC in CMEMS and 0.43 °C at 15 UTC in the top layer of the model, and on 6 July, under a wind of 1 to 2 m/s, units 9 and 11 warmed to 28 to 30 °C against 26 to 27 °C in CMEMS and 25 °C in the short run. The sensors therefore suggest a measurement within the uppermost decimetres, where the diurnal warming under calm conditions exceeds that of a layer of 1 m, and the model is colder at every depth tested, so the depth of the sensor does not account for the departure of the model.

The short runs depart from the sensors by −0.2 °C in May and −0.9 °C in July, of the order of the cold bias of 1.4 °C of the top layer against the BLUE buoy in the hindcast of 2025. The summer run is colder by 4.2 to 4.3 °C at the drifting units and at the mooring alike. At the BLUE station of the run its top layer falls from 24.2 °C on 25 June to 21.2 °C on 10 July and then rises to 25.6 °C by mid-September, while its bottom layer warms from 16.3 to 19.0 °C, and its mean over the domain falls behind that of the other runs from 18 June, a week before the restart, so the departure forms within the first three weeks of the run and the heat of the surface is carried down the column. The summer run and the short run of July share the numerics, the boundary forcing and the ERA5 surface forcing, whose units were verified, and differ in the length of the run and in its initial state. The two runs described below, of the same start and length, place the source of the accumulated departure. The temperature of the renewal runs, and the stratification that bears on the exchange across the mouths in summer, carry this departure.

A run of 15 June to 11 July 2026 tests the vertical discretisation as a source of the departure. It repeats the start, the forcing and the physical settings of the summer run on z-sigma layers (`build_hindcast_v02.py --vertical zsigma`, layerType 2 of FM), five sigma layers following the surface above z-layers 1 m thick down to −10 m and thickening by a factor of 1.2 below, so that the layers beneath the surface stay level over the slopes of the plateau. On these layers the time step fell to 0.2 s on 19 June over a shoal off Żonqor Point, on the south-east coast of Malta, where a transition triangle of the mesh spans 15 m of bed between nodes some 120 m apart. Within 1.5 km of 14.586 E, 35.855 N the bed levels of the run were limited to a ratio |h1 − h2| / (h1 + h2) of 0.3 along each edge, the measure of Beckmann and Haidvogel (1993) for the error of the pressure gradient on layers that follow the bed, by `scripts/limit_bed_slope.py`, which moved 115 nodes by up to 14 m, and the run then completed at a mean step of 9.9 s.

| Day | Summer run, stretched sigma (°C) | z-sigma run (°C) |
|---|---|---|
| 16 June | −2.05 | −1.09 |
| 22 June | −4.31 | −1.92 |
| 30 June | −5.94 | −1.68 |
| 3 July | −3.53 | +0.22 |
| 7 July | −4.97 | −1.00 |
| 10 July | −4.00 | −0.74 |

*Daily mean of the top layer minus the CMEMS surface level on the same day, median over the output stations of each run. The summer run is joined across its restart of 25 June.*

On z-sigma layers the top layer stays 1 to 2 °C below CMEMS over the whole run, with no accumulation, while in the summer run the departure grows to 6 °C by 30 June. At the BLUE station it lies between −1.1 and −2.4 °C against −6.5 °C at most, and at the drifting units of July the bias is −1.5 °C against −4.3 °C, of the order of the short run. At BLUE on 8 July at 12 UTC the z-sigma run holds 24.4 °C nearly uniform over the upper 12 m, against 20.8 °C at the surface of the summer run and, in CMEMS, 26.3 °C at 1 m falling to 20.1 °C at 23 m. The run with the level prescribed at the boundary from 15 June (Section 5) keeps the stretched sigma layers of the summer run and differs from its first part in the boundary condition on the level alone, the two sets of input files being otherwise identical. `scripts/top_temperature_2026.py` gives the mean of the top layer over domain B, weighted by the area of the faces, for the three runs (`data/processed/top_temperature_2026.csv`).

| Day | Summer run, Riemann, stretched sigma (°C) | Prescribed level, stretched sigma (°C) | z-sigma run, Riemann (°C) |
|---|---|---|---|
| 16 June | 23.88 | 23.86 | 23.87 |
| 18 June | 24.20 | 24.22 | 24.37 |
| 21 June | 24.05 | 24.72 | 24.97 |
| 24 June | 23.98 | 25.01 | 25.22 |
| 27 June | 23.51 | 25.24 | 25.46 |
| 30 June | 23.72 | 26.13 | 26.28 |
| 3 July | 22.26 | 24.01 | 24.15 |
| 6 July | 22.74 | 24.39 | 24.63 |
| 9 July | 22.53 | 23.98 | 24.43 |

*Mean temperature of the top layer over domain B at 00 UTC, weighted by the area of the faces. The summer run is joined across its restart of 25 June.*

![Top-layer temperature of the runs from 15 June 2026 under each boundary condition and vertical discretisation, with CMEMS](../figures/temperature_boundary_2026.png)

*Top-layer temperature from 15 June to 11 July 2026 of the three runs of the table above against the CMEMS surface level, as the daily mean at the station of BLUE (a) and as the area-weighted mean over domain B at 00 UTC, set against the CMEMS mean over the box of the domain weighted by the cosine of latitude (b). At BLUE the three runs start within 0.1 °C of each other and 0.4 °C below CMEMS, and their mean departures over the period are −4.1 °C for the summer run, −1.9 °C with the level prescribed and −1.5 °C on z-sigma layers. Drawn by `scripts/figure_temperature_boundary_2026.py`.*

The heat held by each run over domain B, and the place where the departure of the top layer forms, were taken from the partitioned maps at 00 UTC of each day (`scripts/cooling_origin_2026.py`). The layer volumes are the water depth times the sigma step on sigma layers and the difference of the interface levels on z-sigma layers, and the volume-weighted mean temperature is split at 30 m below the surface.

| Volume mean over domain B (°C) | 15 June | 25 June | 11 July |
|---|---|---|---|
| Upper 30 m, summer run (Riemann, stretched sigma) | 20.43 | 20.45 | 20.66 |
| Upper 30 m, prescribed level, stretched sigma | 20.43 | 20.54 | 21.25 |
| Upper 30 m, Riemann, z-sigma | 20.49 | 21.05 | 22.36 |
| Below 30 m, summer run | 15.55 | 15.68 | 15.98 |
| Below 30 m, prescribed level | 15.55 | 15.43 | 15.60 |
| Below 30 m, z-sigma | 15.55 | 15.52 | 15.56 |
| Whole column, summer run | 16.12 | 16.23 | 16.53 |
| Whole column, prescribed level | 16.12 | 16.03 | 16.25 |
| Whole column, z-sigma | 16.12 | 16.15 | 16.34 |

![Volume mean temperature over domain B of the three runs from 15 June 2026](../figures/cooling_origin_heat_2026.png)

*Volume-weighted mean temperature over domain B of the upper 30 m (a), of the water below 30 m (b) and of the whole column (c), at 00 UTC, for the summer run, the run with the level prescribed and the run on z-sigma layers. The dotted line marks 25 June.*

The summer run does not lose heat. Its whole column warms by 0.41 °C over the 26 days, against 0.13 °C with the prescribed level and 0.22 °C on z-sigma layers, while its upper 30 m warm by 0.23 °C against 0.82 and 1.87 °C and the water below 30 m warms by 0.43 °C, where the other two change by 0.05 °C or less. The cold top layer of the summer run therefore lies over a column that holds more heat than in the other runs, the heat of the surface being carried below 30 m. Over a domain some 260 m deep in the mean, the warming of the whole column corresponds to some 190 W/m² over its surface in the summer run, against 60 W/m² with the prescribed level and 110 W/m² on z-sigma layers. The difference of some 130 W/m² between the two runs on stretched sigma layers exceeds the departures of 10 to 30 W/m² of the surface fluxes found in the hindcast of 2025 ([hindcast_v03_first_week.md](hindcast_v03_first_week.md), Section 6), so the additional heat enters mostly laterally, through the open boundary, which the condition on the level governs.

![Top-layer temperature of the summer run minus that of the run with the prescribed level, 18 June to 6 July 2026](../figures/cooling_origin_map_2026.png)

*Top-layer temperature of the summer run minus that of the run with the level prescribed at the boundary, at 00 UTC on six days, by face of mesh v03. The title of each panel gives the median over the faces.*

The departure of the top layer does not form uniformly over the domain. On 21 June it appears over the deep water south-west and west of Malta and Gozo, near the western boundary, and along the north coast of Gozo, and by 24 to 30 June it surrounds both islands over the slope and the plateau, reaching −6 °C north-west of Gozo, while the open sea to the north and east of the domain stays within 1 °C of the run with the prescribed level, or warmer. The region where it forms is that of the spurious top-layer currents over the slope south-west of Malta ([hindcast_v03_first_week.md](hindcast_v03_first_week.md), Section 7), where the stretched sigma layers hold the upper 30 m in two to five layers, the top layer being 4 m thick over 400 m of water and 12 m over 1150 m.

The two diagnostics suggest that the cooling of the summer run is a downward transport of heat over the western slope, combined with a lateral gain of heat through the boundary, rather than a loss at the surface or an inflow of cold water. They are consistent with an error of the horizontal pressure gradient on stretched sigma layers over the slope, which a boundary that lets the level adjust freely does not contain, and do not establish it.

The three runs agree to 0.2 °C over the first three days. From 18 June the summer run falls behind the other two, by 2.4 °C on 30 June, while the run with the prescribed level stays within 0.1 to 0.5 °C of the z-sigma run, and at the drifting units of July its bias is −1.3 °C against −1.5 °C on z-sigma layers and −4.3 °C in the summer run. The accumulated cooling therefore arises where the Riemann condition and the stretched sigma layers are combined, and neither alone produces it, the Riemann condition on z-sigma layers and the prescribed level on stretched sigma layers both remaining within 1 to 2 °C of CMEMS. The horizontal momentum filter and the anti-creep correction of FM, on the Riemann condition and the stretched sigma layers of the summer run, also keep the top layer within 1 to 2 °C of CMEMS at BLUE (Section 5), which places the accumulation in the numerics of the stretched sigma layers over the slope, the share of each of the two options being untested. The remaining departure of 1 to 2 °C, with an upper layer mixed deeper than in CMEMS, suggests the vertical mixing or the surface fluxes. The runs that retain the heat of the surface either lose the shelf current of July, on z-sigma layers and with the two options, or exceed it after three weeks, with the prescribed level (Section 5). The prescribed level with the two options keeps most of the stratification and a depth-mean shelf current near that of CMEMS, and at BLUE its top layer stays 1.6 to 2.8 °C below CMEMS, as with the prescribed level alone. That combination rests on the prescribed level, which reflects the long waves of the seiche band, so that a run on the Riemann condition which retains the heat and reproduces the shelf current is not yet established.

The three variants of the short run of July (Section 5) bear on the remaining departure of the short runs. The prescribed level at the boundary leaves the temperature at the units unchanged, −0.89 against −0.94 °C. With the wind of ICON-2I, weaker offshore than ERA5, the bias falls to −0.59 °C, and with the coupling with SWAN it grows to −1.78 °C at the top layer while at 10 m it falls from −3.02 to −2.76 °C, a redistribution of heat over the upper 10 m. Both responses are consistent with a departure of the upper layer governed in part by the vertical mixing, which a weaker wind reduces and the waves increase. The CMEMS initial state leaves the bias at −1.03 to −1.05 °C, the temperature of the start being that of CMEMS in every short run.

## 7. Matters for the group

1. The draft of the units and the depth of the temperature sensor, which set the windage to be applied and the layer of the model to which the temperature compares. The units are similar to the OceanWave buoy without its wave sensor, as stated by the group, so the Stokes drift along the tracks is not recorded and rests on the CMEMS wave product.
2. The exact time of release on 20 May, since the record resumes at 07:58 UTC after a gap of 5.7 days.
3. Whether further deployments are planned, in particular inside the harbours, where the circulation of the model remains untested.

## References

Beckmann, A. and Haidvogel, D. B. (1993). Numerical simulation of flow around a tall isolated seamount. Part I: Problem formulation and model accuracy. Journal of Physical Oceanography 23, 1736–1753.

Ernst, L. (ed.) (2026). University of Malta tracks marine debris with Satlink drifters. Environment Coastal and Offshore (ECO) Magazine, 24 September 2026. https://ecomagazine.com/news/research/university-of-malta-tracks-marine-debris-with-satlink-drifters/

Liu, Y. and Weisberg, R. H. (2011). Evaluation of trajectory modeling in different dynamic regions using normalized cumulative Lagrangian separation. Journal of Geophysical Research 116, C09013.

Open-Meteo (2026). Historical Forecast API. https://open-meteo.com/en/docs/historical-forecast-api

Xeos by Satlink (2025). OceanWave Buoy, small wave monitoring buoy for accurate wave data. Product brochure. https://xeostech.com/sites/default/files/2025-03/OceanWave%20Brochure.pdf
