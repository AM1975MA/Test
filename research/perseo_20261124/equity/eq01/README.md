# EQ01 · Quattro strategie su 1.000 azioni USA

22 dicembre 2026 · [Piano preregistrato](https://github.com/AM1975MA/Test/blob/e782445c16d9d9c64132828aa3586d0d7967198c/research/perseo_20261124/equity/eq01/PIANO.md) · [Conferma U94 e controlli](https://github.com/AM1975MA/Test/blob/9565f81144a2dc1a3f4705d9b552d0fc24810ed1/research/perseo_20261124/equity/eq01/AVVIO.md) · [Rapporto interattivo](Perseo_EQ01_attivo.html) · [Riproduzione](RIPRODUZIONE.md) · [Archivi](ARCHIVIO.md)

**UNICA è il riferimento di ricerca per questo campione. Nessuna promozione operativa.** La coppia semplice 50/50 ottiene un rendimento simile e subisce un calo più profondo. UO supera UNICA in 13 dei 20 sottocampioni di base, ma soltanto in 5 sotto stress combinato. Il divario fra le due strategie è incerto.

## Confronto attivo dal 2 gennaio 2024 al 2 novembre 2026

Il test parte liquido con 10.000 USD. Ogni mese la seconda apertura permette di acquistare dall'intero catalogo. Escluse le liste dinamiche e X+C. ORIG e le priorità U90/U109 archiviate si riferiscono agli ETF. Le versioni azionarie usano il [selettore comune U94, U46 e F7](ranking_metodo.md) con le [regole trasferite da ET201](pesi_metodo.md). Si usano solo esiti già maturati per la stima. Le calibrazioni trasferite e gli stati di mercato USA derivano dal progetto ETF. Le coppie coincidono per tutte le strategie sul catalogo intero. F7 interviene in un solo piano su 34.

| Strategia | Finale USD | CAGR | Calo max | Sharpe | Sortino | Ordini | Stop | Costi USD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| UNICA | 35.333 | 56,12% | 45,52% | 1,13 | 2,58 | 498 | 129 | 9.288 |
| UO | 34.581 | 54,93% | 45,52% | 1,08 | 2,58 | 518 | 129 | 9.749 |
| X | 20.253 | 28,28% | 51,26% | 0,74 | 1,34 | 407 | 73 | 5.380 |
| E0414 | 27.522 | 42,94% | 57,15% | 0,83 | 1,73 | 238 | 58 | 6.785 |
| Stesse coppie 50/50 | 36.023 | 57,19% | 54,71% | 1,07 | 2,11 | 127 | 0 | 3.273 |

[336 conti](out/conti.csv) · [Patrimonio giornaliero](out/patrimonio.csv) · [Rendimenti mensili](out/mensili.csv) · [Coppie](out/coppie.csv) · [Controllo 50/50](out/controllo50.csv)

Il controllo 50/50 riporta entrambe le posizioni alla metà a ogni piano e le mantiene fra i piani. Senza costi il CAGR è del 62,53%. L'effetto complessivo di pesi, esposizione, stop e costi in UNICA abbassa il calo massimo di 9,19 punti rispetto al 50/50 netto, con 1,07 punti di CAGR in meno. UNICA è esposta in media per il 63% alle aperture dopo gli ordini e gli stop simulati valorizzati ai prezzi di apertura. I costi cumulati sono su capitali variabili. [Diagnosi](out/diagnosi.csv) comprende anche la semplice riaggiunta dei costi al capitale finale a quantità ferme, senza reinvestimento.

## Dipendenza da esecuzione e composizione

Ogni ordine costa 1 USD e 15 punti base sul controvalore in base. Lo stress porta la componente variabile a 30 punti base, il ritardo sposta le decisioni di una seduta, lo scenario combinato aggiunge anche 10 punti base in uscita sugli stop. Quote frazionarie e prezzi rettificati. Performance al netto degli attriti modellati, prima di imposte e cambio. I minimi giornalieri non attestano l'eseguibilità effettiva degli stop.

| CAGR | Base | Costi maggiori | Ritardo | Combinato | Mediana 800 base | Mediana 800 combinato |
|---|---:|---:|---:|---:|---:|---:|
| UNICA | 56,12% | 42,38% | 25,14% | 11,82% | 27,77% | −2,46% |
| UO | 54,93% | 40,59% | 25,00% | 11,15% | 25,07% | −3,38% |
| X | 28,28% | 19,41% | 4,10% | −4,18% | 13,77% | −10,68% |
| E0414 | 42,94% | 33,07% | 4,22% | −4,30% | 14,23% | −19,34% |

I 20 sottoinsiemi da 800 sono statici e sovrapposti, stratificati per settore e con lo stesso addestramento. UNICA batte SPY in 12 su 20 in base e 2 su 20 sotto stress. In quest'ultimo caso perde capitale in 12 su 20. UO ha una mediana di CAGR inferiore a UNICA, ma una mediana dei differenziali appaiati di +2,02 punti nella base. Sono due statistiche diverse.

Sul catalogo, intervalli centrali del 95% della differenza di CAGR contro UNICA su 12.000 ricampionamenti circolari appaiati, blocchi di sei mesi. UO da −15,75 a +10,31 punti, X da −66,22 a −4,64 ed E0414 da −50,22 a +36,96. L'intervallo di X include zero con blocchi di tre mesi. Il protocollo non prova una graduatoria definitiva su nuove date. Eliminando i tre mesi di maggior vantaggio di ciascuna alternativa rispetto a UNICA, il divario diventa −8,32 punti per UO, −53,76 per X e −30,65 per E0414.

[Robustezza](out/robustezza.csv) · [Ricampionamenti](out/ricampionamento.csv) · [Ritardo](out/ritardo.csv)

## Concentrazione e inversione nel 2026

UNICA guadagna il 154,29% nel primo periodo annuale e il 128,70% nel secondo. Dal 2 gennaio al 2 novembre 2026 perde il 39,25%, contro +11,62% di SPY. Anche la coppia semplice netta perde il 34,39%. La debolezza interessa già la scelta dei titoli. Sul periodo completo la sanità genera 29.655 USD su 25.333 USD di utile totale. CTMX contribuisce per 15.996 USD. Nessun conto principale deteneva CAPR alla vigilia del salto del 3 dicembre 2025. L'attribuzione contabile non simula l'eliminazione di un titolo.

Come verifica descrittiva successiva, escludendo marzo e luglio 2024 e settembre 2025, i tre mesi migliori di UNICA, il CAGR annualizzato sui 31 mesi residui scende al 19,77% contro 17,68% per SPY sulle medesime date. L'esclusione è a posteriori. [Periodi](out/periodi.csv) · [Contributi per titolo](out/contributi.csv) · [Sensibilità](out/sensibilita.csv)

La composizione IWV di dicembre 2026 è posteriore al test. Imprese uscite o fallite potrebbero mancare. I controlli sui tempi degli input non correggono questo limite. Per riaprire la valutazione occorrono composizioni storiche e titoli usciti, insieme a una verifica dei prezzi realmente eseguibili. Il risultato azionario non modifica la scelta operativa per gli ETF TR.

## Riferimenti passivi

[Rapporto passivo iniziale](Perseo_EQ01.html) · [Titoli](out/universo.csv) · [Fonti](DATI.md) · [Controlli](DATI_VERIFICA.md)

Acquisto iniziale di 10.000 USD frazionabili e mantenimento senza ribilanciamenti dal 2 gennaio 2024 al 2 novembre 2026, alle aperture rettificate. Il primo conto assegna 10 USD a titolo. Il secondo ripartisce il capitale in undici parti uguali e poi in parti uguali tra le società del settore. SPY proviene dalla serie USA congelata in ET182. Sono riferimenti teorici lordi, senza costi, fiscalità o effetto del cambio.

| Riferimento | Finale USD | CAGR | Calo massimo | Sharpe | Sortino |
|---|---:|---:|---:|---:|---:|
| Mille azioni di pari peso iniziale | 14.259 | 13,34% | 24,67% | 1,02 | 1,83 |
| Undici settori di pari peso iniziale | 14.224 | 13,24% | 23,98% | 1,03 | 1,86 |
| SPY | 16.611 | 19,61% | 19,77% | 1,67 | 3,57 |

Su questa finestra il peso iniziale dei settori cambia il CAGR di 0,10 punti. SPY precede il conto equiponderato di 6,27 punti. 695 titoli su 1.000 chiudono in utile, 258 superano SPY. Il CAGR mediano individuale è 8,26%. I migliori dieci generano il 15,55% del guadagno netto delle perdite degli altri titoli. A posteriori nessuno di questi dati dimostra che i titoli vincenti siano riconoscibili prima dell'acquisto.

CAGR calcolato sui giorni effettivi con anno di 365,2425 giorni. Calo massimo come perdita dal precedente massimo alle aperture giornaliere. Sharpe e Sortino annualizzati con radice di 12 su 34 rendimenti semplici fra prime aperture mensili, riferimento zero. Sharpe usa la deviazione standard campionaria. Sortino usa la radice della media dei quadrati delle sole parti negative, includendo gli zeri. Le due assenze di volume sono valorizzate all'ultima chiusura disponibile per il solo calcolo del patrimonio. Nessun acquisto alle date mancanti.

[Confronto](out/passivi.csv) · [Mesi](out/passivi_mesi.csv) · [Dettaglio settoriale](out/passivi_settore.csv) · [Distribuzione](out/ampiezza.csv)

