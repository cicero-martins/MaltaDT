# Requirements for the assimilation of CALYPSO HF radar currents into the Valletta model

The surface currents of the CALYPSO HF radar network are an observation independent of both the model and its boundary forcing, since the Mediterranean analysis-forecast product of CMEMS (MEDSEA_ANALYSISFORECAST_PHY_006_013) assimilates sea level anomaly and profiles of temperature and salinity and no velocity ([hfr_calypso_validation.md](hfr_calypso_validation.md), Section 5.8). Their assimilation into the three-dimensional Delft3D FM configuration of domain B was raised as a line of work in the meeting with Prof. Gauci of 16 December 2026, together with the question of how the CMEMS field is reconciled between cells with and without radar data. They rest on the validation of the radar against the runs and the drifters of 2026, from the experiments on the initial state and the open boundary, and from the assimilation of HF radar currents reported for other coastal systems. They concern the working configuration, namely the v03 mesh, 20 stretched σ layers, the Riemann boundary with the daily CMEMS current, and D-Flow FM 2026.01.

## 1. Precedents in the literature

HF radar currents have been assimilated into coastal models since the early 2000s, by methods that differ in what they require of the model.

| Study | Region and model | Method | Point bearing on the present configuration |
|---|---|---|---|
| Breivik and Sætra (2001), *J. Mar. Syst.* 28, 161–182 | Norwegian coast, operational coastal model | Optimal interpolation with spatial covariances taken from the ocean model rather than from analytical functions, in real time | Analyses and six-hour forecasts available some 45 minutes after the radar measurement |
| Oke et al. (2002), *J. Geophys. Res.* 107, doi:10.1029/2000JC000511 | Oregon shelf, primitive equation model | Sequential optimal interpolation of low-pass filtered radar currents | Filtering in time before assimilation, as for a subinertial target |
| Paduan and Shulman (2004), *J. Geophys. Res.* 109, doi:10.1029/2003JC001949 | Monterey Bay, regional circulation model | Several assimilation schemes compared against moorings | Correction of the wind forcing by the radar proposed, given the link between upwelling-favourable wind and surface current |
| Barth et al. (2008), *J. Geophys. Res.* 113, C08033 | West Florida Shelf, ROMS nested in HYCOM, without tides | Radial currents with an ensemble-based error covariance, a filter for surface gravity waves and wind stress in the state vector | Currents at depth as well as at the surface reported improved |
| Sperrevik et al. (2015), *Ocean Sci.* 11, 237–249 | Slope off Vesterålen, northern Norway, ROMS | Four-dimensional variational (4D-Var) of radar currents and CTD profiles | Best results with background correlation scales of 10 km or less and a window of about one day, and radar with a few profiles better than either alone |
| Hernandez-Lasheras et al. (2021), *Ocean Sci.* 17, 1157–1175 | Ibiza Channel, operational model of the western Mediterranean (WMOP) | Ensemble optimal interpolation with covariances from a stationary ensemble of model states, totals or radials added to sea level, temperature and Argo profiles | Restart directly from the analysis compared with an intermediate step of strong nudging, the mean separation from 13 drifters after 48 h reduced by 53 per cent with the totals and direct restart |

The methods divide into those that insert an analysis into the state at intervals (optimal interpolation and its ensemble variants), those that propagate an ensemble of runs (ensemble Kalman filter, Evensen 2003, *Ocean Dyn.* 53, 343–367), and those that require the adjoint of the model (4D-Var). The effect below the surface depends in every case on the covariance between the surface current and the current at depth, which none of the radar systems observes.

## 2. Observations

**Products.** The European HFR Node distributes hourly totals on a grid of about 3 km and hourly radials by station on a polar grid of 3.02 km in range and 5 degrees in bearing, from November 2022 ([hfr_calypso_validation.md](hfr_calypso_validation.md), Section 1). Totals are a least-squares combination of radials whose error grows where the beams intersect at narrow angles, measured by the geometric dilution of precision. Radials carry one component each but no error from the combination, and enter an assimilation through an observation operator that projects the model current on the bearing from the antenna at the cell. In the files of the node `DRVA` points towards the antenna despite its label, so the operator uses the bearing, as `hfr_skill.py` does (Section 3 of the same document).

**Availability.** The record of Ta' Sopu ends on 12 February 2026. In the windows of 2026 either Ta' Ċenċ or Ta' Barkat is absent, and Ta' Barkat holds no radials from 16 January to 5 February 2026 and fails the radial count test near BLUE afterwards ([harbour_renewal_2026.md](harbour_renewal_2026.md), Section 8). The coverage of the totals near the north-east coast depends on the overlap of two Maltese stations, so its extent changes from one window to the next. An assimilation cycle therefore requires that each station enter or drop out hour by hour without a change to the configuration, and that the skill be reported against the coverage actually available.

**Representativeness.** At 13.5 MHz the radar current is representative of the first metre of the column (Capodici et al., 2019, *Remote Sens. Environ.* 225, 65–76). The top layer of the model is 1 per cent of the column, some 1.3 m at the median depth of 132 m along the July 2026 tracks and less over the shelf near the coast. The model current is Eulerian, and the share of the Stokes drift contained in the radar current is to be fixed before the two are equated, given a surface Stokes drift of 0.02 to 0.05 m/s per component in the CMEMS wave product along the drifter tracks of May and July 2026 ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 5).

**Observation error.** Capodici et al. (2019) report rms differences of 10 to 14 cm/s between the radials of Ta' Barkat and drogued drifters, and 9.8 to 12.6 cm/s for the components of the totals. Against the drifters of July 2026 the radials of the same station give 5.9 cm/s over 23 hours, too short a sample for a general value. The totals carry standard deviations and the geometric dilution of precision, and the radials a spatial uncertainty by bin (`ESPC`, median 0.03 m/s over BLUE in December 2026, [forecast_skill_2026.md](forecast_skill_2026.md)), from which an error by cell can be formed. The model resolves 480 m near the coast and 1920 m offshore, so several faces fall within a radar cell and the operator averages the model over the cell rather than sampling one face. Neighbouring radar cells share radials, and their errors are correlated, which is commonly treated by thinning or by inflating the error.

## 3. Model state

**Variables and their location.** D-Flow FM advances the normal velocity on the flow links of each layer, from which the face velocities `mesh2d_ucx` and `mesh2d_ucy` of the map are reconstructed. An analysis inserted into the state is written in the restart files as link velocities. `seed_restart_cmems.py` already writes a three-dimensional current and the level into the partitioned restart files of a seed run, and its `--check` option tests the sign convention of the links against a run in motion, so the mechanism by which an analysis enters a restart exists and has been tested.

**Persistence of an inserted state.** The CMEMS state written into the restart at 3 July 2026 is lost within a day under the Riemann boundary, the skill at the July drifters falling to 0.34 against 0.47 with the prescribed level ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 6). An analysis of the radar currents written into the velocity alone decays faster, half of it within some 2.5 hours (Section 6.3). The decay of a whole state sets an upper bound of about one day on the interval of the cycle, and the inertial period of 20.4 h at this latitude, at which the model and the radar run out of phase over the first four days of a cold start ([hfr_calypso_validation.md](hfr_calypso_validation.md), Section 5.3), suggests an interval of a few hours. A correction of velocity alone, without the matching level and density, also excites inertia-gravity waves, so the increment is either balanced or introduced gradually over some hours.

**Vertical reach of a surface correction.** The radar observes the first metre. In the hourly CMEMS current at the boundary of domain B the regression of the current at depth on the current at 1 m carries 0.1 to 0.2 of a surface anomaly below 15 m in July 2026 and 0.6 to 0.9 down to 30 m from October to December ([hfr_calypso_validation.md](hfr_calypso_validation.md), Section 5.8). A covariance of this kind confines the correction to the mixed layer, about 10 m in summer and 30 to 40 m in autumn, and leaves untouched the southward deficit of July 2026 at 10 to 30 m. Whatever covariance is adopted, from CMEMS, from model runs or from an ensemble, describes a model and not the sea, and is a working assumption to be stated as such.

**Density structure of the background.** The summer run loses 40 to 70 per cent of its stratification under the Riemann boundary and stretched σ layers, and carries a depth-mean current 1.5 to 3 times that of CMEMS ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 6). A covariance taken from such a background would project the surface correction over a column that is too mixed. The prescribed level with the momentum filter and the anti-creep correction keeps 84 to 87 per cent of the stratification, while the seiche band requires the Riemann boundary. The choice of the background configuration precedes the assimilation, in summer in particular.

**Consistency with the open boundary.** Increments near the open boundary conflict with the CMEMS level and current prescribed there, which carry no radar information. Increments are therefore to be tapered to zero over a band inside the boundary, of the order of the localisation length. Within the domain the cells without radar receive increments from neighbouring observations through the covariance and its localisation, so that the CMEMS field is not reconciled cell by cell but through the length over which the covariance is allowed to act. That length answers the question raised on 16 December and is a parameter of the method to be set and tested.

## 4. Methods available to the configuration

| Method | Requirement on the model | Status in the configuration | Cost relative to one run |
|---|---|---|---|
| Nudging of velocity towards a radar field | Relaxation term on the momentum equation | The nudging file of the runs acts on temperature and salinity (`nudge_salinity_temperature`), and velocity nudging is to be confirmed in the manual of FM 2026.01 | About 1 |
| Optimal interpolation, static or ensemble covariance, through restarts | Stop, analyse and restart at each cycle, with a library of states for the covariance | Restart writing and its convention tested (`seed_restart_cmems.py`), and the summer and winter renewal runs offer a library of states | About 1, plus the overhead of restarting every few hours |
| Ensemble Kalman filter | An ensemble of 20 to 50 runs perturbed in wind and boundary forcing | OpenDA, the open-source toolbox for data assimilation, couples to D-Flow FM as a black box through its input files and `_rst.nc` restart files, with partitioned models supported from version 3.1, and its compatibility with FM 2026.01 is to be verified | 20 to 50, or about 1 with a stored gain in the steady-state Kalman filter of OpenDA |
| 4D-Var | Adjoint of the model | No adjoint of D-Flow FM exists | Not applicable |

A week of the three-dimensional run costs some 5.3 h on 12 cores, so an ensemble of 30 members costs some 160 core-days per week of analysis, against about one for optimal interpolation. Optimal interpolation through restarts uses tools already in place and is the first step that the configuration admits. The ensemble filter adds the covariance that follows the flow, at a cost that depends on the computing resources available.

## 5. Validation of an assimilating run

An assimilating run is judged against observations that it does not assimilate, among them the drifters of July 2026 (units 9 and 11, 6 to 8 July, Liu-Weisberg skill 0.31 to 0.47 in the runs without assimilation and 0.56 for CMEMS) and the moored unit 12. A radar station can be withheld, Ta' Barkat in particular, whose radials agree with the drifters at R 0.93 in July 2026. The current meter of BLUE is at the surface, but its amplitude is about a third of that of the radial of Ta' Barkat over the buoy in December 2026, with the same mean ([forecast_skill_2026.md](forecast_skill_2026.md)), and its response is to be confirmed with the group before it serves as a reference. The metrics already in use (complex correlation, ratio of standard deviations, rms vector difference, the regression statistics of Capodici et al. 2019 and the Liu-Weisberg skill) apply unchanged. The comparison over the first four days of a cold start is excluded, as in the runs without assimilation.

The radar grid of 3 km holds no cell inside the harbours. An assimilation acts on the flow at the approach to the harbours, where the summer run departs from BLUE from 23 July to 12 August 2026 ([harbour_renewal_2026.md](harbour_renewal_2026.md), Section 8), and reaches the circulation and renewal inside the basins only through the exchange at the mouths. The effect on the renewal times is a quantity to be measured, by repeating a tracer release with and without assimilation.

## 6. Analysis of map states, 6 to 9 July 2026

The analysis step was tested in two stages over 6 to 9 July 2026, the window of the drifter deployment of July (`scripts/oi_radar_analysis.py`). In the first, each hourly map state of two runs is analysed on its own and no increment is carried into the run, which measures what the radar adds to the state at the hour of the observation (Sections 6.1 and 6.2, figure by `scripts/plot_oi_radar_test.py`). In the second, one analysis is written into the restart files and the run is continued for a day beside a control, which measures how long the addition persists (Section 6.3, `scripts/oi_persistence.py`, figure by `scripts/plot_oi_persistence.py`).

### 6.1 Analysis of single hours

The covariance is that of ensemble optimal interpolation, taken from a stationary library of 329 states of the summer renewal run (`v03_3d20s_0615_0915_uv_thd_ren2_2026`) at intervals of 6 hours from 25 June to 15 September 2026. The anomalies of the eastward and northward current at each of the 26 767 faces and 20 layers about the mean of the library are the ensemble. The totals of quality flag 1 enter as two components compared with the mean top-layer current of the faces inside their cell, and the radials of Ta' Barkat and Għar Lapsi passing the tests of Section 2 as the projection of the mean top-layer current within 1.5 km of the bin on the azimuth away from the antenna. The errors are set at 0.08 m/s for a component of a total and 0.06 m/s for a radial, the covariances are localised by the function of Gaspari and Cohn (1999, *Q. J. R. Meteorol. Soc.* 125, 723–757) with a half-width of 15 km, and the increment is tapered to zero over the 10 km inside the open boundary. The hour holds a median of 860 observations, 468 components of totals and 392 radials. The drifters of units 9 and 11 are not assimilated and serve as the check, over the 110 hours on which their velocity is defined.

| Background | Rms departure from the radar, before and after (m/s) | Drifters, mean v, before and after (m/s) | Complex correlation, before and after | Rms vector difference, before and after (m/s) | Correlation of v, before and after |
|---|---|---|---|---|---|
| Short run from 3 July (`v03_3d20s_0703_0709_uv_thd_2026`) | 0.20, 0.11 | −0.06, −0.12 | 0.29, 0.48 | 0.28, 0.22 | 0.05, 0.53 |
| Summer run from 15 June (`v03_3d20s_0615_0915_uv_thd_ren2_2026`) | 0.23, 0.11 | −0.19, −0.13 | 0.05, 0.38 | 0.26, 0.23 | 0.00, 0.53 |

*Medians over the 73 hours of the departure of the top layer from the radar observations, and statistics of the top layer at the hourly positions of the drifters over 110 hours, against a mean northward drift of −0.24 m/s.*

| Half-width of the localisation (km) | Rms departure from the radar after the analysis (m/s) | Complex correlation at the drifters | Rms vector difference (m/s) | Correlation of v | Mean v (m/s) |
|---|---|---|---|---|---|
| 7.5 | 0.110 | 0.50 | 0.221 | 0.44 | −0.11 |
| 15 | 0.113 | 0.48 | 0.224 | 0.53 | −0.12 |
| 30 | 0.120 | 0.53 | 0.205 | 0.64 | −0.14 |

*Short run from 3 July as background.*

![Increment of the top layer, increment by layer and fit to the drifters of the analysis of the radar currents, 6 to 9 July 2026](../figures/oi_radar_test_jul26.png)

*(a) Increment of the top-layer current on 6 July 2026 at 12:00 over the short run, with the totals and radials assimilated at that hour and the drifter tracks of 6 to 8 July. (b) Rms increment over the domain by layer, median of the 73 hours, with the layer centres placed at the depth they take in a column of 132 m. (c, d) Northward velocity at the hourly positions of the drifters, recorded, in the background and in the analysis. (e) Complex correlation and rms vector difference at the drifters over 110 hours.*

The analysis brings the departure from the radar down to 0.11 m/s from 0.20 to 0.23 m/s, close to the errors assigned to the observations, and at the drifters, which it does not use, raises the correlation of the northward component from nothing to 0.53 over both backgrounds. The rms vector difference falls by a tenth to a fifth. The oscillation of the drifters near the inertial period, which the short run carries out of phase in its first days (Section 3), comes into phase in the analysis (Figure c). The analysis carries half of the mean southward drift, −0.12 to −0.13 m/s against −0.24 m/s, from either background, so that over the summer run the mean moves away from the drifters while the fluctuations move towards them. Over these hours the radials of Ta' Barkat agree with the drifters at R 0.93 with a slope of 0.87 ([hfr_calypso_validation.md](hfr_calypso_validation.md), Section 5.2), and the part of the mean lost between the radar and the analysis, whether in the averaging over the cell, in the weight given to the background or in the covariance, is not separated by this test. The localisation changes the result little between 7.5 and 30 km, the larger half-width giving the closer fit to the drifters and the looser fit to the radar. From one hour to the next the analysis at the drifters jumps by up to 0.2 m/s where the coverage changes, which an analysis cycled through the run would smooth.

The increment is confined to the upper layers. On the faces deeper than 80 m with a top-layer increment above 0.05 m/s, the increment of each layer projected on that of the top layer falls to half at the layer centred near 5 m in a column of 132 m, to a fifth at 10 m and to a tenth at 20 to 30 m, and vanishes below some 50 m. The covariance of the summer run carries it slightly deeper, a third at 10 m and an eighth at 30 m. This is the reach found in the regression of the CMEMS current for the same month (Section 3), and the southward deficit of July 2026 at 10 to 30 m lies below it. The largest increments, above 0.4 m/s, fall west of Malta and Gozo, where the model carries a southward jet stronger than that of CMEMS ([hfr_calypso_validation.md](hfr_calypso_validation.md), Section 5.6).

The library holds the July states of the summer run, so for that background the covariance is drawn partly from the states analysed. The analysis step, the operator and the localisation work on the state of the configuration.

### 6.2 Observation errors and background check

With the errors of 0.08 and 0.06 m/s the top-layer increment reaches 1 to 3 m/s in single hours west of Malta and Gozo, on the slope between 14.13 and 14.28 E, and the analysed current reaches 2.8 m/s there. Raising the errors and rejecting the observations whose departure from the background exceeds k times the standard deviation expected from the background and observation errors, sqrt(HPHᵀ + R), were tested on the short run as background.

| Errors of a total component and a radial (m/s) | Background check | Observations rejected per hour | Rms departure from the radar of the observations retained, before and after (m/s) | Largest top-layer increment over the 73 hours (m/s) | Complex correlation at the drifters | Rms vector difference (m/s) | Correlation of v | Mean v (m/s) |
|---|---|---|---|---|---|---|---|---|
| 0.08, 0.06 | none | 0 | 0.208, 0.115 | 2.90 | 0.48 | 0.224 | 0.53 | −0.12 |
| 0.08, 0.06 | k = 3 | 109 | 0.156, 0.077 | 0.81 | 0.52 | 0.217 | 0.52 | −0.11 |
| 0.15, 0.12 | none | 0 | 0.208, 0.129 | 2.34 | 0.49 | 0.217 | 0.50 | −0.12 |
| 0.25, 0.20 | none | 0 | 0.208, 0.143 | 1.70 | 0.49 | 0.214 | 0.47 | −0.12 |
| 0.15, 0.12 | k = 2 | 94 | 0.155, 0.092 | 0.71 | 0.52 | 0.214 | 0.49 | −0.12 |
| 0.15, 0.12 | k = 3 | 26 | 0.185, 0.112 | 0.80 | 0.51 | 0.214 | 0.50 | −0.12 |

*Short run from 3 July as background, localisation of 15 km, medians over the 73 hours of 6 to 9 July 2026 for the rejections and departures, statistics at the hourly drifter positions over 110 hours. Before the analysis the drifters give a complex correlation of 0.29, a rms vector difference of 0.281 m/s, a correlation of v of 0.05 and a mean v of −0.06 m/s, against −0.24 m/s recorded.*

Larger errors lower the extreme increments by less than half, whereas the background check bounds them at 0.7 to 0.8 m/s whatever the errors, and none of the variants changes the fit at the drifters by more than 0.04 in correlation or 0.01 m/s in rms vector difference. This suggests that the extremes come from a few observations far from the background, on the slope where the model carries spurious top-layer currents above 1 m/s ([hindcast_v03_first_week.md](hindcast_v03_first_week.md)), and not from the weight given to the radar as a whole. Errors of 0.15 m/s for a total component and 0.12 m/s for a radial with k = 3 reject some 3 per cent of the observations and are the configuration carried into the run.

### 6.3 Persistence of an analysis written into the restart

The short run was repeated from 3 July with restart files written daily (`v03_3d20s_0703_0709_uv_thd_rst_2026`), and its state of 6 July 2026 00:00 was analysed with the configuration of Section 6.2. Of 739 observations 22 are rejected, and over the 717 retained the rms departure falls from 0.154 to 0.099 m/s, with a rms top-layer increment of 0.114 m/s. The increment is written into the restart files at the element velocities of the nearest face, the velocity of each link taken as the mean of the two adjacent faces projected on the link normal, while the water level, temperature, salinity and turbulence are left as they are. A control run from the unchanged restart and a run from the analysed one (`v03_3d20s_0703_0709_uv_thd_ctl_2026` and `_oi_2026`) cover 6 July 00:00 to 7 July 00:00 in some 13 minutes each on 12 cores. The difference between the two top layers is projected each hour on the increment, a projection of 1 meaning that the increment is intact and 0 that nothing of its pattern remains, and both runs are compared with all the radar observations of the hour, rejected ones included.

| Hours after the analysis | 0 | 1 | 2 | 3 | 4 | 6 | 9 | 12 | 15 | 18 | 24 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Projection on the increment | 0.98 | 0.72 | 0.58 | 0.41 | 0.25 | 0.10 | 0.10 | 0.09 | −0.07 | −0.09 | 0.01 |
| Rms difference of the top layers (m/s) | 0.112 | 0.091 | 0.083 | 0.076 | 0.078 | 0.067 | 0.100 | 0.089 | 0.076 | 0.068 | 0.064 |
| Rms departure from the radar, control (m/s) | 0.186 | 0.201 | 0.193 | 0.192 | 0.194 | 0.190 | 0.226 | 0.251 | 0.210 | 0.184 | 0.169 |
| Rms departure from the radar, analysed (m/s) | 0.139 | 0.167 | 0.169 | 0.176 | 0.177 | 0.180 | 0.220 | 0.243 | 0.210 | 0.190 | 0.159 |

*Run from the analysed restart against the control, 6 July 2026 00:00 to 7 July 00:00, with 739 to 945 radar observations an hour.*

![Projection of the difference between the analysed and control runs on the increment, departure of both runs from the radar and northward velocity at the drifters, 6 to 7 July 2026](../figures/oi_radar_persistence_jul26.png)

*(a) Projection of the top-layer difference between the run from the analysed restart and the control on the increment of 6 July 2026 00:00, and rms of that difference, with the half and whole inertial period of 20.4 h. (b) Rms departure of both runs from all the radar observations of the hour. (c) Northward velocity at the hourly positions of units 9 and 11, recorded and in both runs.*

Half of the increment is lost within some 2.5 hours and nine tenths within 6 hours, and the departure from the radar returns within 0.01 m/s of that of the control over the same 6 hours. The difference between the runs does not vanish with the increment. It stays at 0.06 to 0.08 m/s, rises to 0.107 m/s near half the inertial period while its projection stays near 0.1, and between 14 and 19 hours points slightly against the increment, which is consistent with an inertial oscillation set off by the insertion, together with the departure from the radar exceeding that of the control by up to 0.006 m/s over those hours. The drifter positions begin at 09:00, once the increment has decayed, and over their 31 hours the control fits slightly better, complex correlation 0.33 against 0.23 and rms vector difference 0.208 against 0.210 m/s, with a mean northward velocity of −0.07 and −0.06 m/s against −0.20 m/s recorded.

The insertion alters the velocity of the upper 10 m and leaves the level and the density field unchanged, so the increment is not in balance with the pressure gradient and the run sheds it as inertial and gravity motion within a few hours. An analysis written once into the restart files does not persist in this configuration. A cycle would require an interval of 1 to 3 hours, or an insertion spread over the interval in the manner of incremental analysis updates (Bloom, Takacs, da Silva and Ledvina 1996, *Mon. Wea. Rev.* 124, 1256–1271), which damps the response to the insertion, or an increment of the level and density consistent with that of the velocity. Hernandez-Lasheras et al. (2021, Section 1) compare the direct restart with an initialisation by strong nudging, in which the velocities are not nudged. None of these reaches the southward deficit at 10 to 30 m, which lies below the reach of the increment (Section 6.1).

## 7. Summary of requirements

| Requirement | Present state |
|---|---|
| Hourly radials and totals by station, with quality control and the bearing convention | Download and QC in place (`download_hfr_calypso.py`, `hfr_skill.py`), near-real-time latency of the node to be measured |
| Observation operator projecting the model on the bearing, averaged over the radar cell | In place (`oi_radar_analysis.py`, Section 6) |
| Observation error by cell and treatment of correlated errors | Values from Capodici et al. (2019) and the 2026 collocation, 0.15 and 0.12 m/s with a background check in the test (Section 6.2), error by cell to be formed |
| Share of the Stokes drift in the radar current | Open |
| Writing an analysis into the restart files | In place and tested (`seed_restart_cmems.py`, `oi_radar_analysis.py restart`, Section 6.3) |
| Cycle interval shorter than the decay of an inserted increment and than the inertial period | Half of a velocity increment lost within some 2.5 hours and nine tenths within 6 hours (Section 6.3), so 1 to 3 hours, or an insertion spread over the interval |
| Covariance between surface and depth, with localisation and taper at the boundary | Library of states of the summer run, localisation of 7.5 to 30 km and taper tested offline (Section 6) |
| Background with a realistic stratification in summer | Open, tied to the choice between the Riemann and prescribed-level configurations |
| Velocity nudging in FM 2026.01, or OpenDA coupling to FM 2026.01 | To be verified |
| Independent observations for validation | Drifters of July 2026, unit 12, a withheld station; BLUE subject to confirmation |
| Computing resources for cycling or an ensemble | The cycle of restarts every few hours runs on the server used for the forecast, and an ensemble requires some 30 times the present cost |
