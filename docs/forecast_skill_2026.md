# Skill of the daily forecast, 29 November to 16 December 2026

*Computed by `scripts/forecast_skill_2026.py`, whose extraction step reads the forecast cycles on simit-server and writes `outputs/forecast_skill_2026/<case>.nc`. Statistics in `data/processed/forecast_skill_2026.csv`, not versioned, and the figure `figures/forecast_skill_2026.png`.*

The daily chain (`scripts/run_forecast_cycle.py`) runs each cycle D from D−2 to D+2 on domain B, restarted from the cycle of the day before, with the CMEMS analysis-forecast fields at the boundary and the open-data forecast of ECMWF IFS at the surface, in the working configuration of 20 stretched sigma layers and the Riemann boundary. The first cycle, of 30 November, started from rest on 25 November with the CMEMS temperature and salinity, and the cycles from 9 December run on mesh v03m, whose bed level is the median of the 10 m survey over the area of each node ([autotimestep_level_spikes.md](autotimestep_level_spikes.md)). Fourteen cycles to 16 December completed. Those of 2 and 7 December failed, the first on mesh v03f and the second at the check of the water level, and that of 11 December was not run, so that each lead day lacks three or four days of the period.

## 1. Observations and method

Each hour is covered by up to four cycles, at lead days −2 and −1, forced by the most recent IFS fields, and 0 and +1, the forecast proper. The cycles of each lead day are joined into one hourly series and compared with three records.

| Record | Position | Variable | Reference |
|---|---|---|---|
| Unit 12, the moored drifter off St Paul's Bay | 36.006 N, 14.431 E, in 50 m of water | sea surface temperature of the sensor, hourly mean | top layer of the face nearest the mooring, 0.18 km away, and the hourly CMEMS surface temperature |
| BLUE buoy | 14.5388 E, 35.9294 N | current of the buoy, single level, cm/s | top layer of the station `blue_buoy` |
| BLUE buoy | same | wind, from the speed and the direction from which it blows | IFS wind at the station |

The sea temperature sensor of BLUE has been out of operation since November 2025 ([blue_buoy_dataset.md](blue_buoy_dataset.md)), so temperature is scored at unit 12 alone. The depth of the current measurement of BLUE is not established, and the top layer is taken as the level of comparison, the level of best agreement in the summer comparison ([harbour_renewal_2026.md](harbour_renewal_2026.md)). Bias is model minus observation, and the standard deviation ratio is that of the model to the observation.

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

Speed and direction are computed from the hourly mean components of the top layer and of the buoy, the direction being that towards which the current flows, in degrees clockwise from north, which matches the direction column of the buoy (median difference 0°). The direction is compared over the hours in which both speeds exceed 0.05 m/s, below which the direction of the buoy is less reliable. The complex correlation and its veering angle follow Kundu (1976), the angle being that by which the model is turned from the observation, positive anticlockwise as in [harbour_renewal_2026.md](harbour_renewal_2026.md).

| | Lead D−2 | Lead D−1 | Lead D | Lead D+1 |
|---|---|---|---|---|
| Mean speed, model / BLUE (m/s) | 0.14 / 0.09 | 0.14 / 0.08 | 0.15 / 0.08 | 0.15 / 0.08 |
| Speed, r / std ratio | 0.24 / 1.9 | 0.28 / 2.2 | 0.45 / 2.3 | 0.32 / 2.4 |
| Hours compared in direction | 189 | 193 | 180 | 162 |
| Mean direction towards, model / BLUE | 194° / 175° | 174° / 176° | 156° / 173° | 160° / 175° |
| Median absolute difference of direction | 30° | 25° | 35° | 29° |
| Share of hours within 45° | 61 % | 71 % | 63 % | 74 % |
| Complex correlation, magnitude / veering | 0.42 / −10° | 0.48 / −11° | 0.49 / +6° | 0.45 / +1° |

![Speed and direction of the current at BLUE in the daily forecast](../figures/forecast_current_2026.png)

*Speed of the current in the top layer at the BLUE station at lead days D−1 and D+1, with the speed recorded by the buoy (a). Direction towards which the current flows over every hour, with open faint markers for the hours at 0.05 m/s or less (b). Hourly speed of the model at lead D−1 against the buoy (c). Share of hours by direction for the buoy (d) and the model at lead D−1 (e), over the hours in which both speeds exceed 0.05 m/s.*

## 3. Reading

The temperature bias is −0.39 to −0.42 °C at every lead and the correlation of the current at BLUE stays between 0.36 and 0.56, so that over two days the departures are those of the state carried from cycle to cycle and of the forcing rather than a loss of skill with the forecast horizon.

The temperature at unit 12 follows the cooling of the sensor from 20.2 to 18.1 °C at a correlation of 0.88 to 0.94, with a cold bias of 0.4 °C, while CMEMS is warmer than the sensor by 0.2 °C. The departure of the model from CMEMS grows from the cold start at about 0.1 °C a day to 1.0 °C on 9 December and falls to 0.2 to 0.3 °C from 12 December, when CMEMS itself cools towards the sensor. The growth from the cold start repeats, at a third to a half of the rate, the cooling of the top layer of the summer run, which reaches 4 to 6 °C in three weeks under the same boundary and layers ([drifters_2026_dataset.md](drifters_2026_dataset.md), Section 6). A smaller rate in a column mixed by winter cooling would be consistent with the mechanism proposed there, which depends on the stratification over the western slope, though the forecast alone does not test it.

At BLUE the mean northward current of the model, −0.075 to −0.084 m/s, is close to the −0.064 to −0.067 m/s recorded, while the mean speed of the top layer is 0.14 to 0.15 m/s against 0.08 m/s and its standard deviation two to three and a half times that of the record. The excess lies in the events of 11 to 12 and 14 to 15 December, when the top layer carries a southward current of 0.3 to 0.4 m/s against 0.1 to 0.2 m/s at the buoy. The summer runs carry the same excess at BLUE, with a standard deviation ratio of 1.4 to 2.2, and since the depth of the current measurement is unknown, a measurement some metres below the surface would account for part of it.

The direction is closer than the speed. In the hours with a current, 61 to 74 per cent of the model directions lie within 45° of the buoy, the median difference is 25 to 35°, and the mean direction at leads D−1 and D+1 is within 2 to 15° of the southward flow of 173 to 176° recorded. The recorded current runs towards 135 to 200° for most of the period, and the model concentrates it towards 120 to 150°, some 20 to 40° to the left, during the events of 10 to 12 and 14 to 15 December, when it is also two to three times faster. The departures of direction beyond 90° fall on 29 November to 1 December, four to six days after the cold start, when the model flows towards the northwest and the buoy towards the south, and on 13 December, when the model reverses northward for some hours between the two events. The speed correlates with the buoy at 0.24 to 0.45 only, so the model places the southward flow at BLUE in the right direction and at the right times of the larger events while overstating its strength in them. The excess of speed under wind and the rotation to the left would both be smaller at a depth of some metres than in the top layer, 1.0 m thick in 104 m of water at the buoy, and the depth of the measurement remains the condition for reading either.

The IFS wind reproduces the eastward component at a correlation of 0.95 to 0.97 and the northward one at 0.67 to 0.71, with a mean speed of 0.86 (lead D−1) to 0.94 (lead D+1) of that of the anemometer. The northward component misses part of the northerly maxima of 8 and 15 December. Over the drifter windows of 2026 the IFS wind was 0.88 to 0.94 of that recorded at BLUE, so the ratio is of the same order.

## 4. Matters open

1. The cooling of the model against CMEMS in the first two weeks after the cold start sets the temperature skill of the forecast. The chain of restarts carries the drift forward, so a periodic reinitialisation of temperature and salinity from CMEMS, or a relaxation towards it, would bound it at the cost of the continuity of the state. Neither has been tested.
2. The current excess at BLUE awaits the depth of the measurement from the group.
3. The comparison is to be repeated as the record of unit 12 and of BLUE extends, and a series of at least a month without failed cycles would separate the drift of the state from the events of wind.

## References

Kundu, P. K. (1976). Ekman veering observed near the ocean bottom. *Journal of Physical Oceanography*, 6(2), 238–242.
