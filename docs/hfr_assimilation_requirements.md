# Requirements for the assimilation of CALYPSO HF radar currents into the Valletta model

The surface currents of the CALYPSO HF radar network are an observation independent of both the model and its boundary forcing, since the Mediterranean analysis-forecast product of CMEMS (MEDSEA_ANALYSISFORECAST_PHY_006_013) assimilates sea level anomaly and profiles of temperature and salinity and no velocity ([hfr_calypso_validation.md](hfr_calypso_validation.md), Section 5.8). Their assimilation into the three-dimensional Delft3D FM configuration of domain B was raised as a line of work in the meeting with Prof. Gauci of 16 December 2026, together with the question of how the CMEMS field is reconciled between cells with and without radar data. They rest on the validation of the radar against the runs and the drifters of 2026, from the experiments on the initial state and the open boundary, and from the assimilation of HF radar currents reported for other coastal systems. They concern the working configuration, namely the v03 mesh, 20 stretched σ layers, the Riemann boundary with the daily CMEMS current, and D-Flow FM 2026.01.

## 1. Precedents in the literature

HF radar currents have been assimilated into coastal models since the early 2000s, by methods that differ in what they require of the model.

| Study | Region and model | Method |
|---|---|---|
| Breivik and Sætra (2001), *J. Mar. Syst.* 28, 161–182 | Norwegian coast, operational coastal model | Optimal interpolation in real time |
| Oke et al. (2002), *J. Geophys. Res.* 107(C9), 3122 | Oregon shelf, primitive equation model | Optimal interpolation distributed in time |
| Paduan and Shulman (2004), *J. Geophys. Res.* 109, C07S09 | Monterey Bay, Princeton Ocean Model | Assimilation of surface currents |
| Barth et al. (2008), *J. Geophys. Res.* 113, C08033 | West Florida Shelf, nested model | Ensemble-based assimilation |
| Sperrevik et al. (2015), *Ocean Sci.* 11, 237–249 | Norwegian slope, ROMS | Four-dimensional variational (4D-Var), constraining energetic slope currents |
| Hernandez-Lasheras et al. (2021), *Ocean Sci.* 17, 1157–1175 | Ibiza Channel, operational system of the Balearic Islands | Ensemble-based assimilation in the operational cycle |

The methods divide into those that insert an analysis into the state at intervals (optimal interpolation and its ensemble variants), those that propagate an ensemble of runs (ensemble Kalman filter, Evensen 2003, *Ocean Dyn.* 53, 343–367), and those that require the adjoint of the model (4D-Var). The effect below the surface depends in every case on the covariance between the surface current and the current at depth, which none of the radar systems observes.

## 2. Observations

**Products.** The European HFR Node distributes hourly totals on a grid of about 3 km and hourly radials by station on a polar grid of 3.02 km in range and 5 degrees in bearing, from November 2022 ([hfr_calypso_validation.md](hfr_calypso_validation.md), Section 1). Totals are a least-squares combination of radials whose error grows where the beams intersect at narrow angles, measured by the geometric dilution of precision. Radials carry one component each but no error from the combination, and enter an assimilation through an observation operator that projects the model current on the bearing from the antenna at the cell. In the files of the node `DRVA` points towards the antenna despite its label, so the operator uses the bearing, as `hfr_skill.py` does (Section 3 of the same document).

**Availability.** The record of Ta' Sopu ends on 12 February 2026. In the windows of 2026 either Ta' Ċenċ or Ta' Barkat is absent, and Ta' Barkat holds no radials from 16 January to 5 February 2026 and fails the radial count test near BLUE afterwards ([harbour_renewal_2026.md](harbour_renewal_2026.md), Section 8). The coverage of the totals near the north-east coast depends on the overlap of two Maltese stations, so its extent changes from one window to the next. An assimilation cycle therefore requires that each station enter or drop out hour by hour without a change to the configuration, and that the skill be reported against the coverage actually available.

**Representativeness.** At 13.5 MHz the radar current is representative of the first metre of the column (Capodici et al., 2019, *Remote Sens. Environ.* 225, 65–76). The top layer of the model is 1 per cent of the column, some 1.3 m at the median depth of 132 m along the July 2026 tracks and less over the shelf near the coast. The model current is Eulerian, and the share of the Stokes drift contained in the radar current is to be fixed before the two are equated, given a surface Stokes drift of 0.02 to 0.05 m/s per component in the CMEMS wave product along the drifter tracks of May and July 2026 ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 5).

**Observation error.** Capodici et al. (2019) report rms differences of 10 to 14 cm/s between the radials of Ta' Barkat and drogued drifters, and 9.8 to 12.6 cm/s for the components of the totals. Against the drifters of July 2026 the radials of the same station give 5.9 cm/s over 23 hours, too short a sample for a general value. The totals carry standard deviations and the geometric dilution of precision, and the radials a spatial uncertainty by bin (`ESPC`, median 0.03 m/s over BLUE in December 2026, [forecast_skill_2026.md](forecast_skill_2026.md)), from which an error by cell can be formed. The model resolves 480 m near the coast and 1920 m offshore, so several faces fall within a radar cell and the operator averages the model over the cell rather than sampling one face. Neighbouring radar cells share radials, and their errors are correlated, which is commonly treated by thinning or by inflating the error.

## 3. Model state

**Variables and their location.** D-Flow FM advances the normal velocity on the flow links of each layer, from which the face velocities `mesh2d_ucx` and `mesh2d_ucy` of the map are reconstructed. An analysis inserted into the state is written in the restart files as link velocities. `seed_restart_cmems.py` already writes a three-dimensional current and the level into the partitioned restart files of a seed run, and its `--check` option tests the sign convention of the links against a run in motion, so the mechanism by which an analysis enters a restart exists and has been tested.

**Persistence of an inserted state.** The CMEMS state written into the restart at 3 July 2026 is lost within a day under the Riemann boundary, the skill at the July drifters falling to 0.34 against 0.47 with the prescribed level ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 6). An analysis inserted at intervals under the Riemann boundary is expected to decay on the same scale. This sets an upper bound of about one day on the interval of the cycle, and the inertial period of 20.4 h at this latitude, at which the model and the radar run out of phase over the first four days of a cold start ([hfr_calypso_validation.md](hfr_calypso_validation.md), Section 5.3), suggests an interval of a few hours. A correction of velocity alone, without the matching level and density, also excites inertia-gravity waves, so the increment is either balanced or introduced gradually over some hours.

**Vertical reach of a surface correction.** The radar observes the first metre. In the hourly CMEMS current at the boundary of domain B the regression of the current at depth on the current at 1 m carries 0.1 to 0.2 of a surface anomaly below 15 m in July 2026 and 0.6 to 0.9 down to 30 m from October to December ([hfr_calypso_validation.md](hfr_calypso_validation.md), Section 5.8). A covariance of this kind confines the correction to the mixed layer, about 10 m in summer and 30 to 40 m in autumn, and leaves untouched the southward deficit of July 2026 at 10 to 30 m. Whatever covariance is adopted, from CMEMS, from model runs or from an ensemble, describes a model and not the sea, and is a working assumption to be stated as such.

**Density structure of the background.** The summer run loses 40 to 70 per cent of its stratification under the Riemann boundary and stretched σ layers, and carries a depth-mean current 1.5 to 3 times that of CMEMS ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 6). A covariance taken from such a background would project the surface correction over a column that is too mixed. The prescribed level with the momentum filter and the anti-creep correction keeps 84 to 87 per cent of the stratification, while the seiche band requires the Riemann boundary. The choice of the background configuration precedes the assimilation, in summer in particular.

**Consistency with the open boundary.** Increments near the open boundary conflict with the CMEMS level and current prescribed there, which carry no radar information. Increments are therefore to be tapered to zero over a band inside the boundary, of the order of the localisation length. Within the domain the cells without radar receive increments from neighbouring observations through the covariance and its localisation, so that the CMEMS field is not reconciled cell by cell but through the length over which the covariance is allowed to act. That length answers the question raised on 16 December and is a parameter of the method to be set and tested.

## 4. Methods available to the configuration

| Method | Requirement on the model | Status in the configuration | Cost relative to one run |
|---|---|---|---|
| Nudging of velocity towards a radar field | Relaxation term on the momentum equation | The nudging file of the runs acts on temperature and salinity (`nudge_salinity_temperature`), and velocity nudging is to be confirmed in the manual of FM 2026.01 | About 1 |
| Optimal interpolation, static or ensemble covariance, through restarts | Stop, analyse and restart at each cycle, with a library of states for the covariance | Restart writing and its convention tested (`seed_restart_cmems.py`), and the summer and winter renewal runs offer a library of states | About 1, plus the overhead of restarting every few hours |
| Ensemble Kalman filter | An ensemble of 20 to 50 runs perturbed in wind and boundary forcing | OpenDA, the open-source toolbox for data assimilation to which Deltares contributes, couples to D-Flow FM through its input and restart files, and its compatibility with FM 2026.01 is to be verified | 20 to 50 |
| 4D-Var | Adjoint of the model | No adjoint of D-Flow FM exists | Not applicable |

A week of the three-dimensional run costs some 5.3 h on 12 cores, so an ensemble of 30 members costs some 160 core-days per week of analysis, against about one for optimal interpolation. Optimal interpolation through restarts uses tools already in place and is the first step that the configuration admits. The ensemble filter adds the covariance that follows the flow, at a cost that depends on the computing resources available.

## 5. Validation of an assimilating run

An assimilating run is judged against observations that it does not assimilate, among them the drifters of July 2026 (units 9 and 11, 6 to 8 July, Liu-Weisberg skill 0.31 to 0.47 in the runs without assimilation and 0.56 for CMEMS) and the moored unit 12. A radar station can be withheld, Ta' Barkat in particular, whose radials agree with the drifters at R 0.93 in July 2026. The current meter of BLUE is at the surface, but its amplitude is about a third of that of the radial of Ta' Barkat over the buoy in December 2026, with the same mean ([forecast_skill_2026.md](forecast_skill_2026.md)), and its response is to be confirmed with the group before it serves as a reference. The metrics already in use (complex correlation, ratio of standard deviations, rms vector difference, the regression statistics of Capodici et al. 2019 and the Liu-Weisberg skill) apply unchanged. The comparison over the first four days of a cold start is excluded, as in the runs without assimilation.

The radar grid of 3 km holds no cell inside the harbours. An assimilation acts on the flow at the approach to the harbours, where the summer run departs from BLUE from 23 July to 12 August 2026 ([harbour_renewal_2026.md](harbour_renewal_2026.md), Section 8), and reaches the circulation and renewal inside the basins only through the exchange at the mouths. The effect on the renewal times is a quantity to be measured, by repeating a tracer release with and without assimilation.

## 6. Summary of requirements

| Requirement | Present state |
|---|---|
| Hourly radials and totals by station, with quality control and the bearing convention | Download and QC in place (`download_hfr_calypso.py`, `hfr_skill.py`), near-real-time latency of the node to be measured |
| Observation operator projecting the model on the bearing, averaged over the radar cell | Projection in place for validation, averaging over the cell to be added |
| Observation error by cell and treatment of correlated errors | Values from Capodici et al. (2019) and the 2026 collocation, error by cell to be formed |
| Share of the Stokes drift in the radar current | Open |
| Writing an analysis into the restart files | In place and tested (`seed_restart_cmems.py`) |
| Cycle interval shorter than the decay of an inserted state, about one day, and than the inertial period | To be set, a few hours suggested |
| Covariance between surface and depth, with localisation and taper at the boundary | CMEMS regression available (Section 5.8 of the validation), localisation length to be set |
| Background with a realistic stratification in summer | Open, tied to the choice between the Riemann and prescribed-level configurations |
| Velocity nudging in FM 2026.01, or OpenDA coupling to FM 2026.01 | To be verified |
| Independent observations for validation | Drifters of July 2026, unit 12, a withheld station; BLUE subject to confirmation |
| Computing resources for cycling or an ensemble | The cycle of restarts every few hours runs on the server used for the forecast, and an ensemble requires some 30 times the present cost |
