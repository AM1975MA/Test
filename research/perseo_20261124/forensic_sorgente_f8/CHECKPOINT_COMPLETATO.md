# F8 — completed 2026-12-11
Parent F7 7e9e4d705d7fa0bc64c1d708226e6f28dbddd4e8, preregistration 55df4f85a16c282f63efabc1124f4a629529e9e7. No promotion or live trades. U109 frozen; F7 CAL_MEAN_DD0 remains research candidate.
## Source forensic
Original OLC19 archive SHA256 3b5799dae060c104408f581c70280cef8ce4d84c3978434d4e6ba81108f16540. U19 code/results SHA256 8b5548d2bc52e9fb95f561c1fd7d0b2251974007537a0f6be31e787f7e3e0baf; original data SHA256 1ec8de3950fe827050f4c22cb3909e6eb75e086beddd831761f2910e449cea91. All seven U19 source panel hashes match FROZEN_INPUTS; 60 head fits, 2,521,967 cumulative train key rows, strict maturity and cutoff verified. OLC16 USA/EU 27040 exact scores, U19 LOCAL USA/EU/TR 135988 exact scores, original copies in OLC99/U40 exact, five date-truncated score prefixes exact. Independent OLC16 2026 final contextual fit (frozen penalty, 158 groups) loss -0.07671554299366318, theta error zero. Not independent retraining of upstream 810 estimators, original nested selection or original feature panels; historical vintage/universe biases remain. Return125 non-linear ranking, Hybrid42 three C21/C42/C63 specialists, context-adapted weights, 3 dated forecasts memory .4/.3/.3, .475/.525 final fusion. 
## Source-domain ablation
Primary OLC16 USA and U19 EU/TR. 76/77/65 matched dates from 2020 through June2026. Gross geometric mean 21-session Top2 return, NOT CAGR:
| Arm | USA | EU | TR |
|---|---:|---:|---:|
| RETURN |2.0279%|.8029%|1.5592%|
| HYBRID |2.1460%|1.2602%|-.1076%|
| CURRENT_FUSION |2.8986%|1.0054%|.3017%|
| FIXED_FUSION |3.3204%|1.5662%|.5426%|
| FULL |3.9066%|1.6052%|.7594%|
| ADAPT |2.2285%|1.2284%|-.3372%|
ADAPT past mature 24 months, min12, pre-fixed weight grid, 50/50 local and market-balanced pool. Two prefixes 190/229 rows exact. 25 simultaneous six-month block intervals all include zero. No new weights justified.
## F8 confirmation native
159/186 original F7 proposals have both source ranks available; source <= known, < execution, maximum age35 days. Hard gate rejects all 4 F7 DD0 TR changes. Calibration on only mature past selected proposals with same support, optional source rank delta; same nine DD0 changes with/without rank feature, worse than F7. RETURN delta one additional swap. USA/EU unchanged. Native guards reused from F7 only for identical pair/date. All corrected U109 bars exact hashes after restoring interrupted TR build. 9 baseline NAV parity checks; 6 new native full replays (two distinct TR sequences x three scenarios), four new native prefixes max7.28e-12; 117 arm/market/scenario curves incl exact plan equivalences to F7/U109, independent metric recomputation error <=1.12e-16. 216 simultaneous six-month block intervals include zero, 168 exact zero.
| Ordinary CAGR | USA | EU | TR |
|---|---:|---:|---:|
| U109 |44.5291%|19.8468%|25.5685%|
| F7 DD0 |44.5291%|19.8468%|28.2943%|
| CONFIRM DD0 |44.5291%|19.8468%|25.5685%|
| LEARN_DELTA DD0 |44.5291%|19.8468%|23.8799%|
| LEARN_DELTA RETURN |44.5291%|19.8468%|25.4081%|
TR F7 stress30 22.4262%, lag1 29.7423%; F8 DD0 18.1861%, 26.0441%. F7 gains four events, fragile, no statistical promotion. Source ranks useful for candidate discovery, hard confirmation counterproductive for pair optimization. No demonstrated improvement in F8. Next experiment only if new distinct hypothesis: freeze donor heads and forecast-memory representation; isolate pair conditional payoff/risk on independent future origins with logged vintage, not retune historic fusion or add ranking gate. 
Archive /ETF/Perseo_F8_Forensic_Sorgente_20261211.zip, file_00000000543481f4a721df3d0655d84d, SHA256 71e151c5347acb88bfd1bc764775403532e7307a884e382f62f59a66a961d66a, 44 files, ZIP test passed. Includes executable audit_source.py, ablation.py, source_confirm.py, replay_confirm.py, results/NAV/ordini/guard/prefix/bootstrap, feature list, source fit metadata, hashes and reproduction instructions. Original large frozen inputs referenced, not duplicated. No original data overwritten.