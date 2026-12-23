# Forcing parameters estimated from the radar currents by Green's functions, July 2026

An analysis of the radar currents written once into the restart files is lost within some 6 hours under the Riemann boundary, the boundary and surface forcing, left unchanged, returning the run towards the state that produced the departure ([hfr_assimilation_requirements.md](hfr_assimilation_requirements.md), Section 6.3). A correction of a few parameters of the forcing, held over the whole run, would let the model itself produce a current closer to the radar. The window is that of the drifter deployment of July 2026, the short run of 3 to 9 July (`v03_3d20s_0703_0709_uv_thd_2026`, 20 stretched sigma layers, Riemann boundary with the daily CMEMS current) serving as control.

## 1. Method

The method of Green's functions, as applied to the calibration of ocean models by Menemenlis, Fukumori and Lee (2005, *Mon. Wea. Rev.* 133, 1224–1240) in the ECCO estimation, proceeds in four steps.

1. A small set of parameters of the forcing is chosen, here five.
2. For each parameter a run is made that differs from the control in that parameter alone, set to a known perturbation. The difference between that run and the control, sampled by the observation operator at every radar observation of the window, is the response of the observations to one unit of the parameter, the unit being the perturbation applied. This response is the Green's function of the parameter.
3. If the response is linear, a run with the parameters η, in those units, departs from the control at the observations by G η, the columns of G being the five responses. The parameters minimise

   J(η) = (d − G η)ᵀ R⁻¹ (d − G η) + ηᵀ η,

   where d is the departure of the radar from the control and R the diagonal of observation errors, 0.15 m/s for a component of a total and 0.12 m/s for a radial. The second term is a prior of one unit on each parameter, which holds back a parameter that the observations constrain poorly. The minimum is η = (Gᵀ R⁻¹ G + I)⁻¹ Gᵀ R⁻¹ d.
4. A run with the fitted parameters tests the assumption of linearity, and the drifters, not used in the fit, test the result.

The observation operator and the background check are those of the analysis of single states ([hfr_assimilation_requirements.md](hfr_assimilation_requirements.md), Section 6.2), the check leaving out the observations whose departure from the control exceeds three times their error. The hourly observations of a radar cell are serially correlated, so the spread of η computed from R is too narrow, and it is given with R inflated twelvefold, as if the observations of 12 hours formed one independent sample. The fit uses 6 July 00:00 to 9 July 00:00, 73 hours with 59 753 observations retained and 3 221 rejected (`scripts/gf_radar_fit.py`).

| Case | Parameter | Perturbation applied | Option of `build_hindcast_v02.py` |
|---|---|---|---|
| `gfn` | Level at the boundary, plane rising towards the north | +0.05 m per 100 km | `--level-tilt 0.05 0` |
| `gfe` | Level at the boundary, plane rising towards the east | −0.05 m per 100 km | `--level-tilt 0 -0.05` |
| `gfc` | Steady uniform current through the boundary, added to the Riemann value | 0.05 m/s southward | `--boundary-uniform-current 0 -0.05` |
| `gfs` | Speed of the ERA5 wind at 10 m | factor 1.25 | `--wind-scale 1.25` |
| `gfr` | Direction of the ERA5 wind at 10 m | 20° anticlockwise | `--wind-rotate 20` |

*Each case is the control with one input file changed, the boundary level file for the first three and the wind files for the last two. The tilt is zero at the centroid of the boundary nodes. In geostrophic balance a slope of 0.05 m per 100 km carries some 0.06 m/s at this latitude, so that the eastward fall of the level in `gfe` corresponds to a southward current of that size. The current of `gfc` enters the Riemann value as the term (H/g)^½ u_n of the CMEMS current in `--riemann-current`, which at the deep boundary nodes amounts to ±0.2 m.*

## 2. Response of the radar observations

![Response of the radar observations to each perturbation and parameters fitted to the radar, 6 to 9 July 2026](../figures/gf_radar_fit_jul26.png)

*(a) Rms over the 59 753 radar observations of the difference between each perturbed run and the control. (b) Parameters fitted to the radar in units of the perturbation applied, with the spread under the twelvefold inflation of R and the value in physical units above each point. The dotted line marks the perturbation applied.*

![Time-mean response of the top-layer and depth-mean current to each perturbation, 6 to 9 July 2026](../figures/gf_radar_maps_jul26.png)

*Time mean over 6 to 9 July 2026 of the current of the control (left) and of the difference between each perturbed run and the control, in the top layer (upper row) and over the depth (lower row). The shading of the responses saturates at 0.1 m/s, and the arrows are scaled within each panel to the length given at its top, one arrow per cell of 0.06°.*

The tilts of the level move the current at the radar by 0.012 and 0.020 m/s, a fifth to a third of the geostrophic current of the slope imposed, and their time-mean response stays below 0.03 m/s over most of the domain. The Riemann boundary lets an imposed slope relax, as it lets the slope of the CMEMS level relax to 26 per cent across the strip off Malta ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 6). The uniform current through the boundary moves the current at the radar by 0.130 m/s, more than twice the current imposed, and its response does not take the form of a southward flow over the domain. The time-mean northward velocity of the response is +0.004 m/s in the top layer and −0.009 m/s over the depth when averaged over the domain, while the speed exceeds 0.1 m/s over the shelf around Malta and Gozo and reaches 1 m/s in jets along the slope. The perturbation acts mainly through the level of ±0.2 m that it places at the deep boundary nodes, and the circulation that it excites around the islands is not the through-flow that the parameter names. The wind perturbations move the current at the radar by 0.05 to 0.06 m/s, in the upper layers and over the shelf, with a depth-mean response below 0.02 m/s over most of the domain. The five responses are nearly independent at the radar, with correlations between pairs of 0.31 or less, so the fit separates them.

## 3. Parameters fitted to the radar

| Parameter | Fitted, units of the perturbation | Spread, inflated | Physical value |
|---|---|---|---|
| Level tilt, north | 2.09 | 0.15 | +0.104 m per 100 km |
| Level tilt, east | 0.71 | 0.10 | −0.036 m per 100 km |
| Uniform current, south | 0.31 | 0.014 | 0.016 m/s southward |
| Wind speed | 0.22 | 0.033 | factor 1.06 |
| Wind direction | −0.51 | 0.038 | 10° clockwise |

*Fit over 6 to 9 July 2026, 59 753 observations. The spread is that of R inflated twelvefold.*

The five parameters together lower the rms departure from the radar from 0.183 to 0.171 m/s, by 7 per cent. Most of the departure varies within hours and days, which parameters held constant over the run do not represent. The radar asks for a slightly stronger wind turned 10° clockwise, and for a fraction of the boundary current tested. It asks for a northward tilt twice the perturbation applied, a value outside the range over which the linearity of the response has been tested and one that the small response of the tilt leaves loosely determined.

## 4. Fit at the drifters

![Northward velocity at the drifters and statistics of the fit for each perturbed run, 6 to 8 July 2026](../figures/gf_radar_drifters_jul26.png)

*(a, b) Northward velocity at the hourly positions of units 11 and 9, recorded, in the control, in two perturbed runs, as predicted for the fitted parameters by the sum of the control and the responses, and in the run with the fitted parameters (Section 5). (c, d) Complex correlation and rms vector difference over the 110 hours of both units.*

| Run | Complex correlation | Rms vector difference (m/s) | Correlation of v | Mean v (m/s) |
|---|---|---|---|---|
| Control | 0.29 | 0.281 | 0.05 | −0.06 |
| Level tilt, north | 0.30 | 0.268 | 0.11 | −0.07 |
| Level tilt, east | 0.29 | 0.277 | 0.17 | −0.06 |
| Uniform current, south | 0.50 | 0.229 | 0.26 | −0.10 |
| Wind speed | 0.40 | 0.246 | 0.20 | −0.11 |
| Wind direction | 0.28 | 0.292 | 0.18 | −0.04 |
| Predicted for the fitted parameters | 0.41 | 0.228 | 0.23 | −0.12 |

*Top-layer velocity at the hourly positions of units 9 and 11, 110 hours, against a recorded mean northward velocity of −0.24 m/s.*

The perturbed run closest to the drifters is that of the uniform boundary current, at the whole perturbation, and next that of the stronger wind. The wind turned anticlockwise moves away from them, in the direction the radar also rejects. The radar and the drifters ask for different amounts of the boundary current, a third of the perturbation for the radar and the whole of it or more for the drifters, which is consistent with a southward deficit confined to the corridor east of Malta that a single parameter for the whole boundary cannot represent without degrading the fit elsewhere. The prediction for the fitted parameters raises the complex correlation from 0.29 to 0.41 and lowers the rms vector difference by a fifth, and carries half the mean southward drift recorded. Over the hours of the drifters the recorded current oscillates between −0.5 and 0 m/s near the inertial period, and none of the runs reproduces that amplitude (Figure a, b).

## 5. Run with the fitted parameters

The case `v03_3d20s_0703_0709_uv_thd_gff_2026` carries the five fitted values (`--level-tilt 0.1067 -0.0363 --boundary-uniform-current 0 -0.0156 --wind-scale 1.0556 --wind-rotate -10.21`). The fit assumes that the responses add linearly, and the run tests that assumption, since its departure from the control can be set beside the sum of the five responses weighted by the fitted values. Both are compared over the same 59 753 radar observations retained by the background check.

| Rms departure from the radar (m/s) | Control | Predicted | Run with the fitted parameters |
|---|---|---|---|
| All observations | 0.183 | 0.171 | 0.180 |
| Totals, 32 688 | 0.198 | 0.180 | 0.186 |
| Radials, 27 065 | 0.164 | 0.159 | 0.172 |
| 6 July | 0.178 | 0.169 | 0.171 |
| 7 July | 0.185 | 0.170 | 0.179 |
| 8 July | 0.188 | 0.174 | 0.188 |

| At the drifters, 110 hours | Complex correlation | Rms vector difference (m/s) | Correlation of v | Mean v (m/s) |
|---|---|---|---|---|
| Control | 0.29 | 0.281 | 0.05 | −0.06 |
| Predicted | 0.41 | 0.228 | 0.23 | −0.12 |
| Run with the fitted parameters | 0.46 | 0.229 | 0.25 | −0.11 |

*Recorded mean northward velocity at the drifters −0.24 m/s. The run is shown as a dashed line and a black bar in the figure of Section 4.*

The departure of the run from the control has an rms of 0.093 m/s at the radar against 0.060 predicted, and the two correlate at 0.56, with a regression slope of the actual on the predicted change of 0.93. The run therefore carries the predicted change in its larger part and adds a component of similar size that the sum of the responses does not contain. At the radar that component lowers the gain from 7 to 2 per cent, and the radials end above the control. The gain is close to the prediction on 6 July and is lost by 8 July, so the departure from linearity grows over the run. At the drifters the run matches or exceeds the prediction, with a complex correlation of 0.46 and half the mean southward drift recorded. The departure from the prediction is visible at unit 9 between 18:00 on 7 July and 00:00 on 8 July, where the run carries −0.25 m/s against −0.40 predicted and then turns northward (Section 4, Figure b).

The northward tilt at twice the tested perturbation and the combination of the boundary current with the wind, whose responses interact through the circulation around the islands, are the likely sources of the nonlinear part, although the run does not separate them. A second iteration of the fit, with the responses recomputed about the run with the fitted parameters, would account for that part.

## 6. Reading

The parameters of the boundary level act weakly on the current near Malta under the Riemann boundary, and the southward deficit of July 2026 does not appear to arise from a constant error in the large-scale slope of the boundary level. The boundary current and the wind act strongly, and the radar constrains them tightly, but the uniform boundary current excites a circulation around the islands rather than the through-flow its name implies, so its fitted value is a calibration of the run and not an estimate of a physical transport. The run with the fitted parameters reproduces the predicted gain at the drifters and a third of it at the radar, with a nonlinear part of the response comparable to the linear one, so the five parameters improve the shelf current recorded by the drifters without reducing the misfit to the radar by more than a few per cent. A next set of parameters would separate the boundary current by side of the domain, or replace it by a balanced perturbation, a level slope across the boundary consistent in geostrophy with the current imposed, and would allow the wind correction to vary in time over windows of a day.
