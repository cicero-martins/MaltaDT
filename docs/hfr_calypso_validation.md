# Surface currents of the CALYPSO HF radar against the hindcast runs and the 2026 drifters

Scripts `scripts/download_hfr_calypso.py`, `scripts/hfr_skill.py` and `scripts/hfr_drifter_collocation.py`. Metrics in `data/processed/hfr_skill.csv`, `data/processed/hfr_drifter_metrics.csv` and, hour by hour along the tracks, `data/processed/hfr_drifter_collocation.csv`. Figures `figures/hfr_skill_*.png` and `figures/hfr_drifter_*.png`.

## 1. Network and access

CALYPSO is the network of high-frequency (HF) radars installed across the Malta Channel under the CALYPSO, CALYPSO FollowOn and CALYPSO South projects of the Italia-Malta programme. It is managed by the University of Malta (A. Gauci), the University of Palermo (G. Ciraolo and F. Capodici), CNR-IAS and ARPA Sicilia.

The network was validated by Capodici et al. (2019), *Validation of HF radar sea surface currents in the Malta-Sicily Channel*, Remote Sensing of Environment 225, 65–76 (copy in `reference/`), on the configuration of 2012 and 2013, which comprised three CODAR SeaSonde direction-finding radars, at Ta' Barkat (BARK) and Ta' Sopu (SOPU) on the Maltese Islands and at Pozzallo (POZZ) in Sicily. The settings stated there are listed below.

- Central frequency 13.5 MHz, bandwidth 90 kHz, angular resolution 5 degrees, hourly radials.
- The current measured is representative of the first metre of the water column at that frequency.
- Totals are combined by least squares on a grid of 3 by 3 km, within a search radius of 6 km, from beams intersecting at 30 to 150 degrees.

The comparison is therefore made with the top layer of the model, 1 per cent of the column, some 1.3 m thick at the median depth of 132 m along the July tracks ([drifters_2026_dataset.md](drifters_2026_dataset.md)).

The European HFR Node distributes the data through its ERDDAP server, `erddap.hfrnode.eu`, to which the EMODnet Physics server redirects. The data are released under a Creative Commons Attribution 4.0 licence with a prescribed acknowledgement. Two products are used.

- **Totals** (`EUHFR_NRTcurrent_HFR-CALYPSO-Total_v3`). Hourly eastward and northward components from November 2022 on a regular grid of 0.0334 by 0.0270 degrees (about 3 km) over 13.69 to 15.37 E and 35.74 to 36.88 N, with standard deviations, the geometric dilution of precision and quality flags.
- **Radials** (`EUHFR_NRTcurrent_HFR-CALYPSO-<site>_v3`). The velocity along the line of sight of each station, on a polar grid of 3.02 km in range and 5 degrees in bearing. Four stations stand on the Maltese Islands, listed below. The Sicilian stations (LICA, MRAG, POZZ) see domain B only at long range and are not used.
  - Ta' Barkat (BARK), 14.5561 E, 35.8825 N, some 2 km east of the mouth of the Grand Harbour.
  - Ta' Ċenċ (CENC), on Gozo.
  - Għar Lapsi (LAPS), on the south-west coast of Malta.
  - Ta' Sopu (SOPU), on Gozo.

## 2. Availability over the windows of the runs

The three windows are those of the runs in the working configuration (20 stretched sigma layers, daily CMEMS current at the boundary, thin dams at the breakwaters), extended by one day on either side.

| Window | Run | Hours | BARK | CENC | LAPS | SOPU | Totals, median cells per hour |
|---|---|---|---|---|---|---|---|
| 16 to 23 May 2026 | `v03_3d20s_0517_0522_uv_thd_2026` | 192 | 2 | 190 | 192 | record ends 12 Feb 2026 | 748 |
| 2 to 10 July 2026 | `v03_3d20s_0703_0709_uv_thd_2026` | 216 | 216 | 2 | 214 | record ends 12 Feb 2026 | 1042 |
| 21 July to 2 August 2025 | `v03_3d20s_0722_0801_uv_thd` | 312 | 312 | 311 | 197 | 308 | 1164 |

The record of Ta' Sopu ends on 12 February 2026, and in 2026 either Ta' Ċenċ or Ta' Barkat is absent from each window. The totals of 2026 therefore lack the overlap of two Maltese stations on which the coverage along the north and north-east coasts depends. Capodici et al. (2019) found the totals most reliable where the contributing stations are balanced and the drifter separations largest where the geometry is suboptimal. In May no total falls within some 15 km of the north-east coast, and in July none falls south of 36.03 N there (Figures 2 and 7). In 2025 the four stations operate together and the totals reach within one or two cells of the coast from Gozo to the south-east of Malta (Figure 5).

## 3. Quality control and the convention of the radials

**Flags.** Totals enter with the overall quality flag of the node equal to 1 (good), which keeps 94 per cent of the values in July 2026. For the radials, the overall flag is 4 (bad data) at every cell of every station in every window. The flag is set by the average radial bearing test (`AVRB_QC`) alone, while the over-water, velocity threshold, median filter, radial count and position tests pass at nearly every cell. The average radial bearing test checks the station as a whole against an expected bearing, so a uniform failure indicates a threshold in the processing of the node rather than defective velocities. Radials therefore enter when every other test is passed, or when the temporal derivative test (`VART_QC`) was not performed.

**Direction of the radial vector.** The files label the radial velocity `RDVA` as positive away from the instrument and the direction `DRVA` as that of the radial vector away from the instrument. In every file `DRVA` lies 180 degrees from the bearing of the bin. The eastward and northward components stored in the same files equal `RDVA` times the sine and cosine of the bearing to within 0.002 to 0.007 m/s, and differ by up to 2.2 m/s when composed with `DRVA`. Projecting the model and CMEMS on `DRVA` gives correlations of −0.36 to −0.66 against the radar, and the sign reverses when the projection is on the bearing. `RDVA` is therefore positive away from the antenna along the bearing, and `DRVA` points towards the antenna. Modelled and drifter radial velocities are the projection of the current on the geodesic azimuth at the point, pointing away from the antenna.

**Antenna pattern.** The radials carry the calibration type APM, the measured antenna pattern. Capodici et al. (2019) found that, for Ta' Barkat alone, the radials of the ideal pattern matched the drifters better than those of the measured pattern, and found no bearing offset for that station against 5 to 10 degrees for Ta' Sopu.

## 4. Comparison

### 4.1 Fields

Only radar cells inside the mesh of domain B are kept, 595 total cells and 856 bins of Ta' Barkat. The model starts from rest, so the first 72 hours of each run are excluded from the comparison of fields. That leaves 49 hours in May, 73 in July 2026 and 169 in 2025.

The top layer of the model is interpolated linearly between face centres at each radar cell, a point value set against a radar estimate over some 3 km. CMEMS is the hourly surface current of the Mediterranean analysis-forecast product, which forces the boundary of the model. It is interpolated to the cell after the coastal gaps of the product are filled by the nearest sea value, as in `drifter_skill_2026.py`. CMEMS is not available hourly for 2025 and is omitted from that window.

The statistics for the totals are listed below.
- The mean vectors.
- The root mean square of the vector difference.
- The complex correlation of Kundu (1976) on the demeaned series. Its modulus measures the agreement of the fluctuations, and its phase the mean veering of the model from the radar, positive anticlockwise.
- The ratio of the standard deviations.

The complex correlation treats each current vector as a complex number w = u + iv, so that a rotation of the vector by an angle θ becomes a multiplication by e^(iθ). With w′ the series less its mean, the correlation of the model with the radar is

ρ = ⟨w′_radar* w′_model⟩ / (⟨|w′_radar|²⟩ ⟨|w′_model|²⟩)^(1/2),

where the asterisk denotes the complex conjugate and the brackets the mean over the hours. The modulus |ρ|, between 0 and 1, measures how closely the fluctuations of the two vectors follow each other once any constant rotation between them is allowed for, and the phase gives that rotation. A model equal to the radar rotated by 30 degrees returns |ρ| = 1 and a phase of +30 degrees, where the correlations of u and v taken separately would both fall (Figure 1). The amplitude of the fluctuations does not enter ρ, which is why the ratio of the standard deviations is reported beside it, and the mean does not enter either, which is why the mean vectors and the root mean square difference are reported as well.

![Complex correlation of two vector series](../figures/complex_correlation_schematic.png)

*Figure 1. Complex correlation on synthetic series (`scripts/plot_complex_correlation_schematic.py`). (a) An hourly current standing for the radar, with a mean southward drift, an inertial rotation and a wind pulse, and a series standing for the model, formed from it by a rotation of 30 degrees anticlockwise, an amplitude of 0.6 and added noise. (b) The fluctuations of both series about their means in the plane of the components, with the vector at one hour in each, rotated by 30 degrees and shortened. (c) The complex correlation of each variant with the reference series in the complex plane, the distance from the origin being |ρ| and the angle from the real axis the phase. Rotation and change of amplitude leave |ρ| at 1, noise reduces it to 0.93, and an unrelated series falls near the origin. The star marks the value of the top layer of the model over the corridor of the drifter tracks in 2025 (Section 5.1), 0.74 at 21 degrees clockwise.*

For the radials they are the bias, the root mean square difference and the Pearson correlation.

The comparison is made over all of domain B and over the corridor of the drifter tracks, the radar cells within 5 km of any drifting fix of the month inside domain B (Figure 8). For the totals, the series averaged over the corridor is formed at hours with at least five good cells. For the radials, it is formed at hours with at least ten good bins. The window of 2025 has no drifters and takes the corridor of July 2026, so that the two summers are scored over the same water. Within the corridor the totals of July 2026 cover only the stretch north of 36.03 N, at the start of both tracks, while the radials of Ta' Barkat cover the stretch along the coast as well.

### 4.2 Drifters

The comparison with the drifters follows the procedure of Capodici et al. (2019) where the data allow it. In that study the drifters were SVP units with a holey-sock drogue centred at 15 m, positions every hour with some 10 m of accuracy, interpolated to regular hourly intervals by kriging and differenced to velocity, with a stated accuracy of 1 to 3 cm/s and a wind slip of about 0.1 per cent of the wind speed. Drifter and radar were matched at the closest hourly map within a search radius of 1 km in the first deployment and 3 km in the later ones. The statistics were the correlation, the rms difference and the slope and intercept of the regression of radar on drifter with their 95 per cent limits, for each component and for the radials of each station.

The units of 2026 report positions at about 30 minutes, and their draft and exposed height are not confirmed ([drifters_2026_dataset.md](drifters_2026_dataset.md)). Their velocity is formed at every full hour of the drifting part of each track inside domain B, as the displacement between the positions interpolated linearly half an hour before and half an hour after, so that it spans the hour over which the radar averages. At each point the drifter is matched with four estimates.

- The radar total in the grid cell containing it, within some 1.5 km of the cell centre.
- The radial of each Maltese station in the bin containing it, within half a range cell and half a bearing cell.
- The top layer of the model.
- The hourly CMEMS surface current.

The drifter is the reference, so that the regression is that of each source on the drifter. Spin-up is not excluded here, since the releases fall on the fourth day of each run.

Capodici et al. (2019) also restricted part of their statistics to pairs whose difference lies within ±6 cm/s, to discount the vertical shear between the drogue at 15 m and the radar near the surface. That restriction selects agreement and is not applied to the evaluation of the model.

## 5. Results

### 5.1 Fields over domain B and over the corridor of the tracks

**Totals over domain B, all cells and hours pooled.**

| Window | Source | Values | Complex correlation | Phase (°) | RMS difference (m/s) | Mean speed, radar / source (m/s) |
|---|---|---|---|---|---|---|
| May 2026 | model | 8456 | 0.21 | 25 | 0.28 | 0.24 / 0.14 |
| May 2026 | CMEMS | 9278 | 0.53 | 0 | 0.23 | 0.25 / 0.17 |
| July 2026 | model | 14 915 | 0.20 | 72 | 0.32 | 0.29 / 0.15 |
| July 2026 | CMEMS | 16 432 | 0.23 | 34 | 0.31 | 0.29 / 0.23 |
| July–August 2025 | model | 56 602 | 0.23 | −21 | 0.33 | 0.34 / 0.23 |

**Totals averaged over the corridor of the July tracks.**

| Window | Source | Hours | Complex correlation | Phase (°) | Std ratio | RMS difference (m/s) | Mean (u, v), radar (m/s) | Mean (u, v), source (m/s) |
|---|---|---|---|---|---|---|---|---|
| July 2026 | model | 70 | 0.66 | 57 | 0.59 | 0.22 | (0.00, −0.16) | (0.11, −0.07) |
| July 2026 | CMEMS | 70 | 0.50 | 19 | 0.61 | 0.27 | (0.00, −0.16) | (0.22, −0.18) |
| July–August 2025 | model | 164 | 0.74 | −21 | 0.96 | 0.14 | (0.14, −0.16) | (0.06, −0.19) |

The corridor of the May tracks, along the north coast west of the harbours, holds seven good totals in the 49 hours, too few for any statistic.

**Radials of Ta' Barkat in the corridor of the July tracks.**

| Window | Source | Values | Correlation | RMS difference (m/s) | Mean, radar / source (m/s) |
|---|---|---|---|---|---|
| July 2026 | model | 7802 | 0.46 | 0.151 | −0.025 / −0.001 |
| July 2026 | CMEMS | 7802 | 0.68 | 0.128 | −0.025 / −0.055 |
| July–August 2025 | model | 17 955 | 0.77 | 0.141 | −0.043 / −0.017 |

Over all the bins of the station in domain B, the correlation is 0.36 for the model and 0.60 for CMEMS in July 2026, and 0.66 for the model in 2025.

![Mean currents and complex correlation by cell, July 2026](../figures/hfr_skill_jul26_field.png)

*Figure 2. Surface current from 6 to 9 July 2026, after 72 h of spin-up, at the total cells of the CALYPSO network inside domain B with a good value in at least half the hours. (a to c) Mean current of the radar, of the top layer of the model and of the hourly CMEMS surface current. (d) Fraction of hours with a good total. (e, f) Modulus of the complex correlation with the radar, cell by cell. The red lines are the drifter tracks of 6 to 8 July.*

![Series averaged over the corridor, July 2026](../figures/hfr_skill_jul26_corridor.png)

*Figure 3. Eastward and northward current averaged over the total cells within 5 km of the July tracks, 6 to 9 July 2026. Hours with fewer than five good cells are left blank.*

![Radials of Ta' Barkat, July 2026](../figures/hfr_skill_jul26_radial.png)

*Figure 4. (a) Bins of the station at Ta' Barkat inside domain B, shaded by the fraction of hours with a good radial, 6 to 9 July 2026, with the drifter tracks. (b) Radial velocity averaged over the bins within 5 km of the tracks, positive away from the antenna, so that a southward current north-east of the station is negative.*

![Mean currents and complex correlation by cell, July–August 2025](../figures/hfr_skill_jul25_field.png)

*Figure 5. As Figure 2, for 25 July to 1 August 2025 without CMEMS, with the tracks of July 2026.*

![Series averaged over the corridor, July–August 2025](../figures/hfr_skill_jul25_corridor.png)

*Figure 6. As Figure 3, for 25 July to 1 August 2025, over the corridor of the July 2026 tracks.*

![Mean currents and complex correlation by cell, May 2026](../figures/hfr_skill_may26_field.png)

*Figure 7. As Figure 2, for 20 to 22 May 2026, when Ta' Barkat holds two hours and the tracks along the north coast lie outside the coverage of the totals.*

### 5.2 Drifters

In May no radar value, total or radial, falls on the tracks. In July, 18 of the 110 drifter hours fall in a cell with a good total, 14 of them within the first 12 hours north of 36.04 N, and 23 fall in a good bin of Ta' Barkat (Figure 8). Ta' Ċenċ holds no data on those days, and Għar Lapsi holds one bin on the tracks.

**Velocity components against the drifters, July 2026.**

| Component | Source | N | R | rmsd (m/s) | Slope a [95 %] | Intercept b (m/s) |
|---|---|---|---|---|---|---|
| U | radar total | 18 | 0.45 | 0.21 | 0.88 [−0.04, 1.81] | −0.10 |
| V | radar total | 18 | 0.63 | 0.13 | 0.52 [0.18, 0.86] | −0.03 |
| U | model | 107 | 0.08 | 0.16 | 0.05 [−0.07, 0.16] | 0.05 |
| V | model | 107 | 0.11 | 0.23 | 0.05 [−0.04, 0.15] | −0.04 |
| U | CMEMS | 110 | 0.47 | 0.15 | 0.50 [0.32, 0.68] | 0.02 |
| V | CMEMS | 110 | 0.45 | 0.13 | 0.34 [0.21, 0.47] | −0.11 |

**Radial velocity of Ta' Barkat against the drifter velocity projected on the same direction, July 2026.**

| Source | N | R | rmsd (m/s) | Slope a [95 %] | Intercept b (m/s) |
|---|---|---|---|---|---|
| radar | 23 | 0.93 | 0.059 | 0.87 [0.71, 1.02] | 0.010 |
| model | 23 | −0.01 | 0.213 | 0.00 [−0.18, 0.18] | 0.074 |
| CMEMS | 23 | 0.88 | 0.091 | 0.44 [0.33, 0.55] | −0.031 |

In May, over 50 drifter hours along the north coast, the components correlate at 0.27 and −0.08 with the model and at 0.22 and 0.26 with CMEMS, with rms differences of 0.09 to 0.13 m/s for both.

![Drifters against the radar, the model and CMEMS, July 2026](../figures/hfr_drifter_jul26.png)

*Figure 8. (a) Tracks of units 9 and 11 inside domain B, 6 to 8 July 2026, with the hours at which a good radar total falls on the track. (b to e) Hourly velocity of each unit, from the positions half an hour either side, against the radar total in the same cell, the top layer of the model and the hourly CMEMS surface current at the same point.*

### 5.3 Agreement by day of run

The comparison over the corridor is repeated without the exclusion of the first 72 hours and split by day counted from the start of each run, the model starting from rest (`scripts/hfr_skill_by_day.py`). The run of 2025 starts on 22 July and that of 2026 on 3 July.

| Day of run | Date | Radar v (m/s) | Model v (m/s) | Rms vector difference (m/s) | Radials of Ta' Barkat, R |
|---|---|---|---|---|---|
| 1 | 22 Jul 2025 | −0.19 | −0.15 | 0.21 | 0.49 |
| 2 | 23 Jul | −0.02 | −0.07 | 0.11 | 0.20 |
| 3 | 24 Jul | −0.06 | −0.03 | 0.13 | −0.28 |
| 4 | 25 Jul | −0.03 | 0.01 | 0.14 | −0.49 |
| 5 | 26 Jul | −0.12 | −0.07 | 0.13 | 0.67 |
| 6 | 27 Jul | −0.25 | −0.31 | 0.16 | 0.86 |
| 7 | 28 Jul | −0.22 | −0.25 | 0.14 | 0.87 |
| 8 | 29 Jul | −0.16 | −0.25 | 0.14 | 0.82 |
| 9 | 30 Jul | −0.14 | −0.21 | 0.11 | 0.68 |
| 10 | 31 Jul | −0.15 | −0.20 | 0.12 | 0.49 |

*Run of 2025 by day. Mean northward current of the radar totals and of the top layer of the model averaged over the corridor, rms vector difference of the two hourly series, and correlation of the radials of Ta' Barkat with the model over the bins and hours of the corridor.*

| Day of run | Date | Radar v (m/s) | Model v (m/s) | CMEMS v (m/s) | Rms, model (m/s) | Rms, CMEMS (m/s) | Radials, R, model | Radials, R, CMEMS |
|---|---|---|---|---|---|---|---|---|
| 1 | 3 Jul 2026 | −0.23 | −0.10 | −0.19 | 0.25 | 0.27 | 0.66 | 0.70 |
| 2 | 4 Jul | −0.19 | −0.08 | −0.10 | 0.23 | 0.27 | 0.25 | 0.28 |
| 3 | 5 Jul | −0.13 | −0.02 | −0.10 | 0.24 | 0.29 | −0.59 | 0.04 |
| 4 | 6 Jul | −0.13 | 0.00 | −0.10 | 0.22 | 0.21 | −0.43 | 0.36 |
| 5 | 7 Jul | −0.17 | −0.11 | −0.20 | 0.24 | 0.31 | 0.50 | 0.73 |
| 6 | 8 Jul | −0.18 | −0.11 | −0.24 | 0.20 | 0.27 | 0.73 | 0.75 |

*Run of July 2026 by day, as above, with the hourly CMEMS surface current.*

![Agreement with the radar by day of run](../figures/hfr_skill_by_day.png)

*Figure 9. (a, b) Northward current averaged over the corridor of the July tracks from the start of each run, for the radar totals, the top layer of the model and, in 2026, CMEMS. (c, d) Rms vector difference from the radar of the series averaged over the corridor, by day of run. (e, f) Correlation with the radials of Ta' Barkat over the bins of the corridor, by day of run. The first 72 hours, excluded from Sections 5.1 and 5.2, are shaded.*

In both runs the correlation with the radials falls below zero on the third and fourth days and recovers on the fifth, to 0.67 to 0.87 in 2025 and to 0.50 and 0.73 in 2026, where CMEMS holds 0.73 and 0.75. From its first day the model carries an oscillation of some 0.1 m/s in the northward current at a period close to one day, the inertial period being 20.4 hours at this latitude, which runs out of phase with the oscillation recorded by the radar until the fourth day and in phase with it from the fifth (Figure 9a, b). In 2025 the correlation does not rise further after the sixth day.

The drifters of July 2026 were released on the fourth day of the run. At their positions the model stays short of the southward drift on each of the three days.

| Day of run | Date | Drifter hours | Drifter v (m/s) | Model v (m/s) | CMEMS v (m/s) | Rms, model (m/s) | Rms, CMEMS (m/s) |
|---|---|---|---|---|---|---|---|
| 4 | 6 Jul 2026 | 29 | −0.22 | −0.07 | −0.14 | 0.21 | 0.21 |
| 5 | 7 Jul | 48 | −0.22 | −0.04 | −0.20 | 0.31 | 0.13 |
| 6 | 8 Jul | 33 | −0.29 | −0.07 | −0.20 | 0.31 | 0.26 |

*Mean northward velocity of units 9 and 11 and of each field at their positions, with the rms vector difference from the drifter, by day of the run of July 2026.*

### 5.4 Hourly current at the boundary

The run of July 2026 is repeated with the advection velocity at the boundary taken from the hourly means of the CMEMS analysis-forecast product over the column (`cmems_mod_med_phy-cur_anfc_4.2km-3D_PT1H-m`) in place of the daily means, every other input being the same (`build_hindcast_v02.py --boundary-velocity-hourly`, case `v03_3d20s_0703_0709_uvh_thd_2026`). The comparisons of Sections 5.2 and 5.3 and the Liu-Weisberg skill of `drifter_skill_2026.py`, defined in `docs/drifters_2026_dataset.md`, are repeated on that case.

| Day of run | Date | Radials, R, daily | Radials, R, hourly | Drifter v (m/s) | Model v, daily (m/s) | Model v, hourly (m/s) | Rms, daily (m/s) | Rms, hourly (m/s) |
|---|---|---|---|---|---|---|---|---|
| 1 | 3 Jul 2026 | 0.66 | 0.66 | | | | | |
| 2 | 4 Jul | 0.25 | 0.23 | | | | | |
| 3 | 5 Jul | −0.59 | −0.63 | | | | | |
| 4 | 6 Jul | −0.43 | −0.47 | −0.22 | −0.07 | −0.06 | 0.21 | 0.22 |
| 5 | 7 Jul | 0.50 | 0.35 | −0.22 | −0.04 | 0.03 | 0.31 | 0.37 |
| 6 | 8 Jul | 0.73 | 0.66 | −0.29 | −0.07 | −0.06 | 0.31 | 0.32 |

*Run of July 2026 with the daily and with the hourly CMEMS current at the boundary. Correlation of the radials of Ta' Barkat with the model over the bins of the corridor, mean northward velocity of the model at the positions of units 9 and 11, and rms vector difference from the drifter, by day of run.*

| Boundary current | Liu-Weisberg, no windage | 1 per cent | 2 per cent | 3 per cent | Separation at 24 h, 1 per cent (km) |
|---|---|---|---|---|---|
| Daily | 0.28 | 0.31 | 0.31 | 0.30 | 15.2 |
| Hourly | 0.22 | 0.25 | 0.27 | 0.27 | 16.5 |
| CMEMS surface field | 0.55 | 0.56 | 0.51 | 0.42 | 6.4 |

*Liu-Weisberg skill over the 12 segments of 24 hours of July 2026, by windage, and mean separation after 24 hours at 1 per cent windage.*

The corridor mean of the northward current differs by 0.01 m/s or less between the two runs on every day, and the loss of correlation on the third and fourth days is the same. At the drifters the hourly current leaves the model at −0.06 m/s on the fourth and sixth days and turns it to 0.03 m/s northward on the fifth, and the Liu-Weisberg skill falls from 0.31 to 0.25.

### 5.5 Vertical profile of the current at the drifters

The profile of the current over the 20 layers of the model is read from the partitioned map at the face nearest to each hourly position of units 9 and 11 (`scripts/extract_profiles_map.py`), and the hourly CMEMS current over the column is interpolated to the same positions and hours. Both are brought to common depths and averaged over the 110 drifter hours (`scripts/drifter_profiles_2026.py`). The water depth along the tracks is 59 to 157 m, the centre of the top layer of the model lies at 0.66 m in the median, and the uppermost level of CMEMS at 1.0 m. The wind of the model over those hours averages 4.5 m/s towards the east-south-east.

| Depth (m) | CMEMS v (m/s) | Model v, daily boundary (m/s) | Model v, hourly boundary (m/s) | CMEMS u (m/s) | Model u, daily boundary (m/s) |
|---|---|---|---|---|---|
| 1 | −0.19 | −0.06 | −0.02 | 0.06 | 0.04 |
| 5 | −0.13 | −0.03 | 0.00 | 0.03 | 0.02 |
| 10 | −0.10 | −0.01 | 0.02 | 0.05 | 0.03 |
| 20 | −0.09 | −0.03 | −0.01 | 0.03 | 0.02 |
| 30 | −0.07 | −0.02 | 0.00 | 0.02 | 0.01 |
| 50 | −0.03 | 0.00 | 0.01 | 0.00 | −0.01 |
| 100 | 0.00 | 0.01 | 0.01 | 0.00 | −0.02 |

*Mean northward (v) and eastward (u) current at the positions of units 9 and 11 over the 110 drifter hours of July 2026, by depth. The drifters average −0.24 m/s northward and 0.09 m/s eastward.*

![Vertical profile of the current at the positions of the drifters](../figures/drifter_profiles_2026.png)

*Figure 10. Mean profile of the eastward (a to d) and northward (e to h) current at the positions of units 9 and 11, by day of the run of July 2026 and over the deployment, for the model with the daily and with the hourly CMEMS current at the boundary and for the hourly CMEMS current over the column. The star marks the mean velocity of the drifters.*

The southward current of CMEMS occupies the upper 40 to 50 m and is intensified in the first 10 m, from −0.10 m/s at 10 m to −0.19 m/s at 1 m. The model holds −0.01 to −0.03 m/s between 10 and 30 m, where CMEMS holds −0.07 to −0.10 m/s, and adds 0.05 m/s southward from 10 m to the surface against the 0.09 m/s of CMEMS. Of the 0.13 m/s by which the model falls short of CMEMS at 1 m, some 0.07 to 0.09 m/s is therefore present already below 10 m and some 0.04 m/s arises in the shear of the first 10 m. The pattern holds on each of the three days. In the model the temperature falls from 24.9 °C at the surface to 18.1 °C at 30 m along the tracks, so that the layer in which the current is missing coincides with the seasonal thermocline. The eastward component agrees within 0.02 m/s over the column.

### 5.6 Sections of the northward current across domain B

The southward current is followed across domain B along seven zonal sections, from 36.29° N, next to the northern boundary, to 35.71° N, next to the southern one (`scripts/current_sections_2026.py`). Along each section the hourly profiles of the model are read from the partitioned map every 0.02° of longitude, and the hourly CMEMS current and the daily CMEMS temperature and salinity are interpolated to the same points. East of Malta, between 14.60 and 15.00° E, the northward current is averaged over the first 10 m, over 10 to 40 m and at 60 m. The shear that the density field sustains is estimated by the thermal wind relation, in which a zonal density gradient in geostrophic balance sets the vertical shear of the northward current, dv/dz = −(g / f ρ0) ∂ρ/∂x, integrated upward from 60 m. The density follows a linear equation of state with the same coefficients for both sources.

| Section | v, 0 to 10 m, CMEMS | Model | v, 10 to 40 m, CMEMS | Model | v at 60 m, CMEMS | Model | Thermal wind, 10 to 40 m from 60 m, CMEMS | Model |
|---|---|---|---|---|---|---|---|---|
| 36.29° N | −0.01 | 0.00 | 0.01 | 0.03 | 0.01 | 0.03 | 0.01 | 0.00 |
| 36.20° N | −0.04 | −0.01 | −0.02 | 0.03 | −0.02 | 0.03 | 0.00 | 0.00 |
| 36.10° N | −0.08 | −0.04 | −0.04 | 0.01 | −0.03 | 0.02 | −0.01 | −0.01 |
| 36.00° N | −0.13 | −0.07 | −0.07 | −0.02 | −0.04 | 0.01 | −0.03 | −0.02 |
| 35.90° N | −0.15 | −0.07 | −0.08 | −0.02 | −0.05 | 0.00 | −0.03 | −0.02 |
| 35.80° N | −0.12 | −0.07 | −0.07 | −0.02 | −0.04 | 0.00 | −0.04 | −0.02 |
| 35.71° N | −0.09 | −0.06 | −0.05 | 0.00 | −0.01 | 0.03 | −0.03 | −0.03 |

*Northward current (m/s) east of Malta, 14.60 to 15.00° E, averaged over 6 to 8 July 2026, the fourth to sixth days of the run with the daily boundary current, and the current over 10 to 40 m relative to 60 m that the zonal density gradient of each source sustains.*

![Zonal sections of the northward current](../figures/current_sections_2026.png)

*Figure 11. Northward current averaged over 6 to 8 July 2026 along four zonal sections of domain B, in CMEMS (a to d) and in the model (e to h). Contours every 0.05 m/s of southward current, land and bed in grey. Malta lies between 14.18 and 14.57° E on the sections at 36.10 and 35.90° N.*

![Northward current east of Malta by section over the run](../figures/current_sections_2026_series.png)

*Figure 12. Northward current east of Malta, 14.60 to 15.00° E, over the run, as a running mean of 25 hours, over 10 to 40 m (a to d) and over the first 10 m (e to h). Dashed, the current over 10 to 40 m relative to 60 m sustained by the zonal density gradient of each source.*

At the northern boundary the two sources agree east of Malta, with no southward current over the column and the same course of the first 10 m over the run (Figure 12e). The southward current of CMEMS east of Malta is formed inside the domain, growing from −0.02 m/s at 36.20° N to −0.08 m/s at 35.90° N over 10 to 40 m, and reaches 60 m and below (Figure 11b, c). The shear between that layer and 60 m is −0.03 m/s in both sources and is the one that the density field sustains, so that the density field of the model holds the baroclinic part of the current. The difference lies in the current at 60 m, −0.03 to −0.05 m/s in CMEMS and 0.00 to 0.03 m/s in the model between 36.10 and 35.80° N, an offset of some 0.05 m/s that is uniform over the column. The first 10 m add 0.05 m/s southward in the model against 0.05 to 0.07 m/s in CMEMS, so that the response to the wind averaged over these sections is close in the two. The stronger shear of CMEMS at the drifters (Section 5.5) is local to the tracks.

West of the islands both sources carry a southward jet that enters at the northern boundary between 14.05 and 14.30° E. In CMEMS it is 0.10 to 0.20 m/s at all four sections. In the model it exceeds 0.25 m/s over the upper 100 m at 35.90 and 35.71° N, beside a northward current above 0.20 m/s at 14.05 to 14.20° E, towards the slope southwest of Malta where spurious currents on the refinement transitions were recorded (`docs/hindcast_v03_first_week.md`).

### 5.7 Normal current in the Riemann value

D-Flow FM closes the weakly reflective boundary as ζ = 2 ζ_b − ζ_0 − √(H/g) u_n, where ζ_b is the value supplied, ζ_0 the initial level, H the depth and u_n the velocity normal to the boundary, positive inward. With the level alone in ζ_b, the transport through the boundary is left to the interior. The run of July 2026 is repeated with the term √(H/g) u_n added to the CMEMS level, u_n being the CMEMS current normal to the boundary averaged over the column, and the sum scaled by the factor of 0.5 of the working configuration (`build_hindcast_v02.py --riemann-current`, case `v03_3d20s_0703_0709_uvr_thd_2026`). Every other input is that of the run with the daily boundary current. Along the boundary the added term has a standard deviation of 0.066 m, against 0.025 m of the level term, positive where the southward jet enters in the north-west and negative where it leaves in the south.

| Section | v, 0 to 10 m, CMEMS | Level alone | With normal current | v, 10 to 40 m, CMEMS | Level alone | With normal current | v at 60 m, CMEMS | Level alone | With normal current |
|---|---|---|---|---|---|---|---|---|---|
| 36.20° N | −0.04 | −0.01 | −0.02 | −0.02 | 0.03 | 0.00 | −0.02 | 0.03 | 0.00 |
| 36.10° N | −0.08 | −0.04 | −0.06 | −0.04 | 0.01 | −0.02 | −0.03 | 0.02 | −0.01 |
| 36.00° N | −0.13 | −0.07 | −0.08 | −0.07 | −0.02 | −0.03 | −0.04 | 0.01 | −0.01 |
| 35.90° N | −0.15 | −0.07 | −0.08 | −0.08 | −0.02 | −0.03 | −0.05 | 0.00 | −0.01 |
| 35.80° N | −0.12 | −0.07 | −0.08 | −0.07 | −0.02 | −0.03 | −0.04 | 0.00 | −0.01 |

*Northward current (m/s) east of Malta, 14.60 to 15.00° E, averaged over 6 to 8 July 2026, in CMEMS and in the model with the level alone and with the normal current in the Riemann value.*

| Quantity | Level alone | With normal current | CMEMS |
|---|---|---|---|
| Model v at the drifters, days 4, 5 and 6 (m/s) | −0.07, −0.04, −0.07 | −0.07, −0.05, −0.07 | −0.14, −0.20, −0.20 |
| Liu-Weisberg skill, 1 per cent windage | 0.31 | 0.32 | 0.56 |
| Separation at 24 h, 1 per cent windage (km) | 15.2 | 14.6 | 6.4 |
| Radials of Ta' Barkat in the corridor, R, days 5 and 6 | 0.50, 0.73 | 0.50, 0.70 | 0.73, 0.75 |
| Level at BLUE after 96 h, rms of the anomalies against CMEMS (m) | 0.014 | 0.012 | |
| Level at the eastern plateau station, mean difference from CMEMS (m) | 0.022 | 0.002 | |

*Drifter and radar comparisons and the level against CMEMS for the two runs. The drifters average −0.22, −0.22 and −0.29 m/s on the three days.*

The current at 60 m east of Malta moves from 0.00 to 0.03 m/s northward to −0.01 m/s, and the layer of 10 to 40 m from −0.02 to −0.03 m/s, a shift of 0.01 to 0.03 m/s towards CMEMS that closes between a fifth and a half of the offset over the column. The level keeps its agreement with CMEMS. At the positions of the drifters the surface current is unchanged within 0.01 m/s and the Liu-Weisberg skill rises from 0.31 to 0.32.

### 5.8 Observations assimilated by CMEMS and the vertical reach of a surface correction

The Mediterranean analysis-forecast product (MEDSEA_ANALYSISFORECAST_PHY_006_013, Product User Manual issue 2.3, November 2023) couples NEMO 4.2 at 1/24° and 141 levels with WaveWatch-III and corrects it by the three-dimensional variational scheme OceanVar on a daily cycle. The analysis assimilates along-track sea level anomaly from the altimeters (Jason-2 and 3, SARAL-AltiKa, CryoSat, Sentinel-3A and 3B, Sentinel-6A, HY-2A and 2B) and profiles of temperature and salinity from Argo floats and gliders, with temperature profiles from XBT. The L4 sea surface temperature enters as a correction of the surface heat flux, with a relaxation constant of 110 W m⁻² K⁻¹, and not through the analysis. No observation of velocity is assimilated, HF radar and drifters included, so the current of CMEMS over the column is a model field constrained by level and density alone, and the radar is an independent reference for CMEMS as well as for the model. The analysis is recomputed weekly for the days J−15 to J−2, and the days after J−2 in the series are forecast without new observations.

A correction of the boundary current by the radar would be known at the surface and would reach the layers below only through a relation between the surface current and the current at depth. The relation tested is the one that CMEMS itself holds (`scripts/cmems_surface_depth_regression.py`). For each of the 76 CMEMS cells crossed by the open boundary of domain B the hourly current w = u + iv, less its mean over the period, is regressed at every level on the current at 1.0 m, giving the complex coefficient R(z) = ⟨w(z) w*(1 m)⟩ / ⟨|w(1 m)|²⟩, whose modulus is the share of a surface anomaly carried to depth z, and the complex correlation ρ(z). The anomaly is split at a period of 40 h into a subinertial band and a band holding the inertial oscillation, the tides and the diurnal cycle of the wind. The hourly three-dimensional product is held for the last two months alone, so the periods are 2 to 10 July 2026, the window of the drifter runs, and 20 October to 15 December 2026.

| Period | Band | \|R\| at 5 m | 10 m | 19 m | 30 m | 51 m | 98 m | \|ρ\| at 19 m | 51 m |
|---|---|---|---|---|---|---|---|---|---|
| 2 to 10 Jul 2026 | total | 0.90 | 0.52 | 0.22 | 0.17 | 0.11 | 0.09 | 0.49 | 0.35 |
| | subinertial | 0.78 | 0.20 | 0.15 | 0.14 | 0.13 | 0.08 | 0.56 | 0.45 |
| | superinertial | 0.95 | 0.64 | 0.30 | 0.24 | 0.15 | 0.12 | 0.60 | 0.40 |
| 20 Oct to 15 Dec 2026 | total | 0.94 | 0.88 | 0.75 | 0.58 | 0.29 | 0.17 | 0.90 | 0.48 |
| | subinertial | 0.92 | 0.85 | 0.70 | 0.56 | 0.31 | 0.14 | 0.90 | 0.57 |
| | superinertial | 0.96 | 0.92 | 0.81 | 0.67 | 0.25 | 0.20 | 0.92 | 0.34 |

*Medians over the boundary cells. The 9 days of July leave few independent values in the subinertial band.*

![Regression of the CMEMS current over the column on the current at 1 m](../figures/cmems_surface_depth_regression.png)

*Figure 13. Modulus of the complex correlation and of the regression coefficient of the hourly CMEMS current at each level on the current at 1 m, and rms of the anomaly, over the 76 boundary cells of domain B, for 2 to 10 July 2026 (top) and 20 October to 15 December 2026 (bottom). Lines are medians and shading the interquartile range.*

In July the relation reaches the first 10 m and stops at the thermocline. Below 15 m a surface anomaly is carried at 0.1 to 0.2 of its value, the superinertial part rotated some 60 degrees clockwise, and the surface accounts for a quarter or less of the variance. In October to December, with the mixed layer deepened, the coefficient stays at 0.6 to 0.9 down to 30 m and falls to 0.3 at 50 m. A surface correction propagated by the regression would therefore act on the mixed layer, some 10 m in summer and 30 to 40 m in autumn, and the southward deficit of July 2026 at 10 to 30 m (Section 5.5) lies below the reach of the relation in the season in which it was found. The relation is that of CMEMS, which carries no observed velocity, so it describes the covariance of the model and not that of the sea, the same assumption that ensemble assimilation of radar currents makes with its own ensemble, as in the Ibiza Channel system of Hernandez-Lasheras et al. (2021, Ocean Science 17, 1157).

## 6. Interpretation

Capodici et al. (2019) report correlations of 0.62 to 0.70 and rms differences of 10 to 14 cm/s between the radials of Ta' Barkat and drogued drifters in the deployment with the longest record, and 0.75 and 0.86 with rms differences of 12.6 and 9.8 cm/s for the components of the totals over all four deployments. Against the units of 2026, the radials of the same station give 0.93 and 5.9 cm/s over 23 hours, with a slope of 0.87 whose limits include one. The sample is short and confined to the stretch north-east of the station on 6 and 7 July, and it supports no general statement on the accuracy of the radar. It does indicate that the 2026 units and the radar sample a current that agrees at the hourly scale, which the drogue at 15 m of the earlier study, against the first metre sampled by the radar, would not lead to expect. The totals agree less well with the drifters, 0.45 and 0.63 over 18 hours at the start of the tracks. These are the hours at the southern margin of the coverage of 2026, where only Ta' Barkat contributes from the Maltese side.

Pooled over all cells, the complex correlation of the totals is low for CMEMS as well as for the model, 0.23 to 0.53, so the pooled value reflects the variability of individual total cells at the margin of the coverage as much as either field. The corridor of the tracks and the drifters themselves discriminate between the fields.

In the 2025 window, after 72 hours of spin-up, the top layer of the model reproduces the series averaged over the corridor of the July tracks. The complex correlation is 0.74, the veering 21 degrees clockwise, the ratio of standard deviations 0.96 and the mean northward current −0.19 m/s against −0.16 m/s observed (Figure 6). The southward pulse of −0.45 to −0.50 m/s on 26 and 27 July is reproduced, as are the oscillations of about one day that follow it. The radials of Ta' Barkat in the corridor correlate at 0.77.

In July 2026, the radar records a southward current of −0.35 to −0.38 m/s over the corridor in the mornings of 7 and 8 July, during the wind maxima, and the drifters −0.39 to −0.50 m/s. CMEMS carries −0.30 to −0.32 m/s at its minima and the model −0.17 to −0.20 m/s (Figures 3 and 8). Along the tracks the model reproduces neither component, correlations of 0.08 and 0.11, where CMEMS reaches 0.47 and 0.45, and the projection on the radials of Ta' Barkat isolates the same contrast, 0.88 for CMEMS against −0.01 for the model. CMEMS underestimates the variance, with slopes of 0.34 to 0.50, and its mean eastward current of 0.22 m/s over the corridor is not recorded by the radar.

The two runs share the configuration and start from rest, and the split by day of run (Section 5.3) shows the same course in both. The agreement with the radials is lost on the third and fourth days and returns on the fifth, while an oscillation near the inertial period, present in the model from the start, comes into phase with the recorded one. That course is consistent with a transient of the cold start lasting some four days, longer than the 72 hours excluded, and the release of 6 July 2026 fell on the fourth day of its run. A transient of that length does not account for the whole departure of July 2026. On the fifth and sixth days the model correlates with the radials of the corridor as CMEMS does and carries two thirds of the southward current of the totals, yet at the positions of the drifters, by then south and east of the coverage of the totals, it carries −0.04 to −0.07 m/s against −0.22 to −0.29 m/s. In 2025 the southward pulse of 27 July fell on the sixth day and was reproduced in full. The deficit that remains along the tracks in 2026 is therefore left between the two other causes of the drifter comparison, the response of the upper layers to the wind and the boundary forcing, the latter prescribed as the daily CMEMS current, which smooths maxima lasting some hours. The run repeated with the hourly current at the boundary (Section 5.4) reproduces neither the southward drift at the drifters nor a higher skill, so that the smoothing of the boundary current in time is not the cause. The boundary forcing is not excluded as a whole by that test, since the current enters as an advection velocity beside a weakly reflective level in both runs, and the response of the upper layers to the wind and the length of the spin-up remain. The profiles at the drifters (Section 5.5) place the larger part of the deficit below 10 m, and the sections across the domain (Section 5.6) show what that part is. East of Malta the model holds the shear that its density field sustains, equal to that of CMEMS, and responds to the wind in the first 10 m nearly as CMEMS does, while a southward flow of some 0.05 m/s uniform over the column, formed inside the domain south of 36.2° N in CMEMS, is absent. A flow uniform over the column is governed by the sea level and by the transport through the open boundary and not by the density field or the wind response of the surface layer. In the present configuration the weakly reflective boundary receives the CMEMS level alone, the current entering as an advection velocity that does not prescribe the transport, and 0.05 m/s over 100 m of water corresponds to 0.16 m in the Riemann invariant, so that the barotropic current of CMEMS left out of the boundary value was taken as a candidate cause. With that current in the Riemann value (Section 5.7) the flow over the column moves towards CMEMS by 0.01 to 0.03 m/s, the sign expected, and the surface current at the drifters does not change, so that the boundary value accounts for a minor part of the deficit. West of the islands the model carries a southward jet stronger than that of CMEMS, which suggests that the flow entering from the north passes west of Malta in the model where part of it turns east of the islands in CMEMS. The three boundary variants of the short run, daily and hourly advection velocity and the normal current in the Riemann value, leave the drifter comparison where it was, and each starts from rest three days before the release. The length of the spin-up is thus the cause that the short runs cannot test, since a flow over the column of a few centimetres per second set by the level field of the whole plateau may take longer than six days to establish from rest, and the summer renewal run started in mid-June 2026 tests it.

## 7. Open items

1. The uniform failure of the average radial bearing test and the reversed direction `DRVA` in the radials of the node, to be raised with the group before the radials enter a publication.
2. The present configuration of the Maltese stations against that of 2013, namely the frequency, the range cell of 3.02 km in the node product against 1.66 km in 2013, and the antenna pattern applied to Ta' Barkat, for which the ideal pattern matched the drifters better in 2013.
3. The draft and exposed height of the 2026 units, on which the agreement of the drifters with the radar near the surface bears.
4. The coverage of 2026, with Ta' Sopu out since February and Ta' Ċenċ and Ta' Barkat absent in turn, which limits the totals along the north-east coast. The radials of Ta' Barkat cover that stretch on their own.
5. The radar totals as a third field in `drifter_skill_2026.py`, scored by the separation of virtual drifters as in the 12-hour reseeding of Capodici et al. (2019), where the separation averaged 4.5 km at 6 hours, to bound the Lagrangian skill attainable from an observed surface field.
6. A spin-up of at least 96 hours before any window is scored, and the comparison of July 2026 repeated on the summer renewal run, with and without the normal current in the Riemann value should the column-uniform southward flow east of Malta remain short after three weeks.
7. The comparison over the full summer of 2026 once the renewal run is available, and an hourly CMEMS current for 2025 should that window be scored against CMEMS.
