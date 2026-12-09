# Checkpoint H1 / H1-E — 2026-12-09
Parent T4: 87184c056f637bdd0d1316ac1434e4b2aa4e2c1e. No change to U109/AFFINI, no economic replay, no new CAGR.
Protocol H1 e868aed098496868a114b833ff971bad68a48d27; exploratory H1-E locked f0c674e5f133406d88433bb9843ab915b6db107c before outcome evaluation.
## Source audit
- Massive ETF Global constituents endpoint NOT_ENTITLED; Financial Datasets account no credits; no purchases.
- SEC official N-PORT archive exists since 2019; e.g. IHI 2020-03-31 report filed 2020-06-01. Automated ZIP access HTTP 403; not bypassed.
- Legacy iShares endpoint 0/30: 25 HTML responses HTTP 200, 5 HTTP 500. New BlackRock JSON endpoint 25/30 exact dates across IHI, IVV, EXV1, EXV3, SMEA (five dates each), EXSA 0/5 HTTP500. SMEA ISIN IE00B4K48X80 maps EUNK.DE in EU and same ISIN in TR.
- Weight schema audit 22/25 of retrieved compositions pass: IHI 5/5, IVV 2/5 (2019, 2020, 2023 weights not numeric), EXV1 5/5, EXV3 5/5, SMEA 5/5. In passing samples weight sum 99.99992–100.05% approximately (exact min 99.99992), positive equity weight 98.26327–99.90000%, 100% of positive equity weight has format-valid ISIN, no duplicate ISIN. This is identifier-format/schema coverage, not return-price coverage or validated security mapping. Publication time not independently verified in any of 25; no source qualifies as verified PIT for H2. Raw issuer payloads not retained in this archive; response SHA256 and QA retained.
- Source secondary phuazz/breadth-thrust-etf frozen a6969bd1a924e33644cc339473b9e2213e528a0d; 18 EU sector ETF series, 31,356 daily ETF observations 2020–2026-11-02; 19,362 pass roster/count QA (61.75%). Unweighted breadth, historic tickers may lack delisted prices; no verified first-publication time or holdings weight coverage. EU rows aligned to known signal date minus 7/63 days, no forward data. 731 native rows at each lag, 605/590 count-QA valid, 521/506 after local ETF price-window eligibility; 18 distinct funds. TR has overlapping ISINs, 1037 rows per lag, 828/836 count-QA valid; not used as independent evidence. No USA secondary series in this test.
## H1-E exploratory matched walk-forward
Monthly expanding logistic offset AFFINI, >=12 completed training months. Control: ETF log price/MA50, price/high63, 21-session momentum, vol. Add unweighted stock-level MA50/high63 breadth. Same rows, no target leakage in fitting; historical source availability is unverified. Conditional Brier, equal date weighting, all risk and deciles 9–10; descriptive 12,000 circular block bootstrap six decision dates, unadjusted multiplicity. 
|Lag|Sample|n/date|Brier AFFINI|ETF-only|Breadth|Gain vs ETF-only|95% descriptive absolute delta|
|---|---|---|---|---|---|---|---|
|7d|all|148/26|.248154|.250851|.249753|+0.438%|[-.000677,.003217]|
|7d|high risk|88/25|.250517|.252619|.249074|+1.403%|[.000641,.006033]|
|63d|all|139/24|.248637|.254269|.260487|-2.445%|[-.011644,-.001660]|
|63d|high risk|83/24|.254910|.258325|.262095|-1.460%|[-.009798,.000495]|
7d high risk gain vs original AFFINI +0.576%; 7d all risk -0.644%. Tests not independent, retrospective source, small cohort and coverage selection, potential survivorship/revisions, no weighted breadth, no family-wise claim, no promotion. Dates 2024-06-03/2024-10-01 through 2026-10-01.
## Decision
H1 data-access progress; strict PIT gate NOT PASSED. H1-E is an exploratory observation only. Next H1.1: build weighted, dated holdings panel of 18 EU ETFs, match ISIN to historical securities including delistings, reconcile against dated issuer/regulatory disclosures and record earliest demonstrable publication, retain raw snapshots where permitted; test only known composition before signal. H2 weighted breadth, dispersion and leadership with paired identical coverage; don't select 7d post hoc or invent new CAGR.
## Reproducibility
GitHub Actions runs 48420443128, 48421018572, 48421534767 (artifacts 16342361223, 16340549693, 16343106179); full audit CSVs and pilot script/results in /ETF/Perseo_Constituents_H1_20261209.zip (local generated archive). Inputs frozen T3/AFFINI and original EU corrected prices. 
