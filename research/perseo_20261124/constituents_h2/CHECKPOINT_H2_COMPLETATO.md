# H2-E completed — 2026-12-10
Parent 6faa427cc4d8eeea151dd563734eb0a5c67ba5ec. Frozen H2 protocol ec3cba4b15bba45f3642185a88632ee358f99bbd. **No promotion or native replay, no new CAGR. U109/AFFINI unchanged.**
Corrected run 48496768089 success, artifact 16379450082 SHA256 e8ee5f2ae29acaafe5cdb93ec8dc11f25f4e5ae7fea98d14de6770f97e657e18. All 162 issuer response hashes match original, 158 pass, all 1462 plan-lag keys match. Valid 7d 488/731 vs 73 before; 63d 353/731 vs 52. 16/18 funds eligible. Mean weight coverage among rows with valid snapshot 85.3768/85.4184%. Original->corrected matched equity weight 54.6330->86.1051%. 577/631 series with bars; 570 stocks and 7 FX.
## Frozen prediction test
Parent T4 features SHA256 03d53b6df0b168840d49e046bb8bf6e7ed1198cfc632cfce01798bc34c1317e5; frozen AFFINI forecasts ee4a3716e76565657b0470ee2ba6cb5ddb7c9a140354563b9d57369e65a98e57. Evaluator d62eae990db21207a4d616bf785db4d8466e42dc4826260e88b78b5dad4cd30d. Python 3.13.5 NumPy 2.3.5 pandas 2.2.3 SciPy 1.17.0; single-thread. 841 valid plan-lag rows, 788 evaluated predictions (7d MSE/Brier 361/130; 63d 220/77). High-risk 7d MSE 154 rows/28 dates, Brier 69/27; 63d 94/17 and 41/16. Forecasts 2024–26, min 12 completed origin months. ETF_ONLY includes age/HHI/coverage alongside ETF features.
| Model | 7d high-risk Brier gain vs ETF_ONLY | 63d |
|---|---:|---:|
| EQUAL | +1.196657% | -0.882837% |
| WEIGHT | +0.637103% | -1.612818% |
| DISP | -0.690328% | -2.969089% |
| CONC | -1.038935% | -3.792870% |
EQUAL vs AFFINI +0.935657% full at 7d, -3.399286% excluding 2025; 2024 -15.473366%, 2025 +6.605043%, 2026 +3.111574%. Matched same 41 high-risk cases on 16 dates: 7d EQUAL .252997 vs ETF_ONLY .252259; 63d .243155 vs .241027. Pair concordance 7d 16 dates/48 pair mass AFFINI 61.4583%, ETF_ONLY 59.7222%, EQUAL 49.6528%, WEIGHT 51.7361%, CONC 54.5139%.
| Model | 7d high-risk MSE | 63d |
|---|---:|---:|
| ZERO | 24.875090 | 27.571313 |
| ETF_ONLY | 24.898395 | 27.169838 |
| EQUAL | 24.755023 | 27.614968 |
| WEIGHT | 24.850221 | 27.770123 |
| DISP | 25.201120 | 28.018552 |
| CONC | 25.139163 | 28.015711 |
8 simultaneous 95% descriptive max-t intervals, 12000 synchronized six-calendar-month bootstrap draws: none favorable; 63d CONC vs ETF_ONLY Brier absolute gain -0.009142, interval [-0.016168,-0.002115]. 17 additional mature prefix checks PASS (3 not mature), max abs 4.44e-16. Prefix on derived data/maturity masking, not physically truncated historical source. Pair/annual/common-lag diagnostics exploratory; dates and holdings highly dependent. Split QC uses retrospectively retrieved corporate actions; eligibility may depend on future vendor events. Source publication policy documented from 2022, not verified historical vintage per snapshot, missing/delisted securities and price identity proxy. No independent USA/TR test.
## SEK defect and source-only correction
500 SEK positions (6.452% total disclosed equity weight) none recognized, no .ST in quote audit. Probe run 48499414979 artifact 16379816328 SHA256 ec4a24705615777bbae0bb32228255367e3a82ab73fa0462d90f588ba2ddd034: all 28 sampled SEK rows exchange Nasdaq Omx Nordic, all unmapped. Correction protocol 6603e17acfd6f82f47808d0124d148ea00391ebd, code 2ee734762449cb1f036f1c51e65a30e0045c0a23, workflow cf83e7cb788922335c41c06d8033f935b050bd62; run 48499718467 in progress when initiated. Only this venue + SEK is routed to .ST. No relaxation of thresholds, no model changes. Check actual run/artifact, source parity and rerun same frozen evaluator, preserve H2 result. 7d mean rank corr B21/B_equal .8291; B21/own21 .7087; B_equal/own21 .6812. No causal inference.
## Durable archive
Library /ETF/Perseo_H2_Risultati_20261210.zip SHA256 03cd02b9a9ed32aaef5cc4852ee8bd08955fe451a4092f9523eebca58f9c6e55. Contains frozen code, full/prefix diagnostics, original/probe/reconciled derived audits, comparison, predictions, coefficients, all metrics, simultaneous intervals, source references, manifest. Reproduction instructions in README_COMPLETATO.md. Original source-only archive in Library /ETF/Perseo_H2_Riconciliazione_20261210.zip. Next H2.1 correction and, only then, consider direct bottom-up stock-level forecast aggregation rather than extra aggregate indicators.