# Verifica e replica H1

## Archivio privato

Estrarre Alfy_01H.zip in una cartella separata. Il controllo della consegna non richiede rete. Versioni usate Python 3.12, pandas 2.2.3, NumPy 2.3.5, SciPy 1.17.0, PyArrow 25.0.1 e pytest 9.2.0. Eseguire senza disattivare le asserzioni.

```bash
sha256sum --quiet -c SHA256.txt
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q verify_h.py
python gate_h.py --verify
python gate_h.py --require-02
```

L'ultimo comando restituisce 2 come controllo del blocco. Nella cartella privata sono conservati i dati necessari a ricalcolare i differenziali e i costi senza ripetere l'addestramento. Gli output aggregati e il codice sono disponibili anche su GitHub Test. Non pubblicare su GitHub le cartelle private.

## Riproduzione delle tabelle da G2

Lavorare su una seconda estrazione. Impostare G2 sulla cartella che contiene Alfy_01G.zip già estratto, con SHA256.txt, risultati e dati privati originali. D1 deve indicare la cartella di Alfy_01D.zip estratto. Utilizzare anche Polars. Il file private/ixlm.parquet e il calendario results/ixlm_source.csv sono inclusi nella consegna per evitare nuove dipendenze esterne. Per la sola ricostruzione dell'iXLM da zero, source_h.py legge gli 83 registri originali da ../g01/cache e ne controlla le impronte contro ../g01/results/input_status.csv. Occorre openpyxl. Le fonti mensili sono quelle scaricate e verificate da G2.

```bash
set -euo pipefail
export G2=/percorso/Alfy_01G
export D1=/percorso/Alfy_01D
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 POLARS_MAX_THREADS=4
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
cp "$G2/results/gate01G.json" results/G2_gate.json
python noise_h.py
python prepare_h.py
python compare_h.py
python size_h.py
python focus_h.py
python report_h.py
python -m pytest -q verify_h.py
```

L'analisi focalizzata sui due strumenti è retrospettiva. Si replica separatamente dopo l'attribuzione. Per il controllo dell'archivio usare sempre la copia originale, i byte di log, Parquet e JSON possono cambiare in ambienti diversi. La replica di G2 e dei modelli antecedenti è descritta nel relativo archivio.

## File principali

| Percorso | Lettura |
|---|---|
| private/Alfy_Ordini.html | Interfaccia autonoma con 72 combinazioni di universo, orizzonte, controllo dati e importo |
| results/Alfy_Ordini.csv | 144 casi, una riga per combinazione e soglia. Le colonne del confronto appaiato sono ripetute per entrambe le soglie |
| results/summary.csv e .json | 24 combinazioni del modello, con Rank IC, ICIR, hit rate, numerosità, margini per un ordine da 1.000 |
| results/paired.csv, primary.csv | Differenze tra soglie, sostituzioni e riordinamento. Il sottoinsieme primary contiene le 36 verifiche dichiarate |
| results/annual.csv, robustness.csv, extremes.csv | Risultati per anno, esclusione delle date più favorevoli e singoli estremi |
| results/sizes.csv e .json, sized_pair.csv | Importo, spread, spese, impatto, quantità intere e scarti sui giorni comuni |
| results/rank_ic.csv | IC sulle sezioni complete e sulle fasce di ADV, richiedendo dieci esiti e almeno l'80% di copertura |
| results/timing.csv, ixlm_source.csv | Fasce orarie, copertura e impronte delle 83 fonti |
| results/focus.csv | Prima esclusione VanEck, poi anche Invesco. original e reranked hanno le medesime date. zeroed conserva i denominatori senza i due contributi |
| private/instruments.csv | 6.088 righe per strumento, mercato, campione, soglia e orizzonte, limitate ai selezionati. Un ISIN può ricorrere in diverse righe |
| private/name_effects.csv, attribution.parquet | Attribuzione additiva delle differenze sulle date comuni. Cambia il segno quando il titolo compare solo nella selezione a un milione |
| private/tickets.parquet, daily.parquet, paired.parquet | Strumenti dei tre gruppi, aggregati di ciascuna data e confronti fra gruppi. Gli alert segnalano discontinuità oltre il 18% durante la finestra, mai usate nella selezione |
| private/focus_candidates.parquet | Selezioni ricostruite a punteggi fissi per le esclusioni successive |
| results/noise.csv, noise_paths.csv | Controllo sintetico della selezione. L'oracolo che vede il futuro è un controllo positivo isolato |

## Unità e denominatori

market identifica TR ed EU in EUR e USA in USD. H è il numero di sedute, adv la soglia e size l'importo per strumento. RESEARCH è il campione di ricerca e STRESS applica ulteriori esclusioni per qualità dei dati. Le colonne di costo, margine e differenza sono punti base per segnale. coverage, floor_fraction, integer_use, over_budget e hit sono frazioni. Le colonne con suffisso pct sono percentuali. La quota di ADV è calcolata sui volumi di t e dei 20 giorni precedenti.

gross_edge e margin in sizes usano le medie su date con dieci esiti e almeno otto costi stimabili. Il primo è lo scarto lordo dei titoli coperti sulla media di tutti gli esiti osservati nella sezione. Il secondo sottrae cost, lo spread stimato più le due commissioni. edge in summary usa tutte le date con dieci esiti senza imporre costi osservabili. flat15 e flat30 adottano costi uniformi su tale campione. vol10 e vol50 aggiungono i due stress di impatto al caso con spread disponibile. break_even_ticket è il rapporto fra il costo fisso in pb per unità e il margine medio prima delle spese fisse, se positivo. La stima presuppone che lo spread non vari con la dimensione.

paired_dates, pair_500k_minus_1m_bp, lo95, hi95 e p_holm riguardano il confronto diretto fra i due gruppi sulle date con requisiti rispettati da entrambi. A importo identico lo stesso costo fisso si elide. L'analisi per importo con impatto è in sized_pair. In paired, all10 e all8 richiedono dieci o otto esiti. ohlc8 e ohlc10 richiedono dieci esiti e almeno otto o dieci spread stimabili. am8 e am10 sono controlli separati al costo iXLM della fascia iniziale. I test su dati mensili di Xetra confrontano solo differenze di costi fra i due gruppi. Non traducono il riferimento di 100.000 EUR in costi per quantità minori.

I confronti con il momentum usano dieci scelte dalla stessa sezione, ordinamento per rendimento a 63 giorni. Tutti i costi costituiscono scenari di entrata e uscita complete. Non si modella il riutilizzo di posizioni, né si calcolano una curva del capitale o uno Sharpe di strategia.
