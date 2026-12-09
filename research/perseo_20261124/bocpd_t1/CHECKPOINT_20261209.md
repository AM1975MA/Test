# Perseo T1 BOCPD — completed 2026-12-09
Preregistration: 8ba41996cb184215d5f76c77d43a7784e18e331a. Status: **FAIL promotion gate, no new CAGR, no native replay**. U109 and AFFINI unchanged.

All three corrected price NPZ hashes match immutable original manifest. Feature count 63,464 full and 31,670 prefix; 53,760 forecasts full and 21,966 prefix. Feature/forecast/placebo prefix parity and archived AFFINI/LOCALE parity passed at 1e-12. Independent segmentation enumeration max absolute error 8.33e-16. Forecast sample 2023–2026 after 12-month training warm-up: USA 44, EU 42, TR 57 evaluated plans. Coverage USA 100%, EU 98.92%, TR 97.38%.

## Relative Brier reduction in highest risk quintile (%)
| Reference | USA | EU | TR |
|---|---:|---:|---:|
| CONTROLLO | +0.2231 | -0.0470 | +0.0346 |
| AFFINI | +0.1767 | -0.2460 | -0.0774 |
| PLACEBO_T1 | +0.1042 | -0.1861 | +0.0499 |

All nine simultaneous 95% CIs (12000 synchronized circular six-calendar-month bootstrap draws, max-t) include zero. vs CONTROLLO, absolute Brier gain times 10000 USA +5.58 [-2.41,+13.56], EU -1.17 [-12.05,+9.71], TR +0.85 [-4.00,+5.71]. Excluding 2025 relative gain vs CONTROLLO: USA +0.2023%, EU -0.1399%, TR -0.0009%. High risk matched pair concordance vs CONTROLLO: USA unchanged, EU +0.223 pp, TR -0.059 pp. No market meets preregistered 2% gate.

Descriptive post-test: pooled corr(adaptive mean,V21) USA .813, EU .845, TR .833. Median posterior mean run length about 53 valid observations. Simulated isolated +5 sigma last-observation shock produces mean P(r<=5)=57.08% versus 7.88% under null, despite Student-t predictive. In the actual panel, top cp5 decile has more frequent two-tail outcomes than other valid ETFs, not consistent direction across markets; not adjusted for existing risk score or volatility and not confirmatory. T2 should distinguish drift regime from volatility and explicitly model duration, independently of failed T1. Do not treat T1 as a new trading layer.

## Durable archive
ChatGPT Library /ETF/Perseo_BOCPD_T1_20261209.zip
SHA256 274f1028d114da85dd46e7f0a7a1faea903aa17fff1a4f8126e3fe7ba070caea
Includes immutable full preregistration (SHA256 fa9e615911323c42c5ae6f2b81cc9e29cd308093b26e487a922f7b62c7d6a938), complete executable test_t1.py, full/prefix feature and probability panels, fitted coefficients, plan-level scores, annual/stress tables, bootstrap CIs, logs, audit, environment and manifest. Input code/panels from /ETF/Perseo_Partecipazione_Affini_input_congelato_20261208.zip (GitHub artifact 16222127474). Five original input ZIPs in Library, hashes as valore_marginale/FONTI.sha256. Exact reproduction instructions inside archive. No new CAGR inferred from Brier. Historical sample repeatedly explored, not prospective holdout.
