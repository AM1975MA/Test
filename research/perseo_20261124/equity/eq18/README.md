# EQ18 · Quanto pesano gli errori di quotazione?

**Il risultato di EQ17 sul catalogo TR resta invariato a selezioni ferme.** Il controllo individua un probabile scambio di piazza fra Xetra e Londra per sei ETF. Per 333 giornate-strumento propongo una rettifica dei prezzi nominali in una copia separata. Il punto ancora aperto è l'effetto sulle stime utilizzate per scegliere gli ETF. Conservare F7 storico e UNICA.

23 dicembre 2026 · Chat ETF «Trova i dati mancanti ed errati dei vari tickers» · [Piano EQ18](https://github.com/AM1975MA/Test/blob/42ef135de545537f72a5f39e09305932da72073e/research/perseo_20261124/equity/eq18/PIANO.md) · [Controllo EQ17](https://github.com/AM1975MA/Test/blob/6093a32955b42aefc6d6bbabee19e77d6d6f82d2/research/perseo_20261124/equity/eq17/README.md)

## 1. Da dove vengono le divergenze?

Su 1.481 segnalazioni di EQ17, 1.404 provengono da TR e 77 da EU. Le 70 comuni coincidono in tutti i campi. Restano **1.411 coppie simbolo-data**. In 1.353 cambia l’apertura, in 1.053 la chiusura e in 941 il volume. Le colonne si sovrappongono. Nessun caso USA nel registro. La verifica riguarda i confronti disponibili, senza implicare copertura completa degli USA.

| Gruppo | Righe | Esito |
|---|---:|---|
| Sei ETF con probabile scambio di piazza | 489 | Incrocio di apertura, massimo, minimo e chiusura in entrambi i versi. 333 proposte, 156 sospese |
| MD4X | 413 | Serie FT più vicina al riferimento in euro. Provenienza della seconda serie irrisolta |
| 21 agosto 2020 | 465 | Stesso volume, differenze soprattutto all’apertura. Nessuna sostituzione definitiva |
| Altri casi | 44 | Restano 13 su 5J50, 8 su CD91, 7 negli stessi sei ETF senza incrocio completo e 16 ulteriori casi, incluso UBUD |

### EMNE e le altre cinque linee

Sulle date contestate, le barre tedesche archiviate in OLC108 sono spesso uguali a quelle della quotazione londinese del Financial Times. Nello stesso giorno la serie Yahoo contrassegnata come londinese coincide con quella tedesca di FT. Verifico ciascuna delle quattro quotazioni entro 0,0052 unità della valuta di confronto. Non converto prezzi esteri in eseguiti Xetra. Per le righe proposte uso i valori più precisi che coincidono con FT Germania. Il confronto non certifica l’origine del dato a monte.

| Xetra | Londra | Contestate | Incrocio dei prezzi | Anche i due volumi | Proposte |
|---|---|---:|---:|---:|---:|
| EMNE | EMUD in GBP | 338 | 332 | 214 | 214 |
| XFNT | XFNT in USD | 72 | 72 | 50 | 48 |
| XNGI | XNGI in USD | 48 | 47 | 40 | 38 |
| XNNV | XNNV in USD | 23 | 23 | 22 | 22 |
| XGEN | XGEN in USD | 11 | 11 | 11 | 10 |
| 8RMY | ARMY in USD | 4 | 4 | 1 | 1 |
| **Totale** | | **496** | **489** | **338** | **333** |

Su EMNE il rapporto fra vecchia chiusura e prezzo tedesco differisce dal cambio GBP per EUR della BCE dello 0,106% mediano. Lo scarto mediano rispetto al riferimento in euro di justETF scende dal 14,19% allo 0,13% usando FT. La soglia supplementare del 2% rispetto a justETF è esplorativa, scelta dopo l’ispezione e applicata alle 338 righe con doppio riscontro dei volumi. Ne esclude cinque. Il file privato proposte_nominali.csv conserva prezzi, volumi, data, ISIN e valori precedenti. Le altre **1.078** righe restano fuori dalla proposta. I fattori per distribuzioni e rettifiche storiche richiedono un controllo distinto prima di riaddestrare i modelli.

### MD4X e la seduta del 21 agosto

Per MD4X, ISIN FR0011857234, i volumi discordano in tutti i 413 casi. La chiusura FT dista meno dello 0,5% dal riferimento in euro in 412 casi, quella archiviata in 354. Gli scarti mediani sono rispettivamente 0,039% e 0,180%. Il confronto con Parigi non dimostra uno scambio reciproco. Non sostituire l’intera serie senza dati giornalieri riferibili a Xetra.

Il 21 agosto 2020 i 465 casi distinti comprendono 458 TR e 72 EU, con 65 comuni. In 333 differisce solo l’apertura fra i due estremi della seduta, in 50 solo la chiusura e in 82 entrambe. Volumi sempre identici. Lo scarto assoluto mediano rispetto a FT è 0,172% in apertura e 0,015% in chiusura. Non è stato possibile verificare l’asta su dati ufficiali al minuto. L’archivio pubblico storico di Deutsche Börse su AWS è dismesso e la richiesta non ha restituito i file.

## 2. Quanti vuoti restano?

Nel codice di EQ17 il controllo a ritroso sulla presenza di una chiusura successiva lasciava il vettore temporale invertito. Ricalcolando le due estremità fino al 2 novembre 2026, **931 dei 933 vuoti TR sono interni**. ZSG0 ha l’ultima chiusura valida il 21 maggio 2025. I due casi del 24 ottobre 2025 e 6 marzo 2026 sono esterni alla serie utilizzabile. Non se ne deduce la cessazione delle negoziazioni. Nessuna delle 6.867 integrazioni TR ordinarie di EQ17 risulta esterna.

| Seduta | Senza volume positivo | Senza seconda fonte | Barra assente | Controlli non superati | Interni TR |
|---|---:|---:|---:|---:|---:|
| 4 dicembre 2023 | 165 | 37 | 6 | 17 | 225 |
| 5 dicembre 2023 | 199 | 37 | 6 | 14 | 256 |
| 6 dicembre 2023 | 162 | 37 | 6 | 14 | 219 |
| 24 ottobre 2025 | 124 | 39 | 0 | 7 | 170 |
| 6 marzo 2026 | 46 | 12 | 0 | 3 | 61 |
| **Totale** | **696** | **162** | **18** | **55** | **931** |

Per 34 dei 55 casi manca un riscontro entro dieci sedute da entrambi i lati, per 16 il coefficiente di rettifica varia e per 5 su 6AQQ l’arrotondamento dopo il frazionamento impedisce una ricostruzione precisa. Restano anche 27 vuoti EU. Nessuna nuova integrazione e nessuna interpolazione.

## 3. Quali ordini cambiano?

Ricostruiti 134.023 eseguiti simulati tra il 2 gennaio 2020 e il 2 novembre 2026, sommando le tre regole, ognuna su catalogo e 90 panieri TR sovrapposti. Il conto usa i piani congelati e la gestione C di EQ17. H mantiene le scelte storiche, C quelle della replica precedente e G quelle ricalcolate dopo EQ17. I 273 conti iniziali riproducono il controllo. Le sei condizioni danno 1.638 percorsi, senza osservazioni indipendenti aggiuntive.

| Regola | CAGR catalogo | Calo massimo | Mediana CAGR 90 | Panieri variati con tutte le barre FT |
|---|---:|---:|---:|---:|
| H | 25,83% | 17,45% | 16,76% | 4 |
| C | 22,93% | 17,45% | 15,82% | 4 |
| G | 24,60% | 17,45% | 15,78% | 4 |

Nessun ordine incrocia i vuoti. Le 333 rettifiche proposte e, separatamente, le sostituzioni del 21 agosto non modificano CAGR, calo massimo, saldo finale, costi, numero di ordini o stop. La simulazione che sostituisce tutte le 1.360 barre TR controverse nel periodo con FT restituisce gli stessi risultati finali di quella che cambia **solo UBUD il 2 dicembre 2025**. Il caso è esplorativo e resta escluso dalle rettifiche. Apertura archiviata 42,99 € contro 42,64 € di FT. La diversa chiusura può influenzare anche la seduta seguente.

| Paniere | Quote prima e dopo | Variazione CAGR H e G | Variazione CAGR C |
|---|---:|---:|---:|
| 94 | 129 → 130 | +0,063 punti | +0,063 punti |
| 179 | 180 → 181 | +0,057 punti | +0,057 punti |
| 197 | 175 → 176 | +0,025 punti | +0,025 punti |
| 200 | 211 → 213 | +0,049 punti | +0,036 punti |

Sono quattro ordini ripetuti in ciascuna delle tre simulazioni. Il catalogo e la mediana dei panieri restano invariati. Conto iniziale 10.000 €, quote intere, commissione 1 €, attrito 15 punti base per lato, altri 10 sugli stop, limite di acquisto all’1% del volume mediano precedente su 20 sedute e maggiorazioni sulle vendite come in EQ17. Imposte escluse. Le simulazioni non attestano l’eseguibilità su Trade Republic.

**Prossimo controllo.** Ricostruire rendimenti e rettifiche delle sei linee per ISIN, verificare gli eventi di distribuzione e poi ripetere la stima progressiva di F7, confrontando graduatorie e sostituzioni a gestione invariata. Per MD4X, UBUD e il 21 agosto occorre uno storico Xetra che distingua aste, primo e ultimo scambio e volume.

## Fonti e replica

[Deutsche Börse per MD4X](https://live.deutsche-boerse.com/en/etf/amundi-mdax-ucits-etf-dist) · [UBUD](https://live.deutsche-boerse.com/en/etf/ubs-solactive-global-pure-gold-miners-ucits-etf-usd-dis) · [iShares EMUD](https://www.ishares.com/uk/professionals/en/products/307585/) · [FT Germania](https://markets.ft.com/data/etfs/tearsheet/historical?s=EMNE:GER:EUR) · [FT Londra](https://markets.ft.com/data/etfs/tearsheet/historical?s=EMUD:LSE:GBP) · [Yahoo](https://finance.yahoo.com/quote/EMUD.L/history/) · [justETF](https://www.justetf.com/it/etf-profile.html?isin=IE00BHZPHZ28) · [BCE](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip) · [Archivio AWS](https://registry.opendata.aws/deutsche-boerse-pds/). justETF e i cambi BCE servono a verificare la scala dei prezzi. Le fonti possono condividere fornitori.

Dal laboratorio privato EQ17, usare la cartella eq18 di questa prova ed estrarre tmp18/fonti dall’archivio privato. Verificare input.sha256 e lanciare `bash eq18/run.sh` dalla radice con Python 3.12, pandas 2.2, NumPy, requests e g++. Confrontare i CSV aggregati. Le cache ricostruite da rete possono cambiare. I dati dei singoli strumenti e gli ordini restano privati. Il codice di EQ17 rimane intatto. Il ricalcolo dei vuoti avviene in vuoti.py. La replica sullo stesso storico è un controllo tecnico interno.
