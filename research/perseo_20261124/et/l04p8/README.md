# L04P8 · La matrice anticipa gli estremi con il segno giusto?

**Sul catalogo TR la rete basata sulle correlazioni riconosce con il segno giusto il 36,6% degli estremi.** Riconosce il 49,3% dei rialzi estremi e il 7,3% dei ribassi estremi. L'addestramento migliora la stima delle probabilità rispetto ai pesi iniziali. L'affidabilità richiesta per entrambi i segni manca in tutte le aree.

[Protocollo](https://github.com/AM1975MA/Test/blob/e9e8b493907455c7929e94ffc189a28ba041d177/research/perseo_20261124/et/l04p8/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/15135b23a5b9dd671f6f229fb7bc0fed5804327f) · [Estensione esplorativa](https://github.com/AM1975MA/Test/blob/893536b65300eed0f825cb06c8b7d0efdaececa5/research/perseo_20261124/et/l04p8/DURATA.md)

## 1. Che cosa distingue la rete?

Ogni mese la rete assegna a ciascun ETF tre probabilità. Un rendimento dall'apertura alla ventesima chiusura pari o inferiore a −3% è un ribasso estremo. Da +3% in su è un rialzo estremo. Tutto ciò che sta in mezzo è centrale. Previsioni emesse anche senza un estremo precedente. I rendimenti intermedi restano nel test. Il segnale S non entra nella previsione.

| Catalogo | Casi valutabili | BA3 | Ribassi colti | Rialzi colti | Estremi colti col segno |
|---|---:|---:|---:|---:|---:|
| TR | 37.456 / 47.450 | 38,42% | 7,34% | 49,29% | 36,58% |
| USA | 2.584 / 2.584 | 32,46% | 15,86% | 37,02% | 29,99% |
| EU | 4.660 / 5.054 | 33,38% | 8,63% | 44,39% | 34,10% |

BA3 è la media delle tre percentuali di riconoscimento per classe. Riferimento casuale 33,33%. Ogni data pesa uno, con peso uguale tra ETF della data. Il richiamo misura quanti eventi veri vengono colti. La precisione misura quante previsioni emesse sono corrette.

| Previsione della rete G | TR | USA | EU |
|---|---:|---:|---:|
| Precisione ribassi | 13,11% | 11,31% | 5,16% |
| Frequenza effettiva dei ribassi | 10,69% | 15,13% | 9,88% |
| Precisione rialzi | 31,21% | 31,80% | 29,15% |
| Frequenza effettiva dei rialzi | 24,60% | 30,42% | 24,47% |
| Brier della rete | 0,5153 | 0,6370 | 0,5582 |
| Brier delle frequenze storiche | 0,5277 | 0,6084 | 0,5340 |

Su TR, il 36,58% degli estremi riceve il segno giusto, il 14,59% quello opposto e il 48,84% finisce nella fascia centrale. Le quote sono arrotondate separatamente. Fra gli estremi che la rete segnala effettivamente come estremi, il 71,49% riceve il segno giusto. Questo dato esclude i mancati riconoscimenti e i falsi allarmi nella fascia centrale. Solo il **28,79% di tutti gli allarmi** è un estremo del segno previsto.

### Matrice di confusione TR

Le righe indicano la realtà e le colonne la previsione. Sono conteggi grezzi. Le percentuali precedenti pesano le date allo stesso modo e possono quindi differire dai rapporti fra i totali.

| Evento reale | Previsto − | Previsto centrale | Previsto + | Totale |
|---|---:|---:|---:|---:|
| Ribasso estremo | 290 | 2.095 | 1.418 | 3.803 |
| Centrale | 1.382 | 13.834 | 9.283 | 24.499 |
| Rialzo estremo | 521 | 3.912 | 4.721 | 9.154 |

Per 1.418 dei 3.803 ribassi estremi TR la rete ha previsto un rialzo estremo. La difficoltà nel segno negativo resta anche estendendo l'addestramento.

## 2. Che cosa aggiungono le correlazioni?

| Modello e ingressi | TR BA3 | USA BA3 | EU BA3 |
|---|---:|---:|---:|
| G · relazioni a 0, 1 e 5 sedute | 38,42% | 32,46% | 33,38% |
| G0 · sole relazioni contemporanee | 40,49% | 32,51% | 32,71% |
| R · coefficienti diretti verso 64 ETF | 37,90% | 39,19% | 38,36% |
| LogG · logistica multinomiale su G | 37,86% | 31,26% | 34,61% |
| D · rendimenti e volatilità propri | 42,17% | 43,79% | 41,37% |
| GD · G, D e movimenti dei vicini | 46,90% | 41,70% | 38,51% |

**GD è interessante su TR, con limiti precisi.** Aggiungere le relazioni e i movimenti dei vicini a D aumenta la BA3 di 4,73 punti. La banda a sei mesi va da −3,07 a +14,17 punti. Il Brier resta quasi identico (0,4718 contro 0,4716). Il vantaggio di BA3 si inverte in USA ed EU. Il confronto include sia la matrice sia la propagazione dei rendimenti, perciò non isola i due contributi.

R riceve coefficienti individuali mantenendo l'identità delle colonne. Sul catalogo TR coglie il 23,39% dei ribassi e il 43,38% dei rialzi, con Brier 0,5429, peggiore delle frequenze. Una correlazione resta identica se tutti i rendimenti cambiano contemporaneamente segno. Questa simmetria limita l'informazione direzionale disponibile, pur consentendo associazioni fra particolari assetti della matrice ed esiti futuri.

### Distinguere l'ampiezza dal segno

L'AUC entro il mese confronta due ETF della stessa data. Il riferimento casuale è 0,50. Per l'evento si confrontano un estremo e un caso centrale con la probabilità complessiva di estremo. Per il segno si confrontano un estremo positivo e uno negativo con la probabilità condizionata di rialzo. Si mediano solo i mesi contenenti entrambe le classi interessate.

| Area | Evento G | Segno G | Evento D | Segno D |
|---|---:|---:|---:|---:|
| TR | 0,623 | 0,569 | 0,766 | 0,486 |
| USA | 0,568 | 0,527 | 0,754 | 0,541 |
| EU | 0,564 | 0,486 | 0,734 | 0,488 |

D ordina meglio il rischio di un movimento ampio in tutte le aree. Il segno resta la parte più incerta. Su TR G ordina il segno meglio di D entro il mese, ma non mantiene il vantaggio su tutti i mercati. L'AUC non è una percentuale di segnali indovinati.

## 3. La rete apprende durante le epoch?

La rete G ha 36 ingressi, 8 neuroni tanh e 3 uscite softmax, per 323 parametri. Adam aggiorna i pesi su gruppi di massimo sei date complete. Ogni epoch attraversa tutte le osservazioni ammesse. Si mediano le probabilità di due inizializzazioni, 147 e 347. Penalità L2 di 0,001 sui pesi. Learning rate 0,003, poi 0,0015 dopo 16 epoch e 0,00075 dopo 32. La scelta interna minimizza la log loss, con preferenza per la prima durata entro 0,001 dal minimo. La durata zero conserva i pesi iniziali.

| Epoch fisse TR | Log loss training | Validazione | Brier esterno | Richiamo ribassi | Richiamo rialzi |
|---:|---:|---:|---:|---:|---:|
| 0 | 1,122 | 1,130 | 0,6851 | 82,8% | 35,1% |
| 1 | 1,096 | 1,111 | 0,6675 | 83,7% | 37,0% |
| 8 | 0,980 | 1,015 | 0,5791 | 68,9% | 55,5% |
| 16 | 0,901 | 0,944 | 0,5334 | 18,7% | 50,2% |
| 32 | 0,871 | 0,903 | 0,5203 | 8,6% | 49,1% |
| 64 | 0,856 | 0,883 | 0,5153 | 7,3% | 49,3% |
| 128 | 0,839 | 0,870 | 0,5113 | 6,9% | 50,6% |
| 256 | 0,820 | 0,881 | 0,5097 | 6,9% | 52,1% |

A zero e una epoch il modello TR assegna ogni caso a una delle due classi estreme, con richiamo della fascia centrale nullo. L'ottimizzazione della log loss migliora le probabilità medie e riduce drasticamente gli allarmi negativi. La BA3 a pesi iniziali è 39,30% contro 38,42% a 64 epoch. I due obiettivi divergono.

**Test originario.** TR seleziona 64 epoch su 34 date, in media 425 aggiornamenti per rete. USA ne seleziona 32 in 22 rinnovi e EU in 25. **Estensione esplorativa.** Poiché TR raggiungeva il limite, il secondo controllo estende la griglia fino a 256 epoch. Sceglie 128 in 33 mesi TR e 96 in uno. BA3 39,47%, Brier 0,5114, richiamo negativo 6,93% e positivo 50,70%. USA ed EU conservano le scelte precedenti. Nessuna durata è stata scelta dai risultati esterni.

## 4. Quanto regge il risultato?

Su TR superano i controlli simultanei due criteri su sei, BA3 sopra il riferimento casuale e precisione positiva sopra la prevalenza. A sei mesi la banda per la BA3 è 34,63–41,44%. Il miglioramento Brier rispetto alle frequenze è 0,0123, con banda da −0,0159 a +0,0386. Omettendo il 2024 il vantaggio si inverte. BA3 per anno 41,32%, 37,71% e 34,93% fino a ottobre 2026.

- Su A2 la BA3 di G è 35,42% TR, 34,99% USA e 33,90% EU. Il Brier di G su A2 TR è 0,8104 contro 0,7607 delle frequenze. Il campione A2 è più ricco di estremi rispetto al catalogo di addestramento.
- Nei 90 panieri sovrapposti per area, a previsioni fisse, G supera i sei criteri puntuali in 0 su 90 in ciascun mercato, sia sul catalogo campionato sia su A2. Su TR il solo Brier batte le frequenze in 90 su 90 sul catalogo e in 0 su 90 su A2. I panieri condividono date e titoli.
- I casi TR senza esito valido sono 9.994. Le conclusioni riguardano il sottoinsieme valutabile. Lo storico rivisto e le 34 origini mensili limitano la generalizzazione. Nessun aggiornamento operativo a S, F7 o UNICA.

**Prossima domanda.** Separare la probabilità dell'estremo dalla sua direzione e scegliere in validazione interna un criterio che tuteli il richiamo dei ribassi, monitorando anche la precisione. Confrontare con D e con la rete diretta R su date nuove, senza tarare le soglie sui mesi già letti.

## Metodo e replica

Walk-forward annidato, 55 rinnovi P01 per area da aprile 2022, primi 21 di avvio e 34 esterni da gennaio 2024 a ottobre 2026. A ogni apertura si usano prezzi fino alla chiusura precedente. Training e selezione progressivi includono solo esiti già chiusi. Standardizzazione e limiti a ±5 stimati sul passato. Il target richiede prezzi validi e 20 sedute a volume positivo. I pesi danno a ciascuna data uguale massa. La classificazione sceglie la maggiore probabilità divisa per la frequenza storica della classe, smussata aggiungendo un conteggio a ciascuna classe. Le probabilità originali alimentano Brier multiclasse, somma dei tre errori quadratici, e log loss. Con il semplice massimo delle probabilità la BA3 TR di G scende a 34,27%.

Per ogni data e area si costruiscono le matrici Pearson dei rendimenti logaritmici giornalieri. La riga è l'ETF da prevedere, la colonna è il possibile anticipatore. Finestra di 120 sedute, almeno 80 osservazioni comuni, ritardi 0, 1 e 5, diagonale esclusa. Le correlazioni mancanti valgono zero nei canali diretti. G aggrega ogni riga con media, modulo, secondo momento, estremi con zero incluso, cinque quote sopra soglia e due misure di connettività propagate dai vicini. Usa tutta la matrice tramite queste 12 misure per ritardo. R usa direttamente 192 coefficienti verso 64 colonne scelte a intervalli regolari sugli ID iniziali. D usa rendimenti normalizzati e volatilità a 5, 20, 60 e 120 sedute. GD aggiunge le medie dei rendimenti normalizzati dei vicini pesate per correlazione con divisore pari alla somma dei moduli. Le reti condividono la stessa architettura nascosta. LogG è una logistica multinomiale con penalità 0,1. Nessuna stima del rendimento numerico.

Bootstrap circolare appaiato sulle date congelate, 10.000 repliche, blocchi 3 e 6 mesi, correzione Bonferroni al 95% sui sei criteri di G per area, campione e blocco. Verifica anche omettendo ciascun anno. Controlli ulteriori esplorativi. I 15 percorsi principali sono stati ricostruiti con impronte identiche. Il prolungamento riproduce G fino a 64 epoch. Ricalcolo separato di 60 combinazioni con scikit-learn. Le previsioni non costituiscono una conferma su dati nuovi.

Nell'archivio privato da radice eseguire `bash p8/replica.sh` per ricontare oppure `bash p8/replica.sh fit` per ristimare. I file delle impronte consentono di verificare le serie di ingresso e le uscite. Ambiente CPU Linux, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, PyTorch 2.16.0+cpu, scikit-learn 1.8.0. Fonte e impronta del pacchetto di partenza nel protocollo.