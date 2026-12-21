# Status report, 21 December 2026

Three lines of work at the Università degli Studi di Palermo, all within the
Interreg VI-A Italia-Malta project WETWISE or alongside it. The Stagnone di
Marsala model and the Valletta harbour model are Delft3D FM 3D models coupled
with SWAN, and the reservoir studies use Sentinel-1, Sentinel-2 and SWOT on
Sicilian reservoirs.

## Overview

| Line | State | Next step |
|---|---|---|
| Stagnone, Paper 1 (canopy and waves in lagoon transport) | Manuscript v3 under final reading by M. De Marchis | Submission to *Estuarine, Coastal and Shelf Science* |
| Stagnone, lagoon renewal | Summer and winter runs complete | Cover-change scenarios |
| Stagnone, daily forecast | Operational 27 Nov to 20 Dec, paused | Decision on its continuation |
| Valletta harbour model | Hindcast, renewal and validation in progress | Shelf current of July 2026 |
| Valletta, circulation against the CALYPSO HF radar | First comparison, July 2025 and July 2026 | Line proposed for a publication |
| Reservoirs, A/P reliability of Sentinel-1 | Submitted to *Water Resources Management*, 26 Nov | Review |
| Reservoirs, satellite bathymetry (Paper 2) | Submitted to *HESS*, 14 Dec (egusphere-2026-7983) | Public discussion |
| Reservoirs, wflow with satellite storage (Paper 3) | Exploratory tests | Research question to be agreed |

## 1. Stagnone di Marsala

### 1.1 Paper 1, canopy drag and wave coupling

The four configurations of the 2 × 2 design (canopy drag and wave coupling,
fixed bed, stratified initial state) are scored against 35 drifters of 6 to
10 July 2025 by the Liu-Weisberg skill.

![Mean skill of the four configurations, single-factor contrasts and canopy contrast by deployment](../figures/status_2026-12-21/stagnone_paper1_attribution.png)

The canopy raises the skill by 0.120 without waves and by 0.114 with them
(from 0.62 to 0.74), while wave coupling lowers it by 0.02 to 0.03. Two
corrections made in December, the Egadi and lagoon islands restored in the
SWAN grids and the inverse barometer removed from the open boundary, raise the
coupled members by about 0.02 and leave the canopy contrast unchanged, so the
submitted numbers stand.

### 1.2 Lagoon renewal

![Remaining tracer fraction by release under the canopy and over the bare bed, throughflow at the northern mouth and lagoon salinity, summer 2025](../figures/status_2026-12-21/stagnone_renewal_canopy_bare.png)

| Summer 2025 case | Lagoon residence time | Northern-mouth flow |
|---|---|---|
| Canopy, h = 0.40 m | 39 d | 1.8 m³/s |
| Canopy, density × 0.6 (La Loggia et al., 2004) | 35 d | 2.2 m³/s |
| Canopy, density × 0.6, h = 0.30 m | 26 d | 3.1 m³/s |
| Bare bed | 5.8 d | 17 m³/s |

The canopy lengthens the residence time about sevenfold and raises the summer
salinity of the central basin from 37.5 to 42.7. Canopy height weighs about
five times more than stem density, so it is the main uncertainty of the
cover-change scenarios.

### 1.3 Daily forecast

From 27 November to 20 December the chain ran D−2 to D+2 every day on the
group server, forced by CMEMS MED analysis-forecast and hourly ICON-2I, and
published to the WetWise portal without intervention. Removing the inverse
barometer counted twice at the boundary lowered the level RMSE at Altavilla
Est from 8.7 to 3.9 cm, and a uniform boundary offset brought the offshore
depth-mean current from 0.18 to 0.095 m/s (CMEMS 0.081). The chain was paused
on 20 December pending a decision on its continuation.

The July 2025 hindcast, unlike the forecast, loses its offshore stratification
within two days and carries an offshore depth-mean current of 0.5 m/s against
0.1 m/s in CMEMS. Lagoon transport is barely affected, but offshore products
are.

## 2. Valletta harbour model (Malta)

Work conducted within the Oceanography Malta Research Group of the University
of Malta. A sweep of 96 long-wave (milgħuba) scenarios is complete. Tracers
fall to 1/e after 2.8 days in the Grand Harbour and 1.5 to 1.8 days in
Marsamxett.

![Observed drifter tracks of July 2026 and 24-hour segments simulated by the model, CMEMS and the HF radar](../figures/drifter_tracks_summary_2026_jul.png)

| Current field, 6 to 8 July 2026 | Skill | Separation after 24 h |
|---|---|---|
| Short run from rest | 0.31 | 15.2 km |
| Summer run from 15 June | 0.47 | 5.1 km |
| CMEMS | 0.56 | 6.4 km |
| CALYPSO HF radar, gaps from CMEMS | 0.67 | 4.9 km |

On the shelf east of Malta the model misses part of the southward drift. The
summer run reaches 0.47 with a mixed water column, and restoring the
stratification with the momentum filter and anti-creep correction lowers it,
which leaves a depth-uniform southward flow of about 0.03 m/s unrepresented.
### 2.1 Validation of the circulation against the HF radar, a line to explore

CALYPSO is the network of HF radars across the Malta Channel, managed by the
University of Malta, the University of Palermo, CNR-IAS and ARPA Sicilia, and
validated by Capodici et al. (2019, *Remote Sensing of Environment* 225). It
gives hourly surface currents on a 3 km grid since November 2022. CMEMS MED
assimilates sea level and T/S profiles but no velocity, so the radar is an
observation independent of both the model and its boundary forcing.

![Mean surface current of the radar, the model and CMEMS, and complex correlation with the radar by cell, 6 to 9 July 2026](../figures/status_2026-12-21/malta_hfr_skill_jul26_field.png)

| Comparison, July 2026 | Model | CMEMS | Radar |
|---|---|---|---|
| Complex correlation with the radar totals, corridor of the drifter tracks | 0.66 | 0.50 | |
| Correlation with the drifter velocity along the radial of Ta' Barkat | −0.01 | 0.88 | 0.93 |
| Liu-Weisberg skill of the drifter tracks | 0.31 to 0.47 | 0.56 | 0.67 |

Along the drifter tracks the radar matches the drifters (R 0.93, 0.06 m/s RMS)
more closely than CMEMS does, which supports its use as the reference for the
shelf circulation. Hour by hour, the agreement of the model with the radar
falls on the third and fourth days of each run and recovers from the fifth,
which places the spin-up of the circulation at four days or more. In 2025 the
model reaches a complex correlation of 0.74 with the radar over the same
corridor.

The comparison was judged publishable at the meeting with A. Gauci
(University of Malta) on 16 December. Directions proposed are a systematic
validation over the 2022–2026 record of totals and radials, the link with the
validation of Capodici et al. (2019) at the University of Palermo, and the
assimilation of the radar currents into the model.

## 3. Reservoirs (remote sensing)

![Basin geometry of Ancipa (area-to-perimeter ratio 90 m) and Pozzillo (240 m)](../figures/status_2026-12-21/reservoirs_two_basins_3d.png)

### 3.1 Sentinel-1 reliability and shoreline compactness

Submitted to *Water Resources Management*. Across 62 reservoirs the efficiency of the Sentinel-1
water area rises with the area-to-perimeter ratio (Spearman ρ 0.52), and 47 of
62 reach a Kling-Gupta efficiency of 0.5.

### 3.2 Fully remote-sensing bathymetry and storage

Submitted to *HESS*. At nine
Sicilian reservoirs during the 2024–2026 drought, waterlines stacked by SWOT
level give a gauge-free storage series with a median Kling-Gupta efficiency of
0.78. Against a 2025 echo-sounder survey at Garcia the band volume is 7 % short.
Code and data are public (doi:10.5281/zenodo.25122481).

### 3.3 Paper 3, exploratory

Most Sicilian reservoirs publish no operation data. Inflow, releases and
spills go unreported, and the public record holds only the monthly storage of
the regional bulletins and, since August 2023, the daily level of the
civil-protection gauges. The exploration couples the satellite products of the
two previous studies with wflow, the open catchment model of Deltares, and asks
whether satellite storage can stand in for the operator data in the water
balance of a reservoir. The reference is the operator balance of Rosamarina for
2017–2020, published in its management plan.

| Practical use | Result of the tests so far |
|---|---|
| Inflow estimated at reservoirs without operator data, by calibrating the catchment model on satellite storage | At Rosamarina the satellite calibration holds the result of the official record while the satellite and record storage agree at r ≥ 0.45, and the agreement exceeds 0.7 at eight of nine reservoirs |
| Realistic storage and evaporation during drawdown, from the satellite area-elevation-volume curve in place of the constant-area prism of the model | The prism overstates the monthly storage change by 1.2 to 2.1 times (up to 2.8 at low stage) and the lake evaporation by 1.3 to 2.5 times |
| Prior screening of where the method applies, through the A/P ratio of the first study | The only failure is Olivo, the reservoir with the lowest A/P |
| Transfer beyond Sicily | Four reservoirs in Spain and California with public inflow records selected for testing |

For the continuation of the research, the chain from satellite observation to
reservoir water balance would give inflow and loss estimates for the 31
Sicilian reservoirs, including those without any operator data, and a base for
drought scenarios at catchment scale. The tests are preliminary, since a
storage observation so far separates only the better half of the parameter sets
from the worse half, and the research question remains to be agreed.

![wflow pilot catchments of Garcia and Arancio on MERIT Hydro elevation](../figures/status_2026-12-21/reservoirs_wflow_pilot_catchments.png)

## 4. Data requests

| Request | State |
|---|---|
| Shapefiles from Prof. A. Maltese | Requested |
| API access to the online stations of the Stagnone (OTT Hydras 3 server of the installer) | To be verified with Prof. C. Nasello |

The North and South Mouth stations are offline since late November, and data
from Altavilla Est and the meteorological stations currently arrive by manual
export. Automatic access would allow the daily forecast to be validated without
intervention.

## 5. Points for discussion

1. Continuation and form of the daily forecast.
2. Paper 1 submission and data deposit.
3. Offshore stratification of the Stagnone hindcast before any new offshore product.
4. Scope of the Stagnone cover-change scenarios.
5. The HF radar validation of the Malta circulation as a joint publication with the University of Malta.

## 6. Detailed documents

### Valletta harbour model (this repository)

- [State of the work, December 2026](work_status_2026-12.md)
- [Surface currents of the CALYPSO HF radar against the runs and the 2026 drifters](hfr_calypso_validation.md)
- [Drifters of 2026 and the shelf current](drifters_2026_dataset.md)
- [Renewal of the harbours, 2026](harbour_renewal_2026.md)
- [Long-wave (milgħuba) sweep](longwave_sweep.md)
- [Skill of the daily forecast](forecast_skill_2026.md)
- [SWAN on nested grids](swan_nested_grids.md)

### Stagnone di Marsala (private repository, access on request)

- [Model configuration](https://github.com/cicero-martins/StagnoneDT/blob/main/docs/model_configuration_summary.md)
- [Paper 1, summary of the revised manuscript](https://github.com/cicero-martins/StagnoneDT/blob/main/docs/paper1_review_summary_2026-11-24.md)
- [Seasonal renewal of the lagoon](https://github.com/cicero-martins/StagnoneDT/blob/main/docs/lagoon_renewal_seasonal.md)
- [Operation of the daily forecast chains](https://github.com/cicero-martins/StagnoneDT/blob/main/docs/forecast_operation_2026-12-07.md)
- [Forecast validation at Altavilla Est](https://github.com/cicero-martins/StagnoneDT/blob/main/docs/forecast_validation_altavilla_2026-11.md)

### Reservoirs

- [Fully remote-sensing bathymetry and storage (Paper 2, public)](https://github.com/cicero-martins/sentinel-swot-reservoir-bathymetry)
- [Sentinel-1 reliability and shoreline compactness (public)](https://github.com/cicero-martins/sar-reservoir-ap-reliability)
- [wflow with satellite storage (Paper 3, private repository)](https://github.com/cicero-martins/reservoirs_s1_svm/blob/main/analysis/docs/paper3_wflow.md)
