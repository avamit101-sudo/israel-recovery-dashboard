# Israel: Post-War Economic Recovery Monitor

**Question:** Is Israel's economy recovering from the October 2023 war shock?

A static dashboard (GitHub Pages) that refreshes itself twice a day through GitHub Actions.
All data come from the Bank of Israel statistics API (SDMX, `edge.boi.gov.il`). That API publishes
Bank of Israel series (policy rate, exchange rate, yield curve) and republishes CBS series
(national accounts, Labour Force Survey, CPI).

| # | Chart | Series code (BoI API) | Units | Freq. | Source |
|---|---|---|---|---|---|
| 1 | Real GDP, rebased 2023-Q3 = 100 | `NA/GDP_Q_FP_SA` | Index (from NIS m, 2020 prices), SA | Q | CBS |
| 1 | Real GDP growth (bars) | `NA/GDP_Q_FP_SA_ANNPCH` | % q/q annualized, SA | Q | CBS / BoI |
| 2 | Unemployment rate 15+ | `LBM/UE_R_M_SA` | % of labor force, SA | M | CBS LFS |
| 3 | CPI inflation | `PRI/CP_PCHYTY` | % 12-month change | M | CBS / BoI |
| 4 | Policy rate | `BR/MNT_RIB_BOI_D` | % per year | D | BoI |
| 5 | USD/ILS | `EXR/RER_USD_ILS` | ILS per 1 USD (up = weaker shekel) | D | BoI |
| 6 | 10-year gov. yield | `ZCM/ZC_TSB_ZND_10Y_MA` | % per year, nominal zero-coupon, monthly avg | M | BoI |

Sample: January 2019 to the latest release (pre-COVID baseline + COVID + war).

## How it works
- `scripts/fetch_data.py` downloads each series (standard library only) and writes `docs/data/data.json`.
  - If one source fails, that series keeps its last good data and is flagged on the chart.
  - It writes `last_successful_refresh_utc` (when the run last fully succeeded), which is separate from each series' `latest_date` (the latest observation date).
  - It appends one line per series per run to `docs/data/refresh_log.csv`.
- `.github/workflows/refresh.yml` runs the script at 05:17 and 16:17 UTC, plus on manual trigger. It then commits the updated data, and GitHub Pages republishes the site.
- `docs/index.html` draws the charts (Chart.js) from `data/data.json`.

## Setup (one time, about 5 minutes)
1. Create a new **public** repository on GitHub, e.g. `israel-recovery-dashboard`.
2. Push these files to it:
   ```bash
   cd israel-recovery-dashboard
   git init && git add . && git commit -m "Initial dashboard"
   git branch -M main
   git remote add origin https://github.com/<your-user>/israel-recovery-dashboard.git
   git push -u origin main
   ```
3. **Settings → Actions → General → Workflow permissions →** select *Read and write permissions* → Save.
4. **Settings → Pages →** Source: *Deploy from a branch*, Branch: `main`, Folder: `/docs` → Save.
5. **Actions → "Refresh dashboard data" → Run workflow.** When it finishes (about 30 seconds), the site is at
   `https://<your-user>.github.io/israel-recovery-dashboard/`.

## Run locally
```bash
python scripts/fetch_data.py
cd docs && python -m http.server 8000   # open http://localhost:8000
```
