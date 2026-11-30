"""
Fetch Israel post-war recovery indicators from the Bank of Israel statistics API
(SDMX, edge.boi.gov.il) and write docs/data/data.json for the dashboard.

- Uses only the Python standard library.
- Each series is fetched independently: if one source fails, the previous values
  for that series are kept and the failure is recorded in the log.
- Writes the refresh time (UTC) separately from each series' latest observation date.
- Appends one line per series per run to docs/data/refresh_log.csv.

Local testing without network: set FIXTURE_DIR to a folder with <SERIES_CODE>.csv files.
"""

import csv
import io
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "docs", "data")
DATA_FILE = os.path.join(DATA_DIR, "data.json")
LOG_FILE = os.path.join(DATA_DIR, "refresh_log.csv")

BASE = "https://edge.boi.gov.il/FusionEdgeServer/sdmx/v2/data/dataflow/BOI.STATISTICS/{flow}/1.0/{code}?startperiod={start}&format=csv"
START = "2019-01-01"  # pre-COVID context, before the Oct-2023 war shock

# Each series: where it comes from, what it means, how it is shown.
SERIES = [
    {
        "id": "gdp_level",
        "flow": "NA",
        "code": "GDP_Q_FP_SA",
        "title": "Real GDP (index, 2023-Q3 = 100)",
        "units": "Index, 2023-Q3 = 100 (computed from NIS millions, constant 2020 prices)",
        "frequency": "Quarterly",
        "adjustment": "Seasonally adjusted",
        "source": "Central Bureau of Statistics (CBS), via Bank of Israel statistics API",
        "transformation": "Rebased: value / value in 2023-Q3 x 100. 2023-Q3 is the last quarter before the 7 Oct 2023 war.",
        "rebase_period": "2023-Q3",
    },
    {
        "id": "gdp_growth",
        "flow": "NA",
        "code": "GDP_Q_FP_SA_ANNPCH",
        "title": "Real GDP growth (quarter-on-quarter, annualized)",
        "units": "Percent, annualized rate",
        "frequency": "Quarterly",
        "adjustment": "Seasonally adjusted",
        "source": "Central Bureau of Statistics (CBS), via Bank of Israel statistics API",
        "transformation": "None (published as annualized q/q % change: (GDP_t / GDP_t-1)^4 - 1).",
    },
    {
        "id": "unemployment",
        "flow": "LBM",
        "code": "UE_R_M_SA",
        "title": "Unemployment rate, ages 15+",
        "units": "Percent of labor force",
        "frequency": "Monthly",
        "adjustment": "Seasonally adjusted",
        "source": "CBS Labour Force Survey, via Bank of Israel statistics API",
        "transformation": "None. Note: break in series when the CBS survey moved to a monthly design / new sample (see source comments).",
    },
    {
        "id": "cpi_yoy",
        "flow": "PRI",
        "code": "CP_PCHYTY",
        "title": "CPI inflation (12-month change)",
        "units": "Percent, change vs. same month a year earlier",
        "frequency": "Monthly",
        "adjustment": "Not seasonally adjusted",
        "source": "CBS Consumer Price Index, 12-month change computed by Bank of Israel",
        "transformation": "None (12-month % change of the headline CPI). Shaded band = BoI inflation target 1-3%.",
    },
    {
        "id": "policy_rate",
        "flow": "BR",
        "code": "MNT_RIB_BOI_D",
        "title": "Bank of Israel policy rate",
        "units": "Percent per year",
        "frequency": "Daily",
        "adjustment": "n/a",
        "source": "Bank of Israel",
        "transformation": "None.",
    },
    {
        "id": "usd_ils",
        "flow": "EXR",
        "code": "RER_USD_ILS",
        "title": "Shekel exchange rate (USD/ILS)",
        "units": "ILS per 1 USD (official representative rate). Up = shekel depreciates.",
        "frequency": "Daily (business days)",
        "adjustment": "n/a",
        "source": "Bank of Israel (representative exchange rate)",
        "transformation": "None.",
    },
    {
        "id": "yield_10y",
        "flow": "ZCM",
        "code": "ZC_TSB_ZND_10Y_MA",
        "title": "10-year government bond yield (nominal, zero-coupon)",
        "units": "Percent per year, monthly average",
        "frequency": "Monthly",
        "adjustment": "n/a",
        "source": "Bank of Israel zero-coupon yield curve estimates",
        "transformation": "None (BoI estimate of the 10-year nominal zero-coupon yield on government bonds, monthly average).",
    },
]


def fetch_csv(flow, code):
    fixture_dir = os.environ.get("FIXTURE_DIR")
    if fixture_dir:
        with open(os.path.join(fixture_dir, f"{code}.csv"), encoding="utf-8") as f:
            return f.read(), f"fixture:{code}.csv"
    url = BASE.format(flow=flow, code=code, start=START)
    req = urllib.request.Request(url, headers={"User-Agent": "israel-recovery-dashboard/1.0 (student project)"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8-sig"), url


def parse(text, code):
    rows = list(csv.DictReader(io.StringIO(text)))
    obs = []
    for r in rows:
        if r.get("SERIES_CODE") != code:
            continue
        v = (r.get("OBS_VALUE") or "").strip()
        if not v:
            continue
        obs.append([r["TIME_PERIOD"].strip(), float(v)])
    obs.sort(key=lambda x: x[0])
    if not obs:
        raise ValueError("no observations returned")
    return obs


def rebase(obs, period):
    base = dict(obs).get(period)
    if base is None:
        raise ValueError(f"rebase period {period} not found")
    return [[t, round(v / base * 100, 3)] for t, v in obs]


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    old = {}
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            old = {s["id"]: s for s in json.load(f).get("series", [])}

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out, log_rows, n_ok = [], [], 0

    for spec in SERIES:
        entry = {k: v for k, v in spec.items() if k not in ("flow",)}
        try:
            text, url = fetch_csv(spec["flow"], spec["code"])
            raw = parse(text, spec["code"])
            obs = rebase(raw, spec["rebase_period"]) if spec.get("rebase_period") else raw
            entry.update(
                url=url,
                observations=obs,
                raw_latest=raw[-1],
                latest_date=obs[-1][0],
                latest_value=obs[-1][1],
                last_success_utc=now,
                status="ok",
            )
            n_ok += 1
            log_rows.append([now, spec["code"], "ok", len(obs), obs[-1][0], raw[-1][1], ""])
        except Exception as e:  # keep last good data for this series
            prev = old.get(spec["id"])
            if prev:
                entry.update({k: prev[k] for k in ("url", "observations", "raw_latest", "latest_date", "latest_value", "last_success_utc") if k in prev})
            entry["status"] = f"error: {e}"
            log_rows.append([now, spec["code"], "error", 0, entry.get("latest_date", ""), "", str(e)[:200]])
        out.append(entry)

    status = "success" if n_ok == len(SERIES) else ("partial" if n_ok else "failed")
    prev_success = None
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            prev_success = json.load(f).get("last_successful_refresh_utc")
    payload = {
        "country": "Israel",
        "question": "Is Israel's economy recovering from the October 2023 war shock?",
        "last_successful_refresh_utc": now if status == "success" else prev_success,
        "last_refresh_attempt_utc": now,
        "refresh_status": status,
        "series_ok": n_ok,
        "series_total": len(SERIES),
        "series": out,
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)

    new_log = not os.path.exists(LOG_FILE)
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_log:
            w.writerow(["refresh_utc", "series_code", "status", "n_obs", "latest_observation", "latest_raw_value", "error"])
        w.writerows(log_rows)

    print(f"[{now}] refresh {status}: {n_ok}/{len(SERIES)} series")
    for r in log_rows:
        print("  ", r[1], r[2], "n=", r[3], "latest=", r[4], r[5], r[6])
    return 0 if n_ok else 1


if __name__ == "__main__":
    sys.exit(main())
