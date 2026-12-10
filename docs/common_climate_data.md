# Common climate data for CC4A models and analyses

**Rule (Pete, 9 and 10 Dec 2026).** Every CC4A crop-model run, hazard metric and climate analysis uses the same daily data:

| Variable | Source |
|---|---|
| Rainfall | CHIRPS v3.0 daily |
| Maximum and minimum temperature | CHIRTS-ERA5 daily, with the station correction below |
| Solar radiation, humidity, wind | NASA POWER, or another stated source. Only because the two products above do not hold them. |

No other source is used for rainfall or temperature.

## Why

- Hazard tiers, loss functions and model results are combined. They must sit on the same rain and temperature.
- Mixing sources changes results. A sugarcane test run on NASA POWER gave a different heat result from the same run on these data. At the two sites compared, POWER was 1 to 3 °C cooler and had 45 to 80 % more rain days.

## The station correction

- Raw CHIRTS-ERA5 daily maximum temperature was compared with 634 stations across sub-Saharan Africa, 2015 to 2024.
- Its level is right over most of the region: the median difference is within 0.1 °C in West, Central and Southern Africa.
- It is not right everywhere: about +2.9 °C in Kenya, +0.9 °C across East Africa, about +1 °C in Chad, Sudan, Uganda and Mozambique, and −2.1 °C in Namibia.
- The difference is in the long-term level, not in the day-to-day weather or the trend.
- The correction shifts each 5 km cell by one estimated offset. Maximum and minimum temperature are shifted by the same amount, so the daily range is kept.
- **Use the corrected series, not the raw files.**

## Where the data are

- Sources: the CGIAR Climate Data Hub copies of the Climate Hazards Center's files (Zarr on the Hugging Face Hub), pinned to one commit per run.
- Corrected daily series exist so far for two areas: Kenya, and the Sahel belt from Senegal to Chad.
- For sites elsewhere, ask Pete before running. The correction has to be built for the area first.

## Known limits

All pending expert review.

- The correction method is proposed, not final. It is weakest far from any station.
- Minimum temperature reads too warm close to the sea and large lakes, because the daily range in the source shrinks there. Results at coastal sites need care. Minimum temperature has not yet been compared with stations.
- CHIRTS-ERA5 is published by its providers as experimental and has no validation paper of its own.
- The findings are being raised with the data providers.

## References

- Climate Hazards Center (2025). CHIRTS-ERA5. University of California, Santa Barbara. <https://doi.org/10.15780/G2F08J>
- Funk C, et al. (2015). The climate hazards infrared precipitation with stations. Scientific Data 2: 150066. <https://doi.org/10.1038/sdata.2015.66>
- Verdin A, et al. (2020). Development and validation of the CHIRTS-daily quasi-global high-resolution daily temperature data set. Scientific Data 7: 303. <https://doi.org/10.1038/s41597-020-00643-7>
