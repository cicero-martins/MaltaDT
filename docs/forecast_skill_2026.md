# Skill of the daily forecast, 29 November to 16 December 2026

*Computed by `scripts/forecast_skill_2026.py`, whose extraction step reads the forecast cycles on simit-server and writes `outputs/forecast_skill_2026/<case>.nc`. Statistics in `data/processed/forecast_skill_2026.csv`, not versioned, and the figure `figures/forecast_skill_2026.png`.*

The daily chain (`scripts/run_forecast_cycle.py`) runs each cycle D from D−2 to D+2 on domain B, restarted from the cycle of the day before, with the CMEMS analysis-forecast fields at the boundary and the open-data forecast of ECMWF IFS at the surface, in the working configuration of 20 stretched sigma layers and the Riemann boundary. The first cycle, of 30 November, started from rest on 25 November with the CMEMS temperature and salinity, and the cycles from 9 December run on mesh v03m, whose bed level is the median of the 10 m survey over the area of each node ([autotimestep_level_spikes.md](autotimestep_level_spikes.md)). Fourteen cycles to 16 December completed. Those of 2 and 7 December failed, the first on mesh v03f and the second at the check of the water level, and that of 11 December was not run, so that each lead day lacks three or four days of the period.

## 1. Observations and method

Each hour is covered by up to four cycles, at lead days −2 and −1, forced by the most recent IFS fields, and 0 and +1, the forecast proper. The cycles of each lead day are joined into one hourly series and compared with four records.

| Record | Position | Variable | Reference |
|---|---|---|---|
| Unit 12, the moored drifter off St Paul's Bay | 36.006 N, 14.431 E, in 50 m of water | sea surface temperature of the sensor, hourly mean | top layer of the face nearest the mooring, 0.18 km away, and the hourly CMEMS surface temperature |
| BLUE buoy | 14.5388 E, 35.9294 N | current of the buoy at the surface, cm/s | top layer of the station `blue_buoy` |
| BLUE buoy | same | wind, from the speed and the direction from which it blows | IFS wind at the station |
| HF radar CALYPSO, radials of Ta' Barkat | bin at 6.04 km and 344°, 0.6 km from BLUE | radial current, first metre | projection of the model, CMEMS and BLUE on 344° |

The sea temperature sensor of BLUE has been out of operation since November 2025 ([blue_buoy_dataset.md](blue_buoy_dataset.md)), so temperature is scored at unit 12 alone. The current sensor of BLUE measures at the surface (A. Gauci, personal communication), and the top layer of the model, 1.0 m thick in 104 m of water at the buoy, is the level of comparison. Bias is model minus observation, and the standard deviation ratio is that of the model to the observation.

## 2. Results

| Variable | Source | Lead D−2 | Lead D−1 | Lead D | Lead D+1 |
|---|---|---|---|---|---|
| Temperature at unit 12, bias (°C) | model | −0.40 | −0.39 | −0.39 | −0.42 |
| | CMEMS | +0.18 | +0.21 | +0.21 | +0.20 |
| Temperature at unit 12, r | model | 0.94 | 0.89 | 0.88 | 0.88 |
| | CMEMS | 0.96 | 0.96 | 0.96 | 0.96 |
| Eastward current at BLUE, r / std ratio | model | 0.48 / 2.5 | 0.55 / 2.7 | 0.51 / 3.5 | 0.56 / 3.0 |
| Northward current at BLUE, r / std ratio | model | 0.36 / 1.9 | 0.42 / 2.3 | 0.48 / 2.5 | 0.37 / 2.3 |
| Eastward wind at BLUE, r / std ratio | IFS | 0.96 / 0.89 | 0.97 / 0.90 | 0.95 / 0.90 | 0.95 / 0.99 |
| Northward wind at BLUE, r / std ratio | IFS | 0.71 / 0.77 | 0.68 / 0.76 | 0.67 / 0.70 | 0.69 / 0.73 |

Hourly values, 293 to 336 hours for each lead. The CMEMS rows are computed over the same hours as the model at each lead.

![Daily forecast against unit 12 and BLUE](../figures/forecast_skill_2026.png)

*Top-layer temperature at the face nearest unit 12, at lead days D−1 and D+1, with the sensor and the hourly CMEMS surface temperature (a). Northward current in the top layer at the BLUE station with the current recorded by the buoy (b). Northward wind of IFS at the station with the anemometer of the buoy (c). Gaps in the model series are the days without a completed cycle.*

Daily means at lead D−1, in °C.

| Day | Model | Sensor | CMEMS | Model − sensor | CMEMS − sensor | Model − CMEMS |
|---|---|---|---|---|---|---|
| 29 Nov | 19.58 | 19.74 | 19.97 | −0.16 | +0.23 | −0.39 |
| 2 Dec | 18.98 | 19.35 | 19.71 | −0.36 | +0.36 | −0.73 |
| 4 Dec | 18.55 | 19.13 | 19.44 | −0.58 | +0.31 | −0.89 |
| 9 Dec | 18.02 | 18.66 | 19.01 | −0.65 | +0.34 | −0.99 |
| 12 Dec | 18.32 | 18.62 | 18.56 | −0.29 | −0.05 | −0.24 |
| 15 Dec | 18.11 | 18.09 | 18.33 | +0.02 | +0.24 | −0.22 |

In the cycle started on 25 November the top layer at unit 12 stays within 0.1 °C of CMEMS for three days and falls below it by 0.4 °C on 29 November and 0.7 °C on 1 December.

### Speed and direction of the current at BLUE

Speed and direction are computed from the hourly mean components, the direction being that towards which the current flows, in degrees clockwise from north, which matches the direction column of the buoy (median difference 0°). The direction is compared over the hours in which both speeds exceed 0.05 m/s, below which the direction of the buoy is less reliable. The complex correlation and its veering angle follow Kundu (1976), the angle being that by which the model is turned from the observation, positive anticlockwise as in [harbour_renewal_2026.md](harbour_renewal_2026.md). The hourly surface current of CMEMS (`cmems_mod_med_phy-cur_anfc_4.2km-2D_PT1H-m`) is interpolated to the buoy after the coastal cells absent from the product take the nearest sea cell, as in `hfr_skill.py`, and is scored over the same hours as the model at each lead.

| | Source | Lead D−2 | Lead D−1 | Lead D | Lead D+1 |
|---|---|---|---|---|---|
| Mean speed, source / BLUE (m/s) | model | 0.14 / 0.09 | 0.14 / 0.08 | 0.15 / 0.08 | 0.15 / 0.08 |
| | CMEMS | 0.10 / 0.09 | 0.09 / 0.08 | 0.08 / 0.08 | 0.08 / 0.08 |
| Speed, r / std ratio | model | 0.24 / 1.9 | 0.28 / 2.2 | 0.45 / 2.3 | 0.32 / 2.4 |
| | CMEMS | 0.55 / 1.2 | 0.41 / 1.1 | 0.23 / 0.9 | 0.31 / 1.1 |
| Mean direction towards, source / BLUE | model | 194° / 175° | 174° / 176° | 156° / 173° | 160° / 175° |
| | CMEMS | 159° / 179° | 167° / 180° | 158° / 175° | 157° / 176° |
| Median absolute difference of direction | model | 30° | 25° | 35° | 29° |
| | CMEMS | 29° | 25° | 28° | 22° |
| Share of hours within 45° | model | 61 % | 71 % | 63 % | 74 % |
| | CMEMS | 72 % | 72 % | 71 % | 81 % |
| Complex correlation, magnitude / veering | model | 0.42 / −10° | 0.48 / −11° | 0.49 / +6° | 0.45 / +1° |
| | CMEMS | 0.67 / +6° | 0.61 / +3° | 0.57 / +10° | 0.67 / +6° |

### Radial current of the HF radar over BLUE

The totals of the CALYPSO radar hold 28 of the 504 hours at the cell nearest the buoy over the period, too few to score. The radials of Ta' Barkat (BARK), 5.4 km south-southeast of the buoy, cover it in the bin at 6.04 km and 344°, whose centre lies 0.6 km from the mooring, with 220 valid hours from 5 to 15 December under the tests of [hfr_calypso_validation.md](hfr_calypso_validation.md), every radial test passed except the average radial bearing test and the temporal derivative test passed or not performed. The radial velocity is positive away from the antenna, towards 344°, and the model, CMEMS and the buoy are projected on that azimuth. The radar measures the current of the first metre or so at 13.5 MHz (Capodici et al., 2019), so that the buoy and the radar are two measurements of the surface current at the same place, a point against a bin some 3 km across. The radials were taken from the ERDDAP server of the European HFR Node as a subset in text form, since the netCDF requests of the period were refused by the server.

| Component towards 344°, against the radar | Lead D−2 | Lead D−1 | Lead D | Lead D+1 |
|---|---|---|---|---|
| Hours | 162 | 177 | 185 | 173 |
| Model, bias / r / std ratio | −0.10 / 0.70 / 0.90 | −0.09 / 0.69 / 0.87 | −0.07 / 0.64 / 0.93 | −0.08 / 0.53 / 0.99 |
| CMEMS, bias / r / std ratio | +0.04 / 0.78 / 0.54 | +0.03 / 0.78 / 0.54 | +0.05 / 0.79 / 0.53 | +0.03 / 0.82 / 0.62 |
| BLUE, bias / r / std ratio | −0.01 / 0.79 / 0.38 | −0.01 / 0.80 / 0.32 | 0.00 / 0.73 / 0.37 | 0.00 / 0.68 / 0.39 |

Bias in m/s, positive towards 344°.

![Speed and direction of the current at BLUE in the daily forecast, with CMEMS and the HF radar](../figures/forecast_current_2026.png)

*Speed of the current in the top layer at the BLUE station at lead days D−1 and D+1, with the speed recorded by the buoy and the CMEMS surface current (a). Direction towards which the current flows over every hour, with open faint markers for the hours at 0.05 m/s or less (b). Component of the current towards 344°, away from Ta' Barkat, for the radial of the radar in the bin 0.6 km from the buoy, the buoy, CMEMS and the model (c). Hourly speed of the model at lead D−1 and of CMEMS against the buoy (d). Share of hours by direction for the buoy (e), the model at lead D−1 (f) and CMEMS (g), over the hours in which the speeds of the buoy and of the model exceed 0.05 m/s.*

### Area of the model about BLUE

The station of the history file takes one face of the model. The top-layer velocity of the faces within 4 km of the buoy was read from the partitioned maps at 30 minutes (`forecast_skill_2026.py --extract-area`), averaged to the hour with weights by face area, and compared for the face nearest the buoy, the faces within 0.5, 1 and 2 km of it, and the faces whose centres fall in the radar bin, 4.5 to 7.6 km from Ta' Barkat between 341.5 and 346.5°. Beyond 2 km the circle reaches the 15 m cells of the Grand Harbour mouth, whence the 4140 faces within 4 km against 89 within 2 km, so it serves as the extraction limit alone.

| Footprint, lead D−1 | Faces | Mean speed (m/s, BLUE 0.08) | Speed std ratio to BLUE | Complex correlation with BLUE | Radial bias against the radar (m/s) | Radial r | Radial std ratio |
|---|---|---|---|---|---|---|---|
| Nearest face | 1 | 0.143 | 2.24 | 0.48 | −0.09 | 0.69 | 0.87 |
| Within 0.5 km | 4 | 0.143 | 2.16 | 0.49 | −0.09 | 0.69 | 0.84 |
| Within 1 km | 14 | 0.130 | 1.96 | 0.48 | −0.07 | 0.69 | 0.75 |
| Within 2 km | 89 | 0.130 | 1.92 | 0.50 | −0.07 | 0.70 | 0.77 |
| Radar bin | 7 | 0.137 | 1.97 | 0.49 | −0.07 | 0.71 | 0.76 |

At lead D+1 the same footprints give a mean speed of 0.137 to 0.155 m/s, a speed ratio to the buoy of 1.98 to 2.36 and a radial correlation of 0.53 to 0.56.

![Radial component of the model top layer by footprint](../figures/forecast_current_area_2026.png)

*Component of the current towards 344°, away from Ta' Barkat, at lead D−1 for the face nearest BLUE, the area mean within 2 km and the mean over the faces of the radar bin, with the radial of the radar and the buoy, 4 to 16 December 2026.*

The area mean lowers the mean speed by about a tenth, the variance of the speed against the buoy from 2.2 to 1.9 times and the amplitude of the radial from 0.87 to 0.75 of that of the radar, and leaves the correlations unchanged. The largest effect falls in the event of 11 to 12 December, where the nearest face carries −0.3 to −0.45 m/s and the 2 km mean −0.2 to −0.37 m/s. The departure of the model from the buoy is therefore not a property of the face sampled, and the footprint of the radar, closer in scale to an area mean, gives the comparison with the radar a ratio of 0.75 to 0.86 rather than 0.87 to 0.99.

## 3. Reading

The temperature bias is −0.39 to −0.42 °C at every lead and the correlation of the current with the buoy stays between 0.36 and 0.56 and with the radar between 0.53 and 0.70, so that over two days the departures are those of the state carried from cycle to cycle and of the forcing rather than a loss of skill with the forecast horizon.

The temperature at unit 12 follows the cooling of the sensor from 20.2 to 18.1 °C at a correlation of 0.88 to 0.94, with a cold bias of 0.4 °C, while CMEMS is warmer than the sensor by 0.2 °C. The departure of the model from CMEMS grows from the cold start at about 0.1 °C a day to 1.0 °C on 9 December and falls to 0.2 to 0.3 °C from 12 December, when CMEMS itself cools towards the sensor. The growth from the cold start repeats, at a third to a half of the rate, the cooling of the top layer of the summer run, which reaches 4 to 6 °C in three weeks under the same boundary and layers ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 6). A smaller rate in a column mixed by winter cooling would be consistent with the mechanism proposed there, which depends on the stratification over the western slope, though the forecast alone does not test it.

At BLUE the mean northward current of the model, −0.075 to −0.084 m/s, is close to the −0.064 to −0.067 m/s recorded, while the mean speed of the top layer is 0.14 to 0.15 m/s against 0.08 m/s and its standard deviation two to three and a half times that of the record. The excess lies in the events of 10 to 12 and 14 to 15 December, when the top layer carries a southward current of 0.3 to 0.45 m/s against 0.1 to 0.2 m/s at the buoy. CMEMS matches the mean speed of the buoy and its standard deviation, at 0.08 to 0.10 m/s and a ratio of 0.9 to 1.2, and correlates with it better in direction, at a complex correlation of 0.57 to 0.67 against 0.42 to 0.49 for the model. Its speed carries a near-daily oscillation of 0.1 to 0.2 m/s from 25 November to 2 December that neither the buoy nor the model holds.

The two measurements of the surface disagree in amplitude and agree in the mean and in timing. Along 344° and over the 177 hours of lead D−1, the radial of the radar and the buoy have means of −0.06 and −0.07 m/s and a correlation of 0.80, while their standard deviations are 0.16 and 0.05 m/s for hourly values and 0.11 and 0.03 m/s for daily means. The spatial uncertainty that the radar files carry for the bin (ESPC) has a median of 0.03 m/s, so noise of the radar does not account for the difference, which persists at the daily scale. On 10 to 12 December the radar records −0.25 to −0.4 m/s, the buoy −0.1 to −0.2 m/s and the model −0.3 to −0.45 m/s. The model reproduces the amplitude of the radial, at a ratio of 0.87 to 0.99, CMEMS about half of it and the buoy a third. The model follows the timing of the radial less closely than the buoy and CMEMS, at a correlation of 0.53 to 0.70 against 0.68 to 0.82, and is displaced from it by −0.07 to −0.10 m/s, a southward component beyond that of both measurements. Whether the excess of the model over the buoy is a departure of the model therefore depends on which of the two surface measurements holds the amplitude of the current, and the response of the current meter of the buoy, together with the units of its current, which the file does not state, remains to be confirmed with the group. The same contrast appears in the winter renewal run, whose daily current at the buoy varies with a standard deviation of 0.19 m/s against 0.04 m/s before 3 February ([harbour_renewal_2026.md](harbour_renewal_2026.md), Section 8).

The direction agrees within 45° in 61 to 74 per cent of the hours with a current, against 71 to 81 per cent for CMEMS, with a median difference of 25 to 35° and of 22 to 29°. The buoy records the current towards 160 to 200° in most hours, while the model and CMEMS both place it towards 135 to 160°, so the surface fields lie 20 to 40° anticlockwise of the buoy. With the sensor at the surface the rotation is not one of depth, and the radar, which gives one component, does not separate an offset of direction in the record of the buoy from a departure common to the model and CMEMS. The departures of the model beyond 90° fall on 29 November to 1 December, four to six days after the cold start, when it flows towards the northwest and the buoy towards the south, and on 13 December, when it reverses northward for some hours between the two events, a reversal that the radial records as +0.1 to +0.25 m/s towards 344°.

The IFS wind reproduces the eastward component at a correlation of 0.95 to 0.97 and the northward one at 0.67 to 0.71, with a mean speed of 0.86 (lead D−1) to 0.94 (lead D+1) of that of the anemometer. The northward component misses part of the northerly maxima of 8 and 15 December. Over the drifter windows of 2026 the IFS wind was 0.88 to 0.94 of that recorded at BLUE, so the ratio is of the same order.

## 4. Matters open

1. The cooling of the model against CMEMS in the first two weeks after the cold start sets the temperature skill of the forecast. The chain of restarts carries the drift forward, so a periodic reinitialisation of temperature and salinity from CMEMS, or a relaxation towards it, would bound it at the cost of the continuity of the state. Neither has been tested.
2. The amplitude of the current of BLUE is a third of that of the radial of Ta' Barkat and its direction 20 to 40° clockwise of the model and CMEMS, both measurements being at the surface. The response and the units of the current meter of the buoy are to be confirmed with the group, and a period with totals over the buoy would give the second component of the radar.
3. The comparison is to be repeated as the record of unit 12 and of BLUE extends, and a series of at least a month without failed cycles would separate the drift of the state from the events of wind.

## References

Capodici, F., Cosoli, S., Ciraolo, G., Nasello, C., Maltese, A., Poulain, P.-M., Drago, A., Azzopardi, J., Gauci, A. (2019). Validation of HF radar sea surface currents in the Malta-Sicily Channel. *Remote Sensing of Environment*, 225, 65–76.

Kundu, P. K. (1976). Ekman veering observed near the ocean bottom. *Journal of Physical Oceanography*, 6(2), 238–242.
