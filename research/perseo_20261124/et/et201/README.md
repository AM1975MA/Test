# ET201 · Quale strategia merita la promozione su TR?

22 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». [Piano depositato](https://github.com/AM1975MA/Test/blob/a56255c49782f6a22e6750c4269278220e475d77/research/perseo_20261124/et/et201/PIANO.md) · [Revisione indipendente](REVISIONE.md) · [Segnale](RUMORE.md)

**UNICA resta il riferimento.** X è la candidata più interessante per rendimento, rischio e tenuta alle diverse partenze. UO permette di isolare l'effetto del riesame settimanale con la stessa struttura di UNICA. Terrei entrambe in simulazione. Nessuna supera tutti i criteri sul catalogo TR. Nessun passaggio al conto reale.

| Modello | CAGR L | CAGR P | Calo L / P | Sharpe L / P | Sortino L / P | Ordini L / P |
|---|---:|---:|---:|---:|---:|---:|
| UNICA | 64,52% | 49,71% | 20,17 / 17,28% | 1,848 / 1,573 | 5,646 / 4,860 | 231 / 230 |
| UO | 68,00% | 51,49% | 20,17 / 17,28% | 1,861 / 1,576 | 5,940 / 5,039 | 243 / 242 |
| X | 72,99% | 57,63% | 19,26 / 17,13% | 1,954 / 1,738 | 6,122 / 5,561 | 216 / 218 |

I dati riguardano il catalogo completo A, con 10.000 euro iniziali dal 2 gennaio 2024 al 2 novembre 2026. Il CAGR è il rendimento annuo composto dopo i costi simulati e prima delle imposte. Il calo è la massima perdita dal picco alle aperture, espressa in valore positivo. Sharpe e Sortino sono annualizzati da 34 rendimenti mensili con soglia zero e tutti i mesi nel denominatore della semideviazione.

## Operatività e stabilità

### 1. Che cosa possiamo verificare su Trade Republic?

Il catalogo U64 su GitHub Test e le impronte delle serie Xetra coincidono con gli input usati. Nel registro TR di ET196 non ci sono righe compilate. Mancano quotazioni denaro/lettera, quantità visibili, disponibilità e conferme di esecuzione contemporanee alle decisioni. Il controllo è retrospettivo. Gli archivi storici, le condizioni pubbliche e la procedura per i nuovi dati sono documentati nella [verifica delle fonti](FONTI.md).

L usa quote intere, liquidità infruttifera e distribuzioni lorde separate. Limita ogni acquisto al 5% della mediana delle 20 sedute precedenti in quote. P stringe il tetto all’1% e aggiunge 50 punti base per ogni vendita sopra il 5% della mediana. Si assume sempre che vendere sia possibile. Per entrambi si simulano un euro per eseguito, margine temporaneo del 5%, 15 punti base per lato e 10 aggiuntivi sugli stop. Gli stress portano il costo a 30 punti base, ritardano di una seduta o combinano entrambi con 20 punti aggiuntivi sugli stop.

**Il 3 giugno 2025** la vendita simulata su un solo ETF arriva al 101% del volume Xetra giornaliero per UNICA, 102% per UO e 193% per X. In P il massimo scende al 38,43% per i tre modelli. La riduzione dell’esposizione spiega una parte del cambiamento. La cassa media di X sale dal 16,53% al 32,63%. Sul catalogo pieno P applica la maggiorazione una sola volta su X e mai sugli altri due modelli nello scenario ordinario. La simulazione misura soprattutto l’effetto del tetto sugli acquisti. [Dettaglio](out/esecuzione.csv).

### 2. Il vantaggio regge su 90 panieri?

| Modello e conto | Migliora su 90 | Δ CAGR mediano | Tutti i criteri individuali | Senza febbraio 2026 sul catalogo | Senza tre mesi migliori |
|---|---:|---:|---:|---:|---:|
| UO · L | 68 | +1,02 punti | 9 | +6,09% | −0,41% |
| X · L | 85 | +10,88 punti | 9 | −7,31% | −13,34% |
| UO · P | 57 | +0,62 punti | 6 | +3,38% | −0,75% |
| X · P | 83 | +10,85 punti | 18 | −6,99% | −15,00% |

Le due ultime colonne misurano il patrimonio relativo cumulato rispetto a UNICA, togliendo i mesi indicati dai rendimenti già ottenuti. Il portafoglio non viene ricalcolato. A febbraio 2026 X guadagna il 23,48% su L mentre UNICA perde lo 0,73%. Sui 90 panieri il saldo mediano di X senza quel mese resta positivo del 9,45% su L e dell’8,98% su P. Il problema è più marcato nel catalogo che si vorrebbe usare. [Omissioni](out/omissioni.csv) · [Confronti](out/confronti.csv).

### 3. Che cosa cambia iniziando in un altro mese?

Ogni simulazione parte in contanti per dodici mesi. Le 23 finestre si sovrappongono. La colonna “Senza febbraio” esclude le finestre che contengono febbraio 2026. L’ultima aggiunge sia costi elevati sia una seduta di ritardo su tutte le finestre.

| Conto | Vittorie su 23 | Senza febbraio su 14 | Parità su 23 in base | Vittorie con stress su 23 |
|---|---:|---:|---:|---:|
| UO · L | 15 | 9 | 7 | 3 |
| X · L | 17 | 8 | 0 | 17 |
| UO · P | 3 | 0 | 7 | 3 |
| X · P | 21 | 12 | 0 | 17 |

Nel conto P senza febbraio UO pareggia cinque volte e perde nove volte. Nel conto L il vantaggio di X su UO si inverte con un giorno di ritardo, dal 72,99% contro 68,00% al 57,79% contro 58,22%. Nello stress congiunto P il CAGR è 36,19% per UNICA, 37,36% per UO e 37,55% per X. Con 5.000 e 25.000 euro, X mantiene il primo posto in entrambi i conti ordinari. [Partenze](out/partenze.csv) · [Finestre](out/finestre.csv).

## Riduzione del rumore

### 4. Come comprimere il paniere mese per mese?

Alla prima apertura di ogni mese si riparte dall’intera graduatoria disponibile. Si raggruppano i codici con correlazione almeno 0,95 rispetto al capogruppo sui 126 rendimenti giornalieri precedenti, con almeno 110 osservazioni comuni. Il gruppo non si estende per concatenazione. H conserva il migliore secondo ORIG e M il mediano. Si riapplica la selezione a monte di U109 e F7. I codici esclusi possono tornare il mese seguente. I non classificati restano intatti. La causalità vale per la regola di raggruppamento con dati e previsioni congelati. L'universo disponibile all’epoca è ricostruito a posteriori.

**Uso consigliato.** Mostrare una riga per gruppo con rango migliore, dimensione e numero di membri fra i primi dieci. Espandere la riga per controllare i singoli strumenti. Conservare tutti i ranghi per la decisione. La graduatoria originale è ricostruibile esattamente in ciascuno dei 34 mesi di ogni area. I 1.552 codici classificati TR scendono in media a 914 righe. Sul catalogo di 1.848 codici restano circa 1.210 voci se si contano anche i non classificati.

### 5. La graduatoria più corta genera valore?

| Regola | IC / deviazione | Extra primi dieci | Coppie diverse | CAGR UNICA L | CAGR UO L | CAGR X L |
|---|---:|---:|---:|---:|---:|---:|
| A · Completa | 0,332 | +1,76 punti | 0/43 | 64,52% | 68,00% | 72,99% |
| H · Primo | 0,351 | +0,94 punti | 23/43 | 56,16% | 59,82% | 58,10% |
| M · Mediano | 0,353 | +1,17 punti | 29/43 | 48,01% | 51,01% | 48,89% |

L’IC è la correlazione di rango con il rendimento nelle successive 20 sedute. H e M battono rispettivamente 87 e 88 esclusioni casuali su 90 per rapporto fra IC medio e deviazione. Per il vantaggio dei primi dieci sulla mediana comune ne battono 10 e 23. La copertura degli esiti scende dal 93,34% all’89,27% e 89,26%. Gli intervalli delle differenze di segnale comprendono zero. In EU e USA peggiorano entrambe le misure.

Una diagnosi successiva su H chiarisce il costo delle sostituzioni. Nei 20 mesi con un cambio e tutti gli esiti osservati, i 74 ETF rimossi dai primi dieci rendono in media il 5,63% a 20 sedute, contro l’1,95% dei subentranti. Con M si osservano 96 sostituzioni in 18 mesi, 3,87% contro 1,53%. Sono episodi ripetibili sugli stessi codici. La somiglianza fra più ETF ai primi posti può segnalare la forza di un tema. [Ricambio](out/ricambio.csv) · [Metodo](RUMORE.md).

## Decisione di ricerca

### 6. Quali condizioni restano aperte?

Il piano richiede almeno un punto aggiuntivo di CAGR, al massimo un punto di calo ulteriore in ogni scenario, nessuna perdita nei tre stress e un saldo relativo positivo tolti fino a tre mesi più favorevoli. Occorrono inoltre almeno 46 panieri in miglioramento e conferma su dati nuovi. Solo UO sul conto frazionario di controllo D2 TR supera le soglie economiche. In D2 EU e USA entrambe le varianti hanno un CAGR inferiore a UNICA sul catalogo.

Le [bande simultanee](out/bande.csv) al 95% per le 32 differenze di CAGR usano 12.000 calendari comuni a blocchi circolari di sei mesi. Sul catalogo L vanno da −4,52 a +11,47 punti per UO e da −32,80 a +49,74 per X. Anche P e le sensibilità a tre e dodici mesi restano inconcludenti per la promozione. I 90 panieri condividono date e strumenti. Il margine su nuove date, gli stop nella stessa seduta di acquisto e le vendite con scarsa profondità sono le prossime verifiche decisive.
