# Abiram · Company research and EUR valuation

Open [Abiram](https://f6krbbctv9-rgb.github.io/Abiram/). Company opens on Meta's revenue breakdown and business assessment. Performance has the Annual and Quarterly chart controls. All five sections appear on the same page. Select a chart series from a menu, then a point, bar or figure to inspect it. Missing values create gaps. The data date belongs to each company and may differ between companies.

Compare allows up to three issuers. Its small charts use independent scales. Financials and Cash flow retain evidence for blocked amounts. Data quality covers 21 core measures including total and net debt. The Changes view compares matching periods with the previous dashboard, including definition changes. An update does not establish a formal restatement.

## V1.7.1 · Current valuation policy, 28 December 2026

This section supersedes earlier valuation and external-data rules. Release 1.7.1 uses financial schema 1.4 with added gate metadata. All scenarios are assumptions. None uses the traded price, provider fair values or analyst consensus to set intrinsic value.

### Reading the chart

The initial chart uses the highest-ranked available Base method. Select any other row to change the scale. The table shows Bear, Base, Bull and Base × (1 − MOS). The band spans the ordered Bear and Bull outcomes only with all three values available. The MOS marker always uses Base, including when you inspect Bear or Bull. Scenario buttons choose the case for Compare, calculation details and the reverse calculation. The chart keeps all three presets and a fixed 10% margin. Reset returns to the original primary Base. Reverse DCF uses the selected DCF or the highest-ranked eligible DCF when viewing earnings. Its growth rate is the annual rate for years 1–5. Years 6–10 fade to terminal growth. Negative early cash flows are retained.

### Presets and limitations

Growth in percent, followed by required equity return. Mature 3/6/9, 9%. Established 5/10/15, 10%. High growth 8/15/22, 11%. Cyclical 2/6/10, 11%. Intel uses cyclical growth and return assumptions only for a conditional earnings recovery. Its illustrative starting EPS equals trailing sales times the median net margin of five consecutive fiscal years divided by the greater of current and diluted shares. This assumes a return to profitability. It is not a reported profit, a normal earnings multiple or a forecast. These are stress assumptions. The Base is halfway between the category midpoint and three-year annual revenue growth capped at category bounds. Bear and Bull shift Base by the corresponding group spread. This sales anchor is an illustrative proxy for FCF and EPS growth when using those methods. Assess unusual margins, acquisitions and cyclicality separately. Terminal growth defaults to 2.5%. The rate must exceed terminal growth.

- Normalized DCF uses the pooled FY cash margin less current stock-based compensation (SBC) as a fraction of sales. Revenue DCF moves the trailing margin to the target in five equal steps. Base uses the pooled historical margin. Bear/Bull move that target halfway to the observed low/high annual margin. Both DCFs assume future grants are replaced by cash at the trailing SBC/sales rate. This can materially understate value if compensation falls. Current awards are reflected by using the greater of quarterly diluted shares and outstanding common plus identified conversion shares. No second future dilution penalty. A missing SBC input blocks both methods.
- These are equity cash flow approximations assuming refinancing at unchanged debt principal, zero net borrowing and no separate excess cash distribution. Operating cash flow already reflects cash interest. There is no enterprise-to-equity debt subtraction. The model omits separate lease adjustments beyond the verified issuer FCF definition. Avoid relying on these proxies when financing or leverage changes materially. Negative economic cash flow blocks the normalized method. A positive year-five economic margin is required for the revenue method.
- Cyclical issuers including AMAT use five-year mean sales and mean diluted EPS. Other issuers except Intel use trailing sales and latest FY diluted EPS. Amazon and Oracle use five years for cash normalization and prioritize earnings because trailing cash flow is negative in the reviewed sample. The usual window is three years. A five-year window can still miss a full cycle.
- Earnings compares the price-only present value of year-five diluted EPS times an illustrative exit P/E. Interim dividends are excluded consistently, which can understate shareholder return. Default exit earnings yield equals required return less a growth allowance, with a 4% yield floor. Allowance is 2.5% plus one quarter of the difference between case growth and 2.5%, floored at zero. P/E equals 100 divided by yield in percentage points. This convention is independent of market multiples.
- Trailing P/E remains market capitalization divided by eligible trailing attributable profit. When consolidated income is unsuitable and the latest period is the fiscal year-end, the starred ratio uses price in USD divided by eligible filed diluted EPS. The standard ratio can differ from a provider's price divided by rounded diluted EPS. For MRVL the cash models cover standalone operations only. The earnings model remains blocked pending comparability review.

### Financial controls

Every build checks the eligible measures against their evidence, net debt arithmetic, TTM totals, share dates and SBC periods. The live build checks the SEC submissions feed and matches supplementary facts to inline filings. Price builds reuse the published financial snapshot and its event screen. Independent archived controls run in test17.py using these source statements (USD millions except shares and EPS).

| Issuer | Archived control |
|---|---|
| [Microsoft](https://www.sec.gov/Archives/edgar/data/789019/000119312526436133/msft-20260930.htm) | Operating cash 58,000 less CapEx 39,367, cover shares 7,426,194,552 |
| [Meta Q3](https://www.sec.gov/Archives/edgar/data/1326801/000162828026066773/meta-20260930.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1326801/000162828026050705/meta-20260630.htm), [release](https://www.sec.gov/Archives/edgar/data/1326801/000162828026066700/meta-09302026xexhibit991.htm) | Lease principal 2,769 less 1,805. Filing cash 96,873 less 64,088 differs from release 32,786 by 1. Review remains open. Both share classes checked. |
| [Oracle](https://www.sec.gov/Archives/edgar/data/1341439/000119312526497485/orcl-20261130.htm) | Borrowings 9,924 plus 124,927 |
| [Micron](https://www.sec.gov/Archives/edgar/data/723125/000072312526000044/mu-20261203.htm) | Cash 48,248 less PP&E 13,210, diluted EPS 41.19 |
| [Salesforce FY](https://www.sec.gov/Archives/edgar/data/1108524/000110852426000060/crm-20260131.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1108524/000110852426000260/crm-20261031.htm) | SBC 3,509 plus 2,753 less 2,426 |
| [Marvell](https://www.sec.gov/Archives/edgar/data/1835632/000183563226000034/mrvl-20261031.htm) | 878.2m common, 21.778m initial conversion shares, 922.3m diluted already includes conversion |

A routine quarterly rollover requires the reviewed annual accession, a matching archived anchor, no screened event since review, unchanged overlapping core values, consistent new periods, share movements within 5%, revenue movement within 25%, financing changes within 10% of anchor sales and margin changes within ten percentage points. See reconciliation.py for event codes and checks. Thresholds are review rules, not materiality guarantees. Amendments, flagged corporate events, new annual filings and uncertain cases require manual reassessment. Structured data cannot detect every business change. Approval of a specific release conflict stays local and does not approve any future filing.

The [Adobe 8-K/A of 1 December](https://www.sec.gov/Archives/edgar/data/796343/000079634326000175/adbe-20260902.htm) supplements CEO compensation terms. Only that specific accession and item are cleared of the capital-structure hold. Future amendments are screened separately. For META, AMD, MRVL, CRWD and ZS, matching reviewed statements and recognized event sets preserve the standalone model with a date and a disclosure. It excludes later transactions. Unrelated amendments and changed filing bases keep the existing checks.

For NVIDIA and Meta, where the normal trailing FCF is withheld, valuation can separately sum four consecutive SEC earnings releases. Each disclosed FCF must equal operating cash less investment and principal. A differing quarter must meet the existing reconciliation limits including a maximum $2m input difference. Otherwise the fallback is excluded. No automatic review approval is recorded. Filing checks remain visible. Alphabet's secondary EBITDA proxy is shown separately from the verified multiple.

### External references

Forward P/E = last Xetra price × ECB USD per EUR ÷ next fiscal year EPS in USD. Forward PEG divides that result by the annual five-year expected EPS growth in percentage points. For each ticker [consensus171.json](consensus171.json) records the Finviz EPS next Y and EPS next 5Y fields checked 28 December 2026 on pages showing 24 December quotes. Each pair was cross-checked against the provider's USD ratios. For example, [MRVL](https://finviz.com/stock?t=MRVL). The company page links to each source. These estimates can use adjusted earnings. They are separate from SEC results and have no influence on the intrinsic models. The estimates are a fixed snapshot. After seven days the view flags their age. Check for splits and fiscal rollovers before relying on old estimates.

[Simply Wall St](https://simplywall.st/terms-and-conditions) and [Morningstar](https://www.morningstar.com/copyright) are outbound links. No third-party fair values are redistributed. There is no entry form or live forecast subscription.

## Data quality

Verified means a direct disclosure passed source checks. Calculated includes cumulative subtraction, split adjustments and derived measures. Calculated & Reconciled also agrees with a separate company earnings exhibit at published precision. This is issuer evidence. It does not constitute an independent audit. Review, Unverified, Failed and Unavailable stay out of eligible outputs. Critical source or structural failures stop publication. Valuation cash flow remains unassigned.

Company Facts is matched to the inline primary document by issuer, consolidated context, dates, US GAAP tag, unit, scale and amount. Debt comparisons require an exact occurrence. Additional occurrences must agree at the precision tagged in the filing. Selected fourth-quarter per-share and share figures use earnings exhibits, with column mapping and a check against net income. Split conversion relies on the filing date and is approximate for rounded disclosures.

Each live refresh checks new SEC data, reopens changed inputs, spot-checks one fiscal year and quarter per issuer and reuses unchanged evidence. Additional checks compare selected Meta operating margins, NVIDIA gross margins and Apple and Microsoft gross profits to earnings exhibits. A rotating stored exhibit per supported issuer is requested again when available. Coverage varies by issuer and disclosure. Previously extracted evidence remains if an optional request fails. Balance sheet identities, roll-forwards and annual sums are checked when comparable inputs exist, generally within USD 1 million. The EPS consistency screen permits the greater of USD 0.02 or 10 percent to allow numerator differences.

## Debt

Total debt uses issuer-specific combinations of tagged carrying values in a single filing. See debt.py for the rules. Current and noncurrent borrowings are added once. A tagged aggregate is used for cross-checking where applicable. A confirmed total equal to the noncurrent balance can support a figure without a separate current line. Commercial paper is included where separately mapped. Microsoft and Texas Instruments use their term debt lines plus separate paper when identified. Amazon adds separate short-term facilities to the current and long-term portions. Face values and available-for-sale debt securities are excluded. Apple's quarterly rounded term debt note is checked at its filed precision. Unmapped combinations of monitored debt tags are held for review.

Net debt subtracts cash and equivalents, excluding marketable securities. Negative net debt means net cash. Separately presented lease liabilities are excluded. Combined debt and finance lease lines may include finance leases. No uniform lease adjustment is inferred. Issuer-specific or newly introduced instruments may require further mapping. An incomplete breakdown stays unavailable. See the V1.6.2 section for the additional checks on single borrowing lines and reconstructions from debt notes.

## Cash flow

The basic measure deducts cash expenditure from operating cash flow. Spending can include intangibles. Amazon adds property sale proceeds and incentives. NVIDIA subtracts principal repayments. Fortinet removes disclosed exceptional proceeds where supported. Meta now deducts finance lease principal across the series for comparability. Its FY2025 basic USD 46,109 million less USD 2,524 million gives USD 43,585 million, matching its earnings release. The Q3 2026 Meta release and cumulative subtraction differ by USD 1 million in operating cash flow. Affected metrics are excluded, as are unresolved NVIDIA cash items. Differences are not automatically attributed to rounding.

Oracle gross profit and margin use the direct expense proxy described below. For selected issuers gross profit uses revenue less cost of revenue. KLA operating income uses the face statement and a second bridge from pretax income. Broadcom and Qualcomm equity includes noncontrolling interests. Selected Intel historical cash figures use a combined tag where the statement labels the line as cash and equivalents.

## Performance

All additional measures use eligible inputs. Growth is year over year, using the corresponding quarter a year earlier. Changes across zero or negative bases use text where a percentage could mislead. Margin movements use percentage points. Revenue CAGR uses four annual observations covering three intervals. Annual ROA and ROE use average opening and closing balances. Nonpositive balances and equity including noncontrolling interests block the corresponding return. Cash conversion uses positive net income. Per-share values use weighted diluted shares. The financial data and multiples do not include forecasts. V1.5 adds an independent three-company intrinsic valuation trial below.

## Business analysis

The revenue categories, optional operating profit and geography in business.json are manual selections from annual reports. Values are in whole USD. Every displayed year's group must tie to eligible consolidated revenue or operating income. Where signed eliminations exist, ring slices represent positive categories and the table retains negative amounts. Zscaler's split is by sales channel. Groups can differ from management segments.

The economic moat and business phase are research judgements under the supplied rubric. They are separate from SEC facts and do not enter any calculation. Each of five advantages receives 0–5 points. Totals of 18–25 mean wide, 10–17 mean narrow and lower totals mean none. Links point to the annual report with browser text searches. A matching term is only a starting point for reading. Revisit the rationale, risks and dates after any change of 10-K or 10-Q. A new accession hides the assessment until reviewed. To refresh it, read both filings, reconcile the new annual columns, update the notes, scores, terms and accession numbers together, then rerun the tests. Do not copy an old score forward without reviewing the evidence.

## Valuation and supplementary facts

Trailing flows use four consecutive eligible quarters and margins use the combined numerator and sales. If a matching year-end total differs, the page discloses the difference. Differences above the lower of $2m and 0.1% of the annual amount block the total. Balance sheet amounts use the latest quarter. Each supplementary flow uses the latest full year plus current year-to-date minus the prior comparable year-to-date, or just the full year at year end. The automated path requires a single matching tag and period throughout. V1.6.2 also supports reviewed SEC statement components. Unavailable inputs stay empty. Working capital components may be incomplete.

Shares are the latest verified cover-page count or consolidated quarter-end outstanding count. Meta uses both class A and B on its filing cover. A difference of 20% or more from diluted shares blocks the count. One listed class price proxies all classes. Verify intervening splits and issuance before relying on market cap. Stock compensation, tax and payout data are informational.

Market cap in EUR equals the price times shares outstanding. The [ECB reference rate](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml) converts that EUR figure to USD for comparisons. P/E requires positive parent earnings. P/S and P/FCF require positive denominators. FCF yield retains negative cash flow. Simplified enterprise value adds total debt and subtracts cash and verified current marketable securities or short-term investments. No missing line is set to zero. Operating income proxies EBIT. The EBITDA proxy adds eligible reported or reconstructed depreciation and amortization as described below. Issuer definitions vary. No noncurrent investments, separate lease or minority interest adjustments are made.

## Prices and schedule

Xetra mappings in xetra.json were matched to the [official T7 file](https://www.cashmarket.deutsche-boerse.com/cash-en/trading/Tradable-Instruments-Xetra/xetra) dated 23 December 2026. Verify new symbols or corporate actions against that file before changing the mapping. Quotes come from [Deutsche Börse delayed Xetra post-trade files](https://mfs.deutsche-boerse.com/DETR-posttrade). The free feed is for non-commercial use under its terms. There is a 15-minute feed delay and an additional interval between checks. Prices are the latest qualifying EUR trade found in sampled minute files, including a closing window. These are neither official closes nor executable quotes. Thin trading, corrections outside the sampled window, outages and delayed jobs can affect freshness. Check the trade timestamp. Trades older than two hours are marked. Verified trades and ECB rates keep their original timestamps until replaced. Weekends, holidays, outages and sparse trading do not invalidate them. Cancelled, conflicting or mismatched trades are excluded. The five-day filter applies only to incoming files. No manual prices are used.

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

Adds ranked valuations for the 24 covered issuers. The original CRM, MRVL and MU manual calculators are available under Legacy, now with the same 10% margin of safety. Their cash-flow presets do not supply V1.6 estimates. No schema, financial extraction or scheduling changes. The new implementation consists of valuation16.js, policy16.json, sws16.json, build-time embedding, template controls and test16.py invoked by verify.py.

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

## V1.6.2 financial coverage

27 December 2026. All issuer lists, source snapshots, calculations, export paths, price mappings and tests cover 24 issuers. A comparison against an earlier, larger universe keeps only common companies and starts a fresh coverage trend. Hourly updates require the exact current universe.

### Source order and limits

Keep eligible figures unchanged. First use the existing SEC Company Facts, inline filing and earnings exhibit checks. For gaps, [recovery.py](recovery.py) reads specific consolidated columns and debt notes reviewed against the SEC documents in [sources162.json](sources162.json). Amounts are whole USD except fields ending in _m, which are USD millions. Operating expenses are in statement order. The source URLs include the filing accession. Periods, SEC links, input checks and reconciliations must match. These reviewed additions apply only to the listed filing versions. Future periods can have gaps until their statements are checked. The normal automated SEC extraction continues.

In the 23 December offline snapshot, 6,381 eligible core values and 185 supplementary values for retained issuers were unchanged. The new rules recover 152 core measures. Eighteen cash flow flags remain for manual review and one Meta FCF margin depends on a pending decision. Supplied inputs remain subject to the existing eligibility rules. Counts refer to field and period combinations, including annual and quarterly views at the same end date.

### Debt

63 additional periods have total and net debt. SEC amounts represent borrowings under the existing definition. A third party including operating leases can report a larger figure. See the [CrowdStrike balance sheet](https://www.sec.gov/Archives/edgar/data/1535527/000153552726000038/crwd-20261031.htm) and the [secondary comparison](https://stockanalysis.com/stocks/crwd/financials/balance-sheet/?p=quarterly).

For reviewed single-line presentations, require the tagged borrowing to match the one separately identified debt line, sum current components to current liabilities and combine them with noncurrent components to match total liabilities. Reject unknown additional borrowing tags and inconsistent sources. The resulting figure measures separately identified borrowings. These checks cannot rule out every amount embedded in other liabilities. Zero requires explicit evidence such as a comparative dash on the borrowing line or settlement plus an undrawn facility.

For the other periods, read the note with the same accession as current liabilities. In the source file, Alphabet, Amazon and AMD list the debt subtotal before discounts, unamortized discount and issuance costs, current carrying portion, noncurrent carrying portion and separate commercial paper, in that order. Check that the first less the second equals the third plus fourth. Add commercial paper once. Older Alphabet totals include the finance lease and other amounts in the note. Amazon's secured credit facility is already in its debt subtotal. Its 2022 paper was reported at USD 6.8 billion, so that total and its net debt inherit rounding. Palo Alto records settled notes and the undrawn facility. Fortinet uses its disclosed noncurrent balance for the two historical years with both series long term. No general zero default applies.

### Gross profit and supplementary inputs

Oracle gross profit is a calculated proxy. Subtract the first three direct costs in the [consolidated operating statement](https://www.sec.gov/Archives/edgar/data/1341439/000119312526497485/orcl-20261130.htm) from revenue. These are cloud and software (previously cloud services and license support), hardware and services. Leave separately presented intangible amortization and overhead below gross profit. Check the full expense sum against filed costs and revenue less operating income. Use annual less nine months for fiscal Q4, then gross profit divided by revenue for the margin. The proxy can differ from other vendors' allocations. The eight quarter amounts also agree with the [independent presentation](https://stockanalysis.com/stocks/orcl/financials/?p=quarterly).

Current securities are available for 20 of 24 issuers. Nine added balances reconcile cash, securities and the remaining current asset lines to total current assets. NVIDIA combines its two current marketable security classes. No separate amount was confirmed for AVGO, CRWD, LRCX and MRVL. Their EV multiples stay unavailable. Cash equivalents and investments have to be distinct to avoid double counting.

SEC D&A coverage is 22 of 24. Seven additional calculations use FY plus current YTD less prior comparable YTD for the two separate rows identified per company. They include separately disclosed acquired intangible amortization where applicable. Exclude deferred contract costs. For Microsoft use the notes rounded to USD 0.1 billion to avoid the broader cash-flow adjustment. Broadcom combines intangible and right-of-use amortization and remains excluded. See the [Microsoft annual](https://www.sec.gov/Archives/edgar/data/789019/000119312526323660/msft-20260630.htm) and [interim](https://www.sec.gov/Archives/edgar/data/789019/000119312526436133/msft-20260930.htm) disclosures.

### Secondary checks and user choice

External values are dated research references. There is no automated scraping or paid API. The Microsoft D&A check compares four quarterly values in [Stock Analysis](https://stockanalysis.com/stocks/msft/financials/cash-flow-statement/?p=quarterly) with the SEC note calculation. Secondary verified refers to agreement with primary evidence. The SEC amount drives the calculation.

The [Alphabet D&A reference](https://stockanalysis.com/stocks/googl/financials/cash-flow-statement/) covers the twelve months ending September 2026. Its full amortization basis cannot be reproduced from the two filings. Matching period and net income identify the statement, without proving the D&A definition. It stays Secondary only and is excluded by default. Inspect it in Data quality. Explicit local approval allows it for EV/EBITDA only and labels the multiple and its CSV row. Undo from the same control. A changed period, source, operating income, filing or replacement by SEC D&A disables that approval. Clearing local storage removes it. No external amount changes the published SEC inputs or any intrinsic model.

### Release tests

Run the rebuild commands above. Verification covers the 24-company universe, exact debt and supplementary benchmarks, an independent Oracle calculation from operating income, provenance mutations and model eligibility. A temporary Chrome profile exercises the source dialogs, secondary approval and undo, and checks that intrinsic estimates stay unchanged before publishing.
