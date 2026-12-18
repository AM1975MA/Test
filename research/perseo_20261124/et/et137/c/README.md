# ET137C · Su Trade Republic conta la scelta dei dieci. L’ordine resta incerto

18 dicembre 2026 · L07 · [Protocollo](../../../../../docs/perseo/esperimenti/2026-12-18_ET137C_v1.md) · [Sintesi](summary.csv) · [1.000 percorsi per mercato](paths.csv)

**Mandato completato.** Nella chat Ottimizzazione dei layer del 18 dicembre alle 13:43 UTC erano stati proposti quattro confronti, accettati alle 16:24 UTC. ET137 e B hanno quantificato la scarsità di esclusi con simile probabilità di movimento estremo. C aggiunge la volatilità e realizza i quattro confronti casuali. Restano congelati gli altri 14 layer. Nessun cambio a UNICA, E14 o V01.

## 1 e 2 · Quali ETF entrano nei dieci?

Gennaio 2024 – ottobre 2026. Si conta +1 se l’ETF supera di almeno 5 punti percentuali la mediana mensile P01 fra aperture, −1 se resta sotto di almeno 5 punti, zero altrimenti. Saldo per 100 selezioni, mesi a pari peso. Questi numeri non misurano il rendimento del portafoglio. Le probabilità in tabella sono code superiori Monte Carlo corrette con Holm su 12 confronti.

| Mercato | Mesi | R | 10 casuali | Scarto 1 | p corretta | 10 condizionati | Scarto 2 | p corretta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 33 | 7,58 | 3,47 | +4,10 | 0,351 | 4,40 | +3,18 | 0,060 |
| EU | 34 | −0,29 | 0,23 | −0,52 | 1,000 | −0,77 | +0,47 | 1,000 |
| TR | 32 | 10,31 | 3,19 | +7,13 | 0,012 | 3,94 | +6,37 | 0,033 |

**TR supera il caso semplice.** In 320 selezioni, 138 forti rialzi relativi e 105 forti ribassi. Nessuna delle 1.000 traiettorie uniformi raggiunge il saldo osservato. Nel 2022–23 lo scarto era +9,49 contro il caso e +6,61 contro i condizionati. Periodi già esaminati. In USA lo scarto condizionato era −0,34 e in EU +5,23.

**Ampiezza e direzione.** In TR il 75,94% dei nomi di R finisce a un estremo contro il 12,35% fra i casuali e il 71,76% fra i condizionati. Fra gli estremi la quota positiva è 56,79%, 62,90% e 52,75% rispettivamente. Il saldo superiore al caso semplice non dimostra da solo abilità sul segno. Rispetto ai condizionati R ha +5,27 rialzi e −1,10 ribassi per 100. Il confronto riguarda solo una parte delle scelte.

### Dove esistono alternative?

Dieci campionamenti senza ripetizioni per piano, mantenendo nel confronto 2 gli stessi conteggi per decile del rango di volatilità relativa a 63 sedute e fascia di 2 punti di probabilità p+down. Le estrazioni possono includere R. Condizionamento per fasce, non equivalenza esatta di rischio. La massima sostituzione simultanea considera la concorrenza per gli stessi esclusi. La tabella usa tutti i 34 piani prima di leggere gli esiti.

| Mercato | Massimo sostituibile | Nomi senza alternative su 10 | Ricambio medio simulato su 10 | Mesi con alternativa al 1° / 2° / 10° |
|---|---:|---:|---:|---:|
| USA | 27,9% | 6,97 | 1,78 | 2 / 8 / 19 |
| EU | 43,2% | 3,76 | 2,93 | 7 / 11 / 27 |
| TR | 50,9% | 4,00 | 3,37 | 19 / 13 / 27 |

Nessuno raggiunge l’80%. In TR il risultato condizionato è interessante nelle scelte sostituibili, ma non soddisfa il criterio per la decina. ET137B usava solo la distanza di probabilità entro due punti, senza fasce fisse né vincolo di volatilità. I diversi tassi di copertura sono quindi attesi. [Dettaglio sui dieci posti](profile.csv)

## 3 e 4 · Chi mettere ai primi due posti?

R e I contengono gli stessi ETF. I li ordina per ORIG. Per 3 si permutano i dieci nomi, per 4 si scambiano R e I in blocchi di sei mesi. Lo scarto 4 è la differenza osservata, il suo riferimento teorico è zero.

| Mercato | R primi due | Permutazioni | Scarto 3 | I primi due | Scarto 4 I−R | p grezza 3 / 4 |
|---|---:|---:|---:|---:|---:|---:|
| USA | 3,03 | 7,13 | −4,10 | 15,15 | +12,12 | 0,767 / 0,185 |
| EU | 2,94 | −0,20 | +3,15 | 7,35 | +4,41 | 0,350 / 0,332 |
| TR | 12,50 | 10,44 | +2,06 | 17,19 | +4,69 | 0,423 / 0,288 |

Tutte le p corrette dei confronti 3 e 4 valgono 1. Enumerando tutti i 64 scambi di blocco la coda del confronto 4 vale 0,156, 0,313 e 0,281. Anche pesando tutti i dieci posti I supera numericamente R di 2,96, 0,86 e 0,88. In TR nel 2022–23 lo scarto sui primi due era −10. Mantenere R e I come confronti.

## Riproducibilità e limiti

1.000 percorsi per confronto e mercato con lo stesso calendario, seme 137003. I mesi sono i primi piani con dieci esiti R validi. ETF P01 idonei, USA in USD, EU e TR in EUR. Etichette ET119, nessun reintegro sui mancanti. Le bande in summary.csv descrivono il caso simulato sul campione. Non sono intervalli di previsione. Per 4 leggere obs per I−R, delta sottrae la piccola media simulata. In metrics.csv top2 e weighted sono interpretabili solo per R, I e permutazioni P. U e H sono insiemi senza ordine.
 
In USA 33 mesi e in EU 31 hanno tutto l’universo valido, in TR zero. In TR assegnare tutti i mancanti al caso più favorevole al controllo lascia scarti +5,92 e +6,02. Nel controllo aggiuntivo successivo alle misure anche le code corrette restano 0,036 per entrambi. Limiti di catalogo e selezione storica invariati. [Controlli](review.csv) · [Misure](metrics.csv) · [Mesi](monthly.csv)

Replica dal percorso research/perseo_20261124/et con `bash et137/c/replica.sh`. Python 3.12.16, NumPy 2.3.5 e pandas 2.2.3, SciPy 1.17.0. Verifica delle 35 fonti ET137 e del blocco di origine, impronte di ogni estrazione, secondo calcolo delle traiettorie, attese analitiche sui mesi interamente validi, replica locale. Stesso autore e storico. Nessuna conferma indipendente.

[Registrazione](https://github.com/AM1975MA/Test/commit/161954e842ea209e16d7e2f88fcec2c88aa608e1) · [Estrazioni](https://github.com/AM1975MA/Test/commit/b8a6f0e93bc27dcc769e14eb89d10c5f91355d49) · [Misure](https://github.com/AM1975MA/Test/commit/1a7ffd1a99a822e77b991e648860d3ecc974f81e)

**Prossima verifica proposta.** Su mesi nuovi in TR misurare la probabilità di segno positivo tra gli estremi a rischio simile, distinguendo le posizioni sostituibili dalle altre e mantenendo fermi i controlli. Nessuna promozione operativa.