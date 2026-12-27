# Abiram
Personal investment research and financial analysis dashboard


[Open Abiram](https://f6krbbctv9-rgb.github.io/Abiram/) · [Methods and rebuilding](METHOD.md) · [Download the current JSON](https://f6krbbctv9-rgb.github.io/Abiram/data.json)

Version 1.6.2 covers 24 US issuers. Company shows the business and manual research judgements. Performance shows trends. Financials retains filing evidence. Valuation compares delayed Xetra prices in EUR with eligible trailing financials. Compare shows up to three companies side by side. Data quality includes the exception queue and cash flow checks.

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

Financial inputs retain schema 1.4. The dashboard calculates model outputs at runtime. SEC, Xetra and ECB updates retain the existing schedule. External reference values are reviewed snapshots and expire after seven days. No analyst forecasts or price targets enter Abiram's own calculations. For personal non-commercial use.
