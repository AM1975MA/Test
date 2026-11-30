# Perseo U68 · Cosa serviva per superare il 70%

**Trade Republic, 30 novembre 2026.** Un vincente è un ETF che conclude il mese nel miglior 25% delle famiglie locali. Ogni mese si scelgono due ETF di famiglie e cluster diversi. Nei 34 mesi di verifica, da gennaio 2024 a ottobre 2026, servivano almeno 48 successi su 68. Il modello base ne ha ottenuti 31, i due nuovi metodi ne hanno ottenuti 35 ciascuno.

### Dove si trovavano i vincenti

Ho mantenuto l’ordine originale della base. Per ogni mese ho contato quanti vincenti si sarebbero potuti prendere dalla rosa conoscendo in anticipo gli esiti e rispettando i due cluster distinti.

| Quanti candidati si potevano esaminare | Massimo di scelte vincenti su 68 | Massimo retrospettivo |
| --- | --- | --- |
| Primi 5 | 43 | 63,2% |
| Primi 6 | 47 | 69,1% |
| Primi 7 | 51 | 75,0% |
| Primi 10 | 58 | 85,3% |

**Sette era il minimo per avere abbastanza vincenti nella rosa su questo periodo.** Nei primi dieci le opportunità bastavano. Per superare il 70% il selettore doveva realizzare almeno 48 dei 58 successi disponibili, ossia l’82,8%. Il modello addestrato appositamente a scegliere fra i dieci ne ha realizzati 35, ossia il 60,3% di quel massimo. Mancavano altre 13 scelte corrette.

### Quanto riuscivamo a prevedere al momento della scelta

| Regola | Vincenti individuali | Mesi con almeno un vincente | Mesi con due vincenti |
| --- | --- | --- | --- |
| Base U67 | 31/68 · 45,6% | 24/34 · 70,6% | 7/34 · 20,6% |
| Probabilità su tutto il paniere | 35/68 · 51,5% | 24/34 · 70,6% | 11/34 · 32,4% |
| Modello addestrato sui primi dieci | 35/68 · 51,5% | 23/34 · 67,6% | 12/34 · 35,3% |

Ritardando entrata e uscita di una seduta, i due nuovi metodi ottengono entrambi 34 successi su 68. Per il modello sull’intero paniere l’intervallo storico al 95% della percentuale individuale è **36,8%–66,2%**. I quattro successi in più rispetto alla base valgono +5,9 punti percentuali. L’intervallo appaiato va da −4,4 a +16,2 punti. Nei quattro mesi da luglio a ottobre il nuovo modello e la base ottengono entrambi 4 su 8. Il selettore dei primi dieci scende a 2 su 8.

**Decisione.** Nessun metodo verificato giustifica una previsione di oltre il 70% sulle singole scelte. La parte ancora da risolvere è distinguere in anticipo i vincenti dagli altri ETF già molto in alto nella graduatoria. Il nuovo metodo sull’intero paniere resta un candidato di ricerca.

## Quanto aiutano i segnali e la selettività

Il nuovo modello stima la probabilità di finire nel quarto migliore usando forza del prezzo rapportata alla volatilità, regolarità dei rialzi, conferma di tre famiglie con movimenti simili e andamento del paniere, insieme ai cinque segnali locali. Combina una regressione logistica con un modello ad alberi. I pesi mensili sono stimati utilizzando solo esiti conclusi prima del segnale.

Sulle 705 osservazioni famiglia-mese con probabilità fra il 40% e il 50%, il modello ha trovato 360 vincenti (51,1%). Sono osservazioni di tutto il paniere nei 34 mesi. Su tutte le famiglie osservabili il punteggio di Brier, che misura l’errore quadratico medio delle probabilità, è 0,176 contro 0,188 prevedendo sempre il 25%. La probabilità più alta assegnata a un ETF nei 61 mesi completi di simulazione è stata 46,7%. Richiedere oltre 70% per entrambi avrebbe lasciato la strategia sempre liquida.

Nello sviluppo, la migliore fra sette condizioni fissate era operare quando almeno metà del paniere saliva sulle precedenti 63 sedute. Applicata ai 34 mesi di verifica avrebbe operato in 29 mesi e trovato **29 vincenti su 58 (50,0%)**. Per confronto, nella verifica il modello sempre attivo ha chiuso con 35 su 68. Sulle stesse 29 date la base ne ha trovati 26 su 58.

Nella rosa dei primi dieci, le famiglie nelle singole posizioni da 1 a 10 hanno chiuso nel quarto migliore da 16 a 19 volte ciascuna, su 34 osservazioni. Nei 29 mesi in cui la rosa conteneva sia famiglie nel quarto migliore sia famiglie fuori da quel quarto, il selettore ha assegnato un punteggio più alto al vincente nel 49,0% dei confronti fra i due tipi, in media per mese e con metà credito ai pareggi. Il 50% corrisponde a un ordine casuale. Il selettore della rosa non ha mostrato una distinzione affidabile.

### Cosa misura la statistica

Il tasso individuale è il numero di ETF vincenti diviso per il totale delle posizioni misurabili. La probabilità di almeno un vincente per coppia conta invece i mesi con uno o due successi. In un confronto casuale, scegliendo uniformemente tra le coppie con cluster diversi e con esito disponibile nel mese, le frequenze attese medie sono 25,0% per singola scelta, 43,9% per almeno un vincente e 6,1% per due.

Gli intervalli descrittivi ricampionano 10.000 volte blocchi di sei mesi tenendo insieme i due titoli di ogni data. Non assumono 68 selezioni indipendenti. La graduatoria dei primi dieci e il nuovo selettore ad essa dedicato sono stati studiati in successione. Il secondo esperimento è esplorativo. Il progetto aveva già esaminato la storia e i quattro mesi finali. La composizione del catalogo è quella ricostruita a novembre. Tutti i risultati riguardano il rango dei rendimenti lordi successivi.

[Previsioni e scelte individuali](results/PREVISIONI.csv) · [Intervalli e copertura](results/TASSI.csv) · [Scelte fra i dieci](results/ROSE_ORDINATE.csv) · [Opportunità per ogni ampiezza della rosa](results/ORACOLO_DETTAGLIO.csv)
