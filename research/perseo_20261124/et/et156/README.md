# Perseo · ET156 A–E · Normalizzazione trasversale e direzione

19 dicembre 2026 · Studio storico · [Protocollo](https://github.com/AM1975MA/Test/blob/82cd665a69110d8ee46cd8820ab862f2c28d2d3e/docs/perseo/esperimenti/2026-12-19_ET156ABCDE_v1.md) · [Previsioni congelate prima delle misure](https://github.com/AM1975MA/Test/blob/c6cdd753f18486edaa3b0743a9654f36a718bae0/research/perseo_20261124/et/et156/locked.sha256)

**Decisione.** Mantenere i percentili semplici come riferimento sperimentale per la graduatoria. Nessuna promozione operativa. La calibrazione riduce l’errore probabilistico sull’universo, ma nei primi dieci non supera in modo convincente la frequenza storica. In TR elimina tutte le differenze di rischio fra i dieci nello stesso piano. Per la prossima prova separare probabilità comune e graduatoria individuale.

## A · Dati, scala e memoria

| Paniere | Idonei dal 2022 | Previsioni dal 2024 | Esiti | Assenze ET151 | Senza rendimento a 63 sedute | Titolari coperti |
|---|---:|---:|---:|---:|---:|---:|
| USA | 4.118 | 2.414 | 2.414 | 3 | 0 | 58 |
| Europa | 5.930 | 3.548 | 3.545 | 301 | 13 | 67 |
| TR | 47.982 | 31.557 | 31.122 | 4.601 | 266 | 66 |

I conteggi sono osservazioni ETF-piano. Un rappresentante per famiglia P01, tutti gli idonei. 34 piani da gennaio 2024 a ottobre 2026. Perdita assoluta se rendimento semplice fra apertura del piano e successiva apertura nativa inferiore a zero. In TR la durata può essere inferiore al mese. Gli esiti mancanti sono esclusi dalle misure. I percentili usano gli idonei con la singola variabile nota al segnale, anche se mancherà l’esito. I 10 titolari senza corrispondenza P01 restano fuori dal confronto. Nessuna sostituzione.

Ogni modello riparte da tutto lo storico disponibile dal 2022 con almeno quattro piani maturi per mercato e fine strettamente anteriore alla decisione. Sono state salvate 53.917 previsioni incluse quelle preliminari usate per calibrare. Le ultime 37.519 di Z e P coincidono con la diagnosi precedente entro 5,6×10⁻¹⁶. Controllati chiavi, famiglie, date dei prezzi, numerosità cumulativa, disponibilità delle aperture e volume positivo per gli esiti. Sulle variabili derivate da prezzi la precedente verifica di cambio di unità ha scarto inferiore a 5×10⁻¹⁶. Le impronte sono state riverificate. Rimangono incompleti gli orari storici di distribuzione e rettifica di P01 e la certificazione di total return. Il walk forward è retrospettivo.

## B–C · Come rendere confrontabili i ticker

Quattordici variabili di base. Probabilità di rialzo e ribasso estremo, segnale di volatilità e di segno, ranghi relativi R e ORIG, due segnali ET151 e flag di assenza, rendimenti a 5, 21, 63 sedute, volatilità logaritmica a 63 sedute e drawdown relativo. Il prezzo nominale non entra direttamente. Le trasformazioni sono calcolate prima della selezione dei primi dieci, mai solo sui titolari. Logistica C=0,1. Imputazione con media e standardizzazione per colonna sul training del mercato, limite ±4. Il flag di assenza non è convertito in percentile.

- Z usa le variabili originali prima dello z-score.
- P usa il rango medio diviso per la numerosità disponibile nella data e nel mercato.
- M sottrae mezzo posto prima della divisione per evitare percentili pari a uno.
- G trasforma M con la funzione quantile della normale, dando maggiore distanza agli estremi.
- H aggiunge a P i livelli della volatilità a 63 sedute, della somma delle probabilità di estremo e del rendimento a 21 sedute.

| AUC del segno assoluto nei primi dieci R | USA | EU | TR |
|---|---:|---:|---:|
| Z | 0,538 | 0,506 | 0,452 |
| P | 0,618 | 0,555 | 0,598 |
| M | 0,618 | 0,555 | 0,596 |
| G | 0,621 | 0,496 | 0,604 |
| H | 0,625 | 0,531 | 0,566 |

Ogni data con entrambi i segni pesa ugualmente. 33 / 31 / 25 date ammissibili. AUC 0,5 significa ordinamento casuale. Il massimo locale di H in USA non è sufficiente per adottarlo. Il suo Brier peggiora rispetto a P in tutti e tre i mercati. G favorisce TR nella graduatoria ma perde qualità in Europa. M e P hanno risultati quasi identici.

| AUC di P per popolazione | USA | EU | TR |
|---|---:|---:|---:|
| Tutti | 0,613 | 0,544 | 0,542 |
| Primi 50 | 0,608 | 0,532 | 0,521 |
| Primi 20 | 0,628 | 0,546 | 0,574 |
| Primi 10 | 0,618 | 0,555 | 0,598 |
| Titolari coperti | 0,400 | 0,500 | 0,444 |

Solo 5 / 12 / 9 piani UNICA con entrambi i segni. La graduatoria dei dieci non si trasferisce automaticamente alle posizioni. Le popolazioni sono annidate e condividono le date.

| Primi dieci R, AUC di P | USA | EU | TR |
|---|---:|---:|---:|
| 2024 | 0,764 | 0,639 | 0,640 |
| 2025 | 0,530 | 0,557 | 0,577 |
| 2026 fino a ottobre | 0,542 | 0,425 | 0,549 |

In tutti e tre i panieri il 2024 è l’anno più favorevole. Non è giustificato proiettare la media storica sui piani futuri.

## D · Calibrazione per fascia

Logistica sul logit di P, pendenza vincolata a essere non negativa. Ogni data passata con previsioni fuori campione mature pesa uno. Penalità quadratica pari a metà della distanza al quadrato dei parametri dall’identità per il mercato e dal calibratore del mercato per ciascuna fascia. Stima ripetuta a ogni piano senza cancellare la storia. Il controllo di frequenza del mercato usa tutti gli esiti maturi. La frequenza locale usa solo la storia delle previsioni mature della fascia.

| Brier del rischio di perdita, inferiore è meglio | USA | EU | TR |
|---|---:|---:|---:|
| Tutti, frequenza di mercato | 0,24654 | 0,24394 | 0,25363 |
| Tutti, P | 0,24188 | 0,24280 | 0,25429 |
| Tutti, calibrato | 0,23489 | 0,23660 | 0,24404 |
| Primi dieci, frequenza di mercato | 0,24935 | 0,24191 | 0,25328 |
| Primi dieci, frequenza locale | 0,25802 | 0,24155 | 0,25445 |
| Primi dieci, Z | 0,25950 | 0,26890 | 0,28885 |
| Primi dieci, P | 0,24791 | 0,24175 | 0,26244 |
| Primi dieci, calibrato | 0,25045 | 0,23943 | 0,25241 |

**Prova principale.** Differenze di Brier rispetto ai controlli con 5.000 ricampionamenti circolari appaiati per blocchi di tre mesi, correzione Bonferroni sui sei confronti per copertura familiare nominale 95%. Un numero negativo favorisce la calibrazione. Tutte le bande comprendono zero.

| Primi dieci | Calibrato − frequenza | Calibrato − Z |
|---|---:|---:|
| USA | +0,00110 [−0,01045, +0,01317] | −0,00905 [−0,03924, +0,02079] |
| EU | −0,00248 [−0,01028, +0,00786] | −0,02947 [−0,06133, +0,00171] |
| TR | −0,00088 [−0,00529, +0,00322] | −0,03644 [−0,09021, +0,01971] |

**Diagnosi successiva su TR.** P assegna ai dieci in media il 54,83% di rischio di perdita contro il 42,97% osservato. La calibrazione scende al 50,10% ma la pendenza è zero in 34 piani su 34, rendendo uguali le probabilità all’interno di ogni piano. L’AUC calibrata scende a 0,500. La covarianza media entro piano fra logit P e perdita passa da −0,02778 nelle 19 date preliminari a +0,00638 nelle 34 di test. Sulle 53 date rimane negativa. Questo aiuta a interpretare la stima cumulativa vincolata. Non dimostra che dimenticare le prime date sia utile. Nessun dato è stato scartato per recuperare il segnale.

## E · Tre obiettivi e prova sulle coppie

Il secondo classificatore è addestrato esplicitamente su rendimento inferiore alla mediana dei rendimenti osservabili degli idonei del mercato. La mediana futura è usata solo come etichetta. AUC di P nei dieci per questo obiettivo pari a 0,626 / 0,448 / 0,615. Le etichette sono diverse dal segno assoluto. Confrontare direttamente le due AUC come se fossero lo stesso bersaglio sarebbe fuorviante.

Per un confronto omogeneo si misura quante volte il titolo favorito ha rendimento maggiore dell’altro, anche quando i segni coincidono. Media delle percentuali per piano, pari rendimento escluso, pari punteggio vale metà. La ridge stima il percentile futuro, con penalità 20. Il momentum usa 63 sedute e richiede entrambi i dati disponibili, perciò copre 1.530 / 1.521 / 1.512 coppie nei dieci.

| Coppie nei dieci R | USA | EU | TR |
|---|---:|---:|---:|
| Coppie valutate per P | 1.530 | 1.530 | 1.521 |
| ORIG | 52,29% | 50,07% | 51,99% |
| R | 47,78% | 47,78% | 49,59% |
| Momentum | 45,75% | 52,40% | 41,52% |
| P, segno assoluto | 57,19% | 53,86% | 48,10% |
| P, relativo alla mediana | 54,77% | 48,56% | 50,69% |
| Ridge sul percentile futuro | 56,01% | 48,76% | 49,58% |

Il vantaggio di P assoluto su ORIG è +4,90 / +3,79 / −3,89 punti. Bande esplorative 95% [−3,01, +12,75], [−4,05, +11,96], [−11,31, +4,28] punti. Le coppie non sono osservazioni indipendenti. Il vantaggio USA nei primi venti è +5,22 punti con banda [−1,87, +11,76].

**Diagnosi successiva.** Sulle sole coppie a segno uguale P assoluto ottiene 54,22% / 51,96% / 42,91%. Quando entrambi i rendimenti sono non negativi, 49,79% / 48,00% / 46,14%. Sapere quale strumento evita una perdita non basta per individuare il maggiore rialzo. La distinzione dei gruppi usa gli esiti a posteriori ed è solo diagnostica.

| Coppie UNICA complete | USA | EU | TR |
|---|---:|---:|---:|
| Piani confrontabili | 25 | 33 | 32 |
| Piani a segno uguale | 20 | 21 | 23 |
| ORIG | 15/25 | 14/33 | 17/32 |
| Momentum | 14/25 | 21/33 | 17/32 |
| P assoluto | 12/25 | 16/33 | 18/32 |
| P relativo | 11/25 | 18/33 | 20/32 |
| Ridge | 12/25 | 17/33 | 20/32 |

Su TR P relativo e ridge raggiungono il 62,5%, ma lo scarto rispetto a ORIG ha banda [−9,38, +28,12] punti. Le differenze locali non autorizzano un cambio di strategia.

## Ripresa

ET157 proposto. Separare il rischio di mercato dalla forza relativa del singolo ETF. Conservare il percentile semplice come controllo, mantenere la media del piano distinta dal punteggio centrato del titolo e verificare sia le probabilità sia la scelta del vincitore. Ricomporre le distribuzioni preservando la dipendenza. Verificare su date nuove anche il decadimento del 2024. Nessuna modifica a R, UNICA, F7, pesi, stop o portafogli. Nessun CAGR nuovo in questa prova.

## Replica e file

Eseguire bash et156/replica.sh dalla directory et nel workspace completo con gli input privati e le dipendenze precedenti. L’archivio contiene anche le previsioni compresse e le impronte. I controlli senza prezzi richiedono comunque et154/universe.csv e direzione155/summary.csv. In scores.csv A è il segno assoluto e L il confronto con la mediana. Nei file delle coppie AP e LP usano P sui due obiettivi. Gli intervalli primari sono solo quelli indicati in D. Gli altri intervalli sono descrittivi. I file covariance.csv e same.csv documentano le verifiche successive.