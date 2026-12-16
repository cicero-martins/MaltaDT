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

Two drifter deployments of 2026 test the surface current of the model. In May the model scores as CMEMS. In July, on the shelf east of Malta, the short run from rest misses most of the southward drift. The skill index of Liu and Weisberg (2011), 1 for a perfect track and 0 for no skill, was computed for each variant of the run.

| Run, 6 to 8 July 2026, windage 1 per cent | Skill | Separation after 24 h (km) |
|---|---|---|
| Short run from rest, Riemann boundary | 0.31 | 15.2 |
| ICON-2I wind and pressure in place of ERA5 | 0.19 | 18.3 |
| Level prescribed at the boundary | 0.40 | 11.0 |
| Level prescribed, coupled with SWAN | 0.37 | 12.3 |
| CMEMS initial state, level prescribed | 0.47 | 8.4 |
| Summer run, three weeks of spin-up, Riemann boundary | 0.47 | 5.1 |
| CMEMS | 0.56 | 6.4 |
| Surface current of the CALYPSO HF radar | 0.67 | 4.9 |

A windage of 2 or 3 per cent lowers the skill of every source, so the tracks give no indication that the units drift faster under the wind than assumed. The Riemann boundary lets the large-scale slope of the level relax to some 26 per cent of that of CMEMS across the strip off Malta, against 62 per cent with the level prescribed, while a level prescribed over several weeks carries −0.30 m/s along the tracks against −0.24 m/s observed. The two boundary conditions therefore bracket the shelf current.

![Simulated and observed drifter tracks of July 2026 under each configuration](../figures/drifter_tracks_forcing_2026_jul.png)

*Observed tracks of July 2026 and the tracks simulated over the same day under each configuration of the run.*

### 2.3 Temperature and current of the summer run

The temperature sensors of the drifters and the moored unit 12 confirm CMEMS within 0.6 to 0.7 °C, while the top layer of the summer run is 4.3 °C colder at the July units. The cooling arises only when the Riemann boundary and stretched σ layers are combined, since a prescribed level on the same layers and the Riemann boundary on z-σ layers both remain within 1 to 2 °C of CMEMS. Week by week it coincides with the loss of the southward surface flow over domain B and, from 23 July to 12 August, with a northward current of 0.13 to 0.21 m/s at the BLUE buoy against −0.04 to −0.13 m/s observed. In winter, with a mixed water column, the model, CMEMS and the radar agree within 0.05 m/s and the temperature within 0.2 °C. The renewal times of the summer release fall in the weeks in which the run is closest to the buoy.

![Weekly northward current of the 2026 renewal runs against CMEMS, the HF radar and the BLUE buoy](../figures/drift_weekly_2026.png)

*Northward current over the area covered by the radar, at the BLUE buoy and in the top layer over domain B, with the wind at the buoy, summer (left) and winter (right) 2026. The shading marks 21 July to 17 August.*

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

A daily cycle runs D−2 to D+2 on simit-server from the restart of the previous day, with CMEMS at the boundary and the open-data forecast of ECMWF IFS. The forecast page of the hindcast portal on EDITO is rebuilt and published after each cycle. Over the drifter windows of 2026 the IFS wind is 0.88 to 0.94 of the wind recorded at BLUE and Kordin, as is ERA5, while ICON-2I gives about half of the wind at Kordin.

## 3. Planned work

| Item | Content | Depends on |
|---|---|---|
| Renewal by inlet | Choice of the offline dispersion, a short winter run writing the FM diffusivity, repetition of the runs by inlet (Manoel Island, head of Msida Creek, French and Dockyard Creeks, Marsa) | Agreement on the dispersion and the regions |
| Summer surface flow and cooling | A summer run with the level prescribed at the boundary or on z-σ layers, to establish whether the flow of August at BLUE and the temperature are recovered | Time on simit-server, some 30 h |
| Geometry experiments | Breakwaters as modified in the planned projects, closure of the gap under the St Elmo bridge, the Msida pier, against renewal and the response of the basins | Geometry of the planned works |
| Waves under storm | SWAN source terms against the week of July 2025, then storm Harry (January 2026) with the harbour grid, and the effect of the waves on the exchange across the mouths | Breakwater cross-sections, output of the wave model of the group |
| Milgħuba events | Test of the sweep against the event of 13 June 2024 (public PORTO pressure and Portomaso level) and the earlier dated events | One-minute pressure and level on the event dates |
| Satellite comparison | Tracer with settling released at the heads and at the mouth over 15 to 28 December 2025, against the PlanetScope series | |
| Forecast | Evaluation of GFS beside IFS and ICON, and the form of integration into the portal of the group | Format agreed with the group |
| Oil spill support | Currents in the industrial area of the Grand Harbour for spill assessment | Scenarios of interest to the group |

## 4. Requirements

### From the group

1. Drifters. Model of the units, draft and depth of the temperature sensor, wave records along the tracks if the units measure waves, and the time of release on 20 May 2026.
2. Drifter releases inside the harbours, subject to the reply of the port authority.
3. BLUE buoy. Depth of the current sensor, and the cause of the isolated speeds of 1 to 2 m/s in the winter record of 2026.
4. Output of the operational wave model of the group at BLUE and at the mouths for July 2025 and storm Harry.
5. Type and crest level of the St Elmo and Ricasoli breakwaters, and the geometry of the planned modifications and of the Msida pier.
6. One-minute pressure and sea level on the dated milgħuba events of 2019, 2022 and 2023.
7. Turbidity or Secchi depth at Marsa, and the discharges at the head of the Grand Harbour, to test the feature seen in the satellite scenes there.
8. Confirmation of the names and extent of the regions by inlet, including Rinella Creek.

### Decisions

1. The horizontal dispersion of the offline tracers, either the diffusivity field of FM or a constant with the times scaled by the ratio of each harbour.
2. The open boundary by purpose, Riemann for the seiche band and a prescribed level or the CMEMS initial state for the circulation over days, or a single condition for all runs.
3. The fields and format of the forecast for the portal of the group.

### Computation

The summer test run and the renewal runs by inlet are estimated at 30 to 60 hours on 12 cores of simit-server, beside the daily forecast, and at some 400 GB of storage, within what is available.

## References

Liu, Y. and Weisberg, R. H. (2011). Evaluation of trajectory modeling in different dynamic regions using normalized cumulative Lagrangian separation. Journal of Geophysical Research 116, C09013.
