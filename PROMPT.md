# Prompt used to build the dashboard

Tool: Claude (Anthropic) running as an AI coding agent.

The prompt was given in three stages. The agent asked for the country, the question and the hosting choice before building.

**1. Task (assignment text, pasted as is):**

> Choose one country whose economy you would like to monitor. Use an AI coding agent to build a dashboard that helps answer your question and updates automatically as new data become available.
> 1. Select and present your data: choose 4–8 relevant indicators; use reliable primary sources (central banks, national statistical agencies, international organizations). For each chart, report the units, data frequency, source, and latest observation date. Specify exchange rate quotation conventions and explain any transformations, such as growth rates or rebasing an index. Choose a sample period that provides enough context to interpret recent developments.
> 2. Automate and verify the refresh: configure the dashboard to retrieve data and update its charts on a regular schedule. Display the date and time of the last successful refresh separately from the latest observation date. Check at least one observation from each series against its original source. Demonstrate a successful refresh using a screenshot or log.
> 3. Submit: the dashboard, the prompt, and evidence of verification.

**2. My choices:**

> - Country: **Israel**.
> - Question: **Is Israel's economy recovering from the October 2023 war shock?**
> - Automation: **GitHub Actions + GitHub Pages** (free, runs on a schedule, public link).

**3. Build specification:**

> Build it as a GitHub repository:
> - Use only primary sources. Prefer the Bank of Israel statistics API (SDMX), which also republishes CBS data, so that every series comes from one consistent official source. Confirm each endpoint and series code before using it.
> - Indicators: real GDP (rebased so the last pre-war quarter, 2023-Q3, = 100), with annualized quarterly growth; unemployment rate (SA); 12-month CPI inflation with the 1–3% target band; BoI policy rate; USD/ILS (state that it is ILS per USD); 10-year government bond yield as a risk / financing-cost measure.
> - Sample from January 2019, so that the pre-COVID and pre-war levels are visible. Mark 7 Oct 2023 on every chart.
> - Under each chart, show units, frequency, seasonal adjustment, source and series code, latest observation date, and any transformation.
> - Show a scorecard of the latest value vs. the pre-war value for each indicator.
> - Python fetch script with no third-party dependencies. Each series is fetched independently; if one fails, keep its last good data and flag it on the chart.
> - Store the last successful refresh time (UTC) separately from observation dates, and append each run to a CSV refresh log.
> - GitHub Actions workflow runs twice daily plus a manual trigger and commits the data; GitHub Pages serves `/docs`.
> - Test the script before delivery, including a failed-source case, and render the page to check that it loads without errors.
