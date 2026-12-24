# Abiram · Company research and EUR valuation

Open [Abiram](https://f6krbbctv9-rgb.github.io/Abiram/). Company opens on Meta's revenue breakdown and business assessment. Performance has the Annual and Quarterly chart controls. All five sections appear on the same page. Select a chart series from a menu, then a point, bar or figure to inspect it. Missing values create gaps. The data date belongs to each company and may differ between companies.

Compare allows up to three issuers. Its small charts use independent scales. Financials and Cash flow retain evidence for blocked amounts. Data quality covers 21 core measures including total and net debt. The Changes view compares matching periods with the previous dashboard, including definition changes. An update does not establish a formal restatement.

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

CSV on Company, Valuation or Compare exports eligible values, units and status for the selected companies and frequency. Data quality CSV retains raw numbers alongside eligibility and evidence links. Full JSON includes the analysis, sources and checks. Up to 30 build dates are retained if available, with a labeled local or V1.1 reference fallback.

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

## V1.6 valuation

### Release changes · 24 December 2026

Adds ranked valuations for the existing company set except ADI. ADI's financial data remains intact. The original CRM, MRVL and MU manual calculators are available under Legacy, now with the same 10% margin of safety. Their cash-flow presets do not supply V1.6 estimates. No schema, financial extraction or scheduling changes. The new implementation consists of valuation16.js, policy16.json, sws16.json, build-time embedding, template controls and test16.py invoked by verify.py.

Each policy row records the preference order, scenario family, reasoning, and reviewed 10-K and 10-Q accessions. N means normalized, E earnings, R revenue and margin. Preference is a research judgement. It does not reflect projected return or company quality. A grey row takes priority over the ranking. The Watchlist never substitutes another method for a blocked primary. Sort upside by selecting its heading. Compare uses the same in-tab assumptions as Valuation. The JSON download remains the financial snapshot.

### Assumptions

All scenario inputs are illustrative assumptions. No probability weight or claim of forecast accuracy is attached. Reviewed families use the following annual percentages.

| Family | Bear | Base | Bull | Required return |
|---|---:|---:|---:|---:|
| Mature | 3 | 6 | 9 | 9 |
| Established growth | 5 | 10 | 15 | 10 |
| High growth | 8 | 15 | 22 | 11 |
| Cycle | 2 | 6 | 10 | 11 |
| Review (Intel) | Manual | Manual | Manual | Manual |

The selected rate of growth applies to cash flow in N, diluted EPS in E and sales in R. The single rate is a simplifying scenario assumption. Terminal growth defaults to 2.5% and exit P/E to 20×. Both are hypotheses and should be stress-tested. AMAT retains the original pilot's 10% base growth and return and three-year starting margin for reproducibility despite its cycle risk. Intel has no preset recovery margin, growth or discount rate. The models do not infer a turnaround from losses.

### Inputs and scope

Use the eligible trailing totals, eligible annual statement amounts and outstanding common shares from the existing verification pipeline. Annual evidence is available inside each valuation. For trailing values use Financial inputs below the models. All cash flows are whole nominal USD in calculations. The annual display uses USD millions. Convert USD per share to EUR by dividing by the current eligible ECB USD/EUR rate. An absent Xetra quote prevents upside only. Upside equals 100 × (fair value / price − 1). The entry value is fair value × (1 − margin of safety). Values are rounded only for display. Manual quotes affect comparisons only.

The annual window is three consecutive full fiscal years by default, five for cycle profiles, Amazon, Oracle and Intel. Either window can be tested. Historical FCF margin equals total eligible FCF divided by total sales over that window, including negative years. The cycle family uses mean annual sales and mean annual diluted EPS to reduce sensitivity to a single year. Others use trailing sales and latest annual diluted EPS. Neither window guarantees coverage of a full cycle. Acquisitions, changes in share count, splits, capacity investments and one-off effects may affect comparisons. The annual EPS measure can lag current trading results.

### Model calculations

- **N** starts with the sales base multiplied by historical FCF margin. Requires positive historical margin and trailing FCF. No margin override affects this method.
- **R** grows the sales base. The starting margin equals eligible trailing FCF divided by trailing revenue. It moves linearly from year zero to the assumed margin in year five, then holds. Default target is the selected historical margin except for Intel. A manually entered positive target is a scenario, never a recovered historical fact. Negative early cash flows are retained. The model suppresses nonpositive total present values. A high capital spending year may make recovery assumptions especially uncertain.
- **Both DCFs** use five years of the selected growth followed by five equal annual steps to terminal growth h. Each annual cash flow is discounted at the required return r. Add year-ten cash flow × (1+h)/(r−h), discounted ten years. Require r greater than h. Divide by verified outstanding shares. FCF approximates equity cash flow with no net borrowing, no separate debt or excess-cash adjustment and no additional ongoing dilution deduction. These models use cash FCF before an economic SBC deduction. Review compensation separately, especially for software. MRVL retains the V1.5 standalone boundary and Series A adjustment of 21,778,000 potential shares. The earnings comparison is withheld pending comparable EPS treatment.
- **E** discounts year-five diluted EPS × assumed exit P/E for five years. It is a multiple-based cross-check. It needs positive eligible EPS and positive attributable trailing income under the existing parent earnings check. This comparison excludes interim dividends except in the original AMAT example, which also discounts each of five dividends grown at the same rate from [FY2026 declared $2.05 per share, consolidated statements of stockholders’ equity](https://www.sec.gov/Archives/edgar/data/6951/000162828026078645/amat-20261025.htm). The exception applies only to that filing. Price-only values can understate total shareholder proceeds.

### Sources and maintenance

The blue row comes from the US Simply Wall St valuation page linked in every sws16.json record. Each record contains the source date, USD DCF per share and direct URL. Snapshots checked 24 December 2026 by matching ticker, report date, two-stage FCFE description and the separate DCF value per share. No analyst target, narrative, consensus value or underlying analyst forecast was imported. SWS can use analyst inputs internally. The US estimate translated at the dashboard's current ECB rate can differ from a German listing or a historical FX conversion. It is independent of every model input. It never sets an Abiram growth rate or fair value.

These are manually verified references without automated scraping. After seven calendar days (UTC), or on filing change, the USD history and link remain but the comparison is withheld. For updates repeat both value checks and verify the share class and splits. Keep original dates. Never roll a date forward to extend coverage. A new 10-K or 10-Q disables company models until the linked filings, share adjustments and assumptions in policy16.json are reviewed. Rebuild and run all checks. Existing Pages updates pick up the embedded files on each rebuild. For an immediate release of a JSON-only change use the manual workflow.

### Verification

Run the offline commands above with Node.js 20+ available. The independent Python checks compare browser model results for all 24 companies across three scenarios with a backwards discount calculation. Test FX and prices are isolated from the published build. Missing dependencies, filing changes, outdated external data and invalid discount spreads are tested. On GitHub Actions, verify.py also runs a temporary headless Chrome smoke test of issuer selection, controls, local approval, undo and Compare before Pages upload. Tests validate arithmetic and data handling. They do not establish forecast accuracy.

## V1.6.1 valuation and data quality

Released 24 December 2026. Multiples precede intrinsic valuation on Valuation and Compare. The Watchlist tab was removed. The detailed trailing inputs and filing evidence remain in Financials.

### Historical PEG

Divide the unrounded trailing P/E defined above by 100 × ((latest fiscal diluted EPS ÷ diluted EPS three fiscal years earlier)^(1/3) − 1). Growth of 10% enters as 10. Use the same SEC-based, split-adjusted EPS series as Financials. Require four consecutive full fiscal years of 350–380 days, all four EPS figures positive and eligible, a positive P/E and positive growth. If any requirement fails, leave PEG blank. A cyclical recovery or low base can make this ratio misleading. The earnings window ends at the last full fiscal year, while P/E uses trailing earnings. Yahoo Finance and analyst growth estimates are excluded.

### Reverse DCF

For each of the 24 companies, solve for constant annual growth in years 1–5 with years 6–10 fading as above. Use normalized cash flow when eligible. When normalized DCF is unavailable and the revenue model has the necessary inputs, solve for sales growth with its initial and target FCF margins. Keep early negative cash flows. Show the growth basis regardless of model rank. Turnarounds need explicit assumptions. Changed filings, missing financials or FX, and invalid discount spreads continue to block calculations.

For price P in EUR, safety fraction m (default 0.10) and the existing per-share DCF V(g), solve V(g) = P and V(g) = P / (1 − m). Hold return, terminal rate, history, margin assumptions, shares and FX fixed. Use 55 bisection steps between −50% and +50% and verify the resulting price within relative error 10⁻⁸. A missing quote or target outside the range has no implied growth result. Manual prices are labelled. The four illustrations use 10%, 15%, 20% and 25% growth and entry price V(g) × (1 − m). They are hypothetical break-even calculations, independent of the selected growth and of Simply Wall St.

Compare operating cash flow, capital spending and FCF over the latest four quarters against the preceding four only when eligible with a positive prior base. Review whether investment is converting to cash and consider cyclicality. The external comparison measures the dated SWS value relative to the selected DCF basis. Its assumptions can differ and the gap alone cannot identify the cause. The external snapshot expires under the V1.6 rules.

### Local decisions

The release snapshot contains 18 Review flags in six quarterly reconciliations for NVIDIA and Meta. Each pending decision links to the SEC earnings exhibit and the underlying filing evidence in USD millions. The user can elect the direct quarterly release basis for the linked measures after inspecting both. No automatic approvals occur. The decision applies to a whole quarter so the inputs and resulting FCF remain consistent.

Eligibility requires the issuer's SEC exhibit, matching filing evidence, a positive eligible revenue figure and an exact reconciliation of reported FCF to operating cash flow less spending and principal. Each disputed filing input may differ by at most USD 2 million. Meta also requires checked lease principal. Missing evidence, failed checks and unrelated exceptions cannot be overridden. Other reconciliation types require separate validation before they can be approved.

Reviewed measures enter the local quarterly calculations. Derived FCF margin can then be calculated. Trailing metrics require all four eligible periods and retain the annual reconciliation limit. Other model checks still apply. The underlying published JSON remains unchanged. The audit CSV separates the original raw value and eligible value. The local date and source basis accompany reviewed measures. Use Manage → Undo review → Undo approval to restore published checks.

Browser storage holds the decision date and an evidence fingerprint for that issuer and period. Changed source data or checks invalidate the approval. Clearing site storage removes it. Another browser or device starts with published exclusions.

### Additional tests

Run python verify.py and python test14.py after building. Test coverage includes independent backwards discounting of the implied growth and sensitivity scenarios, historical PEG eligibility, stale evidence, a changed release amount, failed checks, local restoration and reversal. The Pages browser test checks the order of both valuation sections, the absence of the removed tab, and approval and undo in a temporary browser profile. These tests assess calculations and controls. Future returns remain uncertain.
