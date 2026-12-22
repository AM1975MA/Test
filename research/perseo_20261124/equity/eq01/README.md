# EQ01 · 1.000 azioni statunitensi

22 dicembre 2026 · [Piano preregistrato](https://github.com/AM1975MA/Test/blob/e782445c16d9d9c64132828aa3586d0d7967198c/research/perseo_20261124/equity/eq01/PIANO.md) · [Titoli](out/universo.csv) · [Dati e limiti](DATI.md) · [Audit](DATI_VERIFICA.md) · [Ripristino](ripristina.py)

La preparazione dei dati e i confronti passivi sono completi. Resta aperto il confronto attivo. Il progetto ETF assegna a ORIG la graduatoria e a F7 i titolari. ORIG USA e le priorità U90/U109 contengono identità e stime su ETF. Usare U94 come selettore comune sulle azioni cambia la prima decisione delle strategie. Questa variante è predisposta e richiede conferma. Nessuna promozione o variazione alle regole TR.

[Rapporto HTML](Perseo_EQ01.html) · [Archivio e impronte](ARCHIVIO.md) · [Verifica da Test](RIPRODUZIONE.md) · [File verificabili](SHA256SUMS)

## Che cosa è stato misurato

Acquisto iniziale di 10.000 USD frazionabili e mantenimento senza ribilanciamenti dal 2 gennaio 2024 al 2 novembre 2026, alle aperture rettificate. Il primo conto assegna 10 USD a titolo. Il secondo ripartisce il capitale in undici parti uguali e poi in parti uguali tra le società del settore. SPY proviene dalla serie USA congelata in ET182. Sono riferimenti teorici lordi, senza costi, fiscalità o effetto del cambio.

| Riferimento | Finale USD | CAGR | Calo massimo | Sharpe | Sortino |
|---|---:|---:|---:|---:|---:|
| Mille azioni di pari peso iniziale | 14.259 | 13,34% | 24,67% | 1,02 | 1,83 |
| Undici settori di pari peso iniziale | 14.224 | 13,24% | 23,98% | 1,03 | 1,86 |
| SPY | 16.611 | 19,61% | 19,77% | 1,67 | 3,57 |

Su questa finestra il peso iniziale dei settori cambia il CAGR di 0,10 punti. SPY precede il conto equiponderato di 6,27 punti. 695 titoli su 1.000 chiudono in utile, 258 superano SPY. Il CAGR mediano individuale è 8,26%. I migliori dieci generano il 15,55% del guadagno netto delle perdite degli altri titoli. A posteriori nessuno di questi dati dimostra che i titoli vincenti siano riconoscibili prima dell'acquisto.

CAGR calcolato sui giorni effettivi con anno di 365,2425 giorni. Calo massimo come perdita dal precedente massimo alle aperture giornaliere. Sharpe e Sortino annualizzati con radice di 12 su 34 rendimenti semplici fra prime aperture mensili, riferimento zero. Sharpe usa la deviazione standard campionaria. Sortino usa la radice della media dei quadrati delle sole parti negative, includendo gli zeri. Le due assenze di volume sono valorizzate all'ultima chiusura disponibile per il solo calcolo del patrimonio. Nessun acquisto alle date mancanti.

[Confronto](out/passivi.csv) · [Mesi](out/passivi_mesi.csv) · [Dettaglio settoriale](out/passivi_settore.csv) · [Distribuzione](out/ampiezza.csv)

## Come replicare

1. Installare Python 3.12 e le [dipendenze](requirements.txt) in un ambiente Linux. Da Test copiare la cartella eq01 come stock. Eseguire dalla directory superiore `bash stock/replica.sh dati`. Il calendario è incluso. Le serie sono scaricate dalla revisione indicata e controllate contro mille impronte. Il pannello restituito deve avere 1.717.998 barre valide. Nel pacchetto privato sono già presenti i file necessari, compreso SPY per i controlli passivi. Le serie originarie sono da usare nel rispetto delle condizioni delle fonti.
2. Dal pacchetto privato eseguire `bash stock/replica.sh verifica` con g++ disponibile. Le dipendenze di progetto sono fissate nel [manifesto](dipendenze.sha256). Parità verificata per gli input di protezione e i pesi ETF ET201 USA su quattro configurazioni. Verifiche temporali su simulazioni, inclusa alterazione dell'ultima barra. Prova separata del percorso completo con 55 azioni sintetiche e calendario USA, 336 conti e 61.670 ordini riconciliati. Questi controlli tecnici non misurano il rendimento sulle azioni reali.
3. [Selettore proposto](ranking_metodo.md) e [pesi e protezioni](pesi_metodo.md). Dopo la decisione sul trasferimento si potrà avviare `bash stock/replica.sh modello-u94` dalla radice del pacchetto privato. UNICA, UO, X ed E0414 possono acquistare dal catalogo completo. X+C e le varianti con lista dinamica sono escluse. Le 20 prove statiche da 800 nomi sono solo sensibilità. Il periodo e il campione sono retrospettivi, i titoli sono individuati da una fotografia di dicembre 2026. Non si può stimare quanto pesino le società scomparse. Le ipotesi D2, in USD, non equivalgono a eseguiti di Trade Republic.
