# Abiram
Personal investment research and financial analysis dashboard


[Open Abiram](https://f6krbbctv9-rgb.github.io/Abiram/) · [Methods and rebuilding](METHOD.md) · [Download the current JSON](https://f6krbbctv9-rgb.github.io/Abiram/data.json)

Version 1.6 covers 25 US issuers. Company shows the business and manual research judgements. Performance shows trends. Financials retains filing evidence. Valuation compares delayed Xetra prices in EUR with eligible trailing financials. Watchlist and Compare support side-by-side research. Data quality includes the exception queue and cash flow checks.

## V1.6 · 24 December 2026

Choose **Valuation** and select a company. For 24 issuers the three rows rank suitability by company. Green is primary, amber second, red third. Grey explains missing estimates. Blue links to a dated external Simply Wall St DCF. Analog Devices remains in the financial dashboard only for this feature. The V1.5 manual trials remain collapsed on CRM, MRVL and MU.

The Watchlist shows the primary model, value, sortable upside and margin-of-safety entry. Compare shows all three calculations and the external reference. Edit assumptions for each company in the current tab. The default margin of safety is 10%. See [methods, input restrictions and tests](METHOD.md#v16-valuation) before interpreting results.

Financial inputs retain schema 1.4. The dashboard calculates model outputs at runtime. SEC, Xetra and ECB updates retain the existing schedule. External reference values are reviewed snapshots and expire after seven days. No analyst forecasts or price targets enter Abiram's own calculations. For personal non-commercial use.
