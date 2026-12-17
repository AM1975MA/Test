# ET114–117 · Quando conviene lasciare invariati i pesi?

17 dicembre 2026 · **Conservare i pesi di UNICA.** E14 resta candidata e V01 ferma. Questa verifica riguarda i due titolari già presenti. [ET111–113](../../../../docs/perseo/esperimenti/2026-12-17_ET111-113_v1.md) studia invece le sostituzioni.

[Perseo_ET114-117.pdf](https://chatgpt.com/library?file_id=libfile_fde3_f-b45f669c7e4c8191b6fe467820579a8b_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Perseo_ET114-117_decisioni.csv](https://chatgpt.com/library?file_id=libfile_fde3_f-98144b16990c819182122edb0f7db5c9_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Scheda](https://github.com/AM1975MA/Test/blob/d557561d13fd5017618b0190ac2b5c07c6524e84/docs/perseo/esperimenti/2026-12-17_ET114-117_v1.md) · [Piani congelati](https://github.com/AM1975MA/Test/commit/cc98497f3448b5f2e08b0b24b585c54785bbd800) · [Risultati](https://github.com/AM1975MA/Test/commit/4a85e49ba2abcc134331873f1013be17be04c40b)

Sviluppo retrospettivo sugli stessi 58 mesi per mercato di [ET102](../et102/README.md), gennaio 2022 – ottobre 2026, saldo al 2 novembre. 174 piani, 167 idonei. S sceglie 52 volte di rinforzare l'ETF più pesato con il 10% della quota congiunta. M lo fa sempre se consentito. Due piani scelti in ottobre 2026 senza rinnovo osservato restano nel conto, fuori dalla misura isolata. I 165 esiti isolati sono valutati fino al primo rinnovo F7, anche inframensile. La soglia di rialzo è mensile. I conti continui comprendono gli effetti successivi di cassa, costi, stop e rientri.

## ET114 · Rialzo del fondo da ridurre

| Paniere | Forti / misurabili | Probabilità prevista / osservata | AUC | Brier calibrato / frequenza / grezzo |
|---|---:|---:|---:|---:|
| USA | 12/53 | 23,47 / 22,64% | 0,577 | 0,1748 / 0,1799 / 0,1761 |
| EU | 14/57 | 16,57 / 24,56% | 0,542 | 0,1903 / 0,1914 / 0,2050 |
| TR | 18/53 | 20,67 / 33,96% | 0,725 | 0,2184 / 0,2404 / 0,2534 |

Evento almeno 5 punti percentuali sopra la mediana. Un Brier inferiore indica meno errore. Sui 48 mesi comuni, solo TR migliora rispetto alla frequenza con intervallo simultaneo positivo a 6 mesi (+0,02336, intervallo da +0,00047 a +0,04624). A 12 mesi il limite inferiore scende a −0,00008. Contro il modello grezzo l’intervallo comprende zero. L'AUC grezza TR è 0,859, superiore a quella calibrata. Sono confronti esplorativi.

**Controllo aggiunto dopo la misura.** Fra i 44 forti, il cedente supera l'altro ETF in 10/12, 11/14 e 12/18 casi sul mese. In TR 6 rinnovi anticipati riducono a 10/18 il conteggio fino al rinnovo. I rinforzi pieni simulati da M perdono al netto dei costi in 9/12, 11/14 e 10/18 casi. [Verifica degli orizzonti](out/horizon.csv).

## ET115 · Beneficio e guadagno sacrificato

Medie in punti base sul patrimonio per i soli rinforzi scelti misurabili. Il netto è beneficio meno perdita sul ricevente, più perdita evitata meno rialzo sacrificato sul cedente, più altri contributi meno costo incrementale. Differenze minime per arrotondamento.

| Paniere | n | Beneficio | Perdita | Evitata | Sacrificio stimato / reale | Costo | Netto |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 26 | 101,54 | 14,27 | 20,78 | 42,85 / 29,75 | 2,24 | +76,05 |
| EU | 14 | 26,62 | 12,94 | 15,17 | 34,92 / 27,49 | 0,48 | +0,88 |
| TR | 10 | 60,51 | 21,05 | 9,44 | 30,54 / 44,81 | 1,81 | +2,28 |

Sugli esiti locali idonei, la riduzione di errore quadratico rispetto alla media storica per il rialzo sacrificato è +344,44, +31,85 e −52,97 pb². Per beneficio positivo meno sacrificio vale +1.682,35, −19,36 e +212,11 pb². Sui 48 mesi comuni il primo dato TR cambia segno (+7,40). Tutti questi intervalli includono zero. Media su dati maturi dal 2020, congelati a inizio trimestre, normalizzata per quota trasferita, direzione dominante e vincoli ET96. [Attribuzione](out/attribution.csv).

## ET116 · Il valore di astenersi

| Paniere | Perdite evitate / guadagni persi | Totali evitati / persi in pb | Netto medio per rinuncia | Dal 2024 |
|---|---:|---:|---:|---:|
| USA | 14 / 13 | 1.274,62 / 887,73 | +14,33 | −5,68 (12 casi) |
| EU | 17 / 26 | 788,88 / 1.277,76 | −11,37 | −17,95 (25 casi) |
| TR | 23 / 22 | 1.303,00 / 1.515,53 | −4,72 | −17,97 (22 casi) |

Somme di differenze isolate senza capitalizzazione. Sul conto continuo, S meno M in punti log annualizzati dà +0,74, −0,91, +0,24. Dal 2024 −0,01, −1,40, −0,90. Senza i tre mesi più favorevoli −0,55, −1,51, −0,82. Omettendo i mesi con VTI, USA −0,05. Omettendo febbraio 2022 con IE00BG0J4C88, TR −0,29. Diagnosi sulle serie mensili già calcolate, senza ricalcolare i percorsi dopo l'omissione. [Mesi](out/omit_months.csv) · [Decisioni isolate](out/omit_isolated.csv).

## ET117 · Dimensionamento su dispersione prevista

A parità di date S, D moltiplica il 10% per il margine positivo diviso per margine più rischio mensile del trasferimento. Il rischio è la volatilità annualizzata dello scarto su 63 sedute per la quota, divisa per radice di 12. Misura la dispersione, non l'incertezza statistica dei coefficienti. H trasferisce il 5%. P usa la media delle frazioni D sulle sole scelte passate dello stesso paniere, partendo dal 5%. La dimensione media di D sui segnali è 1,07%, 0,65% e 0,50% della coppia.

| CAGR | UNICA | F7 | M | S | H | P | D | Δ D−UNICA in pp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 50,30% | 46,73% | 53,90% | 55,05% | 52,67% | 50,84% | 50,59% | +0,286 |
| EU | 24,36% | 23,79% | 25,52% | 24,38% | 24,38% | 24,35% | 24,37% | +0,010 |
| TR | 43,69% | 42,33% | 42,90% | 43,23% | 43,46% | 43,32% | 43,72% | +0,035 |

| D | MaxDD | Stop | Ordini | Costi USD o EUR | Turnover annuo | Δ su UNICA costi / ritardo / congiunto in pp |
|---|---:|---:|---:|---:|---:|---:|
| USA | −25,21% | 56 | 418 | 11.874,76 | 29,59× | +0,257 / +0,285 / +0,248 |
| EU | −18,83% | 10 | 261 | 3.258,51 | 20,83× | +0,009 / −0,006 / −0,006 |
| TR | −26,33% | 37 | 399 | 5.958,10 | 32,37× | +0,030 / +0,006 / +0,002 |

CAGR su giorni effettivi. D2 ante imposte, 15 pb per lato più 1 per ordine, stress a 30 pb, ritardo una seduta, congiunto con 10 pb aggiuntivi sugli stop. A rischio attivo equiparato ex post come ET103, D meno P vale −0,292, +0,017 e +0,123 punti di CAGR. Senza i tre mesi migliori per D rispetto a P il vantaggio annuo logaritmico in TR passa da +0,280 a +0,003 punti. Nessuna soglia di +0,50 punti raggiunta. [Conti](out/accounts.csv) · [Rischio](out/equal_risk.csv).

## Audit e replica

12.000 ricampionamenti circolari sincronizzati, seme 20261212, blocchi 6, 3 e 12 mesi. Massimo standardizzato su 15 differenze per famiglia. Tutti gli [intervalli economici simultanei](out/intervals.csv) al 95% comprendono zero. Analisi di sviluppo su storico riusato. Rimangono i limiti di copertura, rettifiche e investibilità di ET102. Controlli interni, nessuna validazione indipendente o su mesi nuovi.

84 percorsi riconciliati. Parità di NAV e 24.804 eseguiti di controllo, compresa la storia iniziale dei 48 percorsi UNICA, F7, S, M. Secondo calcolo in cartella separata con le stesse dipendenze congelate, 23 file identici per SHA-256 e successivamente replicato anche il controllo degli orizzonti. [Piani](out/plans.csv) · [Dettaglio](out/decisions.csv) · [Controlli](out/controls.csv) · [Verifiche](out/audit.csv).

Da research/perseo_20261124/et sul ramo di ricerca usare il primo comando per verificare le impronte. Per il secondo ripristinare in inputs/ETF gli archivi privati Q e M5 con i nomi e le impronte di [ET55](../et55/inputs.sha256). Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Per la nota ReportLab 4.4.10, Inter Regular e Bold in INTER_DIR. Il file italiano usa il punto e virgola come separatore e riporta il netto ipotetico del rinforzo pieno. Per il conto variabile usare D_base in accounts.csv. I prezzi originali restano privati.

```bash
bash et114/replica.sh
bash et114/replica.sh full
python3 et114/report.py et114/Perseo_ET114-117.pdf
```
