# L04P17 · Perché il settimanale migliora su TR?

**Conta soprattutto quali sedute si usano per addestrare il modello.** Su Trade Republic, scegliendo le chiusure di fine settimana e mantenendo la penalità e le date di calibrazione del giornaliero, l’accuratezza bilanciata passa dal 47,05% al 57,66%. Il settimanale completo arriva al 58,50%. Campionare semplicemente ogni cinque sedute peggiora la previsione rispetto a una ogni due.

24 dicembre 2026 · Ricerca Perseo ETF · [Piano registrato](https://github.com/AM1975MA/Test/blob/309be8e88d13f15d147f43d81ca38d5a06876519/research/perseo_20261124/et/l04p17/PIANO.md) · Prova storica su dati già esplorati da L04P15M e L04P16.

## 1 · Che cosa cambia sulle stesse 147 settimane?

Previsione alla chiusura dell’ultima seduta della settimana. Il rendimento di mercato va dall’apertura della seduta successiva alla chiusura della seconda. Le probabilità si riferiscono al rialzo. La BA è la media delle percentuali di rialzi e ribassi riconosciuti. Il Brier misura l’errore quadratico medio delle probabilità, quindi è preferibile un valore basso.

| Catalogo | BA giornaliero | BA settimanale | Brier giornaliero | Brier settimanale | Guadagno Brier |
|---|---:|---:|---:|---:|---:|
| TR | 47,05% | **58,50%** | 0,25067 | 0,24133 | +0,00934 |
| USA | 50,00% | 47,39% | 0,24721 | 0,25242 | −0,00521 |
| EU | 48,77% | 54,55% | 0,24952 | 0,25311 | −0,00359 |

**Il risultato è locale.** Su EU la classificazione migliora alla soglia del 50%, ma le probabilità peggiorano. Negli USA peggiorano entrambe le misure. Su TR il guadagno Brier resta positivo in ogni anno, sull’indice senza gruppi candidati (+0,00787) e in 90/90 panieri. Sono favorevoli 0/90 negli USA e 0/90 in EU. Le 90 rose di ogni catalogo condividono date e previsioni. Non costituiscono 90 repliche indipendenti.

### Che cosa ha imparato il modello TR?

| Addestramento | Probabilità media di rialzo prima dei rialzi | Prima dei ribassi | AUC | Ribassi colti su 66 | Falsi allarmi su 81 |
|---|---:|---:|---:|---:|---:|
| Giornaliero | 52,54% | 53,01% | 0,403 | 1 | 6 |
| Solo campione settimanale¹ | 52,30% | 50,30% | 0,623 | 37 | 33 |
| Settimanale completo | 51,68% | 48,87% | 0,612 | 43 | 39 |

¹ Il modello usa le penalità scelte dal giornaliero e calibra sui medesimi giorni, con i propri residui.

Il giornaliero pronostica 140 rialzi su 147. Le sue probabilità sono concentrate intorno al 52,75%, con deviazione standard di 1,92 punti. Inoltre ordina in media gli esiti nella direzione sbagliata. Il settimanale separa meglio i casi, con dispersione di 7,51 punti. Rispetto al giornaliero cambia 87 decisioni, corregge 48 errori e ne introduce 39. Recupera **42 ribassi** al prezzo di **33 falsi allarmi aggiuntivi**. Sulle altre 572 sedute TR il suo Brier peggiora da 0,24944 a 0,25315.

## 2 · Quale fattore spiega il divario?

Le righe misurano il Brier iniziale meno quello finale. Il segno positivo favorisce il passaggio indicato. Per i tre confronti centrali si mantengono le stesse penalità mensili e le stesse date di calibrazione. Si fa la media degli errori di tutte le possibili partenze.

| Passaggio controllato | TR | USA | EU | Criterio completo |
|---|---:|---:|---:|---|
| Giornaliero → settimanale completo | +0,009338 | −0,005213 | −0,003592 | No |
| Due sedute consecutive ogni quattro → una ogni due | +0,000874 | +0,000048 | −0,000058 | No |
| Una ogni due → una ogni cinque | −0,000901 | −0,000246 | −0,000037 | Sì, peggiora |
| Una ogni cinque → ultima della settimana | +0,010518 | −0,000749 | +0,002703 | No |
| Solo penalità del settimanale sul giornaliero | −0,002554 | +0,000708 | −0,004214 | No |

**Sovrapposizione.** Due origini consecutive condividono una delle due sedute dell’esito. A densità pari al 50%, eliminare questa condivisione riduce di poco l’errore TR. Anche imponendo identica numerosità entro ogni rinnovo il guadagno è +0,000945. Rimangono comuni parte delle finestre storiche delle variabili e la dipendenza di mercato. Cambia anche la spaziatura temporale.

**Frequenza.** Una seduta ogni cinque aumenta l’errore rispetto a una ogni due. È l’unico confronto che supera il criterio stabilito, in direzione sfavorevole al diradamento. La scomposizione descrittiva lo spiega. Su TR la dispersione fra le probabilità delle diverse partenze sale da 0,000180 a 0,001143 in termini di varianza. Il Brier della probabilità media cambia poco, da 0,250266 a 0,250204. Il costo deriva quindi dalla sensibilità alla partenza. Con selezione della penalità e calibrazione proprie per ogni variante il segno si inverte (+0,000708), con intervallo a tre mesi che comprende zero. Il risultato vale a controlli fissi.

**Calendario.** Ogni cinque sedute e fine settimana divergono per festività e settimane corte. Con i controlli comuni il Brier TR scende da 0,251347 a 0,240829. Le quattro alternative da una a quattro sedute prima della chiusura danno rispettivamente 0,26273, 0,25023, 0,25431 e 0,24671. Una delle cinque partenze regolari arriva a 0,24118. La superiorità riguarda la media delle partenze.

### Controprova esplorativa a numerosità identica

Si addestra un modello per posizione usando esclusivamente le stesse settimane complete dal lunedì al venerdì già mature. Si valuta ogni modello sulle medesime 147 chiusure settimanali, comprese quelle delle settimane corte. Penalità giornaliera e date di calibrazione comuni.

| Brier per giorno di addestramento | Lunedì | Martedì | Mercoledì | Giovedì | Venerdì |
|---|---:|---:|---:|---:|---:|
| TR | 0,24905 | 0,25576 | 0,24909 | 0,26514 | **0,24271** |
| USA | 0,24569 | **0,24535** | 0,24751 | 0,24961 | 0,24940 |
| EU | 0,25111 | 0,25036 | 0,24938 | 0,25319 | **0,24750** |

Su TR il venerdì conserva il vantaggio anche a parità di settimane e osservazioni. La prova identifica una differenza fra campioni. Non determina se l’origine economica sia il fine settimana, la composizione del catalogo, il calendario degli scambi o una coincidenza dello storico.

## 3 · Quanto pesa la regolarizzazione?

Su TR il giornaliero sceglie λ=10 in 24 rinnovi e λ=1 negli altri 10. Il settimanale sceglie λ=0,1 in 18 rinnovi e λ=10 nei restanti 16. Copiare il percorso del settimanale sul giornaliero fa scendere la BA al 41,50%, con 1 ribasso riconosciuto e 15 falsi allarmi. Addestrare tutti i giorni e usare solo le chiusure settimanali per selezione e calibrazione dà BA 50,28% e Brier 0,25315.

| λ uguale per entrambi, calibrazione giornaliera | 0,01 | 0,1 | 1 | 10 |
|---|---:|---:|---:|---:|
| Guadagno TR del campione settimanale sul giornaliero | +0,01514 | +0,01708 | +0,01873 | +0,00845 |

**Attribuzione del guadagno Brier.** Si incrociano otto combinazioni di campione, percorso di λ e date di calibrazione. I contributi Shapley sono le variazioni medie nei sei possibili ordini di sostituzione. Questa scomposizione è alternativa ai confronti della sezione 2.

| Contributo | TR | USA | EU |
|---|---:|---:|---:|
| Campione di addestramento | +0,013312 | −0,003335 | +0,006864 |
| Percorso della penalità | −0,000827 | −0,000317 | −0,001510 |
| Date di calibrazione | −0,003146 | −0,001561 | −0,008946 |
| Totale prima degli arrotondamenti | **+0,009338** | **−0,005213** | **−0,003592** |

La penalità influenza quanto si muovono le previsioni. Su TR il guadagno resta con tutti e quattro i valori di λ. Su EU la calibrazione settimanale assorbe il vantaggio attribuito al campione. Questi contributi descrivono i modelli provati e dipendono da come si distribuiscono le interazioni.

## 4 · Quanto rimane del 71,41% iniziale?

La replica riproduce le probabilità originali. Nel vecchio protocollo il settimanale poteva utilizzare gli esiti maturati fino alla prima chiusura settimanale del mese. Anticipando il taglio alla prima seduta per tutti, la BA settimanale TR scende da 60,49% a 58,50%, mentre il Brier migliora di 0,000172. Le probabilità esattamente al 50% sono assegnate al rialzo.

| Partecipazione TR a 5 sedute | Date | BA giornaliera | BA settimanale originaria | BA settimanale allineata |
|---|---:|---:|---:|---:|
| Fino al 50% | 53 | 46,00% | 71,41% | **67,08%** |
| Oltre il 50% | 94 | 48,89% | 52,65% | 51,54% |

Nelle 53 settimane deboli il settimanale allineato coglie 11 ribassi su 17 e genera 11 falsi allarmi su 36 rialzi. Il giornaliero ne coglie 1 con 5 falsi allarmi. Il guadagno Brier è +0,01750, con banda al 99% da −0,00634 a +0,04266 a tre mesi. La stessa fascia dà BA settimanale 42,17% negli USA su 58 date e 59,29% in EU su 63. Il sottogruppo era già stato osservato e comprende pochi ribassi.

## 5 · Incertezza e decisione

| Guadagno Brier TR | Banda al 99% con blocchi di 3 mesi | Con blocchi di 6 mesi |
|---|---:|---:|
| Settimanale sul giornaliero | −0,00300 … +0,02171 | +0,00091 … +0,01895 |
| Rimozione della sovrapposizione | +0,00002 … +0,00190 | +0,00019 … +0,00178 |
| Passaggio da due a cinque sedute | −0,00213 … −0,00020 | −0,00201 … −0,00019 |
| Allineamento al calendario | +0,00181 … +0,01959 | +0,00347 … +0,01816 |
| Cambio della sola penalità sul giornaliero | −0,00679 … +0,00075 | −0,00698 … +0,00025 |

Il guadagno del settimanale sulla frequenza storica giornaliera TR è +0,00676. Entrambe le bande comprendono zero. Per i cinque confronti primari si richiedevano due bande TR fuori zero, segno stabile eliminando a turno ogni anno e concordanza con USA, EU e TR esclusi i gruppi candidati. La concordanza richiede il segno, non significatività separata nei controlli.

**Decisione.** Conservare il campionamento di fine settimana come ipotesi TR da verificare su date nuove, contro giornaliero, passo cinque e frequenza storica, tenendo fisse le regole e contando anche i falsi allarmi. Nessun filtro operativo. L04, S, F7, ORIG e UNICA invariati. Effetti sul conto, costi, CAGR e drawdown non misurati.

### Metodo e controlli

Dati aggregati L04P15M da EQ17, indice a pari peso per famiglia con almeno l’80% di copertura. Rendimento logaritmico a 1, 5, 10 e 20 sedute, volatilità a 20, partecipazione a 5 e 20. Ridge su errore quadratico medio con intercetta libera e standardizzazione del solo addestramento. Walk forward annidato espansivo dal 2020, previsioni interne dal 2022, selezione mensile sul MSE del rendimento e calibrazione con residui interni. A entrambi i livelli l’esito deve maturare strettamente prima della prima seduta del mese. 34 rinnovi esterni da gennaio 2024 a ottobre 2026. Prima chiusura valutata il 5 gennaio 2024, ultima il 23 ottobre 2026. Il 30 ottobre manca la seconda seduta futura.

Previsioni congelate prima dei punteggi. Bootstrap circolare appaiato di 10.000 repliche per lunghezza, su mesi delle previsioni già prodotte, senza riaddestramento. Le bande descrivono la variabilità temporale condizionata ai modelli. I 34 mesi e l’esplorazione precedente limitano la generalizzazione. Una seconda implementazione con minimi quadrati aumentati ha replicato tutte le 8.600 probabilità D e W, inclusi gli indici senza candidati, con scarto massimo zero. Dettagli tecnici in REPLICA.md nell’archivio.
