# Sharia Screening Methodology

## Status

- Document status: draft
- Methodology version: `0.1.0-draft`
- Intended use: internal research screening only

This document defines a proposed house methodology for a future optional Sharia-screened universe in this repo.

This methodology is:

- an internal research implementation
- informed by publicly available Sharia screening frameworks
- not affiliated with, endorsed by, certified by, or licensed by SP Funds, S&P Dow Jones Indices, or AAOIFI

This methodology is not a religious ruling and does not constitute financial, legal, tax, or investment advice.

## Safe Product Wording

Use the following wording in product/UI surfaces:

- Feature name: `U.S. Sharia-Style Screened Universe`
- Subtitle: `Internal research universe using a published-rules-inspired screening framework`
- Status badge: `Draft methodology`
- Helper text: `Applies business-activity and financial screens defined in this repo's methodology document.`

Do not use:

- `SPUS-style screened universe`
- `S&P Shariah-style universe`
- any wording that implies endorsement, licensing, certification, or official replication

Suggested UI disclaimer block:

> This screening framework is an internal research methodology informed by publicly available Sharia screening frameworks. It is not affiliated with, endorsed by, certified by, or licensed by SP Funds, S&P Dow Jones Indices, or AAOIFI. It is a research tool only and does not constitute religious, legal, tax, or investment advice.

Suggested opt-in helper text:

> This universe is optional. It is not enabled by default. Users may opt into additional screening rules, including an optional accounts-receivable screen with configurable thresholds.

## Scope

This methodology is intended to screen a large-cap U.S. equity universe into a narrower research universe by applying:

1. business-activity exclusions
2. financial ratio screens
3. data-quality requirements

The first implementation target should be a house screen over a U.S. large-cap benchmark universe already supported by the app. The methodology should not be described as an official SPUS or S&P Shariah replication.

## Base Universe

Unless a different universe is explicitly configured and labeled, the screening input universe is:

- active constituents of the app's selected U.S. large-cap benchmark universe

For a future first implementation inside this repo, the safest default is:

- `russell_1000_subset`

If a later implementation uses S&P 500 constituent data, the app should do so only if the constituent list is sourced lawfully and the UI language remains non-affiliative.

## Screening Sequence

Apply the following steps in order:

1. Start with the configured base universe.
2. Remove securities with missing required business-classification inputs.
3. Apply business-activity screens.
4. Apply financial ratio screens.
5. Remove securities with missing required accounting inputs for those screens.
6. Mark remaining securities as passing the methodology for that evaluation date.

The default policy for missing required screening inputs is:

- fail closed

That means a security is excluded if the required input cannot be computed reliably.

## Business-Activity Rules

### Rule A: Prohibited Primary Business Exposure

Exclude a security if its primary business classification falls into a prohibited business category.

Initial prohibited categories should include:

- alcohol
- gambling
- pork-related products
- adult entertainment
- tobacco and nicotine products
- conventional banking
- conventional insurance
- interest-based consumer lending

### Rule B: Revenue Tolerance Test

If business-involvement or segment-revenue data is available, exclude a security if:

- `non_permissible_revenue / total_revenue >= 0.025 with option for the user to use 0.05 instaed`

Equivalent percentage form:

- non-permissible revenue must be `< 2.5%` of revenue to pass

### Rule C: Additional Optional Exclusions

If the product owner wants a stricter variant, optional additional exclusions may be layered on top and versioned explicitly, for example:

- aerospace & defense
- financial exchanges & data
- transaction and payment processing services
- data processing & outsourced services

These optional exclusions must be presented as a stricter house policy, not as a claim of official SPUS replication.

Optional exclusions may include:

- weapons / armaments

## Financial Ratio Rules

The draft house methodology uses published threshold structures commonly associated with public Sharia screening frameworks.

The methodology is split into:

- core default screens
- optional user-elected stricter screens

By default, the product should not exclude companies based on accounts receivable. That screen should only apply if the user explicitly opts into it.

### Definitions

Let:

- `MVE36` = 36-month average month-end market value of equity
- `Debt` = interest-bearing debt
- `CashAndIBS` = cash plus interest-bearing securities
- `Receivables` = accounts receivable

### Formula 1: Leverage Screen

Pass only if:

- `Debt / MVE36 < 0.33`

Equivalent percentage form:

- `Debt / MVE36 < 33%`

Note:

- in this draft, the leverage screen uses a fixed `33%` threshold
- it is intentionally not user-configurable in the first version

### Formula 2: Cash Screen

Pass only if:

- `CashAndIBS / MVE36 < 0.33`

Equivalent percentage form:

- `CashAndIBS / MVE36 < 33%`

Note:

- in this draft, the cash screen also uses a fixed `33%` threshold
- Formula 1 and Formula 2 intentionally share the same default threshold in this methodology draft

### Formula 3: Receivables Screen

This is an optional opt-in screen. It is not part of the default product behavior.

If the user enables the receivables screen, pass only if:

- `Receivables / MVE36 < 0.49`

Equivalent percentage form:

- `Receivables / MVE36 < 49%`

Supported user-selectable thresholds for the receivables screen are exactly:

- `30%`  -> `0.30`
- `33%`  -> `0.33`
- `33.33%`  -> `0.3333`
- `49%`  -> `0.49`

Recommended product behavior:

- default: receivables screen disabled
- if enabled: user must explicitly choose one threshold
- the chosen threshold must be shown in the UI, saved with the run, and included in any exported results

Example stored configuration:

- `receivables_screen_enabled = true | false`
- `receivables_screen_threshold = 0.30 | 0.33 | 0.3333 | 0.49 | null`

### Formula 4: Non-Permissible Revenue Screen

If revenue-involvement data exists, pass only if:

- `NonPermissibleRevenue / Revenue < 0.05`

Equivalent percentage form:

- `NonPermissibleRevenue / Revenue < 5%`

## Exact Field Requirements

The methodology requires standardized fields for each security and evaluation date.

### Market Data Fields

- daily adjusted close or equivalent price series
- shares outstanding
- market capitalization or enough inputs to derive it

### Business-Activity Fields

- primary industry classification
- preferably GICS sector, industry group, industry, and sub-industry
- business-involvement flags or segment revenue mapping for prohibited categories

### Accounting Fields

- revenue
- accounts receivable
- cash and cash equivalents
- short-term interest-bearing securities, if available separately
- short-term borrowings
- long-term debt
- total interest-bearing debt if available directly

### Optional Supplementary Fields

- total assets
- total liabilities
- net income
- operating cash flow
- free cash flow

These supplementary fields are useful for broader portfolio research, but they are not sufficient by themselves to implement the full draft Sharia screen.

## Data-Source Requirements

### Minimum Required Sources

At minimum, the methodology needs:

1. live or otherwise trustworthy price history
2. reliable shares-outstanding data
3. standardized fundamentals
4. reliable business-classification or business-involvement data

### Repo-Compatible Source Plan

For this repo, the most realistic source split is:

- price history: Polygon / Massive
- shares outstanding and core financial statement items: SEC EDGAR company facts
- business classification / involvement data: external classification provider, licensed index data, or a maintained house mapping layer

### Current Source Gap

The repo currently has:

- live price support
- SEC-based core fundamentals support

The repo does not yet have:

- a robust prohibited-business mapping layer
- standardized receivables and cash-plus-interest-bearing-securities extraction across the universe
- a 36-month market-value calculation workflow dedicated to this methodology

## Exact Computation Notes

### Market Value of Equity

For each security:

1. compute month-end market capitalization for each month in the trailing 36-month window
2. use:
   - `month_end_market_cap = month_end_close * diluted_shares_outstanding`
3. compute:
   - `MVE36 = average(month_end_market_cap over the trailing 36 months)`

If fewer than 36 monthly observations are available, the default draft policy is:

- fail closed

If the team later decides to allow a shorter-history fallback, that change must increment the methodology version and be disclosed.

### Debt

Preferred definition:

- total interest-bearing debt

Fallback construction if direct debt is unavailable:

- `short_term_borrowings + current_portion_of_long_term_debt + long_term_debt`

If the data cannot reliably isolate interest-bearing debt, the security fails closed.

### Cash and Interest-Bearing Securities

Preferred definition:

- cash and cash equivalents
- plus short-term interest-bearing investments / marketable securities

If those cannot be isolated reliably, the security fails closed.

### Receivables

Preferred definition:

- trade and other accounts receivable, net

If receivables cannot be extracted comparably, the security fails closed.

## Evaluation Timing

Recommended default review schedule:

- monthly

At each review:

1. refresh prices
2. refresh fundamentals
3. refresh business-involvement / classification data
4. rerun the screen

The app should display:

- methodology version
- evaluation date
- data as-of date
- pass/fail reason per rule

## Output Requirements

For each screened security, store and expose:

- `passed_sharia_style_screen`
- `failed_business_activity_screen`
- `failed_leverage_screen`
- `failed_cash_screen`
- `failed_receivables_screen`
- `failed_non_permissible_revenue_screen`
- `failed_due_to_missing_required_data`
- raw values used in each ratio
- receivables-screen enabled/disabled flag
- receivables-screen threshold used for that run
- methodology version
- data source metadata

This is required for auditability.

## Known Limitations

This draft methodology has several important limitations.

### 1. No Religious Certification

This repo is not a Sharia advisory body. A passing screen in this app is not a religious ruling or certification.

### 2. Business-Activity Mapping Is Not Yet Implemented

The current repo does not yet maintain a production-quality prohibited-business classification layer.

### 3. SEC Data Is Not Enough for Full Standardization

SEC EDGAR is valuable, but it does not provide a fully normalized, universe-wide business-involvement dataset and may not expose all screening inputs in a uniform way across issuers.

### 4. Balance-Sheet Field Comparability

Interest-bearing debt, receivables, and interest-bearing securities are not always uniformly named across filers.

### 5. Historical Comparability

If the methodology changes, old screened results are not directly comparable unless both:

- the methodology version
- the historical source set

are preserved.

## Versioning Policy

Use semantic-style methodology versions:

- `MAJOR.MINOR.PATCH`

Rules:

- `MAJOR`
  - change when thresholds, exclusion categories, base-universe policy, or missing-data policy change in a way that can materially change membership outcomes
- `MINOR`
  - change when new diagnostics, additional transparent fields, or stricter optional overlays are added without changing the default rule set
- `PATCH`
  - change when wording, documentation, labels, or non-economic implementation details are corrected without changing screening outcomes

### Current Draft Version

- `0.1.0-draft`

Interpretation:

- `0` means not production-ready
- `1` means first draft rule set
- `0` patch means no documentation-only revision has yet been published after the initial draft

## Recommended Next Implementation Steps

1. Add a methodology version field to any future Sharia-screened universe artifacts.
2. Add a business-classification and prohibited-activity mapping layer.
3. Add standardized debt, receivables, and cash-plus-interest-bearing-securities extraction.
4. Add monthly screen outputs with pass/fail reasons by rule.
5. Add explicit UI disclaimers before exposing the feature as user-selectable.
6. Make the receivables screen a user opt-in setting rather than a default exclusion.
7. Add a comparison workflow against an SPUS holdings snapshot that shows:
   - names in the SPUS snapshot that pass the app's methodology
   - names in the SPUS snapshot that fail the app's methodology
   - clear failure reasons, methodology version, enabled optional screens, and snapshot dates

## Optional SPUS Snapshot Comparison

If this repo later adds an SPUS comparison view, it should be presented only as a holdings-snapshot comparison against the app's internal house methodology.

Recommended UI wording:

- `SPUS Snapshot Comparison`
- `Compare an SPUS holdings snapshot with this app's house screening methodology`
- `These names appear in the SPUS holdings snapshot but did not pass this app's screen.`

Required disclaimer:

> This comparison is provided for research and auditability only. Differences may reflect snapshot dates, data-source differences, optional screen settings, or differences between this app's house methodology and third-party methodologies. This feature does not imply affiliation with, endorsement by, or replication of SP Funds or any third-party index methodology.

## Source Basis

This draft is informed by publicly available methodology and disclosure materials, including:

- S&P Shariah Indices Methodology:
  - https://www.spglobal.com/spdji/en/documents/methodologies/methodology-sp-shariah-indices.pdf
- SPUS prospectus / SEC filing:
  - https://www.sec.gov/Archives/edgar/data/1742912/000199937124011646/spus-497_090924.htm
- AAOIFI standards portal:
  - https://aaoifi.com/shariaa-standards/?lang=en

Those sources should be consulted directly if this draft moves closer to implementation.
