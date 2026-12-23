# Abiram · Company research and EUR valuation

Open [Abiram](https://f6krbbctv9-rgb.github.io/Abiram/). Company opens on Meta's revenue breakdown and business assessment. Performance has the Annual and Quarterly chart controls. All five sections appear on the same page. Select a chart series from a menu, then a point, bar or figure to inspect it. Missing values create gaps. The data date belongs to each company and may differ between companies.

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

All additional measures use eligible inputs. Growth is year over year, using the corresponding quarter a year earlier. Changes across zero or negative bases use text where a percentage could mislead. Margin movements use percentage points. Revenue CAGR uses four annual observations covering three intervals. Annual ROA and ROE use average opening and closing balances. Nonpositive balances and equity including noncontrolling interests block the corresponding return. Cash conversion uses positive net income. Per-share values use weighted diluted shares. The financial data and multiples do not include forecasts. V1.5 adds an independent three-company intrinsic valuation trial below.

## Business analysis

The revenue categories, optional operating profit and geography in business.json are manual selections from annual reports. Values are in whole USD. Every displayed year's group must tie to eligible consolidated revenue or operating income. Where signed eliminations exist, ring slices represent positive categories and the table retains negative amounts. Zscaler's split is by sales channel. Groups can differ from management segments.

The economic moat and business phase are research judgements under the supplied rubric. They are separate from SEC facts and do not enter any calculation. Each of five advantages receives 0–5 points. Totals of 18–25 mean wide, 10–17 mean narrow and lower totals mean none. Links point to the annual report with browser text searches. A matching term is only a starting point for reading. Revisit the rationale, risks and dates after any change of 10-K or 10-Q. A new accession hides the assessment until reviewed. To refresh it, read both filings, reconcile the new annual columns, update the notes, scores, terms and accession numbers together, then rerun the tests. Do not copy an old score forward without reviewing the evidence.

## Valuation and supplementary facts

Trailing flows use four consecutive eligible quarters and margins use the combined numerator and sales. If a matching year-end total differs, the page discloses the difference. Differences above the lower of $2m and 0.1% of the annual amount block the total. Balance sheet amounts use the latest quarter. Each supplementary flow uses the latest full year plus current year-to-date minus the prior comparable year-to-date, or just the full year at year end. A single matching tag and period are required throughout. Unavailable inputs stay empty. Working capital components may be incomplete.

Shares are the latest verified cover-page count or consolidated quarter-end outstanding count. Meta uses both class A and B on its filing cover. A difference of 20% or more from diluted shares blocks the count. One listed class price proxies all classes. Verify intervening splits and issuance before relying on market cap. Stock compensation, tax and payout data are informational.

Market cap in EUR equals the price times shares outstanding. The [ECB reference rate](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml) converts that EUR figure to USD for comparisons. P/E requires positive parent earnings. P/S and P/FCF require positive denominators. FCF yield retains negative cash flow. Simplified enterprise value adds total debt and subtracts cash and verified current marketable securities or short-term investments. No missing line is set to zero. Operating income proxies EBIT. The EBITDA proxy adds the filed combined depreciation and amortization line. Issuer definitions vary. No noncurrent investments, separate lease or minority interest adjustments are made.

## Prices and schedule

Xetra mappings in xetra.json were matched to the [official T7 file](https://www.cashmarket.deutsche-boerse.com/cash-en/trading/Tradable-Instruments-Xetra/xetra) dated 23 December 2026. Verify new symbols or corporate actions against that file before changing the mapping. Quotes come from [Deutsche Börse delayed Xetra post-trade files](https://mfs.deutsche-boerse.com/DETR-posttrade). The free feed is for non-commercial use under its terms. There is a 15-minute feed delay and an additional interval between checks. Prices are the latest qualifying EUR trade found in sampled minute files, including a closing window. These are neither official closes nor executable quotes. Thin trading, corrections outside the sampled window, outages and delayed jobs can affect freshness. Check the trade timestamp. Trades older than two hours are marked. Prices expire from calculations after 96 hours. Manual prices are session-only scenarios.

GitHub Actions requests a price refresh at minute 23 from 07 through 21 UTC on weekdays, including exchange holidays. GitHub may delay a run. Reload an open page to see the new deployment. The lightweight job reuses the previous Pages financial payload and only replaces market data. If Pages cannot supply a valid 1.4 build, the job stops. The daily job rebuilds financials from SEC records independently. Only the previous snapshot is used for change history and to preserve last known quotes with their original timestamps.

## Rebuild and export

CSV on Company, Watchlist or Compare exports eligible values, units and status for the selected companies and frequency. Data quality CSV retains raw numbers alongside eligibility and evidence links. Full JSON includes the analysis, sources and checks. Up to 30 build dates are retained if available, with a labeled local or V1.1 reference fallback.

To rebuild the 23 December 2026 snapshot with Python 3.12 from the repository root, run

    python -m pip install -r requirements.txt
    python build.py
    python verify.py
    python test14.py

Open public/index.html. The offline rebuild leaves prices and FX blank. Save the published HTML for an offline copy including its market snapshot. For live refresh set SEC_EMAIL in the environment, then use python build.py --live and python verify.py. Keep credentials out of the repository. GitHub Actions uses the existing secret and daily financial schedule, Tuesday through Saturday at 05:37 UTC, plus manual runs and pushes of source changes to main. No paid feed, AI subscription or API key is required.




## V1.5 intrinsic value trial

The underlying financial snapshot remains schema 1.4. The UI adds a separate 5-year and 10-year equity cash-flow valuation for CRM, MRVL and MU only. The other 22 companies retain existing functionality.

- Historical eligible free cash flow less verified stock compensation is shown as an economic cash-flow reference, not a standardized FCFE measure. Future cash flows are explicit editable assumptions by scenario, not consensus or automatic estimates. No external fair values are stored.
- Years 1–5 use geometric interpolation. Years 6–10 taper the year-five growth rate toward terminal growth linearly, with stable growth after year five when the endpoint has already normalized declining cash flows (e.g. Micron). The 5-year version transitions immediately to terminal growth. Both discount annual cash flows and Gordon terminal value to the present using the user's required return.
- The calculation approximates equity cash flow assuming no net borrowing. It has no additional net cash/debt adjustment or ongoing dilution deduction. It divides by outstanding common shares (plus 21,778,000 potential common shares from Marvell's Series A preferred, per its reviewed 2026-10-31 10-Q) and ECB USD per EUR. Marvell is valued standalone, excluding the proposed Lumentum transaction. New filings require manual review of the trial assumptions; missing inputs suppress values.
- The presets are illustrative judgments tied to the reviewed filings, not company guidance for those amounts. Guidance links are contextual evidence. Browser-local control values are not persisted between reloads. Required returns and terminal growth are assumptions, not CAPM estimates.
- Method reference: [Simply Wall St public documentation](https://github.com/SimplyWallSt/Company-Analysis-Model) (CC BY-NC-SA 4.0 for their published model documentation) and [valuation help center](https://support.simplywall.st/hc/en-us/articles/4751563581071-Understanding-the-Valuation-section-in-the-company-report). The original implementation uses standard DCF mathematics, not SWS code, report contents, or data feeds. Xetra SWS links are for independent manual comparison.
