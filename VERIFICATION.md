# Evidence of verification

## 1. Data checks: one observation per series against its original source

**Method.** For each series I queried the Bank of Israel statistics API directly (URL below) and recorded the value.
For CPI and the policy rate I also compared it with an official publication.
After the first automated run, I compared the value in the dashboard's `data/data.json` with the source value. For the rebased GDP index I recomputed the transformation by hand.

API base: `https://edge.boi.gov.il/FusionEdgeServer/sdmx/v2/data/dataflow/BOI.STATISTICS/<FLOW>/1.0/<CODE>?startperiod=...&format=csv`

| Series | Observation checked | Value at source (queried 30 Nov 2026) | Independent official check | Value in dashboard | Match |
|---|---|---|---|---|---|
| Real GDP level `NA/GDP_Q_FP_SA` | 2026-Q3 | 468,609.381 NIS m (2020 prices); 2023-Q3 = 421,398.45 | Rebased by hand: 468,609.381 / 421,398.45 × 100 = **111.20** | _fill after first run_ | |
| Real GDP growth `NA/GDP_Q_FP_SA_ANNPCH` | 2026-Q3 | 8.0119 % (ann.) | Recomputed from the levels: (468,609.381 / 459,666.743)^4 − 1 = **8.01 %** ✓ | _fill_ | |
| Unemployment `LBM/UE_R_M_SA` | 2026-10 | 3.0607 % | — | _fill_ | |
| CPI 12m `PRI/CP_PCHYTY` | 2026-10 | 1.0567 % (headline index `CP` = 105.2) | CBS CPI release, 15 Nov 2026: CPI −0.1 % m/m, **1.1 %** y/y, index 105.2 ✓ | _fill_ | |
| Policy rate `BR/MNT_RIB_BOI_D` | 2026-10-28 | 3.25 % | BoI minutes of the Oct 2026 decision (published 4 Nov 2026): rate left unchanged at **3.25 %** ✓ | _fill_ | |
| USD/ILS `EXR/RER_USD_ILS` | 2026-11-03 | 3.157 ILS per USD | BoI representative rate (same publisher) | _fill_ | |
| 10Y yield `ZCM/ZC_TSB_ZND_10Y_MA` | 2026-10 | 4.2379 % | — | _fill_ | |

## 2. Refresh test

- **Before deployment (local test):** the fetch script was run twice on saved source data. The first run succeeded (7/7 series). The second run had one source removed on purpose: the script logged `partial 6/7`, kept the last good USD/ILS data, flagged the failure on that chart, and kept the earlier "last successful refresh" time.
- **Live refresh on GitHub Actions:** _paste the screenshot of the green workflow run and the matching rows from `docs/data/refresh_log.csv`._

Example log line format:
```
refresh_utc,series_code,status,n_obs,latest_observation,latest_raw_value,error
2026-11-30T16:17:05Z,RER_USD_ILS,ok,1960,2026-11-27,3.xxx,
```

## 3. Refresh time vs. observation date

The header shows **last successful refresh** (UTC and local time), which comes from `last_successful_refresh_utc` in `data.json`.
Each chart shows its own **latest observation date**. For example, after a refresh on 30 Nov 2026 GDP is still at 2026-Q3 and CPI at 2026-10, while the exchange rate is daily.
A successful refresh does not have to change any values if no new data were released.
