# L04P18 · Quanto costa aspettare la conferma di S?

**S resta il riferimento per la direzione.** Su TR A2, a due sedute il filtro riconosce soprattutto segnali che non partono. A cinque riconosce anche 22 degli 84 ritracciamenti, ma esclude 6 inversioni reali. L’attesa da sola ha dato un vantaggio medio di 164 punti base. Aggiungere il filtro lo riduce a 119. Nessuno dei cinque tempi soddisfa i criteri di adozione.

Perseo ETF · 24 dicembre 2026 · Chat «Ok procedi con il discriminatore causale a 0, 1, 2, 3 e 5 sedute» · [Piano registrato](https://github.com/AM1975MA/Test/blob/fa3a6bca9674254e058be3f1a98831b86924a4e1/research/perseo_20261124/et/l04p18/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/57e4c7fed14b21e7b5c36c6807d7b019ec845c5c).

## 1. S e i falsi cambi

Il [segnale settoriale S](https://github.com/AM1975MA/Test/blob/4686cbf39be72c79c8b90ea5514a8da9a4bbd6a0/research/perseo_20261124/et/l04s3/README.md) stima il verso dai differenziali di nove ETF settoriali rispetto al mercato, con esposizioni stimate sulle 120 sedute precedenti. L03 seleziona l’ampiezza attesa. Il campione principale richiede lo stesso ETF nel decile A2 a entrambi i rinnovi. Qui S ha il significato di P7 e [P15](https://github.com/AM1975MA/Test/blob/2d89f683970a79d2b19438091da5fdcc3d043c61/research/perseo_20261124/et/l04p15/README.md), distinto dalla somma di P14.

Il filtro si attiva quando S cambia verso dopo aver colto un movimento di almeno il 3% già concluso. Al momento del cambio nessuno conosce l’ampiezza del secondo movimento. Si valuta il rendimento dalla prima apertura alla ventesima chiusura. Una vera inversione raggiunge il 3% nel nuovo verso. Un falso allarme raggiunge il 3% nel verso precedente. Fra i falsi, il ritracciamento ha almeno una chiusura oltre la prima apertura nel nuovo verso, anche di pochissimo. Una mancata partenza non ne ha nessuna. Queste categorie servono a verificare gli esiti solo a fine finestra.

| Campione | Candidati | Inversioni | Ritracciamenti | Mai partiti | Sotto 3% | Incompleti |
|---|---:|---:|---:|---:|---:|---:|
| TR A2 | 349 | 95 | 84 | 30 | 112 | 28 |
| USA A2 | 11 | 4 | 1 | 4 | 2 | 0 |
| EU A2 | 32 | 15 | 5 | 3 | 9 | 0 |
| TR catalogo | 2.019 | 347 | 188 | 367 | 957 | 160 |
| USA catalogo | 123 | 35 | 7 | 15 | 66 | 0 |
| EU catalogo | 261 | 82 | 28 | 29 | 100 | 22 |

## 2. Che cosa distingue il filtro?

Si respinge il cambio sotto il 20% di probabilità di inversione condizionata a un esito estremo. A zero sedute il filtro ha già le informazioni precedenti al rinnovo. S immediato accetta invece tutti i cambi. I conteggi seguenti si riferiscono ai 321 eventi TR A2 osservabili.

| Sedute | Ritracciamenti evitati / 84 | Mai partiti evitati / 30 | Vere perse / 95 | Sotto soglia bloccati / 112 |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 1 | 2 |
| 1 | 0 | 0 | 1 | 2 |
| 2 | 2 | 18 | 2 | 5 |
| 3 | 6 | 9 | 6 | 5 |
| 5 | 22 | 23 | 6 | 37 |

**A due sedute, il 90% degli errori evitati non è mai partito.** Dei 66 ritracciamenti già apparsi entro la seconda chiusura, il filtro ne blocca zero. Alla quinta chiusura, fra i casi già partiti, blocca 16 dei 73 ritracciamenti e 4 delle 92 inversioni. Gli altri 6 ritracciamenti evitati e 2 inversioni perse non avevano ancora mostrato una chiusura favorevole. Il vantaggio nel respingere le mancate partenze è molto più marcato, 23/30 contro 22/84 sui ritracciamenti.

**Il saldo delle inversioni può ingannare.** Ricontando tutte le coppie consecutive anche quando il primo segno è stato modificato, S parte da 106 inversioni esatte, 255 cambi su verso reale stabile, dei quali 121 dannosi e 134 correttivi. Le 106 comprendono 11 esatte con il precedente ancora aperto al rinnovo. Il filtro non può usarle come candidati diretti. Le 146 esatte storiche di P15 includono anche il 2024.

| Regola | Cambi su verso stabile | Dannosi | Esatte | Perse | Aggiunte | Accuratezza bilanciata |
|---|---:|---:|---:|---:|---:|---:|
| S immediato | 255 | 121 | 106 | 0 | 0 | 60,36% |
| Filtro 0 | 256 | 121 | 105 | 1 | 0 | 60,26% |
| Filtro 1 | 256 | 121 | 105 | 1 | 0 | 60,26% |
| Filtro 2 | 241 | 107 | 113 | 2 | 9 | 61,07% |
| Filtro 3 | 241 | 106 | 108 | 6 | 8 | 60,67% |
| Filtro 5 | 218 | 85 | 115 | 6 | 15 | 62,53% |
| Progressivo | 217 | 83 | 112 | 11 | 17 | 62,42% |

Le sei perdite a cinque sedute riguardano il secondo segno. Due il 4 febbraio 2025, due il 2 aprile 2025, una il 3 febbraio e una il 5 maggio 2026. **Tutte e sei avrebbero ancora guadagnato nel verso indicato da S dalla sesta apertura.** Il registro privato consente di verificarle per ISIN. Le 15 aggiunte non le sostituiscono nel criterio di tutela.

## 3. Valore dell’attesa e contributo del filtro

Ogni evento parte con 10.000 unità. Con S positivo si attende in cassa prima di comprare. Con S negativo si resta investiti prima di vendere. Se il filtro blocca il cambio si mantiene lo stato iniziale. Esecuzione all’apertura successiva alla chiusura osservata, frazioni, 15 punti base per compravendita più 1 unità per ordine, liquidità a zero, nessuno stop o posizione corta. Valore alla chiusura 20 senza liquidazione forzata.

Si calcola prima la media fra eventi della stessa data, poi fra le 19 date TR A2 con esito disponibile su 22 rinnovi. **Un valore positivo nella colonna attesa indica un risparmio.** Si confronta S ritardato con S immediato. Il contributo del filtro confronta il veto con S comunque eseguito alla stessa apertura. La somma è il vantaggio netto in punti base. Sono decisioni alternative isolate, senza concatenazione di portafoglio.

| Sedute | Attesa | Filtro | Netto | Banda 95%¹ | Senza le 3 date migliori | Stress congiunto |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0,0 | −3,7 | −3,7 | −17 / 0 | −4,3 | −3,6 |
| 1 | +12,5 | −4,0 | +8,4 | −102 / +106 | −36,4 | +14,0 |
| 2 | +32,8 | +35,5 | +68,3 | −79 / +211 | −36,9 | +129,1 |
| 3 | +109,6 | +1,5 | +111,1 | −168 / +516 | −54,9 | +62,3 |
| 5 | +163,9 | −45,3 | +118,6 | −83 / +311 | +11,4 | +86,4 |

¹ Blocchi di tre mesi, correzione per i 15 confronti primari. Anche con sei mesi tutte le bande economiche includono zero. Gli arrotondamenti possono differire di un decimo. Lo stress porta i costi a 30 pb più 1 e rinvia entrambe le alternative di un’apertura.

**Il costo è asimmetrico.** A cinque sedute la sola attesa costa 136,4 pb sulle vere inversioni e fa risparmiare 403,4 pb sui falsi, a date equiponderate entro ciascun gruppo. Per singolo evento i valori sono rispettivamente 283,6 e 377,4 pb. Il netto complessivo è positivo in 11 date su 19, +133,6 pb nel 2025 e +97,9 nel 2026. La peggiore data è il 5 maggio 2025 con −436,2 pb. La migliore è il 5 maggio 2026 con +895,1 pb.

| Da dove arrivano i 118,6 pb a cinque sedute? | Attesa | Filtro | Netto |
|---|---:|---:|---:|
| Inversioni reali | −87,3 | −25,4 | −112,7 |
| Ritracciamenti | +108,6 | +19,5 | +128,1 |
| Mancate partenze | +54,6 | +40,0 | +94,6 |
| Sotto il 3% | +88,0 | −79,5 | +8,5 |

Qui ogni categoria contribuisce alla **stessa media complessiva**. I 37 veti sotto soglia pesano più di tutti i vantaggi del filtro sui falsi. Un movimento che finisce vicino al prezzo iniziale può avere un forte recupero dopo la quinta seduta. Il 2 aprile 2025 il solo filtro sottrae 1.461 pb alla media della data. Escludendo a posteriori quella data, il suo contributo medio passa da −45,3 a +33,3 pb. La stima è fragile. Il filtro a due sedute aggiunge +35,5 pb, di cui +39,4 dalle sole mancate partenze. Anche questa banda comprende zero.

Il progressivo accetta da 80%, respinge sotto 20% e negli altri casi prosegue fino al quinto giorno. Vi arrivano 256 proposte su 349. Netto +55,3 pb, contributo del veto −48,0 pb e 11 esatte perse. A cinque sedute la conferma semplice del prezzo produce +195,3 pb ma perde 23 esatte. La soglia del 50% ne perde 35. Nessuna rispetta il vincolo.

## 4. Riconoscere il passato o prevedere il tratto residuo?

Per il primo compito si valuta la probabilità di inversione tra i 209 estremi. Per il secondo si riaddestra un modello distinto sul verso dalla prossima apertura alla ventesima chiusura, includendo i movimenti piccoli. Il Brier misura l’errore quadratico delle probabilità, più basso è meglio. La frequenza storica viene stimata e smussata nel solo passato. Il controllo semplice è una regressione logistica con il solo movimento orientato e normalizzato per volatilità.

| Sedute | Intero | Frequenza | Sola dinamica | Residuo | Frequenza residua | Sola dinamica residua |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0,2952 | 0,2432 | 0,2436 | 0,2556 | 0,2456 | 0,2455 |
| 1 | 0,2984 | 0,2432 | 0,2418 | 0,2549 | 0,2459 | 0,2461 |
| 2 | 0,3005 | 0,2432 | 0,2398 | 0,2702 | 0,2446 | 0,2437 |
| 3 | 0,2924 | 0,2432 | 0,2260 | 0,2574 | 0,2441 | 0,2421 |
| 5 | 0,1981 | 0,2432 | 0,1757 | 0,3214 | 0,2520 | 0,2539 |

Solo a cinque sedute il modello supera la frequenza sull’intero movimento, con un vantaggio incerto e inferiore al controllo semplice. Escludendo le mancate partenze, Brier 0,2243 contro 0,2459 sui 179 casi di inversione o ritracciamento. Limitandosi ai 165 già partiti, 0,2243 contro 0,2465. Sono diagnosi condizionate a esiti estremi futuri, inutilizzabili per preselezionare gli ordini. La capacità di ordinare i casi nella stessa data può essere buona anche con probabilità mal calibrate. A tre sedute l’AUC media sui 179 casi è 0,851 fra le 11 date miste, ma il Brier è 0,3010.

**Il modello residuo TR non batte la frequenza in nessuno dei cinque tempi.** A cinque sedute l’errore aggiuntivo è +0,0694, con banda da +0,0131 a +0,1477 a tre mesi e da +0,0175 a +0,1228 a sei. In entrambi gli anni peggiora. Il vantaggio sulla finestra intera comprende quindi informazione sul movimento ormai trascorso.

Fra gli ETF che confermano S alla quinta chiusura, 61/139 proseguono dalla sesta apertura, contro 89/182 fra quelli che lo smentiscono. Abbinando data e verso su 11 rinnovi, il divario sui successi passa da +30,3 punti percentuali sull’intera finestra a +0,6 sul residuo. Resta un divario medio di ampiezza orientata di +2,27 punti sul residuo, positivo 8 volte su 11, banda da −0,48 a +5,97. Scende a +1,39 su 42 coppie di famiglie diverse con volatilità entro un rapporto di 1,25. Rispetto agli ETF con S invariato la differenza aggiuntiva è +3,00 punti su appena dieci date comuni. Questi controlli esplorativi non identificano la causa economica.

## 5. Trasferibilità

Differenza netta in punti base rispetto a S immediato per i cinque ritardi, sempre con soglia 20%. Le ultime due colonne riportano gli effetti diretti del filtro a cinque sedute.

| Campione | 0 | 1 | 2 | 3 | 5 | Falsi evitati | Vere perse |
|---|---:|---:|---:|---:|---:|---:|---:|
| TR A2 | −4 | +8 | +68 | +111 | +119 | 45 | 6 |
| USA A2 | 0 | −56 | −163 | −129 | +36 | 0 | 0 |
| EU A2 | +76 | +53 | +83 | +123 | +21 | 8 | 1 |
| TR catalogo | +11 | +18 | +59 | +94 | +62 | 406 | 27 |
| USA catalogo | 0 | +26 | +18 | +16 | +79 | 0 | 0 |
| EU catalogo | +1 | 0 | +1 | +13 | −21 | 46 | 7 |

USA A2 ha sei date con rendimento e cinque con estremi. Il filtro non blocca nessun cambio neppure sul catalogo USA. EU A2 ha undici date con rendimento e nove con estremi. A cinque sedute evita tutti gli otto falsi ma perde un’inversione. Il catalogo EU registra un costo netto. I Brier residui dei cataloghi a cinque sedute sono TR 0,2850 contro 0,2537 della frequenza, USA 0,2506 contro 0,2514 ed EU 0,3060 contro 0,2544.

Nei 90 panieri A2 TR sovrapposti, il saldo economico è positivo in 90 a due sedute e 89 a cinque. Solo 17 e 1 rispettivamente riducono falsi e danni senza perdere esatte e senza abbassare l’accuratezza bilanciata di due punti o più. A cinque sedute questo criterio parziale riesce in 0 panieri USA e 32 EU. Si riutilizzano le stesse previsioni e le stesse date. I panieri misurano sensibilità alla composizione.

## 6. Protocollo e verifica

- **Walk-forward annidato separato per area.** S e A2 ereditati dall’archivio P6. Il 2024 avvia il filtro. Da luglio 2024 si producono previsioni interne progressive. Da gennaio 2025 a ottobre 2026 si verificano 22 rinnovi esterni. Intere date restano insieme. Solo finestre a 20 sedute chiuse prima del rinnovo entrano in addestramento e validazione anche per il quinto giorno. L’esterno include solo date con casi per la metrica. Si tratta di storia già esplorata nelle prove precedenti.
- **Ingressi disponibili al momento della decisione.** Verso e margini di S, ampiezza precedente, volatilità, quota di rotazioni, ritorni e partecipazione a 5 e 20 sedute. Poi percorso, persistenza, accelerazione, recupero e arretramento. Infine mercato e fino a dieci vicini di famiglie diverse, correlazione almeno 0,5 e almeno 80 osservazioni comuni sulle 120 precedenti. Nessuna apertura di esecuzione entra nel modello. A zero il controllo usa le cinque sedute precedenti.
- **Selezione.** Logistica Ridge, standardizzazione sui dati di stima, taglio a quattro deviazioni, penalità 0,01, 0,1 o 1. Un voto per data. Scelta per ogni bersaglio e ritardo tramite Brier interno, preferenza per blocco semplice e penalità maggiore entro 0,001 dal minimo. Minimo osservato di date interne esterne al rispettivo addestramento, 6 TR, 3 USA e 4 EU. A cinque sedute su TR per l’inversione vincono 15 volte il percorso e 5 anche i vicini. Nessuna scelta del ritardo sul test.
- **Copertura e limiti.** Su TR A2 sette traiettorie sono già incomplete alla quinta seduta e comportano astensione. Dei 349 candidati, 28 non hanno un esito valido con scambi in tutte le sedute. Restano nei registri e sono esclusi dai confronti di valore. La disponibilità finale potrebbe essere selettiva. La simulazione non incorpora spread specifici, imposte o prezzi eseguibili reali. Lo stato iniziale di ogni evento è fissato dal verso precedente di S. L’accuratezza bilanciata del segnale pesa le famiglie entro data e non misura il ritorno realizzabile dopo l’attesa.
- **Incertezza.** 10.000 ricampionamenti circolari del calendario esterno in blocchi di tre e sei mesi, bande percentile con correzione Bonferroni entro area e campione per cinque ritardi e tre metriche. Per le componenti economiche, analisi aggiuntiva su dieci confronti. Le repliche senza casi sono escluse e conteggiate nelle bande principali. Poche date e selezione storica limitano l’inferenza.
- **Replica.** Dalla radice dello ZIP eseguire `bash p18/replay.sh`. Verificati hash, indice ETF/mese con ricostruzione indipendente, contabilità per quote, esatte perse e aggiunte, e invarianza degli ingressi oscurando tutti i prezzi futuri all’ultimo rinnovo utile di ogni area per ciascun ritardo. Replica completa con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0.

Nello ZIP, `main.csv` riepiloga le alternative principali. `wait` è il costo puro, opposto alla colonna attesa del rapporto. `benefit` è il contributo del filtro e `net = benefit − wait`. `signals.csv` riconta le coppie, `mechanism.csv` separa gli esiti, `quality.csv` misura gli errori. `private18` contiene le decisioni congelate, gli esiti e le inversioni perse. I dati individuali restano nell’archivio privato.

**Decisione.** Conservare S per L04. F7, ORIG e UNICA invariati. In una verifica futura, separare le mancate partenze dai ritracciamenti già visibili e stimare il valore residuo includendo i movimenti piccoli. La prova discriminante sarà il vantaggio rispetto a S eseguito alla stessa apertura con tutela di ogni inversione, su date nuove.
