# Abiram 1.3 · Financial performance and business quality

Open [Abiram](https://f6krbbctv9-rgb.github.io/Abiram/). Company opens on Meta's latest annual figures. Use the company selector and Annual or Quarterly. All five sections appear on the same page. Select a chart series from a menu, then a point, bar or figure to inspect it. Missing values create gaps. The data date belongs to each company and may differ between companies.

Watchlist searches 25 issuers and sorts eligible measures. Compare allows up to three issuers. Its small charts use independent scales. Financials and Cash flow retain evidence for blocked amounts. Data quality covers 21 core measures including total and net debt. The Changes view compares matching periods with the previous dashboard, including definition changes. An update does not establish a formal restatement.

## Data quality

Verified means a direct disclosure passed source checks. Calculated includes cumulative subtraction, split adjustments and derived measures. Calculated & Reconciled also agrees with a separate company earnings exhibit at published precision. This is issuer evidence. It does not constitute an independent audit. Review, Unverified, Failed and Unavailable stay out of eligible outputs. Critical source or structural failures stop publication. Valuation cash flow remains unassigned.

Company Facts is matched to the inline primary document by issuer, consolidated context, dates, US GAAP tag, unit, scale and amount. Debt comparisons require an exact occurrence. Additional occurrences must agree at the precision tagged in the filing. Selected fourth-quarter per-share and share figures use earnings exhibits, with column mapping and a check against net income. Split conversion relies on the filing date and is approximate for rounded disclosures.

Each live refresh checks new SEC data, reopens changed inputs, spot-checks one fiscal year and quarter per issuer and reuses unchanged evidence. Additional checks compare selected Meta operating margins, NVIDIA gross margins and Apple and Microsoft gross profits to earnings exhibits. A rotating stored exhibit per supported issuer is requested again when available. Coverage varies by issuer and disclosure. Previously extracted evidence remains if an optional request fails. Balance sheet identities, roll-forwards and annual sums are checked when comparable inputs exist, generally within USD 1 million. The EPS consistency screen permits the greater of USD 0.02 or 10 percent to allow numerator differences.

## Debt

Total debt uses issuer-specific combinations of tagged carrying values in a single filing. See debt.py for the rules. Current and noncurrent borrowings are added once. A tagged aggregate is used for cross-checking where applicable. A confirmed total equal to the noncurrent balance can support a figure without a separate current line. Commercial paper is included where separately mapped. Microsoft and Texas Instruments use their term debt lines plus separate paper when identified. Amazon adds separate short-term facilities to the current and long-term portions. Face values and available-for-sale debt securities are excluded. Apple's quarterly rounded term debt note is checked at its filed precision. Unmapped combinations of monitored debt tags are held for review.

Net debt subtracts cash and equivalents, excluding marketable securities. Negative net debt means net cash. Separately presented lease liabilities are excluded. Combined debt and finance lease lines may include finance leases. No uniform lease adjustment is inferred. Issuer-specific or newly introduced instruments may require further mapping. An incomplete breakdown stays unavailable. The 23 December snapshot has debt and net debt for 262 of 325 periods, including 22 issuers in each latest view. KLA, CrowdStrike and Zscaler lack sufficient current/noncurrent or aggregate evidence in this mapping for their latest figures.

## Cash flow

The basic measure deducts cash expenditure from operating cash flow. Spending can include intangibles. Amazon adds property sale proceeds and incentives. NVIDIA subtracts principal repayments. Fortinet removes disclosed exceptional proceeds where supported. Meta now deducts finance lease principal across the series for comparability. Its FY2025 basic USD 46,109 million less USD 2,524 million gives USD 43,585 million, matching its earnings release. The Q3 2026 Meta release and cumulative subtraction differ by USD 1 million in operating cash flow. Affected metrics are excluded, as are unresolved NVIDIA cash items. Differences are not automatically attributed to rounding.

Oracle gross profit and margin remain unavailable. For selected issuers gross profit uses revenue less cost of revenue. KLA operating income uses the face statement and a second bridge from pretax income. Broadcom and Qualcomm equity includes noncontrolling interests. Selected Intel historical cash figures use a combined tag where the statement labels the line as cash and equivalents.

## Performance

All additional measures use eligible inputs. Growth is year over year, using the corresponding quarter a year earlier. Changes across zero or negative bases use text where a percentage could mislead. Margin movements use percentage points. Revenue CAGR uses four annual observations covering three intervals. Annual ROA and ROE use average opening and closing balances. Nonpositive balances and equity including noncontrolling interests block the corresponding return. Cash conversion uses positive net income. Per-share values use weighted diluted shares. No forecast, quality score, valuation or current price is included.

## Rebuild and export

CSV on Company, Watchlist or Compare exports eligible values, units and status for the selected companies and frequency. Data quality CSV retains raw numbers alongside eligibility and evidence links. Full JSON includes the analysis, sources and checks. The comparison feed supplies history only. Up to 30 build dates are retained if available, with a labeled local or V1.1 reference fallback.

To rebuild the 23 December 2026 snapshot with Python 3.12 from the repository root, run

    python -m pip install -r requirements.txt
    python build.py
    python verify.py

Open public/index.html. For live refresh set SEC_EMAIL in the environment, then use python build.py --live and python verify.py. Keep credentials out of the repository. GitHub Actions uses the existing secret and schedule, Tuesday through Saturday at 05:37 UTC, plus manual runs and pushes of source changes to main. No paid feed, AI subscription or API key is required.
