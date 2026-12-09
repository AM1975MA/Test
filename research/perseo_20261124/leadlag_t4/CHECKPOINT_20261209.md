# Perseo T4 — completed 2026-12-09
Preregistration fcb07aec4048fc708665d2598b50d4705df7c1e1; full protocol SHA256 27245aa6ceaf6b77c6ad7eaa1d533507d99070eb9afa23719ec86d51e9d36df4. Parent T3 4529f027852d29a0d84e84c8d3269585a9362fdf. Executed code SHA256 fa4ecb13a9b7e33fbd4f0ba85de4c209d012ddc1dd5d2a0d65cd13710d003417. **Both gates FAIL, no promotion, no native replay, no new CAGR.** U109/AFFINI unchanged.

Five original ZIP and three corrected NPZ hashes verified against original manifest. 63464 full and 31670 prefix features, 53760 full and 21966 prefix forecasts. Parent AFFINI/CONTROLLO parity at 1e-12; feature, matured target, forecast and coefficient (282 rows) prefix parity PASS. Synthetic lag coefficient +0.672786 versus contemporaneous -0.008704, independent regression exact parity. First attempt schema collision on beta during merge, fixed by selecting only required columns, preserved failed log and original code; no protocol or threshold changes, rerun exit 0. Placebo permutes complete rows only within date/market/risk quintile, preserves availability. Direct target beta-only 21 open-open from actual execution, unlike prior close-close T3; MSE levels not comparable. Direct high-risk plans USA/EU/TR 26/39/55, rows 364/777/7605. Ranking high-risk plans 44/42/57. Feature coverage full panel 63.27/94.89/95.70%; 16/57 USA plans incomplete 63-day foreign returns, 5/57 exact date missing or short history; EU 3/55 missing/short date, TR 73/73 plans usable.

## MSE beta-only
| Model | USA | EU | TR |
|---|---:|---:|---:|
| ZERO | 21.865189 | 25.027855 | 25.953862 |
| LOCALE4 | 21.222012 | 25.682584 | 26.357685 |
| ESTERO | 21.282007 | 25.499467 | 26.184856 |
| LEAD | 21.278816 | 25.590874 | 26.210117 |
| T4 | 21.317853 | 25.588139 | 26.181267 |
| PLACEBO | 21.138121 | 25.559323 | 26.171762 |
T4 vs ZERO gain +2.5032/-2.2386/-0.8762%. USA since2024 -0.5628%, ex2025 +1.3624%. LEAD vs ESTERO +0.0150/-0.3585/-0.0965%.

## High-risk conditional Brier reduction (%)
| Reference | USA | EU | TR |
|---|---:|---:|---:|
| AFFINI | -0.7128 | +0.9613 | -0.2607 |
| CONTROLLO | -0.6660 | +1.1580 | -0.1485 |
| ESTERO | -0.2138 | -0.1208 | -0.2154 |
| LEAD | -0.2723 | -0.1453 | -0.1627 |
| PLACEBO | -0.1380 | -0.1610 | -0.1850 |
LEAD vs ESTERO +0.0584/+0.0245/-0.0526%. All 36 simultaneous max-t CIs include zero (12,000 synchronized circular 6-month bootstrap draws, 46 months). EU T4 vs AFFINI ex2025 -0.0893%.

## Post-test exploratory attribution
EU ESTERO vs LOCALE4 Brier reduction +0.8005% full, +0.8650% ex2025, positive in each 2023-26 year. Six-contrast exploratory simultaneous CI absolute full [0.000115,0.003856], ex2025 [-0.000627,0.004958]. Not primary comparison; selection after results, not independent evidence. Relative to AFFINI baseline, EU stage changes CONTROLLO -0.1989%; LOCALE4 +0.4815%; ESTERO +0.7982%; LEAD +0.0242%; regime -0.1437%. EU raw static 5-session exposure rank IC vs 1/5/21 open beta-only target -0.02385/-0.09637/-0.13746, lag1 -0.04666/+0.01873/-0.01030, same 39 high-risk plans. Pooled direct ESTERO five-day projection coefficient negative in 46/46 refits; compatible with reversal, not causal proof. Native currency and civil dates before trade open, no intraday availability timestamps; synchrony and FX confounds possible. Repeatedly explored history, not fresh holdout. One placebo not a formal randomization inference. No new CAGR inferred.

## Durable archive
ChatGPT Library /ETF/Perseo_LeadLag_T4_20261209.zip
SHA256 8b1cff647ece1af4bac45352940e6a89c4ae2b0baba0ed5663a5e28c28469a0c
38 files, source verification, complete frozen protocol, executable test_t4.py, diagnostic scripts, original schema-failure code/log, full/prefix panels, coefficients, all metrics/intervals, logs, environment and internal manifest; ZIP integrity verified. Reproduction instructions inside checkpoint in archive. Input frozen archive /ETF/Perseo_Partecipazione_Affini_input_congelato_20261208.zip (GitHub artifact 16222127474); five original source ZIPs and T2/T3 packages in Library.

Next: keep EU ESTERO observation exploratory, require prospective evidence rather than retuning. Prioritize genuinely new underlying constituent point-in-time data (breadth, dispersion, leadership, historical weights) with explicit availability/coverage audit and ETF-only control; no current holdings used as historical composition. Preserve U109.
