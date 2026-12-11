# F9 / F9.1 completed — 2026-12-11
Parent F8 3ed57472fa8fed857a55e0c8dd705516db79795c, protocols F9 409b77298647fc57d9ccff884aa0b39f00f82c85 and post-result F9.1 efa18acf24bd0fcc0f4a4459a9271d9051945b2a. U109 frozen, F7 CAL_MEAN_DD0 retained research candidate. **Incremental upper-decile predictive evidence, no new CAGR improvement, no promotion.**
Verified all F8 source archive SHA256 and original corrected price matrices, M4/M5/M6/F7/F8 archive hashes. Original C21/C42/C63 from OLC16 USA, U19 LOCAL EU/TR (with original fallback); U19 archived HYBRID price features as common controls. Current ranks, price momentum and its changes, vol rank residualized against momentum. Two prior adjacent calendar-month scores. Incremental speed, acceleration, convergence, persistence (min prior two FULL ranks and both prior ranks in top20%). Deterministic joint placebo within date/risk quintile. Expanding market/date equal normalized ridge1/12, 12 mature dates per market, conservative 50 calendar-day embargo ensuring at least 5 days after H21 labels. 125959 eligible rows USA13112/EU13298/TR99549, 110638 full and 89140 same-year-stress forecasts; 67/68/68 primary loss dates. 72 simultaneous six-month max-t intervals, 15 favorable (all Brier), no unfavorable. Two feature prefix and four forecast prefix checks exact; 4368 independent loss recomputations <1e-16. Final boundary audit masks 97 TR May2026 observations with end July1 before upper-decile labels, USA May group already excluded. Prior TR PERSIST Brier +.60362% corrected +.60541%, all predictions unchanged; original summary preserved. Initial incomplete gzip never used, rebuilt pickle; initial native import order corrected.
| Gain vs CTRL (%) | USA | EU | TR |
|---|---:|---:|---:|
| Brier SPEED | .06559 | .12859 | .05131 |
| Brier ACCEL | .05618 | .12912 | .03250 |
| Brier CONV | .07040 | .09164 | .01774 |
| Brier PERSIST | .91513 | 1.02054 | .60541 |
| Brier PLACEBO | .01241 | -.01083 | -.01177 |
| MSE PERSIST | -.05796 | -.19689 | -.15508 |
| Brier PERSIST same-year | .90151 | 1.05870 | .52582 |
PERSIST Brier simultaneous CI vs CTRL [.1308,1.6994]/[.3883,1.6528]/[.0537,1.1571]% all positive, also all vs placebo. Same-year stress only EU vs CTRL excludes zero (USA/TR marginally include zero). No MSE gain vs zero. 2% both-objective gate fails. q-PERSIST Top2 geometric H21 return 2.1769/1.3735/.6539%, static original FULL same support 4.4695/2.1652/1.5325%; NOT CAGR. 72 top2/top8 secondary CIs 0 favorable, 3 unfavorable. F9-B 86 selected DD0 proposals, 72 covered, 17 have incremental calibration (5/5/7); identical F7 native choices and NAV, no additional simulation claimed.
## F9.1
101 covered active dates (39/26/36), preserve original M6 UNION, add 8 from static FULL, q_CTRL, q_PERSIST or q_PLACEBO outside union. Frozen M6 pair score/risk model, one-leg DD0, F7 CAL_MEAN/sign calibration unchanged as written. Pair feature and score parity max3.47e-17. 364 raw proposals, 2 candidate/proposal prefix and 2 calibration/choice prefix checks pass. Added-name precision 39/26/32 matched dates:
| Arm | USA | EU | TR |
|---|---:|---:|---:|
| FULL_ADD |18.2692%|24.0385%|13.6719%|
| CTRL_ADD |19.5513%|24.5192%|16.7969%|
| DYNAMIC_ADD |19.8718%|24.5192%|18.3594%|
| PLACEBO_ADD |18.5897%|24.0385%|17.1875%|
9 monthly-block CIs all include zero, TR 24 distinct months. 
| Native CAGR full period, ordinary | USA | EU | TR |
|---|---:|---:|---:|
| U109 |44.5291%|19.8468%|25.5685%|
| F7 |44.5291%|19.8468%|28.2943%|
| FULL_ADD |44.5291%|19.8468%|23.1314%|
| CTRL_ADD |44.5291%|19.8468%|28.1477%|
| DYNAMIC_ADD |44.5291%|19.8468%|28.2943%|
| PLACEBO_ADD |44.5291%|19.8468%|26.2100%|
DYNAMIC_ADD exact same 4 TR swaps as F7, 0 USA/EU, MaxDD -27.7868/-27.1190/-25.9563%, TR stress30 22.4262%, lag1 29.7423%. No new economic improvement. 54 native curve combinations incl 9 fresh simulations of 3 distinct TR sequences ×3 scenarios; 9 baseline NAV parity, 6 fresh NAV prefixes max1.4552e-11, 6 native guard prefixes. Independent 54 CAGR/DD max2.50e-16. 99 economic simultaneous CIs all cross/include zero, 69 exact zero. No changes to native weights/protection/reserve. Same historical period repeatedly studied, original head vintages/catálogo survivorship unresolved, no fresh holdout. 
Archive /ETF/Perseo_F9_Dinamica_Previsioni_20261211.zip SHA256 07714636304cf5fbeef2c540a02a71a0de1017d8bb92851105588e433587de90, file_0000000009e4821090867d2b5162b948, 127 files, 120950455 bytes, ZIP test PASS, SHA manifest, scripts, full/prefix features/predictions, source hashes, calibrated proposals, native NAV/orders, stats, audit and reproduction instructions. Incomplete gzip and reproducible compact parent pickle excluded. Next: if continuing on old history, preregister a direct candidate-generator objective conditional on forecast persistence and current source score, isolate calibrated opportunity precision vs ranking level; prospective frozen U109/F7/F9 log essential, do not claim independent confirmation from further variants on same sample.