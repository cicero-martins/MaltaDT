# State of the work, December 2026

Valletta harbour model (Grand Harbour and Marsamxett), Delft3D FM coupled with SWAN, within the Interreg VI-A Italia-Malta project WETWISE, deliverable D.3.3.3, conducted within the Oceanography Malta Research Group of the University of Malta.

## 1. Components and their state

| Component | State | Document |
|---|---|---|
| Bathymetry, coastline and datums | Complete | [mepa_4036_dataset.md](mepa_4036_dataset.md), [coastline_dataset.md](coastline_dataset.md) |
| Mesh v03 (15 m in the inlets, 1920 m offshore) and outer domain outer03 | Complete, v03m in the daily forecast | [harbour_bathymetry_cleaning.md](harbour_bathymetry_cleaning.md), [autotimestep_level_spikes.md](autotimestep_level_spikes.md) |
| Long-wave (milgħuba) sweep, 96 scenarios | Complete, test against dated events pending | [longwave_sweep.md](longwave_sweep.md) |
| Three-dimensional hindcast, 20 σ layers, CMEMS boundary, ERA5 | Working configuration | [hindcast_v03_first_week.md](hindcast_v03_first_week.md) |
| Renewal runs, summer and winter 2026 | Complete by harbour, by inlet pending | [harbour_renewal_2026.md](harbour_renewal_2026.md) |
| Validation against drifters, HF radar, BLUE buoy and Portomaso | In progress | [drifters_2026_dataset.md](drifters_2026_dataset.md), [hfr_calypso_validation.md](hfr_calypso_validation.md) |
| SWAN coupling | Tests T1 and T2 complete | [swan_nested_grids.md](swan_nested_grids.md) |
| Satellite imagery for renewal | Survey complete | [satellite_renewal_windows.md](satellite_renewal_windows.md) |
| Daily forecast, D−2 to D+2, published on EDITO | Running daily | `scripts/run_forecast_cycle.py` |
| Geometry experiments (breakwaters, St Elmo bridge, Msida pier) | Not started | |

## 2. Work completed

### 2.1 Renewal of the harbours

Tracers released in each harbour after ten days of spin-up fall to 1/e of their initial mass after 2.8 days in the Grand Harbour in both seasons, and after 1.5 days (summer) and 1.8 days (winter) in Marsamxett. Particles tracked by OpenDrift give 4.8 and 2.2 days in summer, and the range of the two methods is the summer estimate. In winter the particles gather where the horizontal flow converges and remain in the harbours for weeks while the tracers leave within days, so the renewal by inlet is computed with offline tracers of D-Water Quality. Under a constant dispersion of 1 m²/s these renew more slowly than the FM tracers, the ratio of the renewal times being 0.65 to 0.85, and the diffusivity field of FM in place of the constant removes 30 to 40 per cent of that difference.

![Remaining fraction of the tracers in the Grand Harbour and Marsamxett, summer and winter 2026](../figures/tracer_renewal_2026.png)

*Fraction of the tracer mass remaining in each harbour after release, summer (25 June) and winter (11 January) 2026.*

### 2.2 Shelf current against the drifters and the HF radar

Two drifter deployments of 2026 test the surface current of the model, with units of the University of Malta similar to the OceanWave buoy of Xeos by Satlink without its wave sensor, a hull of 37 cm diameter without drogue. Particles released at the observed positions every 6 hours are advected for 24 hours by OpenDrift in each current field, and each segment is scored by the skill index of Liu and Weisberg (2011), 1 for a perfect track and 0 for no skill. The fields are of two kinds. The runs of the model compute the current, either as short runs started some three days before the release or as runs started on 15 June, three weeks before it. CMEMS and the CALYPSO HF radar enter as given current fields, the first as the reference of a regional model and the second as the observed surface current.

In May the units, released some 500 m off the north coast of Malta outside the coverage of the radar, drifted north-eastward to some 3.7 km offshore and back to the shore within 26 hours. Neither a short run started on 17 May nor CMEMS reproduces that excursion, both carrying the particles along the coast to the shore 3 to 4 km west of the point where the units grounded. The skill of 0.64 for the run and 0.67 for CMEMS, over two segments only, therefore measures a common departure from the observed track rather than an agreement with it, and the deployment does not establish the skill of either field near the coast.

![Drifter segments and skill, May 2026](../figures/drifter_skill_2026_may.png)

*Observed track of units 9 and 11 on 20 and 21 May 2026 with the segments simulated in the short run and in CMEMS at a windage of 1 per cent (a), and the mean skill against the windage (b).*

In July, on the shelf east of Malta, the short run from rest misses most of the southward drift, and the variants below change one element at a time.

| Field, 6 to 8 July 2026, windage 1 per cent | Start | Skill | Separation after 24 h (km) |
|---|---|---|---|
| Short run from rest, Riemann boundary | 3 July | 0.31 | 15.2 |
| ICON-2I wind and pressure in place of ERA5 | 3 July | 0.19 | 18.3 |
| Level prescribed at the boundary | 3 July | 0.40 | 11.0 |
| Level prescribed, coupled with SWAN | 3 July | 0.37 | 12.3 |
| CMEMS initial state, Riemann boundary | 3 July | 0.34 | 13.5 |
| CMEMS initial state, level prescribed | 3 July | 0.47 | 8.4 |
| Summer run, Riemann boundary | 15 June | 0.47 | 5.1 |
| z-σ layers, Riemann boundary | 15 June | 0.33 | 12.9 |
| Level prescribed at the boundary | 15 June | 0.40 | 7.6 |
| CMEMS | given field | 0.56 | 6.4 |
| CALYPSO HF radar, gaps from CMEMS | given field | 0.67 | 4.9 |

Three weeks of spin-up raise the skill of the run with the Riemann boundary from 0.31 to 0.47 and bring the separation after 24 hours below that of CMEMS. The surface current of the radar, filled with CMEMS south of about 36.0° N where the coverage ends, reproduces the southward drift most closely. In the three segments that start inside its coverage on 6 July, the units turning south north-east of Malta, the separation after 24 hours is 2 to 4 km against 5 to 11 km in CMEMS, which carries a flow 40 to 50° to the east of the observed drift there. A windage of 2 or 3 per cent lowers the skill of every source, so the tracks give no indication that the units drift faster under the wind than assumed. The Riemann boundary lets the large-scale slope of the level relax to some 26 per cent of that of CMEMS across the strip off Malta, against 62 per cent with the level prescribed, while a level prescribed over several weeks carries −0.30 m/s along the tracks against −0.24 m/s observed. The two boundary conditions therefore bracket the shelf current.

![Simulated and observed drifter tracks of July 2026 in three runs of the model and in the given current fields of CMEMS and the HF radar](../figures/drifter_tracks_summary_2026_jul.png)

*Observed tracks of units 9 and 11 from 6 to 8 July 2026 and four segments of 24 hours simulated at a windage of 1 per cent. Upper row, runs of the model, the short run from rest under the Riemann boundary (a), the short run from the CMEMS initial state under the prescribed level (b) and the summer run from 15 June under the Riemann boundary (c). Lower row, on grey, current fields advected directly without the model, CMEMS (d) and the totals of the HF radar filled with CMEMS where no total is valid (e), and the share of the hours of the drifting period in which the radar holds a valid total, with the contour of one half and the area of the other panels dotted (f). Each simulated segment (dashed, open circle at its end) shares its colour with the observed track over the same 24 hours (solid). Skill and separation are means over all twelve segments. The remaining variants of the table are drawn in [drifters_2026_dataset.md](drifters_2026_dataset.md), Section 5.*

### 2.3 Temperature and current of the summer run

The temperature sensors of the drifters and the moored unit 12 confirm CMEMS within 0.6 to 0.7 °C, while the top layer of the summer run is 4.3 °C colder at the July units. The cooling arises only when the Riemann boundary and stretched σ layers are combined, since a prescribed level on the same layers and the Riemann boundary on z-σ layers both remain within 1 to 2 °C of CMEMS. Week by week it coincides with the loss of the southward surface flow over domain B and, from 23 July to 12 August, with a northward current of 0.13 to 0.21 m/s at the BLUE buoy against −0.04 to −0.13 m/s observed. In winter, with a mixed water column, the model, CMEMS and the radar agree within 0.05 m/s and the temperature within 0.2 °C. The current of the buoy responds weakly to the wind until early February 2026, a change that the group attributes provisionally to maintenance of the buoy, so the winter record before that date is not used to judge the model. The renewal times of the summer release fall in the weeks in which the run is closest to the buoy.

The three runs started on 15 June from the same CMEMS state lie within 0.1 °C of each other at BLUE on the first day, 0.4 °C below CMEMS. The run with the level prescribed and the run on z-σ layers follow the warming of CMEMS at a mean departure of 1.9 and 1.5 °C at BLUE, while the summer run departs from them from 21 June and reaches 6.5 °C below CMEMS in early July.

![Top-layer temperature of the runs from 15 June 2026 under each boundary condition and vertical discretisation, with CMEMS](../figures/temperature_boundary_2026.png)

*Top-layer temperature from 15 June to 11 July 2026 of the summer run (Riemann boundary, stretched σ layers), of the run with the level prescribed at the boundary on the same layers and of the run with the Riemann boundary on z-σ layers, against the CMEMS surface level. Daily mean at BLUE (a), and area-weighted mean over domain B at 00 UTC against the CMEMS mean over the box of the domain (b). The dotted line marks the release of the tracers on 25 June.*

The temperature sensor of BLUE is out of operation throughout 2026, so the observed temperature of the summer is that of unit 12, moored 5 km off the north coast from 21 July, where the daily mean of the top layer is 4.3 °C below the sensor and CMEMS 0.7 °C above it. At BLUE the top layer of the run is already 3.0 °C below CMEMS on 25 June, ten days after the start from the CMEMS state, the departure reaches some 5 °C in early July and then holds at 4 to 5 °C while both warm through the summer, so the cooling forms within the first weeks of the run and is carried thereafter. The wind of ERA5 that drives the run follows the anemometer of BLUE day by day at a correlation of 0.93 and 0.94 for the northward and eastward components in summer, 0.5 to 0.6 m/s stronger in the mean, and holds the same pattern from 21 July to 17 August, so the reversed flow at the buoy in that period is not accounted for by the wind forcing.

![Temperature, northward current and wind of the 2026 renewal runs against the moored unit 12, CMEMS, the HF radar and the BLUE buoy](../figures/drift_weekly_2026.png)

*Summer (left) and winter (right) tracer legs of 2026. Daily mean temperature of the top layer and of CMEMS at the moored unit 12 against its sensor from 21 July and at BLUE from 25 June (dashed) in summer, and at BLUE in winter, BLUE holding no observation of temperature in 2026 (first row). Northward current over the area covered by the radar (second), at the BLUE buoy (third) and of the top layer over domain B as weekly medians with the interquartile range of the daily values (fourth). Eastward (fifth) and northward (sixth) wind at BLUE, daily medians of the anemometer and of the ERA5 wind of the run. The shading marks 21 July to 17 August.*

### 2.4 Waves

SWAN runs coupled with FM on nested grids of 1200 and 250 m. Over 25 to 31 July 2025 the significant wave height at BLUE follows the buoy at R 0.95, with a bias of +0.36 m against −0.12 m for CMEMS, the north-westerly wind sea being overestimated by about a third. FM 2026.01 does not initialise a coupled run with a Riemann boundary, so the coupled runs use a prescribed level.

![Significant wave height, peak period and direction at BLUE, 25 to 31 July 2025](figures/swan_skill_blue.png)

*Significant wave height, peak period and peak direction at BLUE for the buoy, CMEMS and the coupled runs.*

### 2.5 Numerics and the seiche band

The time-step criterion on the horizontal outflow alone (`autoTimeStep = 3`) with implicit vertical advection of momentum raises the mean step from 1.3 to 2.5 s to some 13 s. The level spikes it produced over steep cells are removed by mesh v03m, whose bed level is the median of the 10 m survey over the area of each node, and the daily forecast runs on that pair. The criterion weakens the southward current east of Malta by some 0.08 m/s against the radar in July, so the hindcasts keep the default. At Portomaso the recorded level holds 5 to 10 times the standard deviation of the model at periods below 2 hours, since ERA5 resolves no pressure disturbance at the scale of the milgħuba.

![Water level in the band of 30 to 120 minutes at Portomaso and in the runs, January 2026](figures/portomaso_band_skill.png)

*Water level in the band of 30 to 120 minutes at Portomaso and at the mouth of Marsamxett, and the spectrum of the unfiltered level, 12 to 25 January 2026.*

### 2.6 Satellite imagery

Sentinel-2 shows no contrast that follows the exchange in the summer of 2026. In the PlanetScope scenes of December 2025 a body of brighter water retreats from the mouth of the Grand Harbour to Marsa between 17 and 25 December, the pattern expected of renewal through the mouth, while Marsamxett stays close to the open sea. The contrast follows the easterly sea state as closely as the rain, so the decay of the brighter water combines renewal with settling and is not read directly as a renewal time.

![PlanetScope contrast in the harbours, December 2025](../figures/planet_harbour_green_dec2025.png)

*Contrast of the harbours against the open sea in the PlanetScope scenes of 17 to 28 December 2025.*

### 2.7 Daily forecast

A daily cycle runs D−2 to D+2 on simit-server from the restart of the previous day, with CMEMS at the boundary and the open-data forecast of ECMWF IFS. The forecast page of the hindcast portal on EDITO is rebuilt and published after each cycle. Over the drifter windows of 2026 the IFS wind is 0.88 to 0.94 of the wind recorded at BLUE and Kordin, as is ERA5, while ICON-2I gives about half of the wind at Kordin. From 29 November to 16 December the top layer of the forecast follows the temperature of the moored unit 12 off St Paul's Bay at a correlation of 0.88 to 0.94 with a cold bias of 0.4 °C (CMEMS +0.2 °C), its departure from CMEMS growing to 1.0 °C over the first two weeks after the cold start, and the skill changes little from lead D−2 to D+1 ([forecast_skill_2026.md](forecast_skill_2026.md)).

## 3. Planned work

| Item | Content | Depends on |
|---|---|---|
| Renewal by inlet | Both treatments of the offline dispersion as tests, the diffusivity field of FM (with a short winter run that writes it and a repetition of the runs by inlet) and the present constant with the times scaled by the ratio of each harbour, over the regions of Manoel Island, the head of Msida Creek, French and Dockyard Creeks and Marsa | Computing time |
| Summer surface flow and cooling | A summer run with the level prescribed at the boundary or on z-σ layers, to establish whether the flow of August at BLUE and the temperature are recovered | Computing time |
| Geometry experiments | Breakwaters as modified in the planned projects, closure of the gap under the St Elmo bridge, the Msida pier, against renewal and the response of the basins | Geometry of the planned works |
| Waves under storm | SWAN source terms against the week of July 2025, then storm Harry (January 2026) with the harbour grid, and the effect of the waves on the exchange across the mouths | Breakwater cross-sections, output of the wave model of the group |
| Milgħuba events | Test of the sweep against the event of 13 June 2024 (public PORTO pressure and Portomaso level) and the earlier dated events | One-minute pressure and level on the event dates |
| Satellite comparison | Tracer with settling released at the heads and at the mouth over 15 to 28 December 2025, against the PlanetScope series | |
| Forecast | Evaluation of GFS beside IFS and ICON, and the form of integration into the portal of the group | |
| Oil spill support | Currents in the industrial area of the Grand Harbour for spill assessment | Scenarios of interest to the group |

## 4. Requirements

### From the group

1. Drifters. Draft of the units and depth of the temperature sensor, and the time of release on 20 May 2026.
2. Drifter releases inside the harbours, subject to the reply of the port authority.
3. BLUE buoy. The units and response of the current meter, which measures at the surface and holds a third of the amplitude of the HF radial over it, confirmation that the change in the current record of early February 2026 follows maintenance of the buoy, the cause of the isolated speeds of 1 to 2 m/s in the winter record, and whether the temperature and salinity sensor, constant in the record to 16 December 2026, is to return to operation. Whether the group holds a temperature record in St Paul's Bay other than that of unit 12.
4. Output of the operational wave model of the group at BLUE and at the mouths for July 2025 and storm Harry.
5. Type and crest level of the St Elmo and Ricasoli breakwaters, and the geometry of the planned modifications and of the Msida pier.
6. One-minute pressure and sea level on the dated milgħuba events of 2019, 2022 and 2023.
7. Turbidity or Secchi depth at Marsa, and the discharges at the head of the Grand Harbour, to test the feature seen in the satellite scenes there.

### Computation

The hindcasts, the renewal runs and the daily forecast run on simit-server at the University of Palermo, 12 cores for each run. Access to the computing cluster of the University of Malta would allow the model to run from Malta, independently of the server in Palermo, and would make the daily forecast an operation of the group. The access, the scheduler and the availability of Delft3D FM 2026.01 on that cluster remain to be established.

## References

Liu, Y. and Weisberg, R. H. (2011). Evaluation of trajectory modeling in different dynamic regions using normalized cumulative Lagrangian separation. Journal of Geophysical Research 116, C09013.
