# Methodology

## Principles

1. **Observed, dated, sourced.** Every statistic is an observation published by a named source for a stated period. The Atlas stores it with that period and never relabels it as "current".
2. **No invention.** The platform does not estimate, interpolate, forecast or back-fill missing values. An indicator without verified data is shown as *not available*, with the reason.
3. **Missing is not zero.** A withheld or absent value is stored as NULL with a suppression status and is rendered as a dash, excluded from totals and rankings, and drawn in a separate "no data" colour on maps.
4. **Like with like.** Figures from different programs are never combined into one series, even when they share a name.

## Indicators and their caveats

- **Establishments, employment, payroll (County Business Patterns, `census-cbp-it`).** Establishments with paid employees; mid-March employment; annual payroll. Reference years 2017, 2022 and 2023, national and state, for NAICS 334 (computer and electronic products) and its semiconductor and equipment children, 511210 (software publishers), 518210 (data processing and hosting), 519130 (internet publishing and web search portals) and 5415 (computer systems design) with its children. **All three CBP files publish information industries on the NAICS 2017 basis**: the 2022 and 2023 files still use 511210 and 519130 and contain no 513210 or 519290. The Atlas therefore labels every CBP observation "NAICS 2017 basis" and does not relabel them to NAICS 2022 codes. CBP applies noise infusion and withholds some cells; source flags are preserved and withheld cells are NULL.
- **Monthly employment and producer price indexes (BLS CES and PPI, `bls-it-series`).** CES employment for the Information sector (NAICS 51), software publishers (5132), computing infrastructure and data processing (518), computer systems design (5415), computer and electronic products (334) and semiconductors (3344); PPIs for semiconductors, computers, software publishers and hosting. CES and CBP both measure employment but are different programs (monthly survey vs. annual administrative count, different reference periods); they are stored as separate datasets and never merged. Index levels are relative to each series' base period. Recent months are preliminary and revised; each refresh is a new dataset version.
- **Occupational employment and wages (BLS OEWS, `bls-oews-it-occupations`).** National cross-industry estimates for 17 computing occupations (SOC 2018): employment, annual mean wage and annual median wage, May reference period. These count people in an occupation across all industries, so they are not comparable with industry employment from CBP or CES. Values BLS does not publish are NULL.
- **Change indicators** are computed only between two observations of the same metric from the same program (for example CBP employment 2017 → 2023), never across programs.

Indicators the Atlas does **not** have (value added, IT trade, digital-economy accounts, data-center counts and energy) are listed in the overview as *not available*, with the reason.

## Disclosure control

State is the finest geography. The IT datasets are published aggregates; the platform computes no cells of its own from unit-level data, so the minimum-cell rule (`ATLAS_MIN_CELL_SIZE`) is in place but currently unused. Cells withheld by the source stay withheld (NULL with `suppressed_by_source`). No complementary-suppression analysis is performed beyond this rule, which is a known limitation recorded in the plan.

## Content

Explanatory content (segments, technology components, ontology classes, occupations, service blueprints, controls, reliability practices, regulations, incidents, courses) is original summary text written for the Atlas, each record citing registry sources. Incident case studies report findings from official investigations and separate documented facts from unknowns. Regulatory entries record a legal status and the date it was last verified. Service blueprints are fictional reference architectures, not descriptions of any real system. The cloud ontology rewords NIST SP 800-145 and SP 500-292 concepts in original text and maps each class to the NIST term; its IRIs use a placeholder namespace (`https://applied-insight.example/`) that does not resolve.

## Knowledge graph

Nodes are published records and categories; edges are derived from the cross-references in the seed content. Each edge stores its source, an evidence statement, a confidence level, a verification status and a review date. Supply-chain and cross-sector edges link **categories of industry**, labelled *documented*, *widely accepted* or *illustrative*; widths in diagrams are uniform because no flow quantities are loaded.

## Simulations

All four models are synthetic teaching models on fictional systems with abstract units. Results depend on the stated assumptions, are reproducible from the seed, and are labelled synthetic in the UI and in exports. Monte Carlo outputs show the median with a 5th–95th percentile band. Sensitivity analysis varies defensive levers one at a time; the models do not search for damaging scenarios and cannot be pointed at real facilities.

## Maturity self-assessment

Thirteen domains, four practices each, rated 0–5 (0 = not assessed). A domain score is the mean of its **rated** practices; unrated practices are excluded rather than counted as zero. The overall score is the mean of rated domains. The roadmap lists practices at level 1 ("Now"), level 2 ("Next") and level 3 without confirmed evidence ("Later"). The baseline shown on the radar chart (level 3) is illustrative. This is an educational instrument designed for this platform; it is not a NIST assessment, a certification, or evidence of regulatory compliance.

## Assistant

Requests are screened for unsafe or out-of-scope intent, then answered from the top-ranked passages of published Atlas content. Without an API key the answer is the passages themselves; with one, a model writes a short answer restricted to those passages and must cite them. Citations are registry sources attached to the retrieved records, so they cannot be invented. Retrieved text is treated as data, not instructions.

## Research index

Publications are retrieved from OpenAlex by fixed topic queries and ranked by citation count. This is a bibliographic convenience, not a systematic review: some highly cited results are only loosely related to the chemical sector, and inclusion is not endorsement.
