# Perseo T2 — completed 2026-12-09
Preregistration fe7f121d46a47bda0972d83c5fa4dc3b4b05c38e. **FAIL promotion gate, no new CAGR, no native replay.** U109 and AFFINI unchanged, no BOCPD predictions used.

Five source ZIP and three corrected NPZ hashes match original manifest. 63,464 full and 31,670 prefix feature rows; 53,760 full and 21,966 prefix forecasts. Parent AFFINI/LOCALE and T1 AFFINI/CONTROLLO parity passed; feature and forecast prefix parity at 2024-06-14 passed. Dense joint-state forward recursion audit max absolute error 1.44e-15, 8 cases. Valid high-risk plans USA 44, EU 42, TR 57, 2023–2026 after training warmup. Coverage USA 100%, EU 98.92%, TR 97.38%.

## Relative Brier reduction highest-risk quintile (%)
| Reference | USA | EU | TR |
|---|---:|---:|---:|
| AFFINI | -0.491365 | -0.306153 | -0.158084 |
| CONTROLLO | -0.444686 | -0.107013 | -0.046038 |
| VOL_MODEL | -0.464414 | -0.088999 | +0.012194 |
| HMM | -0.269077 | -0.232112 | +0.000093 |
| PLACEBO_T2 | -0.447465 | -0.225514 | +0.032980 |

All 15 simultaneous max-t 95% CIs from 12000 synchronized circular six-calendar-month bootstrap draws include zero. Excluding 2025 vs HMM USA -0.371740%, EU -0.315176%, TR +0.001828%; vs AFFINI -0.6023%, -0.3434%, -0.1366%. No basket meets preregistered 2% gate.

## Mechanism
HMM21/HSMM21 correlation USA .962635, EU .963230, TR .963862. Posterior mean residual duration USA 41.98, EU 42.06, TR 41.92; cross-sectional pooled SD 1.09/1.04/1.17 observations; stationary prior 42. Age is weakly identified under this fixed specification.

Synthetic 256 paired paths per scenario: mean HSMM P(high vol) 20.70% null, 81.98% isolated +5 sigma shock, 28.22% persistent +0.5 sigma drift over 21 observations, 80.65% doubled vol over 21; corresponding predicted cumulative drift 0, +0.336, +1.965, 0. Zero symmetric means arise from antithetic construction. No market evidence.

Exploratory post-test trajectory diagnostic: next 21 local close-to-close cumulative residuals, beta/intercept/sigma frozen at origin, require all future returns observed and same valid rows for all models; plan equal-weighted. High-risk sample 45/41/56 plans USA/EU/TR and 627/762/7791 rows, different target maturity from main test. MSE for ZERO: 27.9782/25.5590/27.4709; HMM: 28.4724/25.6798/27.4632; HSMM: 28.1000/25.6755/27.8435. HSMM improves naive F21/V21 extrapolation but fails zero residual forecast MSE all baskets. HSMM rank IC .0835/.0982/.0930; HMM .0636/.0956/.1365. Descriptive only, no claim of significant edge. Fixed assumed filter parameters, not estimated; failure does not rule out entire HSMM family. History repeatedly explored; one placebo not formal randomization inference. No new CAGR inferred.

## Durable archive
ChatGPT Library /ETF/Perseo_SemiMarkov_T2_20261209.zip
SHA256 9114a1a150f50da92e6477f91a80010ac08ff72e4365f0e04a8bb476b3431f3f
Full protocol (SHA256 ee4e67ead3b3768eb3c9f57872418dbd78dc349ed28f421813f0f6a2be902806), test_t2.py, diagnostica.py, full/prefix panels, coefficients, annual and stress metrics, bootstrap intervals, logs, source and archive manifests, reproducibility instructions. Input frozen archive from Library Perseo_Partecipazione_Affini_input_congelato_20261208.zip, five original inputs in Library, T1 archive for independent baseline parity. Do not combine failed T1/T2 as an active trading layer.
