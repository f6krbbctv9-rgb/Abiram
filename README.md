# Abiram
Personal investment research and financial analysis dashboard


[Open Abiram](https://f6krbbctv9-rgb.github.io/Abiram/) · [Methods and rebuilding](METHOD.md) · [Download the current JSON](https://f6krbbctv9-rgb.github.io/Abiram/data.json)

Version 1.8 covers 24 US issuers. Business shows the business and manual research judgements. Performance shows trends. Financials retains filing evidence. Valuation compares delayed Xetra prices in EUR with eligible trailing financials. Compare shows up to three companies side by side. Data quality includes the exception queue and cash flow checks.

## V1.7.1 · 28 December 2026

Open Valuation and select a method row to change the linear scale. The shaded range shows eligible Bear to Bull outcomes. The margin of safety is applied to Base. Reverse DCF identifies the cash model used. The old manual trial panels have been retired.

The all-company table uses preset Base values. Delayed Xetra prices retain the trade timestamp across holidays and outages. Forward P/E and forward PEG use a dated Finviz estimate snapshot with automatically updated prices and FX. No user entry is required. SWS and Morningstar open the provider pages. No licensed live estimate feed is configured. See [model assumptions, SEC controls and sources](METHOD.md).

### Operating checks

1. Inspect trade times, ECB date and filing periods separately. A recent build alone says nothing about trade age. In Actions, inspect Refresh Abiram for warnings or a failed run. A failed gate preserves the previous deployment.
2. On a temporary outage retry the failed job or wait for the next scheduled check. If a financial review persists, inspect Data quality and the source filings. Never change an accession merely to clear a warning. Review policy, share basis, events and archived anchors together before accepting a new annual basis.
3. Rebuild offline with Python 3.12, requirements.txt and Node. Run `python build.py`, `python verify.py` and `python test14.py`. The Pages runner also exercises Chrome. Live SEC retrieval uses SEC_EMAIL in Actions. The JSON financial schema stays at 1.4 with release 1.8 metadata.

## V1.6.2 · 27 December 2026

All sections and refresh jobs now use the same 24 companies. The 23 December offline snapshot recovers 63 total debt figures, their 63 net debt figures and 13 pairs of calculated gross profit and gross margin for Oracle. Open a figure in Financials to inspect its period, source and calculation. Oracle gross profit is an analytical proxy. The reviewed historical columns only apply while their source evidence matches.

Data quality shows the external check on Microsoft's depreciation and amortization and a separate, optional Alphabet figure. **Secondary only** stays excluded until approved on this browser. Approval affects Alphabet EV/EBITDA alone. No quote, analyst estimate or intrinsic valuation input is supplied by this fallback. The original cash flow review decisions remain yours.

See [source records](sources162.json) and [coverage, validation and limitations](METHOD.md#v162-financial-coverage).

## V1.6.1 · 24 December 2026

**Valuation** and **Compare** show multiples first. Historical PEG divides trailing P/E by three-year annualized diluted EPS growth in percentage points. Expand the calculation under Valuation to inspect the four annual SEC inputs. Financial inputs remain under **Financials**. The Watchlist tab has been removed.

**Reverse DCF** shows what annual growth would justify the displayed price and what growth would meet your margin of safety. Expand **Growth sensitivity & business checks** for four scenarios and the latest cash flow trends. All 24 valuation companies use the same eligibility checks as their forward models. A dash or a reason identifies unavailable results.

**Data quality → Pending review → Review & approve** compares filed data with the quarterly SEC release. After inspecting the evidence, choose **Approve quarter for calculations**. Related Review flags become Reviewed together. Select **Manage** in the local review banner to undo. Decisions apply only in this browser and expire if the underlying evidence changes. No approval changes the published data. See [calculation and review rules](METHOD.md#v161-valuation-and-data-quality).

## V1.6 · 24 December 2026

Choose **Valuation** and select a company. For 24 issuers the three rows rank suitability by company. Green is primary, amber second, red third. Grey explains missing estimates. Blue links to a dated external Simply Wall St DCF. The V1.5 manual trials remain collapsed on CRM, MRVL and MU.

Compare shows all three calculations and the external reference. Edit assumptions for each company in the current tab. The default margin of safety is 10%. See [methods, input restrictions and tests](METHOD.md#v16-valuation) before interpreting results.

Financial inputs retain schema 1.4. The dashboard calculates model outputs at runtime. SEC, Xetra and ECB updates retain the existing schedule. The V1.8 private reference store supersedes the older expiry policy. No analyst forecasts or price targets enter Abiram's own calculations. For personal non-commercial use.

## 1.8 · Overview and private references

The lead valuation uses the highest-ranked eligible model, with the selected model driving the Valuation scale. FY ROIC uses operating income after tax over average equity plus debt minus cash. The tax rate uses same-year pre-tax earnings and tax expense, including benefits. Unusual rates appear with a warning. A missing ROIC can show separately labelled FY ROE. Five-year growth needs an additional comparable SEC endpoint. A 3Y label identifies the shorter period. Nonpositive growth endpoints stay unavailable. Strengths and risks are assessments based on Business and its linked filings.

In Data Quality open Private fair values and select the original private 28 December 2026 HTML file once per browser. The browser stores USD figures locally. Keep a backup for cleared storage. Rebuilds and feed outages do not clear them. The original source links and dates remain accessible. Always verify splits and share classes.

The separate Refresh External Values action needs an authorised private HTTPS JSON endpoint in the ABIRAM_PRIVATE_FEED secret and a strong random ABIRAM_SNAPSHOT_PASSPHRASE secret of at least 20 characters. No public scraping or credentials in the repository. The endpoint must return a ticker map with provider keys SWS and Morningstar. Each record requires numeric positive usd, ISO date, provider url and method (DCF for SWS, analyst fair value for Morningstar). Download the encrypted workflow artifact, unzip it and select private-refresh.json in Data Quality with the passphrase. The temporary transport artifact expires after seven days. The local values have no expiry. Only strictly newer provider records replace existing ones. No feed is included. No reference enters the valuation models.
