# M4 completed — 2026-12-11
Parent 6b62f636b47c7fc5b3b369397d548dd00829e311. Protocol edeab6428bbeb288db83840f8e0edd0a62a5aedf. **No promotion. U109/AFFINI frozen. No native replay in M4; motor-only 50/50 ledger.** All three original corrected NPZ hashes and M3 archive hash verified. New eligibility cohort (not exact M1/M3): family dedup, nine W momentum ranks and squares to neutralize log sigma, no cluster veto, raw W21 input + 4 controls. 5086 origin dates, 1299964 ETF-date rows (USA125414/EU158312/TR1016238). D/W/M sampled origins USA1718/357/83, EU1694/348/81, TR1674/344/80. Monthly refit, only fully mature origin months common to markets/frequencies, 96 arms per objective D/W/M × H5/10/21/42 × memory3/6/12/EXP × normalized L2=1/12,1/3; centered pairwise return ridge and top-decile linear ridge with .1 prior, clipped Brier. Predictions 75476 rows each objective, all-grid complete 49548, 48/44/65 plans USA/EU/TR. First common activation October2021, eight EU timestamp mismatches fallback (four pre-activation), terminal decision not traded. H21 relative-return scaling 21/h fixed before fit, rank selection unaffected; adaptive rank averaging and separately raw average for MSE. All fixed frequencies use same dates in their comparison. 
| Gain vs monthly fixed H21 M12 R12 | USA | EU | TR |
|---|---:|---:|---:|
| Daily MSE | +0.008544% | +0.028309% | +0.049259% |
| Weekly MSE | +0.066887% | +0.332668% | +0.040539% |
| Daily upper-decile Brier | +0.252908% | +0.210575% | +0.149916% |
| Weekly Brier | +0.207335% | +0.214005% | +0.119146% |
51/46/67 evaluated frequency dates, 48/43/64 grid. 60 max-t common six-month block CI: 4 favorable TR Brier vs neutral .1 (daily/weekly fixed, EQUAL/SOFT), none vs monthly. Relative loss not beta-only MSE; Brier upper decile, not AFFINI conditional directional Brier. 
## MOTOR_ONLY CAGR %, 2020-01-02–2026-11-02
|Arm|USA|EU|TR|
|---|---:|---:|---:|
|U109_50|35.1474|19.3427|25.7968|
|return daily H21 M3|7.7952|6.6366|-2.3194|
|return daily H21 M6|18.5833|11.5513|11.2316|
|return daily H21 M12|16.1522|6.3645|6.7146|
|return daily H21 EXP|10.9798|6.7289|16.4730|
|return daily H5 M12|10.0312|8.7645|3.9494|
|return daily H10 M12|15.9130|7.6236|7.0219|
|return daily H42 M12|14.4877|4.6154|2.1911|
|return weekly H21 M12|14.7101|7.5523|4.1733|
|return monthly H21 M12|12.4232|8.1480|6.9480|
|return EQUAL|15.3183|8.2553|13.0216|
|return HARD|13.9628|7.5028|-2.5001|
|return SOFT|21.0302|6.1911|10.3195|
|top SOFT|10.3372|3.5228|.5323|
All fixed listed lambda1/12. Best fixed retrospective USA return_W_H42_M6_R3 23.5495%, EU return_W_H21_M6_R12 12.6760%, TR top_M_H42_M3_R12 21.7196%. No variant beats U109_50 in any market. Same ledger and dates, fallback U109 before common model activation. U109 schedule includes path-dependent TR intramonth decisions; not a new fully optimized system or pure monthly fixed calendar. 675 curves (199 ordinary+13+13 stress per market), 9 M3 baseline NAV parity max 7.28e-12, 39 prefix NAV exact, all CAGR/maxDD independently recalculated; 6 model prefix checks PASS. 180 simultaneous economic contrasts, 0 favorable, 18 unfavorable vs U109_50. 54 post-test exploratory memory/horizon max-t intervals all cross zero including M6 vs M12 economic. 12000 common circular six-month draws each family. No multiplicity across whole research program, retrospective history. Missing quotes at most 7 events/curve. Stress orders reproducible, not archived; all ordinary orders and stress NAV archived.
Archive /ETF/Perseo_M4_Frequenza_Orizzonte_20261211.zip, SHA256 d1436d79d12d04fe369da564985a324e50c6209b9103372d0f3183678f21d2b2, Library file file_000000009d7081f4a3ec1464d81fee98. 62 files+manifest, ZIP test PASS, full predictions, sufficient stats and evaluation matrices, coefficients, metrics, NAV/orders/choices, logs, reproducibility README. Prefix/derived score matrices omitted only for archive size, reproducible from archived inputs and code. m4.py b5c0e3f0f3dc4e581c9c045045ca80a5e30165e615eb001dfcd52a8981d602eb; evaluate.py 5107c401f20eae46f4fd80c3f0244256a32762c3f59d07666692104f16a9f519.
Next: test listwise/top2 economic objective (rather than mean squared residual or broad top-decile classification), with turnover/cost-aware selection and only mature observations; keep downstream layers unchanged until an independently better engine is demonstrated.