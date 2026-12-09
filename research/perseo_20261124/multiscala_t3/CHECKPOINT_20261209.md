# Perseo T3 — completed 2026-12-09
Preregistration 36ec365772ddb5f1e6b3e27c8186f2b8153a995d; frozen local protocol SHA256 32a450a9508b5efc1265b146ea6c21c08927c7b200bd955747c5931759935065. Parent T2 9841b53a9eeefdd984fc919c0d6fcecc84b474ea. Both gates FAIL. No native replay, no new CAGR, no promotion; U109/AFFINI unchanged. Five ZIPs and three corrected NPZs match original source hashes. 63464 full and 31670 prefix features, 53760 full and 21966 prefix forecasts. AFFINI/CONTROLLO parent parity; feature, mature-target, coefficient (198 rows), and forecast prefix parity PASS. Synthetic tests PASS. Forecast coverage USA 100%, EU 94.80%, TR 91.12%. Direct 21-local-close target evaluated on same complete rows, 45/40/54 high-risk plans, 627/736/7428 ETF-plan rows USA/EU/TR; native ranking target is different, 44/42/57 high-risk plans.

## Direct MSE
| Model | USA | EU | TR |
|---|---:|---:|---:|
| ZERO | 27.978206 | 25.876623 | 27.284312 |
| STATICO | 28.691392 | 25.466142 | 26.466124 |
| PRECISIONE | 27.898959 | 25.665929 | 26.776576 |
| T3 | 27.899646 | 25.533439 | 26.913520 |
Relative T3 improvement vs ZERO +0.2808/+1.3262/+1.3590%. Vs STATICO +2.7595/-0.2643/-1.6904%. Since 2024 vs ZERO -2.0397/+0.8462/-0.2645%. Excluding 2025 +0.2937/+0.6189/+1.0962%. Rank IC STATICO .1700/.2017/.2281; T3 .1248/.1423/.1633, identical direct sample.

## Relative high-risk conditional Brier reduction (%)
| Reference | USA | EU | TR |
|---|---:|---:|---:|
| AFFINI | +0.0675 | -0.3499 | -0.3462 |
| CONTROLLO | +0.1139 | -0.1507 | -0.2340 |
| STATICO | -0.5091 | -0.1290 | +0.0530 |
| PRECISIONE | -0.0312 | -0.0706 | +0.0475 |
| PLACEBO | +0.4033 | -0.2058 | -0.2688 |
All 24 simultaneous 95% max-t intervals cross zero (12000 synchronized circular 6-calendar-month bootstrap draws, 46 months). T3 pair concordance vs CONTROLLO -0.6021/-0.3394/-0.1621 pp. No gate passed.

## Shared intercept diagnostic
Protocol-specified sensitivity: beta-only target z=sum(r-beta*r_bench)/sigma, residual target y=z-21*alpha_hat/sigma. Restore the same intercept to forecast and target (MSE invariant), but compare against zero beta-only forecast. Zero beta-only MSE 25.234421/24.850847/25.412112; T3 deterioration +10.5619/+2.7468/+5.9082%. Post-test descriptive diagnostic: rank IC of raw STATICO score against beta-only target -0.01553/-0.00397/+0.00305; T3 -0.04643/-0.00566/-0.05076. Shared estimated intercept can induce mechanically positive correlation; not proof all observed correlation is artificial, nor future leakage. Beta-only MSE diagnostic is not native P&L or statistically confirmed. Variance diagonal approximation omits explicit beta error, serial and cross-scale covariances. In 47 monthly refits, tau2 at 63/126 closes was zero 5/8 times. History repeatedly explored, single placebo not formal randomization inference. No tuning after reading results.

## Durable archive
ChatGPT Library /ETF/Perseo_Multiscala_T3_20261209.zip
SHA256 1c548829efa76f6ede39e044675cb3028d06f159860527e5facc1ddd23178cd5
Includes full immutable protocol, executable test_t3.py, diagnostic and verification scripts, full/prefix feature and forecast panels, coefficients, plan-level scores, subgroup metrics, 24 bootstrap intervals, source manifest, environment, logs, internal SHA256 manifest and detailed reproduction instructions. Input frozen archive /ETF/Perseo_Partecipazione_Affini_input_congelato_20261208.zip (GitHub artifact 16222127474); T2 archive for parent comparisons. Next T4 should freeze beta-only forecast target, separate historical intercept, and test genuinely distinct cross-market lead-lag shocks with common factor and availability-time controls. Do not combine failed T1–T3 into active trading model.