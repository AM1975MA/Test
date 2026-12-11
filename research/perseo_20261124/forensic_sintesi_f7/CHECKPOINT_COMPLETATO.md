# F7 — completed 2026-12-11
Parent 8d4e16c92c5255afa6b60f321f4f5622a732bc3f; preregistration 71796c0fae199f12b5340bf41cd7d7f52788ec85. No promotion or live trades. U109/AFFINI frozen. Source documentation U90/U108/U109: U109 transfers historical donor exposures, not a fresh local selector. USA/EU proxy minimax in two prior 63-session halves; TR next open after new donor buy. Archived changes 37/18/23, known<date; chosen regional variants retrospectively. U90 source scoring differs USA OLC19 vs U19 EUR; upstream model training/vintage not fully independently reconstructed. Five source ZIP and corrected NPZ hashes match original manifest.
## Forensic
Archived U108 CAGR USA/EU/TR 35.9242/15.0535/20.7636%, U109 44.5291/19.8468/25.5685%. Same-date observable M4/M5 universe 48/33/53 dates, hit >=1 top-decile future ETF U109 54.1667/60.6061/43.3962%, LIST 29.1667/21.2121/45.2830%, RIDGE 35.4167/39.3939/35.8491%. Selection-conditioned matched subset, no prospective holdout. Native order and NAV parity; fixed-trade additive daily log attribution max NAV error 8.194e-8, max log error 1.777e-15. Costs log contributions -.319625/-.268634/-.368316; orders 618/446/623, stops 80/23/61. 
| Native ablation CAGR/MaxDD % | USA | EU | TR |
|---|---:|---:|---:|
| STATIC50_NATIVE |35.11/-56.00|17.54/-44.10|25.85/-50.13|
| STATIC_MOM63 |37.76/-54.32|17.62/-45.29|24.56/-48.70|
| TRAIL_MOM63 |37.61/-54.32|16.47/-45.13|25.36/-48.70|
| FULL50_NATIVE |40.62/-23.26|19.15/-27.01|25.15/-26.72|
| U109 |44.53/-27.79|19.85/-27.12|25.57/-25.96|
Native reserve dormant; risk-layer benefit not attributed to external reserve. Separate simplified U109_50 differs by execution/reweighting. Interacting layers, not additive. 36 archived and 63 native layer simultaneous monthly log-return intervals all include zero. U109−U108 cumulative log gain .419484/.278934/.266636; top three months 71.5/86.6/86.1%, excluding 3 annualized relative gap +2.587/+.661/+.691 pp, excluding 6 -1.124/-1.362/-1.971 pp. Retained-month descriptive stress not alternative executable strategy. 
## Calibrated F7 synthesis
One-leg union shortlist M6 (aggressive listwise + Ridge), separate pair DD, selected-OOS margin calibration using strictly matured proposals, local and pooled 50/50, minimum 12 global origin months and eight local observations; require corrected margin>0 and smoothed historical sign fraction>.5; DD0 forecast risk cap. Cost .0017 NAV/leg proxy for candidate selection; actual fees in ledger. Native anchor weights by slot frozen, family/cluster/ reserve veto, native protection unchanged. DD prediction not account MaxDD guarantee. Calibration confidence not conditional probability validated. Same rule all markets, abstains in USA/EU. 
| Native full-period CAGR % | USA | EU | TR |
|---|---:|---:|---:|
| U109 |44.5291|19.8468|25.5685|
| RAW_RETURN |33.395|15.983|21.061|
| RAW_DD0 |34.043|14.340|24.292|
| CAL_MEAN_RETURN |44.5291|19.8468|26.218|
| CAL_SHRINK_RETURN |44.5291|19.8468|25.5685|
| CAL_MEAN_DD0 |44.5291|19.8468|28.2943|
| CAL_SHRINK_DD0 |44.5291|19.8468|23.596|
| CAL_STRICT_DD0 |44.5291|19.8468|26.218|
CAL_MEAN_DD0 ordinary MaxDD -27.7868/-27.1190/-25.9563%, changes 0/0/4 (TR 2023-08-02, 2023-08-09, 2025-01-03, 2026-07-02). TR costs30 CAGR 22.4262 vs19.7378%, DD -26.4100 vs-32.4731%; lag1 CAGR 29.7423 vs27.3399%. Retained-month exclusion best 1 +1.1755pp, best3 -.5389pp. 216 simultaneous block CIs all include zero incl null arms, TR CAL_MEAN_DD0 ordinary monthly log delta CI [-.002937,.006517]. No gate passed (four swaps, no gain USA/EU, wide CI). CAL_MEAN_DD0 is research candidate, not retrospective promotion. No combining prior AFFINI/NET_MEDIA NAV as independent returns.
## Audit/archive
144 synthesis NAV and 45 native layer NAV, 189 independent CAGR/DD checks max error 1.67e-16, 18 baseline parities max 5e-8. 72 prefix replays pass max error 2.19e-11; extra CAL_MEAN_DD0 replay reuses archived native guards, not independent cluster reconstruction. M6 physical 2024 prefix and derived 2025 cutoff; calibration choices exact (121/157 proposals, 1267/1540 rows). Upstream U90 not rebuilt on untouched point-in-time vintage; already explored history, catalogue availability/survival bias, TR path-dependent calendar, approximate learning costs, frozen weights, maxDD observed at opens. No prospective evidence. 
Archive /ETF/Perseo_F7_Forensic_Sintesi_20261211.zip SHA256 bffcab3212090aa23c4ae89a8411d4157345232600bbf6c7ea2dc4756bfbbb38; backing file file_000000007b9081f4a1823c1022bcdeda; 83 files incl manifest, zip tested. Executable native.py forensic.py synthesis.py aggregate.py extra_prefix.py, source documents, full results, NAV/order audit, logs, manifests and reproducibility instructions. No original data overwritten. Next most informative forensic: reconstruct original donor OLC19/U19 feature/scoring and training vintage, compare against U109, test frozen candidate prospectively, avoid unlimited variants on historical period.