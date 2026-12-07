# Satellite imagery for the renewal of the harbours

*Scene survey by `scripts/survey_satellite_scenes.py` (Sentinel-2 L2A from Earth Search, Landsat 8/9 Collection 2 Level-2 from the Microsoft Planetary Computer), rain and clear sky from the one-minute record of the PORTO station at Msida (`scripts/download_porto_stations.py`), event windows by `scripts/satellite_event_windows.py`. Tables in `data/processed/satellite_scenes_harbours.csv` and `data/processed/satellite_event_windows.csv`, not versioned. Period 1 October 2024 to 1 December 2026.*

## 1. Requirements set by the harbours

The inlets of the Grand Harbour and Marsamxett are 100 to 400 m wide, so that a pixel of 30 m or less is needed for several pixels to lie clear of the shore, where the reflectance of the limestone and of the built-up ground spills into that of the water. The renewal runs of 2026 place the e-folding time of a passive tracer at 2.8 days in the Grand Harbour and at 1.5 to 1.8 days in Marsamxett ([harbour_renewal_2026.md](harbour_renewal_2026.md)), so that the decay of a contrast between harbour and sea is resolved by daily images and barely sampled at an interval of two to three days.

A satellite records an optical or thermal property of the surface layer and not the renewal itself. The property informs the renewal when an event sets up a contrast between the water of the harbours and that of the open sea and when the contrast is lost mainly by exchange at the mouths rather than by settling, growth or surface fluxes. Runoff after rain meets the first condition, since the valleys draining to Msida and to Marsa plausibly discharge at the heads of Msida Creek and of the Grand Harbour, and the turbidity and coloured dissolved organic matter it carries are visible in the red and blue bands. Turbidity settles and is resuspended by vessel traffic, so the decay it shows is an upper bound on the rate of renewal, and its comparison with the model requires a tracer released at the heads with the same settling.

Among the sensors with a pixel of 30 m or less, PlanetScope (SuperDove, 3 m, eight bands) is the one acquiring daily. Sentinel-2 (10 to 20 m) and Landsat 8/9 (30 m) are of better radiometric quality and serve as reference for the PlanetScope series. Sentinel-3, MODIS and VIIRS acquire daily at 250 m to 1 km, which does not resolve the harbours.

## 2. Sentinel-2 and Landsat acquisitions over the harbours

The cloud cover stated in the catalogues refers to a tile of 110 km (Sentinel-2) or 185 km (Landsat). The cloud mask of each acquisition is therefore read over a window of 4.2 by 3.4 km holding both harbours (14.488 to 14.535 E, 35.875 to 35.906 N), and an acquisition counts as clear when less than 5 per cent of the window is flagged as cloud, cirrus or cloud shadow (classes 3, 8, 9 and 10 of the Sentinel-2 scene classification, and bits 1 to 4 of the Landsat QA_PIXEL band).

| Quarter | Sentinel-2 acquisitions | clear | Landsat 8/9 acquisitions | clear |
|---|---|---|---|---|
| 2024 Q4 | 38 | 6 | 11 | 2 |
| 2025 Q1 | 40 | 5 | 11 | 5 |
| 2025 Q2 | 54 | 29 | 12 | 5 |
| 2025 Q3 | 54 | 35 | 11 | 9 |
| 2025 Q4 | 52 | 6 | 10 | 5 |
| 2026 Q1 | 43 | 3 | 11 | 1 |
| 2026 Q2 | 53 | 29 | 11 | 2 |
| 2026 Q3 | 55 | 30 | 12 | 8 |
| 2026 Q4 (to 1 Dec) | 34 | 6 | 6 | 1 |
| Total | 423 | 149 | 95 | 38 |

*Acquisitions over the window of the harbours. Sentinel-2 from three units (2A, 2B, 2C) on two relative orbits, crossing at 09:51 and 10:01 UTC; Landsat on path 188, row 35, at 09:36 UTC. Reprocessings of one acquisition are counted once.*

Malta is imaged by Sentinel-2 on 4 to 5 days in 10, from two adjacent orbits and three units, and by Landsat every 8 days. From April to September more than half the Sentinel-2 acquisitions are clear over the harbours, against one in seven to one in fifteen from October to March. In the wet season, when runoff creates the contrast, the two missions together provide one or two clear images per event at most, which suffices as radiometric reference and not as a series.

The cloud mask of Sentinel-2 also flags sun glint on the water as cloud (15 June 2026, with Malta itself clear) and the bright ground of the islands under low sun, so that the counts of clear acquisitions are lower bounds.

## 3. Clear sky at the PlanetScope overpass

PlanetScope acquires daily, so the limit on its series is the cloud. The global radiation recorded at Msida between 08:30 and 10:30 UTC, the interval in which the SuperDove constellation crosses Malta, is divided by the clear-sky radiation of the Haurwitz model over the same interval, and the ratio is normalised by its 95th percentile within each calendar month. A morning counts as clear when the normalised ratio reaches 0.85 and the one-minute radiation departs from its 15-minute running median by less than 8 per cent of the clear-sky value, which excludes broken cloud.

| Sentinel-2 or Landsat over the harbours | Msida clear | Msida not clear |
|---|---|---|
| clear | 146 | 8 |
| not clear | 64 | 185 |

*Days with a Sentinel-2 or Landsat acquisition, classified by the least obstructed acquisition of the day and by the clear-sky criterion at Msida.*

The criterion identifies 95 per cent of the days on which a satellite sees the harbours clear. Of the 249 days on which it does not, 64 are classed as clear at Msida, a part of them glint flagged as cloud by the Sentinel-2 mask and a part broken cumulus over the harbours that does not cross the sun from Msida (18 September 2025). The criterion is therefore a proxy that slightly overstates the clear mornings over the water. The fraction of clear mornings is 0.84 to 0.94 from June to August and 0.13 to 0.48 from October to March, with April and May between the two.

## 4. Rain events and the windows after them

Days of 1 mm or more of rain at Msida are joined into wet spells, and a spell of at least 10 mm is an event. The window after an event spans the seven following days and is cut at the first day of 2 mm or more, after which a second release of runoff overlays the first. A window is classed as usable when it holds at least three clear mornings in its first five days and at least one clear Sentinel-2 or Landsat acquisition. The record of Msida holds 28 events between November 2024 and December 2026, and the station recorded nothing from 31 January to 10 February 2025 and from 14 to 21 October 2025.

![Rain, clear mornings and clear acquisitions over the harbours](../figures/satellite_event_windows.png)

*Daily rain at Msida (bars), mornings classed as clear at the PlanetScope overpass (orange ticks), clear Sentinel-2 (triangles) and Landsat 8/9 (diamonds) acquisitions over the harbours, and the windows after events of 10 mm or more, usable (green) and other (grey), from October 2024 to March 2026 (a, b) and to December 2026 (c).*

Most events of the wet season are followed within two or three days by another, and the windows of January 2026, the month of the winter renewal run, are all cut at two to three days with one clear morning at most. The usable windows follow the isolated events, in which a front is followed by settled weather.

| Event (rain at Msida) | Total (mm) | Wettest day (mm) | Clear before | Clear mornings after the event (day) | Sentinel-2 / Landsat clear | Mean wind at Msida (m/s) |
|---|---|---|---|---|---|---|
| 14 to 17 Jan 2025 | 47.4 | 28.8 | 13 Jan | 1, 2, 5, 7 | 18 Jan / 20 Jan | 2.1 |
| 16 to 17 Aug 2025 | 22.4 | 21.2 | 15 Aug | 3, 4, 5, 6, 7 | 21, 23, 24 Aug / 24 Aug | 2.6 |
| 3 to 5 Dec 2025 | 39.0 | 16.4 | 2 Dec | 1, 3, 4, 7 | 9 Dec / 6 Dec | 2.5 |
| 19 to 21 Dec 2025 | 29.2 | 13.0 | 17 Dec | 1, 2, 4, 7 | 22 Dec / 22 Dec | 2.6 |
| 30 Mar to 3 Apr 2026 | 17.6 | 5.6 | 28 Mar | 1 to 7 | 6, 8 Apr / none | 2.4 |
| 10 Oct 2026 | 19.8 | 19.8 | 9 Oct | 1, 3, 5, 6, 7 | 15 Oct / none | 3.5 |

*Usable windows. Days counted from the last wet day of the event. Clear before is the last clear morning in the week preceding the event, which gives the reference image.*

| Event (rain at Msida) | Total (mm) | Clear mornings after the event (day) | Window cut on day | Sentinel-2 / Landsat clear |
|---|---|---|---|---|
| 20 Feb 2025 | 39.8 | 2, 3 | 7 | none |
| 6 to 7 Mar 2025 | 36.2 | 3, 4, 6, 7 | none | none |
| 15 May 2025 | 33.8 | 4, 5, 6, 7 | none | 18, 21 May / none |
| 26 to 28 Nov 2025 | 19.8 | 3, 4 | 5 | 2 Dec / none |
| 31 Dec 2025 to 1 Jan 2026 | 35.2 | 2, 3, 4 | 6 | none |
| 30 Jan to 1 Feb 2026 | 14.0 | 2, 5, 6 | none | 7 Feb / none |

*Windows of second rank, with two or more clear mornings but fewer than three in the first five days or without a clear Sentinel-2 or Landsat acquisition.*

The event of 1 December 2026, 12.8 mm, is the most recent in the record, and the days following it can be checked against the PlanetScope archive as they are acquired.

## 5. Periods for the PlanetScope search

The search over each window spans from the clear morning before the event to the seventh day after it, which brings in the reference image, the event and the decay. The area of interest is the window of Section 2.

| Priority | Search period | Event | Remarks |
|---|---|---|---|
| 1 | 2 to 12 Dec 2025 | 3 to 5 Dec 2025, 39 mm | Largest event with a usable window, Sentinel-2 and Landsat in the window |
| 1 | 13 to 24 Jan 2025 | 14 to 17 Jan 2025, 47 mm | Largest total of the record, Sentinel-2 and Landsat in the window |
| 1 | 17 to 28 Dec 2025 | 19 to 21 Dec 2025, 29 mm | Sentinel-2 and Landsat on the same day |
| 1 | 15 to 24 Aug 2025 | 16 to 17 Aug 2025, 22 mm | Summer event, five clear mornings, warm and stratified harbours |
| 2 | 9 to 17 Oct 2026 | 10 Oct 2026, 20 mm | Single heavy day, five clear mornings |
| 2 | 28 Mar to 10 Apr 2026 | 30 Mar to 3 Apr 2026, 18 mm | Seven clear mornings in a row, small daily rain, contrast possibly weak |
| 3 | 13 to 22 May 2025 | 15 May 2025, 34 mm | First clear morning on day 4 |
| 3 | 4 to 14 Mar 2025 | 6 to 7 Mar 2025, 36 mm | First clear morning on day 3, no reference acquisition |
| 3 | 17 to 26 Feb 2025 | 20 Feb 2025, 40 mm | Two clear mornings only |

The four windows of first priority span both wet seasons and one summer event, and each holds at least one Sentinel-2 acquisition for the cross-calibration of PlanetScope. None of them lies within the renewal runs of 2026, which span 25 June to 15 September and 11 January to 1 March, so a comparison with the model requires a hindcast over the chosen window. The mean wind recorded at Msida stays between 2 and 3.5 m/s in all the windows, which suggests weak resuspension by the wind, the station recording some 0.55 to 0.6 of the wind over open water ([porto_stations_dataset.md](porto_stations_dataset.md)).

## 6. Contrast without an event in the summer of 2026

The summer renewal run, 25 June to 15 September 2026, holds 9.4 mm of rain at Msida, 8.8 mm of it on 13 and 14 September, and no event. The sky over the same period is clear on 86 per cent of the mornings, with up to 19 in a row, and 33 Sentinel-2 and 8 Landsat acquisitions see the harbours clear. A series over the run would follow the renewal if the water of the harbours differed persistently from that of the open sea and if that difference varied with the exchange, for instance after the episodes of strong wind. The 33 Sentinel-2 acquisitions are used to test both conditions (`scripts/s2_harbour_contrast.py`).

The surface reflectance of Sentinel-2 L2A is summarised over the Grand Harbour, Marsamxett and their inlets beyond 40 m of the shore, and over the open sea 1 to 3 km off the mouths beyond 500 m of the shore, with vessels and pontoons masked by their near-infrared reflectance. Over water the short-wave infrared band B11 reaches 0.03 to 0.11 in summer, from sun glint, and inside the harbours it exceeds its value over the open sea by 0.01 to 0.07 through the adjacency of the land, which is bright in that band, so that subtracting B11 as a glint correction lowers the harbours below the sea. The differences between visible bands, red minus blue (B04 − B02), green minus blue (B03 − B02) and red edge minus red (B05 − B04), are used instead, since glint is nearly flat across the visible spectrum and cancels in them.

| Region | Green minus blue, mean | sd between acquisitions | rms between the two orbits of one day | Red minus blue, sd | rms between orbits | Correlation of green minus blue with the wind of 48 h |
|---|---|---|---|---|---|---|
| Grand Harbour | 7.8 | 2.9 | 3.6 | 6.9 | 12.4 | 0.07 |
| Marsamxett | 7.4 | 2.7 | 4.7 | 5.9 | 11.0 | −0.13 |
| Marsa | 13.9 | 3.7 | 4.1 | 9.0 | 14.5 | 0.00 |
| French Creek | 10.9 | 3.4 | 4.4 | 7.7 | 13.5 | 0.06 |
| Msida Creek | 11.8 | 3.4 | 5.3 | 8.1 | 11.9 | −0.04 |

*Difference between the median over each region and that over the open sea, in reflectance times 1000, over 33 acquisitions. Five days hold acquisitions from both orbits, at 09:50 and 10:01 UTC. Wind is the mean at the BLUE buoy over the 48 h preceding each acquisition.*

![Contrast between harbours and open sea, summer 2026](../figures/s2_harbour_contrast_summer2026.png)

*Red minus blue, green minus blue and red edge minus red over the Grand Harbour, Marsamxett, Marsa and Msida Creek, less the same over the open sea, at each clear Sentinel-2 acquisition of the summer renewal run, and the wind at the BLUE buoy.*

The harbours are persistently greener than the open sea, green minus blue exceeding it by 0.007 to 0.008 over the two harbours and by 0.011 to 0.014 at Marsa, French Creek and Msida Creek, the heads. The variation of that contrast between acquisitions, 0.003 to 0.004, is no larger than the difference between the two acquisitions of one day, 0.004 to 0.005, which arises from the viewing geometry and the atmosphere and not from the water, and it bears no relation to the wind of the preceding two days. In red minus blue the difference between the orbits of one day exceeds the variation over the summer. The variation over the summer therefore lies within the noise of the retrieval.

| Distance from the shore (m) | Harbours, 17 Jul | Harbours, 11 Aug | Open coast outside the harbours, 17 Jul | Open coast, 11 Aug |
|---|---|---|---|---|
| 0 to 20 | 24.8 | 21.3 | | |
| 20 to 40 | 15.8 | 13.1 | | |
| 40 to 80 | 11.5 | 8.9 | 8.0 | 5.8 |
| 80 to 150 | 8.9 | 6.2 | 8.0 | 5.8 |
| 150 to 300 | 6.7 | 4.6 | 3.6 | 2.2 |
| 300 to 500 | | | 2.0 | 0.8 |

*Green minus blue less the open sea, times 1000, by distance from the coastline. The open coast is all water outside the harbour polygons, for which the bins of 40 to 80 and 80 to 150 m are taken together. Beyond 150 m the harbours hold few pixels, so their last bin spans 150 to 1000 m.*

The contrast falls with the distance from the shore inside the harbours and along the open coast alike, and between 40 and 150 m it is of the same size in both, so that most of it is the adjacency of the land and the bottom of the shallow margins rather than a property of the harbour water. Beyond 150 m the harbours remain greener than the open coast at the same distance by some 0.002 to 0.003, which is the part attributable to the water itself and lies below the noise of a single acquisition.

The summer of 2026 thus offers no contrast between harbours and open sea whose variation Sentinel-2 can follow. A series of that contrast in the summer requires an event, and the summer event of 16 to 17 August 2025 (Section 5) is the one with a usable window. Differences between regions of the harbours within one PlanetScope scene are examined over the end of the same summer in Section 8.

![Red minus blue over the harbours, summer 2026](../figures/s2_harbour_board_summer2026.png)

*Red minus blue at each clear Sentinel-2 acquisition of the summer renewal run, over the water pixels kept by the masks before the 40 m cut. The bright margins in the creeks of the Grand Harbour are quays, docks and moored vessels classed as water.*

## 7. PlanetScope series of December 2025

Five PlanetScope SuperDove scenes cover the window after the event of 19 to 21 December 2025, on 17, 18, 23, 25 and 28 December between 09:51 and 10:27 UTC, as 8-band radiance clipped to the harbours with the UDM2 mask (`data/raw/planet/valeta_dez2025/`, not versioned). No PlanetScope scene was acquired on 22 December, the first day after the event, on which Sentinel-2 and Landsat 9 see the harbours clear. The radiance is converted to top-of-atmosphere reflectance by the coefficients of each scene, and within a scene the path radiance of the atmosphere is the same over the harbours and over the open sea, so that the difference between them is the contrast of the water scaled by the transmittance (`scripts/planet_harbour_contrast.py`). The regions and masks are those of Section 6, with the pixels of UDM2 not clear and the vessels excluded. The 16 December brought 8 mm at Msida, so that the scenes of 17 and 18 December follow a smaller event rather than preceding all rain.

| Scene (UTC) | Rain at Msida | Wind and waves at BLUE, preceding 48 h | Grand Harbour | Marsa | Marsamxett | Harbours less open coast, 150 to 300 m |
|---|---|---|---|---|---|---|
| Sentinel-2, 17 Dec 10:00 | 8 mm on 16 Dec | 7 m/s from ESE to S, 0.6 to 1.2 m from E to SE | 36.1 | 49.5 | 12.5 | 17.4 |
| PlanetScope, 17 Dec 10:18 | | | 17.1 | 32.2 | 6.6 | 10.6 |
| PlanetScope, 18 Dec 10:16 | | 5 to 7 m/s from ESE to S, 0.7 to 1.2 m from E to SE | 17.5 | 28.6 | 5.8 | 8.5 |
| Sentinel-2, 22 Dec 10:01 | 29 mm on 19 to 21 Dec | 2 to 4 m/s from SE to S, 0.5 to 0.9 m | 10.6 | 23.1 | 2.6 | 6.9 |
| PlanetScope, 23 Dec 10:17 | | 2 to 6 m/s from S to SW, 0.5 m | 10.5 | 20.9 | 5.0 | 5.4 |
| PlanetScope, 25 Dec 09:51 | | 6 to 7 m/s from SW, 0.4 to 0.5 m | 10.6 | 18.4 | 6.5 | 5.3 |
| PlanetScope, 28 Dec 10:27 | | 10 m/s from E on 27 Dec, 1.5 to 2.1 m from E | 13.4 | 20.9 | 10.1 | 5.7 |

*Green reflectance over each region less that over the open sea, times 1000, top of atmosphere for PlanetScope (band green, 565 nm) and surface for Sentinel-2 (B03, 560 nm), so that the two sensors are comparable in their ordering and not in their magnitude. The last column is the median over the harbour water between 150 and 300 m from the shore less that over the open coast at the same distance. The scene of 28 December covers a part of the open sea reference only.*

![Green contrast over the harbours, December 2025](../figures/planet_harbour_green_dec2025.png)

*Green top-of-atmosphere reflectance less its median over the open sea, PlanetScope, 17 to 28 December 2025. Land, cloud and vessels in grey.*

In the scenes of December the harbours exceed the open coast at the same distance from the shore by 0.005 to 0.011 in the green, against 0.002 to 0.003 in the summer of 2026 (Section 6), so that the larger part of the contrast belongs to the water and not to the shore. The Sentinel-2 and PlanetScope acquisitions of 17 December, 18 minutes apart, agree in placing the largest contrast of the window on that day, and both sensors give a contrast on 22 and 23 December of a half to two thirds of it.

The maps show a body of brighter water that fills the main channel of the Grand Harbour from Marsa to the mouth on 17 December and extends beyond the mouth, is held in the inner reach from Senglea to Marsa on 18 December, is confined to Marsa on 23 December and is nearly gone on 25 December, while Marsamxett stays close to the open sea throughout, apart from the marina of Msida Creek. The retreat of the brighter water towards the head of the Grand Harbour over 17 to 25 December is the pattern expected of exchange through the mouth, with the head renewed last. On 28 December the brightest water lies at the mouth and along the outer harbour, the day after easterly waves of 1.5 to 2.1 m, which suggests turbid water entering from the coast rather than released at the head.

The contrast is not ordered by the rain recorded at Msida, the larger event of 19 to 21 December leaving less contrast than the 8 mm of 16 December, and it follows the sea state at least as closely, the largest contrasts coinciding with waves from east to south-east, the direction of the mouth of the Grand Harbour, and the smallest with southerly to south-westerly wind and calm sea. The brighter water would then combine runoff at the heads with sediment resuspended or carried in by easterly waves, a source distributed in time and space, and its decay would mix renewal with settling. A decay time read from the five scenes would therefore not be a renewal time, and the comparison suggested is with a model tracer released at the heads and at the mouth with settling, over a hindcast of 15 to 28 December 2025.

## 8. PlanetScope series of late summer 2026

Nine PlanetScope SuperDove scenes see the harbours on 31 August and on 1, 4, 5, 6, 9, 10, 11 and 16 September 2026, between 09:47 and 10:26 UTC, from six satellites, with view angles below 5° and solar elevations of 53 to 60° (`data/raw/planet/valletta2026sep/`, not versioned). All but the last fall within the summer renewal run. No rain is recorded at Msida from 20 August to 12 September, and the significant wave height at BLUE stays between 0.2 and 0.8 m, so that the series holds neither runoff nor wave-driven resuspension of the kind found in December 2025. The processing is that of Section 7. The scene of 31 August covers the western half of the harbours only, and cloud over Kalkara and Rinella on 9 and 16 September leaves a shadow over Marsamxett on 9 September that UDM2 does not flag, so that the values of Marsamxett on that day are not retained.

| Scene (UTC) | Satellite | Wind at BLUE, preceding 24 h | Grand Harbour, green | Marsa, green | Marsamxett, green | Grand Harbour, red | Marsa less Grand Harbour, green | Harbours less open coast, green minus blue, 150 to 300 m |
|---|---|---|---|---|---|---|---|---|
| 31 Aug 09:51 | 2563 | 4.6 m/s, WNW | 12.6 | 18.0 | 11.8 | 12.0 | 5.4 | 2.8 |
| 1 Sep 09:50 | 255d | 6.1 m/s, NW | 11.1 | 16.6 | 9.0 | 6.4 | 5.5 | 1.3 |
| 4 Sep 10:24 | 2530 | 4.4 m/s, N | 7.3 | 20.9 | 6.3 | 1.0 | 13.7 | 2.3 |
| 5 Sep 09:50 | 2563 | 3.1 m/s, N | 17.2 | 28.7 | 12.3 | 11.2 | 11.5 | 3.0 |
| 6 Sep 09:49 | 255d | 3.9 m/s, WNW | 8.5 | 8.9 | 5.1 | 1.4 | 0.5 | 3.0 |
| 9 Sep 10:26 | 2539 | 3.0 m/s, WNW | 5.3 | 17.5 | | −3.2 | 12.2 | 4.1 |
| 10 Sep 09:48 | 2579 | 3.4 m/s, SW | 12.5 | 25.2 | 9.6 | 9.1 | 12.7 | 3.8 |
| 11 Sep 09:51 | 2571 | 4.4 m/s, SE | 11.6 | 19.2 | 6.5 | 4.6 | 7.6 | 3.4 |
| 16 Sep 09:48 | 2571 | 4.1 m/s, NNE | 13.1 | 20.8 | 8.9 | 7.5 | 7.7 | 4.5 |

*Top-of-atmosphere reflectance over each region less that over the open sea, times 1000, PlanetScope bands green (565 nm) and red (665 nm). Wind is the mean speed at the BLUE buoy over the 24 h preceding the scene with the direction of its vector mean, from which it blows. The last column is defined as in Section 7, for the difference green minus blue.*

![Green contrast over the harbours, late summer 2026](../figures/planet_harbour_green_sep2026.png)

*Green top-of-atmosphere reflectance less its median over the open sea, PlanetScope, 31 August to 16 September 2026. Land, cloud and vessels in grey.*

The contrast of each band against the open sea changes between scenes by up to 0.01, and it changes in the same sense over every region and in the green, red and blue alike, the scenes of 5 and 10 September standing high over Marsamxett as over the Grand Harbour and that of 9 September standing low. A change common to the regions and flat across the visible bands is that of the sky and surface reflection over the open sea reference, and not of the water of the harbours, so that the contrast of a single band against the open sea does not form a series in this period. The difference green minus blue cancels it, and between 150 and 300 m from the shore the harbours exceed the open coast at the same distance by 0.0013 to 0.0045, rising slowly over the sixteen days, against 0.002 to 0.003 from Sentinel-2 over the whole summer (Section 6) and 0.005 to 0.011 in the green alone in December 2025 (Section 7).

The difference between Marsa and the Grand Harbour within one scene is free of the common change, and it varies by more than the contrast against the open sea. Marsa exceeds the Grand Harbour by 0.011 to 0.014 on 4, 5, 9 and 10 September and by 0.005 to 0.008 on 31 August, 1, 11 and 16 September, and the two are equal on 6 September, when the brighter water that fills Marsa and the inner reach on 5 September is absent from the map. The Sentinel-2 acquisition of 5 September at 09:50 UTC, one minute from the PlanetScope scene, gives Marsa 0.021 above the open sea in B03, the largest value of the head over the summer (Section 6), and agrees in placing the brightest water at Marsa. The head of the Grand Harbour is the part of the harbours renewed last, and a disappearance of its contrast within 24 h followed by its return within 72 h is shorter than the renewal times of 2.8 to 4.8 days estimated for the Grand Harbour in summer ([harbour_renewal_2026.md](harbour_renewal_2026.md)). A process acting within the harbour would account for it, a redistribution of the surface water by the wind or a change in the vertical mixing that alters the visibility of the bottom at the shallow head. The wind at BLUE does not separate the scenes, since the three of smaller difference follow westerly to north-westerly wind of 3.9 to 6.1 m/s and the scene of 9 September, of large difference, follows the same direction at 3.0 m/s. Two of the three scenes of smaller difference come from the same satellite (255d), which leaves a dependence on the sensor possible, although a difference of calibration would scale the difference between two regions of one scene and not remove it.

The summer renewal run spans the first eight scenes, and its state at the time of each is read at six points along the axes of the harbours, Marsa at 8 m of depth, the inner and middle reaches and the mouth of the Grand Harbour, and Marsamxett (`scripts/compare_planet_model_sep2026.py`, profiles by `extract_profiles_map.py --turbulence`, surface fields by `extract_surface_map.py`).

![Model state at Marsa and in the Grand Harbour, late summer 2026](../figures/planet_model_marsa_sep2026.png)

*Summer renewal run, 29 August to 12 September 2026. From the top, the wind of the forcing at Marsa with the direction from which it blows, the speed of the top-layer current, the difference of temperature between the top and bottom layers, the vertical eddy viscosity averaged over the interior interfaces of the column, at Marsa, three points of the Grand Harbour and the middle of Marsamxett, and the difference of green reflectance between Marsa and the Grand Harbour in the PlanetScope scenes, whose times are marked by the vertical lines.*

| Scene | Marsa less Grand Harbour, green (x1e-3) | Wind at Marsa, preceding 12 h (m/s) | Top-layer speed at Marsa (cm/s) | Temperature, top less bottom at Marsa (°C) | Vertical viscosity at Marsa, preceding 12 h (1e-4 m²/s) | Net top-layer displacement at Marsa since the previous scene |
|---|---|---|---|---|---|---|
| 31 Aug | 5.4 | 5.4 | 4.0 | 0.48 | 1.8 | |
| 1 Sep | 5.5 | 5.7 | 1.3 | 0.33 | 10.7 | 3.0 km towards 159° |
| 4 Sep | 13.7 | 4.0 | 4.4 | 0.28 | 4.3 | 2.8 km towards 181° over 3 days |
| 5 Sep | 11.5 | 2.6 | 0.2 | 0.76 | 2.6 | 1.9 km towards 193° |
| 6 Sep | 0.5 | 4.6 | 3.0 | 0.60 | 1.5 | 1.8 km towards 131° |
| 9 Sep | 12.2 | 4.3 | 1.8 | 0.44 | 1.6 | 4.5 km towards 139° over 3 days |
| 10 Sep | 12.7 | 3.9 | 5.0 | 0.19 | 1.8 | 2.7 km towards 21° |
| 11 Sep | 7.6 | 2.8 | 3.3 | 0.35 | 1.4 | 2.1 km towards 346° |

*Model values at the map time nearest to each scene, the map being written every 30 minutes. The net displacement is the integral of the top-layer current at the fixed point of Marsa between consecutive scenes, a measure of the renewal of the surface water at that point and not the path of a parcel.*

![Surface current and temperature over the harbours at the PlanetScope scenes](../figures/planet_model_maps_sep2026.png)

*Top-layer current (upper row) and top-layer temperature less its median over the area shown (lower row) in the summer renewal run at the time of each PlanetScope scene, with the difference of green reflectance between Marsa and the Grand Harbour in the title.*

The model does not separate the scene of 6 September from those on either side of it. At Marsa the column of 8 m is weakly stratified throughout, 0.2 to 0.8 °C between top and bottom against 1 to 3 °C in the rest of the Grand Harbour and in Marsamxett, and the vertical viscosity of the 12 h preceding 6 September is among the lowest of the series, so that a mixing event before that scene is absent from the run. The top-layer current at the fixed point of Marsa moves 1.8 to 4.5 km between consecutive scenes, more than the length of the head, in every interval and not only before 6 September, while the depth-mean current moves 0.1 to 0.4 km, the wind renewing the top layer, 1 per cent of the column or some 8 cm at Marsa, within a day throughout the series. The calm of 5 September, the top layer at rest over the whole Grand Harbour, precedes the largest contrast against the open sea and one of the large differences between Marsa and the Grand Harbour, and the following day the wind returns from the west and north-west at 4 to 5 m/s, without the run showing a change at Marsa that the others lack. Of the 44 quantities read at the scenes, the stratification in salinity of the Grand Harbour and Marsamxett correlates best with the difference between Marsa and the Grand Harbour, at −0.7 to −0.8, which over eight scenes and that number of quantities lies within the range expected by chance.

The wind forcing the run at Marsa is tested against the one-minute records of the PORTO stations of Kordin, on the ridge above the southern shore of the Grand Harbour at 62 m and some 1 km from Marsa, Elmo at the mouth and Msida ([porto_stations_dataset.md](porto_stations_dataset.md)). Over the 12 h preceding each scene the vector-mean direction at Kordin lies within 20° of that at BLUE, apart from 9 September, when Kordin records 246° against 286°, and within 1 to 37° of that of ERA5 at Marsa, and the mean speed at Kordin lies within 0.9 m/s of BLUE and within 1.5 m/s of ERA5, so that the run receives the timing and strength of the wind recorded over the harbour in this period, with departures of direction of up to some 40° on 6, 9 and 11 September. The component of the wind at Kordin along the axis of the Grand Harbour, from the mouth towards Marsa at 225°, does not order the scenes either. It is directed towards Marsa before the scenes of 1 and 4 September, of small and large difference, and out of the harbour before those of 6, 9 and 10 September, of the smallest and two of the largest, with a correlation of 0.15 to 0.38 with the difference between Marsa and the Grand Harbour for axes of 215 to 235° and means over 6 to 24 h.

The feature of Marsa is therefore not accounted for by the wind over the harbour, nor by the circulation or the vertical mixing resolved by the run. Two explanations outside the model remain, the visibility of the bottom of the shallow head, which depends on the clarity of the water over a column of some 7 m, and local sources at the head, such as the traffic and works of the shipyard basin and the discharges at Marsa, which the run does not hold. The test of either requires observations at Marsa, a measurement of turbidity or a Secchi depth at the time of a scene, rather than a further model run.

## 9. Limits of the survey

The rain gauge stands on the University campus above Msida Creek and represents the catchment of Marsamxett more closely than that of Marsa, so that an event recorded at Msida may deliver different runoff to the head of the Grand Harbour. The clear-sky criterion is evaluated at the position of the station and over a two-hour interval, not over the harbours at the time of each PlanetScope image, whose own cloud metadata settles the matter in the archive. The usable windows are those of the weather alone, and the scenes of December 2025 (Section 7) show that the contrast in the harbours follows the sea state as much as the rain.
