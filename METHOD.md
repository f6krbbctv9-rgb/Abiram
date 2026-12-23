# Abiram 1.2.1

Open the [dashboard](https://f6krbbctv9-rgb.github.io/Abiram/). Select a cell to inspect all periods, then a value for evidence. Select Exceptions for excluded values. Select Cash flow for the company-specific bridge. Data quality CSV contains every period, status, raw amount, eligible amount and source links. Financials CSV includes only eligible values.

## What qualifies

Verified means a direct disclosure matched the extractor checks. For SEC facts the primary comparison is against the original inline filing by company, consolidated context, period, US GAAP tag, unit, scale and amount. Company Facts and the filing share the same origin. Earnings exhibits supply selected missing EPS and weighted share figures using table labels, column mappings and net income consistency checks. These are issuer disclosures, without independent external assurance.

Calculated includes split conversions by filing date, quarterly subtraction of like cumulative periods, calculated profit lines, ratios and FCF. Only verified or calculated numbers are exported in each period's eligible map. Review, Unverified, Failed and Unavailable stay out of eligible outputs. Raw source values remain visible for investigation. No DCF is enabled.

## Snapshot of 23 December 2026

The 25 issuers cover 5 annual and 8 quarterly periods each. Of 6,175 cells, 283 were recovered against the V1.1 baseline without changing previously populated amounts. Oracle lacks a confirmed comparable gross profit line and gross margin for 13 periods. Six NVIDIA cash inputs differ between the release and the cumulative calculation across five quarters. Those inputs and the ten dependent FCF and margin values are excluded.

Gross profit for Alphabet, Amazon, Meta, Qualcomm and KLA uses revenue less cost of revenue. KLA operating income uses the face statement operating costs and a second bridge from pretax income. FY22 and FY23 have no separate impairment expense on the face statement. Broadcom and Qualcomm equity includes noncontrolling interests. Four Intel cash observations use the combined cash tag where the statement labels the line as cash and equivalents. Split conversions of rounded data are approximate.

The FCF bridge uses disclosed spending, which can include intangibles. Amazon adds proceeds and incentives, NVIDIA deducts principal payments, and Fortinet excludes disclosed exceptional proceeds where supported. Negative FCF is possible. Compare definitions before comparing companies.

## Refresh and safeguards

Each refresh checks new SEC facts, reopens changed filing inputs and samples unchanged rows. Unchanged evidence may be reused from the packaged filing snapshot. The build checks periods, formula dependencies, annual sums when four quarters overlap, balance sheet and cash movement identities where available. Statement comparisons generally allow up to USD 1 million for rounding. The EPS consistency screen permits the greater of USD 0.02 or 10 percent for numerator differences. Hard failures such as a core source mismatch stop deployment. Other issues are flagged per cell. A successful build cannot guarantee issuer accuracy.

Changes compares overlapping periods with the previous public snapshot, then a local snapshot or the labeled V1.1 reference if unavailable. Revisions require investigation. Eligible counts retain up to 30 build dates when prior history is available. The comparison feed never supplies financial inputs.

## Own and rebuild

Use Python 3.12. Run these commands from this folder.

    python -m pip install -r requirements.txt
    python build.py
    python verify.py

Open public/index.html. The offline build uses the packaged December snapshot. For a live build, set SEC_EMAIL in the environment to your contact address and run python build.py --live followed by python verify.py. Keep credentials outside the repository. The GitHub workflow uses the existing Actions secret, manual refresh and Tuesday to Saturday schedule at 05:37 UTC. The dashboard needs no paid data feed, AI subscription or API key.
