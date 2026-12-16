# Renewal of the harbours in summer and winter 2026, tracers and particles

*Tracer masses integrated by `scripts/tracer_mass_renewal.py` on simit-server and summarised by `scripts/tracer_renewal_times.py`. Currents and vertical diffusivity extracted by `scripts/extract_harbour_currents_3d.py --diffusivity`, particles run by `scripts/renewal_opendrift.py`, both on simit-server. Offline tracers of D-Water Quality built by `scripts/build_renewal_waq.py` and `scripts/build_waq_dispersion.py`, integrated by `scripts/renewal_waq_inlets.py` on simit-server and summarised by `scripts/waq_renewal_summary.py`. Figures drawn by `scripts/tracer_renewal_times.py --figure`, `scripts/figure_renewal_2026.py` and `scripts/waq_renewal_summary.py --figure`. Currents at the BLUE buoy and over domain B by `scripts/blue_currents_2026.py`, `scripts/summer_drift_map_2026.py` and `scripts/drift_weekly_2026.py`, each with an `--extract` step on simit-server. Cases `v03_3d20s_0615_0915_uv_thd_ren2_2026` and `v03_3d20s_0101_0301_uv_thd_ren2_2026`. Model output, currents and particle files remain on simit-server and are not versioned.*

The renewal of the Grand Harbour and of Marsamxett is the principal question of the study ([research_question_and_literature.md](research_question_and_literature.md)). The two renewal runs of the working configuration, three months of summer and two of winter 2026, carry one passive tracer per harbour released after ten days of spin-up ([harbour_renewal_particles.md](harbour_renewal_particles.md), Section 9). The remaining fraction of each tracer gives the renewal time computed by D-Flow FM itself. Particles released by OpenDrift at the same instant and in the same polygons, in the currents and vertical diffusivity of the same runs, give the Lagrangian estimate, and the comparison of the two delimits the range within which the renewal time is known and the conditions under which the particle method holds.

## Summary

**Work carried out.** The mass of the two tracers inside each harbour was integrated hourly over the partitioned map output of both runs (Sections 1 and 2). Particles were released over the first 30 days of each tracer release, with the vertical diffusivity of the k-ε model read from the map output in place of constant bounds, and with three variants that isolate the grid of the currents, the vertical velocity and the diffusivity (Sections 3 and 4). Conservative tracers released by inlet were transported offline by D-Water Quality on the hydrodynamics of both runs (Section 6), and the offline transport was compared with the FM tracers under variants of the horizontal dispersion (Section 7).

**Results.** The tracers reach 1/e of their initial mass after 2.8 days in the Grand Harbour in both seasons, and after 1.5 days in summer and 1.8 days in winter in Marsamxett (Section 2). In winter about 1 per cent of the tracer of the Grand Harbour remains from the 20th to the 45th day. In summer the particles follow the tracers within 0.04 to 0.08 over the first three days and remain above them afterwards, with e-folding times of 4.8 and 2.2 days. A grid of 15 m in place of 40 m changes the particle curves by 0.02 or less (Section 3). In winter the particles stay in the harbours for weeks while the tracers leave within days, the particles gathering in bands along the shores and at the heads of the inlets, which is consistent with their advection by the horizontal velocity alone in a wind-driven three-dimensional circulation (Section 4). The summer renewal time is therefore given as a range bounded by the two methods, 2.8 to 4.8 days for the Grand Harbour and 1.5 to 2.2 days for Marsamxett, and the winter renewal time rests on the tracers alone (Section 5). By inlet, the water of Marsa remains longest in the Grand Harbour and that of Msida Creek in Marsamxett, while the water of Kalkara Creek leaves first, in both seasons (Section 6). The offline tracers renew the harbours more slowly than the FM tracers, by a factor of 0.65 to 0.85 in the time to 1/e under a constant dispersion of 1 m²/s and of 0.88 to 0.89 under the diffusivity field of FM, so that the times by inlet are likely overstated and the choice of the offline dispersion remains open (Section 7). At the BLUE buoy the summer run follows the daily fluctuations of the current and, from 21 July to 17 August, carries a north-westward mean flow against the south-eastward flow recorded, a departure that extends over the area covered by the HF radar and comes after the period of the summer release. By week, the top layer of the summer run falls short of the southward surface flow of CMEMS over domain B and is some 4 °C colder in every week, while in winter the run follows CMEMS and the radar within 0.05 m/s and within 0.2 °C, so the departure is confined to the stratified season (Section 8).

## 1. Release and integration of the tracers

| Element | Summer | Winter |
|---|---|---|
| Spin-up case | 15 to 25 June 2026 | 1 to 11 January 2026 |
| Tracer case, from the restart | 25 June to 15 September 2026 | 11 January to 1 March 2026 |
| Release | 25 June 00:00 UTC | 11 January 00:00 UTC |
| Map output | 30 minutes, 3937 instants | 30 minutes, 2353 instants |
| Wind at the BLUE buoy, first 30 days | mean 4.1 m/s, never above 10 m/s | mean 8.2 m/s, above 10 m/s for 28 per cent of the time |

*Wind from `data/processed/blue_buoy_10min.csv`. The winter window holds westerly to north-westerly wind of 11 to 14 m/s in the daily mean on 11 and 12 January and the easterly of storm Harry, 14 to 16 m/s on 19 and 20 January.*

Each tracer starts at a concentration of 1 over the whole column inside the polygon of its harbour (`renewal_polygons.py`) and at 0 elsewhere and at the open boundary. It is advected by the three-dimensional flow of the model and mixed with the horizontal diffusivity `dicouv` of 0.1 m²/s and, in the vertical, with the eddy viscosity of the k-ε model divided by the turbulent Schmidt number of the tracers, 1, plus the background `Dicoww` of 10⁻⁶ m²/s, as echoed in the diagnostic file of the run. The mass of a tracer inside a polygon is the sum of c A h Δσ over the faces whose centre lies inside it and over the layers, with A the area of the face, h the water depth and Δσ the thickness of the layer, each partition contributing the faces it owns. The remaining fraction r(t) is that mass divided by its value at release, as for the particles of [harbour_renewal_particles.md](harbour_renewal_particles.md), Section 1.

## 2. Remaining fraction of the tracers

![Fraction of each tracer left in its harbour, summer and winter](../figures/tracer_renewal_2026.png)

*Fraction of the initial mass of each tracer left inside the polygon of its harbour, on a logarithmic scale, after the release of 25 June 2026 (red) and of 11 January 2026 (blue). The dashed line marks 1/e.*

| Season | Harbour | t, r = 0.5 (d) | τ, r = 1/e (d) | t₉₅ (d) | τ_fit (d) | r(10 d) | other harbour, max | domain, end |
|---|---|---|---|---|---|---|---|---|
| Summer | Grand Harbour | 2.1 | 2.8 | 9.9 | 3.4 | 0.047 | ≤ 0.026 | 0.001 |
| Summer | Marsamxett | 1.0 | 1.5 | 5.8 | 2.3 | 0.009 | ≤ 0.026 | 0.001 |
| Winter | Grand Harbour | 2.3 | 2.8 | 15.8 | 5.9 | 0.142 | ≤ 0.026 | 0.05 |
| Winter | Marsamxett | 1.6 | 1.8 | 7.3 | 3.2 | 0.031 | ≤ 0.026 | 0.05 |

*τ_fit is the e-folding time of an exponential fitted to ln r(t) wherever r exceeds 0.02. Other harbour is the largest share of a tracer found inside the polygon of the other harbour, and domain the share of the initial mass left in the whole model domain at the end of the run, 82 days in summer and 49 days in winter.*

Marsamxett renews faster than the Grand Harbour in both seasons, as in the particle estimate of July 2025. The time to 1/e is the same in both seasons for the Grand Harbour and differs by 0.3 days for Marsamxett, and the seasons separate in the later part of the decay. In winter the Grand Harbour holds 14 per cent of its tracer after ten days against 5 per cent in summer, and about 1 per cent from the 20th to the 45th day, so that its fitted e-folding time is 5.9 days against 3.4. The exchange between the two harbours remains below 3 per cent of either tracer. The tracer leaves the model domain through its open boundary, some 30 km from the mouths, with 0.1 per cent of the mass left at the end of the summer run and 5 per cent at the end of the shorter winter run.

## 3. Particles over the summer release

![Remaining fraction of the tracers and of the particles, summer and winter](../figures/renewal_methods_2026.png)

*Remaining fraction of the tracer of D-Flow FM (black) and of the particles released at the same instant in the same polygons, for the first 30 days after the release of 25 June 2026 (top) and of 11 January 2026 (bottom). The particle runs differ in the vertical diffusivity, from the k-ε model or constant, in the grid of the currents, 40 or 15 m, and in the vertical velocity of FM, left out except where stated. The run on the grid of 15 m covers ten days. The dashed grey line marks 1/e.*

The particles follow the configuration of [harbour_renewal_particles.md](harbour_renewal_particles.md), Sections 2 to 4, over the window from 25 June to 25 July 2026, 1441 instants at 30 minutes, with one change. The vertical diffusivity is read at every instant and grid point from the field of the k-ε model, written to the currents file as the tracer diffusivity of Section 1 and interpolated onto the fixed depths as the velocity, and the random walk of OpenDrift applies the scheme of Visser (1997), which corrects for the gradient of the diffusivity.

| Harbour | Method | 1 d | 2 d | 3 d | 5 d | 7 d | 10 d | 20 d | τ, r = 1/e (d) |
|---|---|---|---|---|---|---|---|---|---|
| Grand Harbour | tracer | 0.71 | 0.52 | 0.34 | 0.20 | 0.13 | 0.05 | 0.00 | 2.8 |
| Grand Harbour | particles, Kz of k-ε, 40 m | 0.77 | 0.58 | 0.45 | 0.35 | 0.35 | 0.21 | 0.06 | 4.8 |
| Grand Harbour | particles, Kz of k-ε, 15 m | 0.76 | 0.57 | 0.44 | 0.34 | 0.33 | 0.20 | | 4.1 |
| Grand Harbour | particles, Kz 10⁻⁴ m²/s | 0.77 | 0.57 | 0.41 | 0.28 | 0.26 | 0.20 | 0.05 | 3.7 |
| Grand Harbour | particles, Kz 10⁻² m²/s | 0.87 | 0.79 | 0.70 | 0.61 | 0.54 | 0.43 | 0.26 | 12.5 |
| Marsamxett | tracer | 0.49 | 0.29 | 0.17 | 0.06 | 0.04 | 0.01 | 0.00 | 1.5 |
| Marsamxett | particles, Kz of k-ε, 40 m | 0.53 | 0.38 | 0.30 | 0.21 | 0.20 | 0.06 | 0.01 | 2.2 |
| Marsamxett | particles, Kz of k-ε, 15 m | 0.54 | 0.39 | 0.30 | 0.22 | 0.21 | 0.07 | | 2.2 |
| Marsamxett | particles, Kz 10⁻⁴ m²/s | 0.53 | 0.36 | 0.25 | 0.14 | 0.11 | 0.03 | 0.00 | 1.9 |
| Marsamxett | particles, Kz 10⁻² m²/s | 0.74 | 0.63 | 0.53 | 0.38 | 0.33 | 0.20 | 0.06 | 5.5 |

*Remaining fraction by days after the release of 25 June 2026 00:00 UTC.*

In the summer run the vertical diffusivity of the model inside the harbours is confined to the upper few metres of a stratified column, and in the winter run it reaches 10⁻³ to 10⁻² m²/s over the upper 10 m.

| Depth below the surface (m) | Summer, 10 / 50 / 90 % (m²/s) | Winter, 10 / 50 / 90 % (m²/s) |
|---|---|---|
| 0.5 | 1 × 10⁻⁴ / 4 × 10⁻⁴ / 9 × 10⁻⁴ | 6 × 10⁻⁴ / 1.4 × 10⁻³ / 2.8 × 10⁻³ |
| 2 | 1 × 10⁻⁶ / 5 × 10⁻⁵ / 1.6 × 10⁻³ | 1.4 × 10⁻³ / 3.7 × 10⁻³ / 8.7 × 10⁻³ |
| 4 | 1 × 10⁻⁶ / 1 × 10⁻⁶ / 3 × 10⁻⁴ | 7 × 10⁻⁴ / 4.9 × 10⁻³ / 1.3 × 10⁻² |
| 8 | 1 × 10⁻⁶ / 1 × 10⁻⁶ / 3 × 10⁻⁶ | 1 × 10⁻⁵ / 3.3 × 10⁻³ / 1.6 × 10⁻² |
| 16 | 1 × 10⁻⁶ / 1 × 10⁻⁶ / 2 × 10⁻⁶ | < 10⁻⁵ / 1.3 × 10⁻⁴ / 1.2 × 10⁻² |

*Percentiles of the vertical tracer diffusivity at grid points of the Grand Harbour deeper than the given depth, every third hour over the 30 days of each particle run. Marsamxett shows the same structure.*

Below some 4 m the diffusivity of the summer run stays at the background of 10⁻⁶ m²/s in the median, so the particles under the field of the model behave as those under the constant 10⁻⁴ m²/s and remain within 0.09 of them in the remaining fraction. The constant 10⁻² m²/s, the upper bound of the estimate of July 2025, lies one to two orders of magnitude above the summer field over most of the column and lengthens the e-folding time by a factor of 2.5 to 2.6. The particles under the field of the model follow the tracer within 0.04 to 0.08 over the first three days, and from the third to the tenth day they remain 0.05 to 0.22 above it, the difference being largest during the pause of the decay from the fifth to the eighth day.

On a grid of 0.00015 degrees, about 14 by 17 m, which holds the narrow inlets at the resolution of the 15 m cells of mesh v03, with 9118 seeded columns in the Grand Harbour and 6364 in Marsamxett against 1279 and 895, the remaining fraction over the first ten days stays within 0.02 of that on the grid of 40 m, so the resolution of the inlets by the grid of the currents does not account for the difference from the tracer.

Two differences of method remain, acting in opposite directions, and neither is quantified here. The tracer is subject to the numerical diffusion of the advection scheme in addition to the horizontal diffusivity, which spreads the water held at the heads of the inlets into the flow that leaves and would shorten its renewal. The particles are advected by currents sampled every 30 minutes, which do not resolve the fundamental mode of the Grand Harbour at 23 minutes ([longwave_sweep.md](longwave_sweep.md)) or other oscillations of the exchange at the mouths shorter than one hour, whereas the tracer is advected at the time step of the model. Oscillating exchange at a mouth renews a basin through the mixing of the water carried out on one phase with that of the sea before it returns, and its omission would lengthen the renewal of the particles.

## 4. Particles over the winter release

![Particles of the winter and summer releases at four instants](../figures/renewal_positions_2026.png)

*Particles released in the Grand Harbour (red) and in Marsamxett (blue) at all depths, under the vertical diffusivity of the k-ε model, at the release and after 2, 5 and 10 days, for the winter release of 11 January 2026 (top) and the summer release of 25 June 2026 (bottom). The polygons of the two harbours are drawn in black.*

| Harbour | Method | 1 d | 2 d | 3 d | 5 d | 10 d | 20 d | 30 d |
|---|---|---|---|---|---|---|---|---|
| Grand Harbour | tracer | 0.87 | 0.57 | 0.35 | 0.24 | 0.14 | 0.02 | 0.01 |
| Grand Harbour | particles, Kz of k-ε | 0.88 | 0.77 | 0.77 | 0.76 | 0.70 | 0.56 | 0.53 |
| Grand Harbour | particles, Kz of k-ε, with w of FM | 0.94 | 0.93 | 0.92 | 0.92 | 0.85 | 0.55 | 0.52 |
| Grand Harbour | particles, Kz 10⁻⁴ m²/s | 0.95 | 0.93 | 0.91 | 0.88 | 0.84 | 0.73 | 0.69 |
| Marsamxett | tracer | 0.80 | 0.29 | 0.14 | 0.08 | 0.03 | 0.00 | 0.00 |
| Marsamxett | particles, Kz of k-ε | 0.83 | 0.79 | 0.76 | 0.77 | 0.71 | 0.57 | 0.45 |
| Marsamxett | particles, Kz of k-ε, with w of FM | 0.90 | 0.88 | 0.64 | 0.62 | 0.62 | 0.10 | 0.01 |
| Marsamxett | particles, Kz 10⁻⁴ m²/s | 0.90 | 0.90 | 0.88 | 0.88 | 0.87 | 0.71 | 0.43 |

*Remaining fraction by days after the release of 11 January 2026 00:00 UTC, grid of 40 m.*

Over the first day the particles follow the tracer, and from the second day onward the tracer continues to fall while the particles stay above 0.7 for ten days and above 0.4 after 30, although they are not held at rest, since fewer than 1 per cent of those still active move less than 5 m in a day on the 2nd, 5th and 10th days, and 0.5 to 4 per cent lie within 5 cm of the surface, the median depth being 4 to 6 m. Over the first two days they gather instead in narrow bands along the shores of both harbours and at the heads of Msida Creek, Pietà Creek, Marsa and the creeks of the Grand Harbour, where they remain. In summer the same release spreads over the harbours and leaves through the mouths.

The file of currents read by the particles holds no instant with zero velocity inside the harbours, and its daily mean speed at 0.5 m in Marsamxett is 0.03 to 0.17 m/s in winter against 0.03 to 0.07 m/s in summer. In a release of 216 particles at 1 m in Marsamxett on 13 January 2026, followed for two days without diffusion and with the velocity at each particle written out, no particle receives zero velocity, and within four hours the median speed at the particles falls to 0.02 m/s while the median over the seeding points is 0.045 m/s. The particles therefore move into the places where the horizontal flow is weak and converges.

Under the field of the k-ε model, one to two orders of magnitude above the summer field over the upper 10 m, the particles leave the harbours faster than under the constant 10⁻⁴ m²/s, and the random walk of OpenDrift corrects for the gradient of the diffusivity (Section 3), so that an accumulation in the layers of weak mixing is not expected, and the vertical diffusivity does not account for the retention. The interpolated vertical velocity of FM does not restore the exchange. With it the remaining fraction falls in steps, a quarter to a third of the volume of a harbour within a few hours followed by days of constancy, which is not a physical exchange and is not interpreted.

In a three-dimensional circulation the horizontal velocity at a fixed depth does not conserve volume by itself, the convergence at one depth being balanced by the vertical velocity. Under the wind of the winter window a circulation that carries water downwind at the surface, down along the shore and back at depth would be expected in the harbours, and the tracer, advected by all three components of the model, follows such a path, which has not been mapped here. Particles advected by the horizontal velocity alone collect where it converges, which is consistent with the retention, and the vertical velocity interpolated from the σ layers onto fixed depths is not consistent with the interpolated horizontal components ([harbour_renewal_particles.md](harbour_renewal_particles.md), Section 4). In summer, under a mean wind of 4 m/s and a stratified column, the two methods agree over the first days, which suggests a weaker convergence. The plateau of the particle estimate of July 2025 under the north-westerly of 10 to 13 m/s ([harbour_renewal_particles.md](harbour_renewal_particles.md), Section 6) is likely to be of the same kind.

## 5. Renewal time by season

| Season | Grand Harbour, τ (d) | Marsamxett, τ (d) | Basis |
|---|---|---|---|
| Summer 2026 | 2.8 to 4.8 | 1.5 to 2.2 | tracer and particles under the diffusivity of the k-ε model |
| Winter 2026 | 2.8, fitted 5.9 | 1.8, fitted 3.2 | tracer alone |

*τ is the time at which the remaining fraction first falls below 1/e after a single release in each season. The fitted value is τ_fit of Section 2.*

The renewal times rest on one release per season and on the wind of ERA5, which over the inner basins is likely too strong by a factor of 1.55 to 1.74 ([porto_stations_dataset.md](porto_stations_dataset.md)). The summer range bounds the renewal of a whole harbour between a tracer subject to numerical diffusion and particles that do not see the exchange at periods below one hour. In winter the particles are not a valid estimate, and the tracer of the winter run is subject to the spurious vertical velocity on the transition triangles of Marsamxett and of the mouth of the Grand Harbour during the episodes of westerly wind ([harbour_renewal_particles.md](harbour_renewal_particles.md), Section 10, item 7). The renewal by inlet requires releases by inlet, which the native tracers of the runs do not provide and the offline tracers of Section 6 do, and its dependence on the sequence of wind requires releases at other dates.

## 6. Renewal by inlet from offline tracers

D-Water Quality was run offline on the hydrodynamics written by both renewal runs every 30 minutes and merged by `waqmerge` on simit-server (`build_renewal_waq.py --regions inlets`, `renewal_waq_inlets.py`). One conservative tracer is released in each of seven inlets and one in the remainder of each harbour, at the instant of the FM release and with the same concentration of 1 over the whole column, and a last tracer stands for the sea. The polygons of the inlets are those of `renewal_polygons.py`, a face belonging to the first polygon that contains its centre, and the remainder of the Grand Harbour holds the main channel and Rinella Creek. French Creek and Dockyard Creek carry their local names, the Dockyard and Cospicua, alongside the nautical ones. Horizontal transport uses scheme 24 with a step of 5 minutes and a constant horizontal dispersion of 1 m²/s, and the vertical dispersion is the vertical diffusion file of the FM output through the process VertDisp.

| Region | Own region, summer | Own region, winter | Harbour, summer | Harbour, winter |
|---|---|---|---|---|
| Msida Creek | 1.0 | 1.4 | 3.8 | 3.3 |
| Pietà Creek | 0.6 | 0.9 | 2.8 | 2.6 |
| Manoel Island | 0.8 | 1.3 | 2.9 | 2.3 |
| Marsamxett, remainder | 0.4 | 0.9 | 0.9 | 1.7 |
| Marsa | 2.5 | 1.9 | 6.5 | 9.8 |
| French Creek (Dockyard) | 1.8 | 0.8 | 5.7 | 6.8 |
| Dockyard Creek (Cospicua) | 1.1 | 1.1 | 3.9 | 6.1 |
| Kalkara Creek | 0.5 | 0.3 | 2.3 | 2.6 |
| Grand Harbour, remainder | 1.6 | 1.8 | 3.0 | 3.2 |

*Time in days at which the tracer of each region first falls below 1/e of its initial mass, inside its own polygon and inside the harbour that holds it. Release on 25 June 2026 in summer and on 11 January 2026 in winter, horizontal dispersion 1 m²/s.*

![Fraction of each inlet tracer left in its own region, summer and winter](../figures/waq_inlets_2026.png)

*Fraction of the initial mass of each region tracer left inside its own polygon over the first ten days, the regions of Marsamxett in solid and those of the Grand Harbour in dashed lines, on a logarithmic scale. The dashed grey line marks 1/e.*

The time in the own polygon, 0.3 to 2.5 days, measures the exchange of an inlet with the rest of its harbour, and the time in the harbour measures the departure of the water of the inlet to the sea. In both seasons the water of Marsa remains longest in the Grand Harbour, 6.5 days in summer and 9.8 days in winter, followed by that of French Creek, and the water of Kalkara Creek, near the mouth, leaves within 2.3 to 2.6 days. In Marsamxett the water of Msida Creek remains longest, 3.3 to 3.8 days, against 2.3 to 2.9 days for Pietà Creek and Manoel Island. The inner inlets of the Grand Harbour retain their water longer in winter than in summer, by 1.1 to 3.3 days in the harbour, while those of Marsamxett change by less than a day. In winter the tracers of Marsa and of the remainder of the Grand Harbour fall below 1/e of their own polygons within two days and then decay slowly, holding 8 and 11 per cent of their mass after ten days.

Summed over the regions of a harbour, the offline tracers reach 1/e after 3.8 days in the Grand Harbour and 2.3 days in Marsamxett in summer, against 2.7 and 1.5 days for the FM tracers, and after 3.9 and 2.1 days in winter, against 2.8 and 1.8 days. The ratio of the FM time to the offline time is 0.72 for the Grand Harbour in both seasons, and 0.65 in summer and 0.85 in winter for Marsamxett, so that the absolute times of the table are likely overstated by a factor of that order. The ordering of the inlets would be less sensitive to that departure than their absolute values, which has not been tested.

The mean of the sum of the tracers over the wet volume of the domain remains within 0.001 of 1 over the first three days and reaches 1.016 after 80 days in summer and 1.018 after 45 days in winter. The sum departs locally by up to 10 to 19 times its value in the deep layers of domain B offshore, away from the harbours. In the seasonal runs of StagnoneDT under the same scheme the sum rose to 1.09 over 92 days.

## 7. Offline transport against the FM tracers

The departure of Section 6 was examined over the first six days of the summer release with the harbour tracers alone, one per harbour as in FM, under variants of the offline transport.

| Offline transport | τ GH (d) | τ MX (d) | GH, 1 d | MX, 1 d | GH, 3 d | MX, 3 d | GH, 5 d | MX, 5 d |
|---|---|---|---|---|---|---|---|---|
| FM tracers | 2.73 | 1.49 | 0.713 | 0.491 | 0.335 | 0.173 | 0.198 | 0.064 |
| Constant 0.1 m²/s | 3.31 | 1.78 | 0.739 | 0.526 | 0.386 | 0.218 | 0.252 | 0.092 |
| Constant 1 m²/s | 3.81 | 2.31 | 0.771 | 0.578 | 0.433 | 0.278 | 0.279 | 0.127 |
| Constant 1 m²/s, scheme 15 | 3.80 | 2.32 | 0.771 | 0.580 | 0.432 | 0.278 | 0.275 | 0.128 |
| Constant 10 m²/s | 2.71 | 1.55 | 0.697 | 0.489 | 0.325 | 0.160 | 0.158 | 0.049 |
| FM diffusivity field | 3.07 | 1.69 | 0.731 | 0.517 | 0.373 | 0.203 | 0.243 | 0.082 |

*Remaining fraction of the tracers of the Grand Harbour (GH) and Marsamxett (MX) 1, 3 and 5 days after 25 June 2026, and time τ to 1/e, under scheme 24 unless stated. The FM diffusivity field is the time mean of `mesh2d_diu` over 25 June to 1 July 2026, applied to each exchange by `build_waq_dispersion.py`.*

![Remaining fraction of the harbour tracers, FM and offline variants, summer](../figures/waq_dispersion_2026.png)

*Remaining fraction of the tracers of the two harbours over the first six days of the summer release, for the FM tracers (black) and four variants of the horizontal dispersion of the offline transport, on a logarithmic scale. The dashed line marks 1/e.*

FM mixes its tracers horizontally with a diffusivity equal to the background `dicouv` of 0.1 m²/s plus a Smagorinsky term that grows with the size of the cell. Written to the map by `Wrimap_horizontal_diffusivity_diu`, it is some 0.11 m²/s inside the harbours and, over the sea, 0.4 m²/s in the median and 2 m²/s in the mean, with a 99th percentile of 34 m²/s on the cells of 1920 m. The value of 0.1 m²/s and the Smagorinsky coefficient of 0.2 are the defaults that the graphical interface assigns to a new FlowFM model, and the constant of 1 m²/s of Section 6 rests on its order of magnitude alone. The empirical relation of Okubo (1971) between diffusivity and scale gives 0.005 m²/s at 15 m, 0.05 m²/s at 120 m and 1.2 m²/s at 1920 m.

The integration scheme, implicit upwind of first order (scheme 15) or flux corrected (scheme 24), changes the remaining fraction by 0.004 or less. Hydrodynamics written every 5 minutes in place of 30 minutes leave the result of a three-day run unchanged. The vertical diffusion file holds the eddy viscosity of the k-ε model at the lower interface of each segment, which equals the vertical diffusivity of the FM tracers apart from the background `Dicoww` of 10⁻⁶ m²/s, and adding that background leaves the remaining fraction of the first day unchanged. The vertical transport is therefore not taken to account for the departure.

The response to the horizontal dispersion is not monotonic. A constant of 1 m²/s renews the harbours more slowly than one of 0.1 m²/s, and a constant of 10 m²/s more quickly, the latter matching the time to 1/e of FM within 0.06 days with a different shape, the remaining fraction lying 0.01 to 0.02 below that of FM over the first three days and 0.04 below it after the fifth. The diffusivity field of FM, the choice consistent with the FM tracers, removes some 40 per cent of the departure in the Grand Harbour and 30 per cent in Marsamxett relative to the constant of 0.1 m²/s, and leaves the offline time to 1/e longer than that of FM by 12 to 13 per cent, a ratio of 0.89 for the Grand Harbour and 0.88 for Marsamxett. The remaining part is consistent with a difference between the advection of the tracers in FM and the scheme of D-Water Quality, or with the variation in time of the diffusivity, which a mean over six days does not represent. Neither has been tested.

## 8. Currents at the BLUE buoy and over domain B

The renewal times of Sections 2 to 7 rest on the exchange between the harbours and the sea off their mouths, and the BLUE buoy, 3.7 km off the Grand Harbour, is the only record of the current at that approach ([blue_buoy_dataset.md](blue_buoy_dataset.md)). The station `blue_buoy` of both runs was averaged hourly on each σ layer on simit-server and interpolated to fixed depths of 1 to 30 m below the surface (`blue_currents_2026.py`), the current sensor of the buoy measuring at the surface (A. Gauci, personal communication), so that the comparison at 1 m is the one that applies and the deeper levels show how the agreement varies with depth. The buoy enters as the hourly and daily mean of the retained ten-minute values of `data/processed/blue_buoy_10min.csv`, and CMEMS as its daily field at the wet cell nearest the buoy. The windows are those of the tracer legs, 25 June to 15 September and 11 January to 1 March 2026. The sea temperature of the buoy is missing throughout 2026, the sensor being out of operation, so the comparison holds the current alone.

Each vector series is summarised by its complex correlation with the buoy (Kundu, 1976), whose magnitude, between 0 and 1, measures the agreement of the fluctuations of both components together, and whose phase is the mean angle by which the modelled vector is turned from the observed one, positive anticlockwise.

| At the buoy | Depth (m) | Complex correlation, hourly | Complex correlation, daily | Bias u, v (m/s) | Mean speed (m/s) |
|---|---|---|---|---|---|
| Summer, renewal run (Riemann boundary) | 1 | 0.23 | 0.23 | −0.07, +0.10 | 0.16 |
| Summer, renewal run | 20 | 0.05 | 0.07 | −0.09, +0.11 | 0.10 |
| Summer, CMEMS | 1 | | 0.54 | 0.00, +0.04 | 0.08 |
| Summer, CMEMS | 20 | | 0.17 | −0.01, +0.07 | 0.04 |
| Summer, buoy | | | | | 0.12 |
| Winter, renewal run | 1 | 0.06 | 0.06 | +0.04, +0.03 | 0.21 |
| Winter, CMEMS | 1 | | 0.06 | −0.01, +0.06 | 0.11 |
| Winter, buoy | | | | | 0.13 |

*Statistics over 25 June to 15 September (summer, 1969 hours and 83 days) and 11 January to 1 March 2026 (winter, 1117 hours and 50 days). The daily statistics of the model use its daily mean.*

![Current at the BLUE buoy in the summer and winter runs of 2026, with CMEMS](../figures/blue_currents_2026.png)

*Eastward and northward current at the BLUE buoy over the summer (upper two panels) and winter (lower two panels) tracer legs. Buoy hourly (grey) and daily (black), model daily at 1 m (blue) and 20 m (orange), CMEMS daily at 1 m (green, dashed).*

In summer both the model and CMEMS agree with the buoy best near the surface, the complex correlation of CMEMS falling from 0.54 at 1 m to 0.20 at 10 m and 0.17 at 20 m, which suggests that the current is measured within the upper few metres. The agreement of the model is lower than that of CMEMS over the whole season, and its departure is concentrated in one period.

| Summer, daily means at 1 m | Buoy u, v (m/s) | Model u, v | CMEMS u, v | Complex correlation, model | Complex correlation, CMEMS |
|---|---|---|---|---|---|
| 25 June to 20 July | +0.04, −0.11 | +0.03, −0.05 | +0.05, −0.08 | 0.58 | 0.73 |
| 21 July to 17 August | +0.05, −0.12 | −0.13, +0.11 | +0.03, −0.04 | 0.57 | 0.34 |
| 18 August to 14 September | +0.02, −0.05 | −0.01, −0.03 | +0.03, −0.04 | 0.38 | 0.64 |

From 21 July to 17 August the model carries a north-westward flow of some 0.2 m/s at the buoy from 1 to 20 m, against the south-eastward flow of the buoy and a weak flow in CMEMS. Its daily fluctuations still follow the buoy at 0.57, so the departure lies in the mean flow and not in the response to the wind. The tracers of both harbours fall below 1/e within 2.8 days of the release of 25 June (Section 2), inside the first period, in which the model is closest to the buoy.

The run with the level prescribed at the boundary from 15 June (`v03_3d20s_0615_0711_uv_thd_wlb_2026`, [drifters_2026_dataset.md](drifters_2026_dataset.md), Section 5) ends on 11 July and covers the first period alone.

| 25 June to 11 July, at 1 m | Complex correlation, hourly | Complex correlation, daily | Correlation of v, hourly | Bias u, v (m/s) | Mean speed (m/s) |
|---|---|---|---|---|---|
| Renewal run, Riemann boundary | 0.48 | 0.62 | 0.55 | +0.02, +0.02 | 0.14 |
| Level prescribed from 15 June | 0.67 | 0.74 | 0.72 | +0.03, +0.01 | 0.20 |
| CMEMS | | 0.89 | | −0.01, +0.06 | 0.09 |
| Buoy | | | | | 0.15 |

The prescribed level raises the agreement with the fluctuations at the buoy, the mean biases of both runs being small over that period, and carries a mean speed a third above the buoy, as along the July drifter tracks, where it carries −0.30 m/s against −0.24 m/s observed.

In winter the model and CMEMS agree with each other at a complex correlation of 0.77 and neither agrees with the buoy, 0.07 for both. The months of the winter leg are those in which isolated current speeds of 100 to 200 cm/s remain among the retained values of the buoy ([blue_buoy_dataset.md](blue_buoy_dataset.md), Section 3), and the largest departures, on 19 to 21 January and 3 to 5 February, coincide with such values. The winter record is therefore not used to judge the model until the cause of those values is known. On 3 February the ten-minute currents reach 0.6 to 2 m/s from 10 to 20 h under a significant wave height of 0.55 m, while the meteorological sensors of the buoy record nothing from 07:30 to 23:40 and the totals of the radar within 4 km of the buoy remain below 0.2 m/s in the hours either side, so that episode is taken as spurious. From 11 January to 2 February the buoy records a mean speed of 0.06 m/s against 0.28 m/s in the top layer of the model, and from 4 February to 1 March 0.14 against 0.18 m/s, and its median current for winds of 7 to 10 m/s rises from 4.7 to 11.7 cm/s across 3 February and remains of that order to October 2026, which suggests a change in the current meter on that day, to be confirmed with the group. The radar does not decide between the buoy and the model over the first period. The station of Ta' Barkat, 5.4 km from the buoy, holds no radials from 16 January to 5 February, and from its return its radials near the buoy fail the radial count test (RDCT_QC). In the 41 hours in which the totals of the remaining stations reach the buoy while the model carries an eastward current above 0.2 m/s, the radar gives a median of −0.05 m/s against a mean of 0.31 m/s in the model, too few hours, spread over nine days, for a conclusion.

The surface current of the summer run was averaged over the three periods on all partitions of the map output, and set against the CMEMS field at 1 m and the totals of the CALYPSO HF radar of quality flag 1 at the points valid in half of the hours or more (`summer_drift_map_2026.py`, `download_hfr_calypso.py --window sum26`).

![Mean surface current of the summer run, CMEMS and the HF radar over domain B, by period](../figures/summer_drift_map_2026.png)

*Mean current of the top layer of the summer run (first column), of CMEMS at 1 m (second), their difference (third) and of the HF radar at the surface (fourth), over 25 June to 20 July, 21 July to 17 August and 18 August to 14 September 2026, the model averaged over the faces in each cell of CMEMS. Shading is the speed of the mean vector, or of the difference vector in the third column, and the star marks the BLUE buoy.*

| Over the cells covered by the radar | Cells | Model u, v (m/s) | CMEMS u, v | Radar u, v |
|---|---|---|---|---|
| 25 June to 20 July | 82 | +0.13, −0.10 | +0.14, −0.10 | +0.04, −0.17 |
| 21 July to 17 August | 131 | +0.12, +0.03 | +0.11, −0.07 | +0.01, −0.08 |
| 18 August to 14 September | 88 | +0.15, −0.07 | +0.10, −0.09 | +0.03, −0.06 |

*Mean of each field over the cells of CMEMS where the model, CMEMS and the radar are all valid, mostly north of Gozo and Malta and, in the second period, south-west of Malta.*

Over the area covered by the radar, away from the buoy, the model loses its southward component in the second period alone, +0.03 m/s against −0.07 m/s in CMEMS and −0.08 m/s in the radar, while in the first and third periods it follows CMEMS within 0.02 to 0.05 m/s. Both the model and CMEMS carry an eastward component of 0.10 to 0.15 m/s that the radar does not show, 0.01 to 0.04 m/s, which is the direction of the shelf jet set against the drifters and the radar in July ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 5). In all three periods the top layer of the model holds a clockwise flow around the islands above 0.3 m/s on the slope west and south-west of Malta, absent from CMEMS, where the spurious currents of the slope were found in the first hindcast week ([hindcast_v03_first_week.md](hindcast_v03_first_week.md), Section 7), and is 3.7 to 4.4 °C colder than CMEMS in the mean over the domain, the cooling of the summer run under the Riemann boundary and stretched σ layers ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 6). Over the domain the southward component of the top layer falls short of CMEMS by about 0.1 m/s in all three periods, −0.02, +0.02 and +0.05 m/s against −0.12, −0.08 and −0.06 m/s, while the depth means agree within 0.02 m/s, so the missing flow lies in the upper layers.

The same quantities were summarised by their weekly medians over both tracer legs, eleven weeks in summer from 25 June and seven in winter from 11 January, from the map output of both runs and from the station `blue_buoy`, where the model enters through its top layer (`drift_weekly_2026.py`, `download_hfr_calypso.py --window win26 --totals-only`). The radar area is taken each week as the cells of CMEMS where the totals of quality flag 1 are valid in half of the hours or more, 42 to 140 cells, and the wind is that of the run at the station of the buoy. Medians take the place of means because the current of the buoy holds episodes of some hours above 1 m/s that the radar does not show (see above), and the buoy enters as the median of its hourly medians of the ten-minute values, the model at the station and the radar as the medians of their hourly values, CMEMS as the median of its daily fields and the model over the domain as the median of the hours at each face. Daily medians are formed in the same way over each day, for the top layer of the map output through `drift_weekly_2026.py --extract-daily`, and over the domain the spread within each week is given by the interquartile range of its daily values.

| Week from | Radar area, model v (m/s) | CMEMS v | Radar v | BLUE, model v | Buoy v | Domain, model − CMEMS v, top | Domain, model − CMEMS T, top (°C) | Wind u, v (m/s) |
|---|---|---|---|---|---|---|---|---|
| 25 June | −0.04 | −0.06 | −0.19 | −0.12 | −0.05 | +0.06 | −3.9 | +1.3, −2.1 |
| 2 July | −0.11 | −0.14 | −0.23 | −0.14 | −0.18 | +0.12 | −3.2 | +4.8, −1.9 |
| 9 July | −0.08 | −0.08 | −0.14 | +0.03 | −0.11 | +0.10 | −3.5 | +0.9, +0.3 |
| 16 July | +0.02 | −0.13 | −0.17 | 0.00 | −0.07 | +0.11 | −4.9 | +3.0, −0.6 |
| 23 July | +0.06 | −0.02 | −0.07 | +0.21 | −0.04 | +0.09 | −4.0 | −1.7, +0.9 |
| 30 July | +0.02 | −0.10 | −0.08 | +0.15 | −0.10 | +0.11 | −4.3 | +1.4, +0.3 |
| 6 August | +0.03 | −0.05 | −0.09 | +0.13 | −0.13 | +0.09 | −4.4 | +1.5, −1.7 |
| 13 August | −0.10 | −0.11 | −0.12 | −0.07 | −0.17 | +0.10 | −4.6 | +2.4, −1.0 |
| 20 August | −0.07 | −0.09 | −0.06 | +0.05 | +0.01 | +0.10 | −4.2 | +1.4, +0.3 |
| 27 August | −0.08 | −0.10 | −0.09 | −0.07 | −0.01 | +0.12 | −4.4 | +1.9, −0.9 |
| 3 September | −0.09 | −0.11 | −0.07 | −0.10 | −0.07 | +0.11 | −4.0 | +2.3, −1.5 |
| 11 January | +0.01 | −0.03 | +0.02 | +0.05 | −0.01 | +0.04 | +0.2 | +0.4, +2.7 |
| 18 January | +0.04 | −0.04 | −0.01 | −0.01 | −0.02 | +0.08 | 0.0 | +0.8, +4.7 |
| 25 January | −0.13 | −0.15 | −0.12 | −0.12 | −0.04 | +0.05 | 0.0 | +8.6, −1.5 |
| 1 February | −0.01 | 0.00 | −0.04 | −0.03 | −0.07 | +0.01 | −0.1 | +6.4, +0.2 |
| 8 February | −0.03 | −0.06 | −0.02 | −0.04 | −0.05 | +0.02 | 0.0 | +8.0, −0.7 |
| 15 February | −0.04 | −0.05 | −0.07 | −0.19 | −0.16 | 0.00 | 0.0 | +9.5, −4.9 |
| 22 February | +0.01 | −0.05 | −0.04 | −0.11 | −0.10 | +0.03 | −0.1 | +2.1, −0.1 |

*Weekly medians of the northward component v and of the temperature T. The domain columns are means over the cells of CMEMS within domain B of the weekly medians. The wind is the median of each component, u eastward and v northward.*

![Daily and weekly northward current of the 2026 renewal runs against CMEMS, the HF radar and the BLUE buoy](../figures/drift_weekly_2026.png)

*Daily mean temperature of the top layer and of CMEMS at the moored unit 12 against its sensor from 21 July and at BLUE from 25 June (dashed) in summer, and at BLUE in winter, the temperature sensor of the buoy being out of operation (first row), northward current over the area covered by the radar (second), at the BLUE buoy (third) and of the top layer over domain B (fourth), and eastward (fifth) and northward (sixth) wind at BLUE from the anemometer and from the ERA5 wind of the run, over the summer (left) and winter (right) tracer legs of 2026. In the second and third rows the solid lines are daily medians and the thin pale steps weekly medians, and in the wind rows the lines are daily medians. In the fourth row the points are weekly medians and the bands span the interquartile range of the daily values within each week. The shading marks 21 July to 17 August.*

In summer the top layer of the model falls short of the southward component of CMEMS over domain B by 0.06 to 0.12 m/s in every week from the first, and is 3.2 to 4.9 °C colder, while the depth means differ by 0.02 m/s or less. At the buoy the model departs from the observed southward flow from the week of 9 July, and carries a northward current of 0.13 to 0.21 m/s from 23 July to 12 August, against −0.04 to −0.13 m/s at the buoy. The daily medians place the model north of the buoy on each of the 21 days of that period, at 0.01 to 0.29 m/s against −0.26 to 0.00 m/s, so that the weekly departure is not carried by a few days, and over the domain the top layer falls short of CMEMS on every day of the leg, by 0.04 to 0.19 m/s. The largest departure falls in the week of 23 July, the only week of the leg with a wind towards the north-west, and the departure persists over the two following weeks of light wind. Over the radar area the model follows CMEMS over the first three weeks and departs from it from 16 July to 12 August, and in the first three weeks the radar holds a southward component 0.06 to 0.15 m/s stronger than both CMEMS and the model. In winter, with median wind speeds of 3.9 to 11.5 m/s mostly from the west, the model, CMEMS and the radar agree within 0.05 m/s over the radar area and follow the same changes from week to week, the top layer of the model falls short of CMEMS over the domain by 0.08 m/s or less, and its temperature is within 0.2 °C of CMEMS. At the buoy the weekly winter medians differ from the model by up to 0.08 m/s in either sense, without a persistent departure of the summer kind, and remain subject to the reservation on the winter record stated above. In the daily medians the model swings from +0.26 and +0.35 m/s on 19 and 20 January, under the easterly of storm Harry, to −0.27 to −0.32 m/s on 22, 23 and 25 to 27 January under the westerly that follows, while the buoy stays between −0.05 and +0.02 m/s, a contrast that the weekly medians conceal. Before 3 February the daily values of the model vary with a standard deviation of 0.19 m/s against 0.04 m/s at the buoy, and from 4 February with 0.12 against 0.08 m/s, in keeping with the weak response of the buoy to the wind before that date.

The departure of the surface flow is therefore confined to the stratified season, and coincides week by week with the cooling of the top layer, while in the mixed water column of winter neither appears. This suggests that the loss of the southward surface flow and the cooling of 4 °C are aspects of the same behaviour of the run under the Riemann boundary and stretched σ layers, whose mechanism remains open ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 6), and that at the approach to the harbours that loss turns into a reversed mean flow over about five weeks of July and August.

The comparison suggests that the summer run reproduces the wind-driven fluctuations of the current at the approach to the harbours and departs from the mean flow over weeks, most at the buoy from 23 July to 12 August, together with a surface layer colder than CMEMS and a spurious flow on the western slope, while the winter run follows CMEMS and the radar. The renewal times of the release of 25 June fall in the period in which the run is closest to the buoy. A release in August, or an analysis of the circulation over August, would rest on a mean flow at the mouths that the buoy does not support. Whether the prescribed level, which keeps the summer top layer within 1 to 2 °C of CMEMS, holds the flow at the buoy closer over its first weeks and overshoots the shelf current over longer ones, would hold it in August has not been tested.

## 9. Matters open

1. The horizontal dispersion of the offline tracers is treated by two tests before the renewal by inlet is reported. The first takes the diffusivity field of FM, which requires a field for the winter run, from a short FM run that writes `mesh2d_diu`, and a repetition of both runs by inlet. The second keeps the present runs and scales the times by inlet with the ratio of their harbour, which in Marsamxett differs between the seasons (Sections 6 and 7).
2. The cause of the remaining departure of the offline tracers from FM, of 12 to 13 per cent under the diffusivity field, and of the non-monotonic response to the dispersion has not been identified.
3. The local departures of the sum of the offline tracers in the deep layers offshore have not been explained, although they do not reach the harbours over the periods considered.
4. The share of numerical diffusion in the renewal by FM tracers and the share of the sub-hourly exchange missing from the particles are not separated.
5. The sensitivity to the wind over the inner basins, a factor of 0.6 to 1 on the wind of ERA5, remains to be bounded.
6. The north-westward mean flow of the summer run at the BLUE buoy from 23 July to 12 August and the loss of the southward surface flow over domain B, present in every summer week together with the cooling of the top layer and absent in winter, are not explained, nor is it known whether a prescribed level would remove them over the length of the run (Section 8).
7. The isolated large current speeds of the buoy over the winter leg, and its weak response to the wind before 3 February 2026, prevent a judgement of the winter run against it until their cause is known, and the radar does not cover that period near the buoy (Section 8). The change in early February is attributed provisionally by the group to maintenance of the buoy, which remains to be confirmed.

## References

Okubo, A. (1971). Oceanic diffusion diagrams. Deep-Sea Research 18, 789–802.

Kundu, P. K. (1976). Ekman veering observed near the ocean bottom. Journal of Physical Oceanography 6, 238–242.

Visser, A. W. (1997). Using random walk models to simulate the vertical distribution of particles in a turbulent water column. Marine Ecology Progress Series 158, 275–281.
