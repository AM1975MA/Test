# Partecipazione affini — checkpoint 2026-12-08

**Phase 1 completed. No promotion. Phase 2 not run.**
Frozen code: 8d1837b45cfa60d0c6602a2b402065a02bcdcdbf. AFFINI parent: b024fadb1e3a4acbe037f00b9680e4917b31a7d6.

Recovery: GitHub runs 48169761152 and 48170084324 failed to recover original snapshots from Git/artifacts. All five exact original archives were recovered from ChatGPT Library. All five input SHA256 hashes match valore_marginale/FONTI.sha256. The frozen repository code and intermediate panels were exported in run [48171027702](https://github.com/AM1975MA/Test/actions/runs/48171027702), artifact 16222127474, commit caa4a4d85b2d31c1e080175198be3117233ba36a. All three rebuilt corrected NPZ files match the original manifest byte-for-byte.

Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, single-thread BLAS/OMP. features.py and stima.py executed without modifications; diagnostica.py in the results archive adds a fixed deterministic paired placebo shuffle by market/date/risk quintile and annual breakdown. 63464 full feature rows, 31670 prefix; 53760 full forecast rows and 21966 prefix. Full/prefix parity PASS for features, predictions and placebo. AFFINI parent probability parity PASS at atol=rtol=1e-12. Evaluation dates 2023–2026, after warmup: USA 44, EU 42, TR 57; excluding 2025: USA 32, EU 31, TR 46.

## Paired Brier gain, highest risk quintile (x 10000)
| Feature | USA full | EU full | TR full | USA ex2025 | EU ex2025 | TR ex2025 |
|---|---:|---:|---:|---:|---:|---:|
| breadth5 | -4.42686 | -2.56518 | -1.32980 | -8.08146 | -0.65005 | -1.64350 |
| breadth_acc | -13.63619 | -3.65917 | -2.50498 | -22.55106 | +1.40170 | -6.12452 |
| residual21 | -6.56133 | -5.70823 | -0.44896 | -8.89126 | -7.26844 | -1.63476 |
| coherence5 | -3.28880 | -4.89864 | -0.47219 | -5.08845 | -5.47954 | -0.06465 |
| divergence5 | +1.93241 | +0.11542 | -0.24364 | +0.83410 | -1.82693 | -0.22554 |

All 15 nominal 95% block-bootstrap intervals in the full high-risk comparison cross zero. USA divergence5 CI [-5.12770,+10.01425] x 1e-4; positive in 3/4 calendar years; placebo gain -1.40697. EU divergence5 positive only in 2025. EU breadth_acc ex2025 gain +1.40170 below single placebo +1.63158. Feature raw coverage 95.7–98.1%. Coherence5 executed as mean(abs(2*b-1)), not the earlier redundant version noted in PROTOCOLLO. Single placebo diagnostic is not a formal randomization test. Bootstrap blocks of three dates, not necessarily months; no multiplicity correction; no new CAGR estimates.

## Durable artifacts (ChatGPT Library /ETF)
- Perseo_Partecipazione_Affini_20261208.zip — SHA256 f29de0d4944520a585290172a2d94b524085c6b04e6a2d953499433e0c0f2879; full 60-row metrics, annual and placebo CSV, features/forecasts full and prefix, code, logs, manifests.
- Perseo_Partecipazione_Affini_input_congelato_20261208.zip — SHA256 e54343ea912f3fb5b40d6530053125eaffef382bf66f6fc77d70dc01607b6ddb; original GitHub export with internal SHA256 and complete phase1 code/panel input.
- Original five source archives remain in Library, validated by immutable manifest. No need to fetch new prices.

Rebuild and restore using u92/bars.py and u109/quotazioni.py --snapshot, then with PERSEO_WORK set and OPENBLAS_NUM_THREADS=OMP_NUM_THREADS=1 run features.py, stima.py, diagnostica.py. Preserve U109/LOCALE/AFFINI. Next research should preregister a genuinely distinct EU forecast hypothesis rather than tune these five features. 
