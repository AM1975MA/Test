# M3 — 2026-12-11
Parent e7091a6bbfe055584343de1f54cae24cf5df28f4. Protocol d0eda129cd66b94732b7756616f39e9f76fe2bdb. No promotion; U109/AFFINI frozen. Source archive M2 SHA256 70a5d38d179b78df92b73dbd8c83f6acbe778b1596bb368a9989fcd95f1e14bf; all 3 NPZ and parent hashes verified, 43110 native open-to-open returns parity max 4.996e-16.
M3-A 24 memory/normalized lambda arms with W21 fixed. 42871 MSE/42125 Brier predictions, 6 M2 parity checks. Relative MSE gain vs ORIG_EXP on common exp/short sample USA/EU/TR: 3m original +4.438/+0.485/+3.689%; strong R1_EXP +4.042/+1.706/+5.505%; AD_EXP +2.588/+1.616/+3.366%; AD_JOINT +2.696/+1.180/+3.286%. AD_EXP Brier -0.384/+0.038/+0.198%; AD_JOINT -1.660/-0.005/-0.674%. R1_EXP still worse MSE than zero. All 48 simultaneous intervals include zero.
M3-B 18 broad pair-spread regressions, 42125 forecasts, 29772 mature common rows; target gross relative log open-to-open return, not native net outcome. D63_EXP_R12 gain vs zero +1.0764/+0.5718/+0.2104%; D_AD +0.1499/-0.7041/-0.6192%. All 63 simultaneous intervals include zero. Six temporal prefix tests PASS. Exact old net labels exported run 48677140282 artifact16468334899 SHA256 fe10ecbe4bdcf5d32d2b1d1d34c3d8320effcfa4551a8b0b6a96cc57b800897d source commit c25d4578c8e09fbe1e1f5c2a80f67561492f9976. 132 opportunities, 129 mature; 65 raw predictions, 34 calibrated, 31 mature, active from Oct/Nov2025. Actual net calibration vs conservative gross spread hurdle distinguished.
## Motor-only 50/50 ledger CAGR %
| Engine | USA | EU | TR |
|---|---:|---:|---:|
| U109_50 |35.1474|19.3427|25.7968|
| P_AFFINI |3.3719|13.9564|16.6103|
| P_ORIG_M3 |3.2066|10.8700|9.0860|
| P_R1_EXP |1.7724|12.7569|10.8107|
| P_AD_EXP |1.0249|12.7711|10.6973|
| D63_EXP_R12 |15.6376|14.3569|1.8206|
| DMULTI_EXP_R12 |17.0824|13.4637|6.4161|
| D_AD |11.5916|10.5223|4.2551|
Common active plans 32/26/36; U109 fallback before forecasts, four EU date mismatches fallback; no native stop/weight/protection. 108 curves, 36 prefix ledger checks pass. Same family-deduped forecast pool, two equal-weight holdings, missing trades deferred/skip, stale mark, fractional units. Not comparable directly with native CAGR. U109 selection optimized historically; not an independently tuned new full system.
## Native ordinary cost CAGR %
| Arm | USA | EU | TR |
|---|---:|---:|---:|
| U109 |44.529|19.847|25.569|
| AFFINI |48.847|18.476|27.810|
| R1_EXP |46.251|18.074|26.278|
| AD_EXP |46.404|18.421|24.886|
| AD_JOINT |44.459|18.790|24.253|
| NET_MEDIA |45.009|20.677|25.968|
| NET_AD |45.414|20.607|24.796|
NET_MEDIA 17 swaps; stress 30bps 38.806/16.515/20.054%, lag1 44.885/19.837/28.455%; U109 lag1 45.011/18.964/27.340. NET_AD 21 changes. Only 31 calibrated mature events. 213 archived curves independently recomputed max error 3.06e-16; 33 motor +18 native simultaneous 95% block CIs all include zero. Native USA/EU 14 arms×3, TR 7 core×3. Seven secondary TR variants completed before timeout, rounded log retained but no archived NAV; excluded from CI and count. Repeated TR core and net in chunks. 18 archived native NAV parity checks; not full new native prefix replay. Calibration prefix at June2024 trivially lacks available fit; no mature predictions until Oct2025, no claim of active calibration prefix. History repeatedly explored, no retrospective model promotion.
Archive /ETF/Perseo_M3_Shrinkage_Spread_20261211.zip SHA256 8bddcc31841a7f184fa2dc575df760057ceba5ebcf20ea7555c58004ef56d6ff, Library file file_00000000560881f48aa4602e405d407a. 101 files plus manifest, ZIP integrity checked; full scripts, derived results, NAV/orders, source labels artifact, logs, parent reproduction and limits. Next: more independent temporal origins for short-memory learning (daily/weekly with purged maturities), optimize ranking/relative net action before old layers, then reoptimize downstream one layer at a time using a frozen better engine.