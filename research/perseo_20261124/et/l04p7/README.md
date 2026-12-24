# L04P7 · Quando conviene bloccare un cambio di segno?

**Conservare S.** Su TR nessuno dei cinque modelli riduce i falsi cambi senza sacrificare almeno un’inversione già riconosciuta. La rete ottiene il Brier medio più basso tra i cinque sul catalogo, ma non interviene mai. XGBoost evita quattro falsi cambi al prezzo di otto inversioni perse e quattro nuove. Negli USA e in EU nessuno dei cinque cambia il segnale A2.

Perseo ETF · 24 dicembre 2026 · Chat «Matematica predittiva causale». Studio storico del solo L04. [Piano registrato](https://github.com/AM1975MA/Test/blob/e45f683f22c02a35630a1b21aff42b2d8bec72e6/research/perseo_20261124/et/l04p7/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/de94e6145a9d614efa2fa0baedab3f376be2b7e4).

[Replica successiva su 0–24 epoch](https://github.com/AM1975MA/Test/blob/e0ed394e3c3a65a532f17dcda0ced00e0ce7ca26/research/perseo_20261124/et/l04p7/EPOCHS.md). A parità di rete e tasso, includendo i pesi iniziali lo stop interno sceglie zero epoch in tutti i rinnovi TR.

## 1. La rete sta imparando?

Su TR la selezione interna ha scelto sempre **una convoluzione causale da 8 filtri, 157 parametri, uscita logistica senza Dense nascosta, un’epoca e learning rate 0,003**. Sui 34 rinnovi la perdita media di addestramento scende da 0,25567 alla prima epoca a 0,23306 alla ventiquattresima. Nello stesso intervallo l’errore interno di validazione sale da 0,24061 a 0,25265. Il Brier misura l’errore quadratico delle probabilità e valori minori sono migliori.

| Area | Scelte nei 34 rinnovi | A 1 epoca | LR 0,003 / 0,01 | Validazione scelta → epoca 24 |
|---|---|---:|---:|---:|
| TR | 8 filtri × 34 | 34 | 34 / 0 | 0,24061 → 0,25265 |
| USA | Dense 8 × 18, 4 filtri × 16 | 22 | 21 / 13 | 0,24201 → 0,26020 |
| EU | 8 filtri × 19, 8→4 + Dense × 9, Dense 8 × 6 | 34 | 34 / 0 | 0,24172 → 0,25801 |

Negli USA il tasso più alto è stato scelto 13 volte, sempre con quattro filtri. In 12 rinnovi sono servite da due a quattro epoche. Su tutte le 102 scelte proseguire fino alla ventiquattresima riduceva il Brier di addestramento e peggiorava la validazione interna. Sono finestre sovrapposte, non 102 esperimenti indipendenti. Il tasso è selezionato a ogni rinnovo e resta costante nella singola curva. Le epoche dopo lo stop servono solo alla diagnosi.

### Il controllo decisivo è l’epoca zero

Dopo la prova principale ho mantenuto architettura, dati e inizializzazioni selezionati e confrontato le probabilità esterne prima e dopo l’aggiornamento dei pesi. Ho poi ripetuto il confronto con altre 12 coppie di inizializzazioni, senza cambiare la selezione. È un controllo esplorativo.

| Area | Prima del fit | Epoca scelta | Epoca 24 | Frequenza | Nuove coppie migliori della frequenza |
|---|---:|---:|---:|---:|---:|
| TR | 0,23897 | 0,23870 | 0,23584 | 0,24585 | 2/12 |
| USA | 0,24225 | 0,24077 | 0,23893 | 0,25230 | 7/12 |
| EU | 0,24811 | 0,24820 | 0,25090 | 0,24852 | 4/12 |

Su TR il primo passo migliora il Brier di appena 0,00027. Circa il 96% dello scarto dalla frequenza era già presente con pesi iniziali. Con gli altri semi migliorano tutte e 12 le coppie rispetto a se stesse, ma in media passano solo da 0,25105 a 0,25044. La rete aggiorna i pesi, mentre l’utilità trasferibile resta incerta. Scegliere ora 24 epoche sulla base del risultato esterno introdurrebbe una selezione retrospettiva. Nei casi A2 in cui si poteva intervenire, su TR, 24 epoche peggiorano il risultato da 0,26182 a 0,26469.

### Quali ingressi e quanti strati

Ogni ETF è rappresentato da quattro settimane consecutive di cinque sedute. Ogni settimana contiene rendimento proprio e settoriale normalizzati, residuo rispetto al settore, ampiezza del mercato, differenza tra gruppo e resto del mercato, dispersione relativa, concordanza dei segni e quota di sedute scambiate. Si aggiungono segno e modulo dell’ultimo movimento concluso, correlazione settoriale e logaritmo della volatilità. I primi cinque canali sono orientati contro il segno precedente. Nessun identificativo del titolo.

L’ancora è la più correlata fra nove serie di settore, escludendo il titolo stesso, con almeno 80 osservazioni comuni nelle 120 sedute precedenti le quattro settimane. Se manca, i contributi settoriali sono neutralizzati. L’ampiezza esclude il titolo. Il differenziale richiede almeno due vicini e dieci esterni. Normalizzazione pesata sul solo passato, valori standardizzati limitati a ±4.

| Controllo neurale | Parametri | TR | USA | EU |
|---|---:|---:|---:|---:|
| 4 filtri | 81 | 0,24308 | 0,23762 | 0,25101 |
| 4 filtri, solo titolo | 40 | 0,24805 | 0,25018 | 0,25482 |
| 4 filtri, media dei passi standardizzati | 81 | 0,24082 | 0,23786 | 0,24247 |
| 8 filtri | 157 | 0,23870 | 0,23813 | 0,24155 |
| 8 → 4 filtri | 217 | 0,24915 | 0,25033 | 0,24877 |
| 8 → 4 filtri + Dense 4 | 261 | 0,25371 | 0,25322 | 0,25061 |
| Dense 8 su 36 ingressi | 305 | 0,25020 | 0,25285 | 0,25185 |

A quattro filtri, togliere il contesto collettivo peggiora tutte le aree. Mediare i passi migliora TR ed EU e cambia poco negli USA. Il contributo dell’ordine temporale resta da dimostrare. Aggiungere una Dense da quattro dopo la seconda convoluzione aumenta i parametri e peggiora tutte e tre le aree. Se si ripete la prova, conviene conservare una rete piccola e il controllo con media temporale.

## 2. Probabilità di inversione

Il confronto principale riguarda le coppie con precedente estremo già chiuso e nuovo estremo osservabile a scadenza. La previsione parte prima di conoscere il secondo movimento. Ogni data utile pesa uno. La frequenza è la media storica per data con un conteggio aggiuntivo per classe. La colonna finale isola le sole occasioni A2 TR in cui S aveva ragione e ora proponeva di cambiare verso.

| Modello | TR | USA | EU | TR · veto A2 |
|---|---:|---:|---:|---:|
| Frequenza | 0,24585 | 0,25230 | 0,24852 | **0,24684** |
| Rete selezionata | **0,23870** | **0,24077** | **0,24820** | 0,26182 |
| Ridge logistica | 0,24072 | 0,24534 | 0,25866 | 0,25526 |
| Random Forest | 0,24157 | 0,25088 | 0,25904 | 0,25363 |
| XGBoost | 0,26359 | 0,24900 | 0,25679 | 0,24844 |
| CatBoost | 0,25646 | 0,25050 | 0,25217 | 0,25445 |
| Coppie / date utili | 5.120 / 31 | 578 / 30 | 630 / 31 | 302 / 30 |

Nessun vantaggio supera entrambe le verifiche statistiche. A sei mesi la banda simultanea della differenza rete meno frequenza è da −0,01435 a +0,00117 in TR, da −0,02475 a +0,00345 negli USA e da −0,00777 a +0,00767 in EU. Il dato TR resta favorevole omettendo ciascun anno sul catalogo. Nelle occasioni di veto A2 è sfavorevole in tutte e tre le omissioni.

Su TR la rete assegna in media il 46,32% alle inversioni contro il 38,98% osservato, a pari peso per data. Fra i veti A2 stima il 45,06% contro il 49,20%. Le 520 occasioni TR scendono a 302 con esito estremo, di cui 148 inversioni. La probabilità minima fra le 520 è 29,31%, sopra la soglia del 25%. Anche nelle altre due aree la rete si astiene. Le occasioni valutabili di veto A2 sono appena 13 negli USA e 37 in EU.

## 3. Falsi cambi e inversioni conservate

Su A2 il confronto usa coppie adiacenti dello stesso ETF selezionato in entrambe le date. Sono estremi i rendimenti di modulo almeno 3% dall’apertura alla ventesima chiusura con volumi positivi in tutte le sedute. Tra due estremi dello stesso verso un cambio è falso. È dannoso se parte da un segno corretto, altrimenti corregge un errore. Un’inversione è esatta solo se entrambi i segni sono giusti. Le perdite sono contate una per una, anche quando altre inversioni le compensano.

| TR · A2 | Interventi | Falsi | Danni | Esatte | Perse / nuove | Acc. bilanciata |
|---|---:|---:|---:|---:|---:|---:|
| S | 0 | 325 | 148 | 146 | 0 / 0 | 59,889% |
| Rete | 0 | 325 | 148 | 146 | 0 / 0 | 59,889% |
| Ridge | 0 | 325 | 148 | 146 | 0 / 0 | 59,889% |
| Random Forest | 1 | 325 | 148 | 146 | 0 / 0 | 59,889% |
| XGBoost | 12 | 321 | 144 | 142 | 8 / 4 | 59,896% |
| CatBoost | 0 | 325 | 148 | 146 | 0 / 0 | 59,889% |
| PM di L04P6 | 29 | 308 | 131 | 155 | 1 / 10 | 60,534% |

TR comprende 852 coppie stabili e 584 inversioni. S corregge 177 errori sui 325 cambi falsi. XGBoost conserva le 177 correzioni, ma tutti i 12 interventi risalgono al 2 febbraio 2024. Cinque inversioni si perdono sul secondo segno e tre sul primo della coppia successiva. Le quattro nuove derivano dal primo segno. Tenendo fermo il primo segno di S, le esatte scendono da 146 a 141. Omettendo quella data sparisce ogni effetto. La soglia fissa del 20% azzera gli interventi A2 dei cinque modelli nelle tre aree.

| A2 | Coppie stabili | Inversioni | Falsi di S | Danni | Esatte di S | Esito dei cinque |
|---|---:|---:|---:|---:|---:|---|
| USA | 72 | 54 | 21 | 10 | 6 | Invariato |
| EU | 74 | 60 | 29 | 18 | 16 | Invariato |

PM conserva un vantaggio aggregato TR, ma perde una singola inversione il 4 febbraio 2025. Col primo segno di S fermo, ottiene 145 esatte. Rimane una pista di ricerca. Il criterio richiede meno falsi e danni, zero perdite individuali, esatte almeno pari e calo di accuratezza bilanciata inferiore a due punti.

### Controlli di robustezza

- Sui 90 panieri A2 sovrapposti per area XGBoost rispetta i criteri puntuali in 4 panieri TR, nessuno USA o EU. Gli altri quattro modelli in zero. PM in 34 su TR. I panieri condividono titoli e date.
- Sul catalogo TR XGBoost passa da 1.624 a 1.620 falsi e da 436 a 432 esatte. Random Forest perde due esatte senza ridurre i falsi. Nessun vantaggio dei cinque sui cataloghi USA ed EU. F7 offre solo 5, 9 e 3 coppie estreme rispettivamente.
- Su TR A2 con finestre disgiunte XGBoost passa da 285 a 281 falsi e da 135 a 131 esatte. Con regolarità P6 in entrambi i mesi resta pari a S con 26 falsi e 23 esatte. Sui bersagli EQ17 a decisioni ferme passa da 367 a 363 falsi e da 188 a 184 esatte, ancora otto perse e quattro nuove.
- Le bande a sei mesi per XGBoost TR A2 vanno da −2,54 a 0 punti sui falsi e da −2,67 a +0,43 sulle inversioni esatte. Nessun risultato giustifica un cambio operativo.

## Metodo e riproducibilità

55 rinnovi P01 per area da aprile 2022. I primi 21 servono all’avvio. Le 34 origini esterne vanno da gennaio 2024 a ottobre 2026. A ogni apertura d sono ammessi dati fino a d−1 e solo esiti conclusi. Dall’origine di indice 10 (undicesima data) ogni configurazione è ristimata da zero su date precedenti intere. La selezione esterna usa le previsioni interne progressive già mature, da 9 a 40 date utili, fino a 38 negli USA. La stessa curva può essere riutilizzata solo per l’origine per cui è stata prodotta. Il passato resta in memoria. S e PM sono quelli congelati di P6.

Le convoluzioni usano kernel 2, ReLU, media e ultimo stato. Adam a lotto intero con L2 0,001 minimizza l’entropia incrociata. Si mediano due inizializzazioni. Stop dopo quattro epoche senza miglioramento di almeno 0,0001, preferendo a parità entro 0,001 meno parametri, epoche e un tasso minore. Ridge prova 0,01, 0,1 e 1. La foresta usa 100 alberi di profondità 2 o 4 e foglia minima 2%. I due boosting provano profondità 2 o 4, 20 o 60 alberi, tasso 0,05 e L2 pari a 5.

La soglia è la massima fra 0, 10, 15, 20 e 25% senza inversioni storiche interne sotto soglia, su tutto l’universo. Il modello può intervenire soltanto se S aveva colto il precedente estremo chiuso e ora propone il contrario. Il primo mese esterno resta invariato. L’accuratezza bilanciata pondera date e famiglie come P6. Il bootstrap appaiato usa 10.000 repliche circolari di 3 e 6 mesi, bande simultanee 95% con Bonferroni su cinque differenze probabilistiche o venti contrasti di segno per area, campione e lunghezza. Si richiede meno dell’1% di repliche indefinite e si omette un anno per volta.

**Limiti.** Storico rivisto già esplorato. La prova verifica il filtro a segnali di partenza congelati, non la costruzione storica dei cataloghi né la redditività di portafoglio. Le probabilità sono condizionate a un secondo movimento estremo. Le verifiche su inizializzazioni aggiuntive, direzione precedente, epoca 24 esterna e implementazione PyTorch sono esplorative. Quest’ultima cambia anche normalizzazione, inizializzazione e alcune architetture. Su TR migliora il Brier aggregato a 0,23268 ma resta a 0,25567 sui veti A2, sopra la frequenza.

**Prossima verifica proposta.** Su date nuove stimare direttamente il rischio di bloccare un’inversione dove S propone un cambio, confrontando frequenza, segno precedente e una rete piccola con controllo a pesi iniziali. Registrare separatamente il costo sul primo e sul secondo segno. Nessuna modifica a S, UNICA o F7.

Nell’archivio privato eseguire dalla radice `bash p7/replica.sh` per ricontare gli esiti e `bash p7/replica.sh fit` per ristimare i modelli. Il secondo argomento `alt` rigenera anche il controllo PyTorch. I file di verifica fissano le versioni numeriche attese. Ambiente Linux CPU, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, xgboost-cpu 3.1.3, CatBoost 1.2.10, PyTorch 2.16.0+cpu per il controllo aggiuntivo. Le previsioni, i punteggi interni e le soglie riproducono gli hash del congelamento. Errore massimo sui gradienti 1,69 × 10⁻¹⁰. Secondo conteggio verificato.

I file in p7 contengono le scelte per data, le curve aggregate, la calibrazione, i risultati annuali, i panieri e le bande. In priv7 sono conservate le curve complete, le previsioni, gli interventi e le coppie perse o aggiunte. Nel file learning.csv il campo train0 rappresenta il valore iniziale prima del primo aggiornamento. Il campo trainBest corrisponde all’epoca scelta.
