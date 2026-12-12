[Indice](README.md)

# Perseo · Dalla graduatoria alla scelta di due ETF

**Una rosa migliore può produrre una coppia peggiore.** Per capire dove un modello crea valore occorre misurare separatamente chi entra nella rosa, chi viene scelto e quanto rende l’ordine rispetto al mantenimento.

I valori in sequenza seguono l’ordine USA, Europa e Trade Republic (TR). Il CAGR misura la crescita annua composta al netto dei costi simulati e prima delle imposte. Le differenze di CAGR sono in punti percentuali.

## Quale conto confrontare

Dal 2 gennaio 2020 all’apertura del 2 novembre 2026 ci sono 82 cicli completi. Il conto nativo comprende pesi, stop, riserva e rientri. Nel conto 50/50 di M4–M6 ciascun ETF riceve metà del capitale. Il portafoglio del primo decile acquista invece il 10% degli strumenti in testa alla graduatoria.

| Confronto storico | CAGR USA | CAGR Europa | CAGR TR | Che cosa misura |
|---|---:|---:|---:|---|
| [U90 storico](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/confronto_storico_20261206/README.md) | 47,49% | 24,80% | 31,83% | Conto sui vecchi cataloghi |
| [U93](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u93/README.md) | 20,39% | 8,04% | 18,43% | Gestione di controllo con la selezione geografica U91 |
| [U107](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u107/README.md) con soglia | 11,87% | 2,60% | 6,65% | Primo decile equiponderato |
| [U109](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u109/README.md) | 44,53% | 19,85% | 25,57% | Conto nativo con regole scelte per mercato |
| [U109_50](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/frequenza_m4/CHECKPOINT_COMPLETATO.md) | 35,15% | 19,34% | 25,80% | Coppia 50/50 di controllo per M4–M6 |
| [F7](https://github.com/AM1975MA/Test/blob/460fd271ddede8930e1cfe09e22acfc2114bca19/PERSEO_F7_PROMOZIONE_20261211.md) | 44,53% | 19,85% | 28,29% | Riferimento retrospettivo successivo, quattro cambi su TR |

Per isolare un contributo si confrontano due varianti sullo stesso conto. [U91](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u91/README.md) ha ridotto il catalogo USA da 149 a 76 linee, quello europeo da 165 a 159 e portato TR da 1.846 a 1.848. Conta la geografia dei sottostanti. In Europa la riserva è passata a EXSA.DE.

[U94](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u94/README.md) attribuisce 30.511,62 euro del guadagno storico europeo di U90 agli strumenti poi esclusi, con costi contabilizzati a parte. La nuova coppia europea rende il 14,33% contro l’8,04% di U93. Dal 2024 il margine scende da 6,99 a 0,57 punti quando si azzerano in entrambi i conti le posizioni dirette nelle banche.

## Che cosa era già stato provato

| Ipotesi | Esito e limite |
|---|---|
| Trasferire esposizioni e scegliere il giorno di ingresso | [U20](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u20/RAPPORTO_PERSEO_U20.md) migliora Europa e TR trasferendo esposizioni USA. La procedura annuale di adozione non conferma il vantaggio. In [U28](https://github.com/AM1975MA/Test/blob/c2ef237dbbfe51399111bc0e0aa618ff046e864d/research/perseo_20261124/u28_timing/RAPPORTO_PERSEO_U28_TIMING.md) la regressione ridge per scegliere l’apertura perde contro U27 in tutti i panieri. Entrambi i test terminano il 1º luglio 2026. |
| Ordinare i primi dieci e scegliere la coppia | Il confronto a coppie di [U48](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u48/RAPPORTO_PERSEO_U48.md) migliora di poco l’errore delle probabilità, misurato dal punteggio di Brier. Nessun vantaggio economico comune. In [U52](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u52/RAPPORTO_PERSEO_U52.md) il risultato sulla prima posizione dipende dalla data iniziale. |
| Cercare periodi simili e scegliere prima il gruppo | In [U71](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u71/RAPPORTO_PERSEO_U71.md) su TR si contano 42 successi nel miglior quartile contro 31 nel 2024–26, ma 11 contro 22 nel 2022–23. Su 82 cicli entrambi arrivano a 74 su 164. [U73](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u73/confronto_completo/README.md) perde su rendimento e drawdown contro U44 nei tre mercati. |
| Arricchire o stabilizzare i punteggi | In [U78](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u78/README.md) le 42 variabili di ETF Trader aggiungono 0,43 punti negli USA e peggiorano Europa e TR. In [U81](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u81/README.md) prevedere un vantaggio relativo nullo dà meno errore assoluto di Kalman in tutti e quattro i confronti. |
| Uscire e rientrare più spesso | Fra le 45 varianti U84 riesaminate in [U85](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u85/README.md) nessuna migliora il CAGR intero USA o europeo. In [U86](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u86/README.md) la foresta ExtraTrees riduce il CAGR nei tre conti. La [protezione settimanale](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u87_settimanale_ml/README.md) manca i tre peggiori drawdown. |
| Modificare i pesi a titoli fissi | Fino al 13 novembre 2026, sui vecchi cataloghi, [U90](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u90/RAPPORTO.md) assegna due terzi al titolo più forte e un terzo all’altro. Differenze rispetto a U75 di +2,40, −0,67 e +3,38 punti. Gli intervalli mensili includono zero. |
| Prevedere la traiettoria o il rimbalzo | [U99](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u99/README.md) migliora la stima della volatilità futura nei tre panieri. Il vantaggio sulla traiettoria delle chiusure rimane incerto. In [U102](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u102/README.md) stimare la probabilità di una ripresa duratura cambia appena l’ordinamento. |

## Quanti vincitori arrivano davvero in portafoglio

Negli USA [U103](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u103/README.md) porta la quota di futuri vincitori intercettati nel primo decile equiponderato dal 14,63% al 23,63%, mentre il CAGR scende dal 10,74% all’8,17%. [U104](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u104/README.md) ricostruisce le 656 scelte per modello. Quelle finite nel miglior decile passano da 96 a 155 e quelle nel peggiore da 84 a 151. La quota di acquisti fra gli ETF a maggiore volatilità residua sale dal 41,9% all’87,5%. Il segnale identifica anche il rischio di movimenti estremi.

La correzione basata sulla tenuta del rimbalzo modifica appena 13 acquisti su 656 negli USA. [U106](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u106/README.md) studia quindi la distanza dalla soglia di ingresso. U107 introduce un obiettivo di crescita netta e una soglia legata alle commissioni. Migliora il decile USA, che resta sotto il conto nativo.

La [diagnosi della coppia](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/diagnosi_coppia_20261206/README.md) localizza le occasioni mancate. In 95 delle 118 rotazioni senza un vincitore, nessuno dei due gruppi scelti conteneva un ETF del miglior decile. Riordinare soltanto quei due gruppi non avrebbe recuperato quelle occasioni. È una diagnosi a posteriori.

## Quanto vale sostituire il titolare

La [rosa di tre sfidanti](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/previsione_sfida/README.md) intercetta almeno un ETF del decile migliore in 29/56, 28/54 e 46/70 piani contro 17/56, 14/54 e 28/70 della rosa multiscala. In una [prova settoriale distinta](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/selezione_perdite/README.md) il titolare da vendere finisce nel primo decile 29 volte su 125, il sostituto appena 13.

La [diagnosi economica](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/switch_economico/README.md) stima il valore di sostituire una posizione da un terzo del conto fino alla rotazione successiva. La frequenza di pareggio dipende dalle dimensioni medie dei guadagni e delle perdite osservate.

| Misura sulla lista esaminata | USA | Europa | TR |
|---|---:|---:|---:|
| Cambi con vantaggio netto | 34/79 (43,0%) | 31/76 (40,8%) | 20/57 (35,1%) |
| Frequenza di pareggio stimata | 52,2% | 58,7% | 65,7% |

In Europa, cogliendo tutti i cambi favorevoli e nessuno sfavorevole, questa lista offre 5,79 punti di rendimento logaritmico annuo. A U109 ne servirebbero 8,13 per arrivare al 30% di CAGR. Il calcolo statico esclude stop e operazioni intramensili. Il limite vale per questa lista e questa quota.

La [regressione sul vantaggio netto](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/valore_marginale/README.md) dispone di 97 proposte con previsione ed esito. Il CAGR varia rispetto a U109 di −4,23, +0,27 e −2,78 punti. La semplice media storica guadagna meno di un punto ovunque con appena otto cambi in tre mesi. Tutti i 24 intervalli simultanei comprendono zero.

## Segnali di direzione e rischio

- La [prova sulla trasformata veloce di Fourier (FFT)](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/spettro_momenti/PROTOCOLLO.md) stima con il metodo di Welch la quota di potenza nei periodi da 8 a 32 sedute sulle ultime 128 osservazioni. Testa anche asimmetria e curtosi. Tutti i [72 intervalli previsionali](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/spettro_momenti/risultati/intervalli_72.csv) e i [sei intervalli economici](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/spettro_momenti/risultati/intervalli_conto_momenti.csv) includono zero.
- Su TR il [COMBINATO](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/condizioni_combinato/README.md) rende il 29,26%. Ricalcolando gli ordini senza tre cambi già indicati da DIREZIONE si scende al 24,76%, sotto il 25,57% di U109.
- [AFFINI](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/direzione_affini/PROTOCOLLO.md) usa i movimenti degli ETF correlati per stimare il segno condizionato a un esito estremo. Nel [conto nativo M2](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/memoria_adattiva/CHECKPOINT_COMPLETATO.md) raggiunge 48,85%, 18,48% e 27,81%. L’Europa peggiora. Nella verifica della [partecipazione degli affini](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/partecipazione_affini/CHECKPOINT_20261208.md) tutti i 15 intervalli nominali comprendono zero e la fase economica non è stata eseguita.

## Memoria, regressione e scelta della coppia

| Prova | Risultato che serve alla prossima verifica |
|---|---|
| [M1](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/rischio_momentum/CHECKPOINT_COMPLETATO.md) · Nove finestre | Nella fascia ad alto rischio, 63 sedute danno l’errore quadratico medio più basso tra le nove finestre. Prevedere zero resta migliore nei tre mercati. Tutti i 114 intervalli simultanei comprendono zero. |
| [M2](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/memoria_adattiva/CHECKPOINT_COMPLETATO.md) · Memoria adattiva | Trenta combinazioni di finestra e memoria. Accorciare la storia modifica anche la forza effettiva della regolarizzazione. Tutti i 207 intervalli economici comprendono zero. |
| [M3](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/shrinkage_spread_m3/CHECKPOINT_COMPLETATO.md) · Regressione sul differenziale | Nel conto nativo NET_MEDIA rende 45,01%, 20,68% e 25,97% con 17 cambi. Solo 31 previsioni calibrate hanno un esito maturo. Con un’apertura di ritardo gli USA scendono al 44,885% contro il 45,011% del controllo. Sette varianti TR secondarie prive di curve archiviate sono escluse dagli intervalli. |
| [M4](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/frequenza_m4/CHECKPOINT_COMPLETATO.md) · Frequenza e orizzonte | Su circa 1,3 milioni di righe ETF-data, 96 configurazioni per obiettivo. Nessuna supera U109_50 in alcun mercato. I piani comuni attivi sono appena 48, 44 e 65. |
| [M5](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/listwise_m5/CHECKPOINT_COMPLETATO.md) · Ordinamento dell’intera lista e utilità | La variante giornaliera LIST rende 13,89%, 2,13% e 7,06%. L’utilità media su molte coppie assegna probabilità molto basse alla coppia poi comprata. Nessuno dei 180 intervalli economici è favorevole. |

### M6 · L’errore sulle coppie selezionate

[M6](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/sintesi_opportunita_m6/CHECKPOINT_COMPLETATO.md) confronta rose diverse e stima separatamente il rendimento relativo e il rischio. La variante UNION_RETURN sceglie la coppia dal margine previsto più alto. Il margine misura il vantaggio lordo per ciclo rispetto alla coppia di controllo.

| Misura | USA | Europa | TR |
|---|---:|---:|---:|
| Piani attivi comuni | 40 | 28 | 38 |
| Margine medio previsto | +3,496% | +2,172% | +3,385% |
| Margine medio realizzato | −1,238% | −0,908% | −0,016% |
| CAGR del conto 50/50 UNION_RETURN | 25,49% | 14,69% | 29,24% |
| CAGR del controllo U109_50 | 35,15% | 19,34% | 25,80% |

Su TR sono maturati 36 esiti su 38 previsioni. Il divario suggerisce ottimismo dopo la selezione. Il CAGR comprende anche i periodi in cui il conto segue U109. Per UNION_RETURN il peggior drawdown risale al marzo 2020, prima dell’attivazione del modello. M6.1 è successivo alla lettura di M6. Tutti i 279 intervalli economici delle due prove comprendono zero.

## Come leggere una nuova proposta

Prima di ripetere una prova, indicare quale ordine cambierebbe e quale costo dovrebbe recuperare. Confrontare cambio e mantenimento dallo stesso stato del conto, seguendo gli effetti degli stop anche oltre il piano successivo. Riportare l’errore sui candidati scelti, il numero di ordini diversi e la quota di vantaggio attribuibile ai singoli episodi.

I [controlli U109](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u109/risultati/robustezza.csv) usano 15 e 30 punti base per lato più un’unità per ordine e una prova separata con un’apertura di ritardo. Le [stime di incertezza](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u109/risultati/incertezza.csv) riguardano confronti sullo stesso storico esplorato più volte. Per una verifica prospettica, registrare previsioni e ordini simulati prima di conoscere gli esiti.
