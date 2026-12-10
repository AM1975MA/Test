# H8-R / M1 completed — 2026-12-10
Parent 72c7c2eb489da0c513ce15cd46a497406517c074. Protocol 7f05b49137bed6c2d7b08f34675d36a87c7d738d; full preregistration SHA256 e1af5c60b983789fd30fe57f1b22f097658db2893674553be1a0aead8b896fd8. **Both primary gates failed. No native replay, no new CAGR, U109/AFFINI frozen.**
All corrected USA/EU/TR NPZ, frozen T4 and AFFINI full/prefix and H7 Cboe files match original SHA256. H8 normalized centered future variance 21 tradable open-open returns, T4 frozen beta/sigma, sum agrees with actual21 on 45182 rows max error 2.98e-11; prefix 17594 rows. E=upper+lower and archived e; q=AFFINI unchanged. Historical variance offset mean centered 21/63/126; local and observed-market risk controls, IV/RV, term, skew incremental, placebo lag21; lags1/5. Cboe source public historical, not exact vintage; no single ETF option surface; FRED crosscheck unavailable in H7.
| H8 lag1 relative gain vs CTRL | USA | EU | TR |
|---|---:|---:|---:|
| E Brier IV | -0.0196% | -0.0196% | -0.0101% |
| E Brier TERM | +0.0037% | -0.0410% | -0.0431% |
| E Brier SKEW | +0.0403% | -0.0688% | -0.0732% |
| QLIKE IV | +0.1492% | -0.0441% | +0.0167% |
| QLIKE TERM | +0.1854% | -0.0877% | +0.2737% |
| QLIKE SKEW | +0.1756% | -0.0681% | +0.2016% |
60/60 max-t 95% CIs include zero (12000 common six-month circular blocks). 50145/51796 complete rows lag1/5; mature E 32902/34547, QLIKE 29367/30941. Ten prefix tests PASS. Post-test diagnostic CTRL vs historical variance reference QLIKE +5.0445/+7.9804/+4.3229% USA/EU/TR, all QLIKE diagnostic CI cross zero; not option contribution.
## M1 — independent lookbacks
Nine raw close-close windows W5/10/21/42/63/84/126/189/252, independent joint fits on common controls, BASE and MULTI4; nine beta-only windows secondary. Common cohort 45534/53760 rows (3015 USA,3791 EU,38728 TR); 30928 forecasts each objective; mature MSE 27133, conditional Brier 6083. High-risk MSE 446/527/4562 rows USA/EU/TR, dates 32/29/33; conditional Brier 220/251/2519 on 31/29/35 dates. MSE horizon fixed 21 openings; Brier conditional tail labels original variable-length next native plan. Risk sigma residualized on all 9 raw ranks and their squares, so shared risk control depends on all windows. Beta-only historical calibration uses 126 sessions before longest 252-session window, not subtracted historical intercept. Long common-history selection reduces representativeness.
| Gain vs W21 (MSE / Brier), high-risk | USA | EU | TR |
|---|---:|---:|---:|
| W5 | +.287 / +.139% | +.080 / -.577% | -.229 / -.144% |
| W10 | +.253 / -.006% | +.072 / -.379% | +.002 / -.029% |
| W42 | +.910 / +.144% | +.114 / -.451% | +.191 / -.379% |
| W63 | +1.589 / +1.224% | +.194 / +.081% | +.224 / -.272% |
| W84 | +1.291 / +1.066% | -.180 / -.821% | +.013 / +.104% |
| W126 | +1.278 / +.319% | -.377 / -.727% | -.137 / +.057% |
| W189 | +.468 / -.266% | +.151 / -.965% | -.082 / -.172% |
| W252 | +.915 / -.281% | -.141 / -.536% | -.212 / -.129% |
| MULTI4 | +1.277 / +2.003% | -.659 / -.041% | -.148 / -.084% |
114/114 simultaneous max-t CIs cross zero, 12000 valid draws. W63 best individual raw MSE among 9 in all 3, not vs ZERO (gain -3.2730/-2.3598/-6.5221%). W63 q Brier vs AFFINI +1.2100/-2.2961/-2.9235%. W63 coefficient negative 34/34 fits both metrics; means -.18609 MSE and -.28551 logit. Raw diagnostic high-risk rank IC with native forward_return -.130736/-.059863/-.041683; actual21 -.102636/+.003222/-.062207, minimum ten rows/date. W63 Brier annual gain vs W21 2024 +2.179/+2.350/+1.229%, 2025 -.876/-3.267/-.744%, 2026 +2.934/+1.924/-1.590%. Ex2026 EU MSE/Brier -1.033/-.892%. No evidence of universal contrarian strategy. Six primary prefix tests PASS.
## Secondary training memory
W21 fixed, same common dates with 12/18/24 mature calendar months and expanding. High-risk MSE 21/20/19 dates USA/EU/TR; Brier 20/20/21.
| Gain vs expanding (MSE / Brier) | USA | EU | TR |
|---|---:|---:|---:|
| 12 months | +1.632 / -.377% | +.470 / -.933% | +3.813 / -1.950% |
| 18 months | +.691 / -1.106% | +.287 / -.946% | +1.857 / -.431% |
| 24 months | -.251 / -.781% | +.039 / -.147% | +.607 / -.818% |
Secondary family of 18 max-t intervals: 17 cross zero; TR MEM12 MSE delta +1.56886, CI [.108299,3.029424], but MSE 39.574959 vs ZERO 37.401244 (+5.8119% worse), only 19 dates. MEM12 Brier worsens all full common dates, improves all in 2026 and worsens all 2025. Four memory prefix passes. No joint variation of memory and lookback yet. 
## Durable archive
/ETF/Perseo_H8_Momentum_20261210.zip SHA256 2f7b7cc3ed0f29f154d76baa768a2783fff0f4257b6ab2f18eb12c29c4aebe61, Library file_00000000414481f59d8458f58e55423e. 56 manifest files, zip integrity PASS. Code common.py eda1f24991641b7280dc5a755894ad0c070ea14e33a725500f4eb66282f6acec; risk.py f13ad6445a875b28bc2a0690149e1f2d7a286e6207b127c3386c8c4697cf75bb; momentum.py f963085b83466a7ea54a7ccd199ff832bdd3120819c137b001268fefea965a21. Complete source/dependency copies, metrics, predictions, coefficients, coverage, all intervals, memory and rank diagnostics, input and file manifests, reproducibility README. Independently recomputed 198 archived primary losses max error 5.68e-14. 20 tabulated prefix checks PASS. Historical 2024–26 evaluation repeatedly explored, no fresh holdout. Next: preregister nested walk-forward selection/combination of lookback and training memory using only past mature OOS losses, contrast against fixed window and original AFFINI; do not select retrospectively best 63. Native U109 unchanged.