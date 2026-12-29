# F06 · Perché H sbaglia e come correggere gli acquisti

29 dicembre 2026 · Chat ETF «Ok ma continua ad analizzare dove sbagliamo e perché. Usa tale diagnostica per correggere la strategia». [Piano](PIANO.md) · [Estensione sui pesi](PIANO_B.md) · [Estensione sugli aumenti](PIANO_C.md) · [Controprove](CONTROPROVA.md) · [Replica](REPLICA.md)

**Decisione.** Correggere la finestra delle conferme in G, usata come controllo. Conservare nel simulatore di ricerca le due varianti EJ ed EK. EJ privilegia il rendimento su TR, EK riduce il calo nel caso centrale. Entrambe dipendono da pochi ingressi e perdono negli USA. La condizione di calo non peggiore del piano principale manca per EJ. EK la soddisfa nel caso centrale, ma il vantaggio viene meno nello stress a due sedute. Nessun aggiornamento operativo. BP resta il riferimento parallelo e W11 mantiene i propri risultati storici.

## 1. I mesi in perdita

Nel conto H combinato di F05, 38 mesi TR su 82 sono negativi. In 31 di questi il piano ritardato ideale perde anche con quote frazionarie e senza attriti. In 33 mesi negativi la selezione degli ETF rende meno dell'indice ampio a pari esposizione. In 16 l'indice cresce. Questi insiemi si sovrappongono. Nei 38 mesi il primo nome contribuisce per −115,30 punti di crescita logaritmica cumulata relativa, il secondo per −25,06. In tutti gli 82 mesi i due contributi sono invece +92,37 e +29,77. Il residuo fra piano ritardato e conto è −54,28 punti logaritmici cumulati e include anche protezioni ed esposizione. Il risultato aggregato non identifica una regola di uscita. [Metodo e riscontri](diagnosi/README.md) · [Mesi TR](diagnosi/mesi_TR.csv)

La prima posizione riceve mediamente il 78,31% e a ottobre 2026 il 91,03%. Quel mese il conto perde il 16,77%. L'episodio è noto a posteriori. In [F06B](risultati/locale_TR.csv) dimezzare la distanza dal 50/50 a parità di investimento (A) costa 9,40 punti logaritmici sul piano teorico ritardato e porta il CAGR del conto al 25,83%. Condizionare la modifica alla debolezza relativa del primo nell'ultimo mese concluso (T) porta al 26,85%. Le vittorie su 30 metà sono 16 e 10. La combinazione esplorativa EQA ottiene 28,93%, calo −25,23%, 13 vittorie. Conservare i pesi di partenza. [Tutti gli abbinamenti](risultati/confronti_F06B.csv)

## 2. Quando è lecito rientrare

Uno stop in seduta k avviava una pausa, ma la vecchia conferma poteva leggere la chiusura di k oppure una chiusura precedente. Nelle ripetizioni del controllo C si trovano 2.154 riammissioni premature. Le riammissioni rendono possibile un acquisto e non implicano un eseguito. G richiede che la seduta della chiusura di conferma sia strettamente successiva allo stop e lascia invariata la scadenza. La condizione è soddisfatta in tutti i conti modificati. Su TR H c1 non cambia. In c2 passa dal 26,64% di C al 26,54% di G, con sei riammissioni premature in C. [Riconciliazione](verifica/README.md)

## 3. Da quale prezzo misurare la perdita

In 5 ingressi su 186 TR il prezzo d'apertura è già sotto la barriera di vendita. E misura il primo stop di una posizione da zero dal prezzo pagato e mantiene la distanza prevista. Per la quota già detenuta, anche dopo un incremento, vale ancora la chiusura della vigilia. Su TR gli allarmi in giornata su nuovi ingressi scendono da 10 su 186 a 2 su 183. I cinque casi di acquisto già in stop diventano zero. Con E cresce il rendimento in 28 metà su 30 ma il calo del catalogo peggiora di 1,22 punti. [F06](risultati/confronti_F06.csv)

Il 3 aprile 2025 E conserva due acquisti e il 4 aprile aumenta entrambe le posizioni prima di perdere per stop. Il 2 febbraio 2026 avviene l'opposto. La discesa che avrebbe provocato l'uscita è già avvenuta prima dell'acquisto. La perdita dal prezzo pagato al minimo giornaliero è solo lo 0,18%. [Effetti isolati di dieci ingressi](risultati/episodi_TR.csv). Cambiare il riferimento per uno solo dei due ordini del 3 aprile può costare 2,35 punti logaritmici a fine campione. Cambiarlo il 2 febbraio ne aggiunge 13,76. Non si possono sommare questi effetti perché cambiano anche le posizioni successive.

## 4. Aumentare o conservare

| Regola di H su TR | CAGR | Calo massimo | 10.000 € diventano | Movimenti | Vittorie su G nelle metà |
|---|---:|---:|---:|---:|---:|
| G · Conferma corretta | 28,01% | −24,95% | 54.074 € | 929 | — |
| E · Primo stop dal prezzo pagato | 32,24% | −26,16% | 67.505 € | 949 | 28/30 |
| EJ · Pausa dopo l'allarme | **32,55%** | −25,13% | **68.600 €** | 948 | 29/30 |
| EK · Non aumentare sotto il primo costo | 29,85% | **−24,38%** | 59.597 € | 743 | 27/30 |
| EX · Massimo due posizioni effettive | 31,84% | −26,33% | 66.128 € | 680 | 26/30 |

EJ lascia aperta la posizione se viene toccata soltanto la vecchia soglia. Per aumentarla attende il recupero confermato o la scadenza di 4 o 7 sedute del vecchio allarme. Ricalcola la quantità ancora desiderata senza riutilizzare i proventi della stessa asta. Sul catalogo centrale TR registra 6 avvisi e cambia 3 richieste. Verso E il vantaggio è di 0,31 punti di CAGR e 1,04 sul calo. Rispetto a G il Calmar sale da 1,12 a 1,30 e il Sortino da 1,73 a 1,97, ma il calo peggiora di 0,18 punti. Il CAGR e il calo migliorano insieme in 18 metà.

EK impedisce un aumento se la chiusura di vigilia è sotto il primo prezzo pagato nella posizione ancora aperta. Su TR risparmia 186 movimenti e 432,50 € rispetto a G. I giorni con più di due posizioni effettive per vendite incomplete scendono da 98 a 80. Migliora insieme CAGR e calo in 25 metà. EJ supera due posizioni per 103 sedute. EX azzera il superamento ma in stress a due sedute scende a 16,92% con calo −32,60%. Anche per G, EJ ed EK resta un'uscita in sospeso al saldo finale centrale TR.

Q evita il riesame dovuto al solo limite di prezzo superato. Sale al 29,61% sul catalogo ma prevale in 5 metà, mediana −1,38 punti. V ripristina la massa votata al posto di metà capitale per nome attivo, con 27,95% e 14 vittorie. D rinvia tutti gli stop all'apertura disponibile successiva e ottiene 29,39%, ma solo 22,61% con due sedute. I risultati si riferiscono a modifiche distinte. [F06C](risultati/confronti_F06C.csv) · [TR](risultati/cataloghi_TR.csv) · [USA](risultati/cataloghi_USA.csv) · [EU](risultati/cataloghi_EU.csv)

## 5. Cosa potrebbe smentire il risultato

- **Concentrazione.** Fino al 2025 G, EJ ed EK producono rispettivamente CAGR 24,91%, 26,81% e 25,13%. Nei dieci mesi 2026 i rendimenti cumulati sono 42,33%, 64,88% e 55,22%. Febbraio spiega 13,34 punti logaritmici su 23,79 del vantaggio di EJ. Senza i tre mesi più favorevoli allo scarto, a posizioni invariate, restano +1,64 punti per EJ e −11,17 per EK. [Anni](risultati/anni.csv) · [Scarti](risultati/differenze_log_F06C.csv)
- **Eseguibilità.** Se il 2 febbraio 2026 manca l'acquisto principale, con facoltà di riprovarlo, i CAGR di G, EJ ed EK diventano 28,08%, 29,86% e 27,99%. Se mancano tutti i dieci specifici acquisti nei giorni selezionati a posteriori diventano 29,21%, 29,18% e 27,38%. Rinviare tutti gli stop al prossimo prezzo di apertura disponibile dà 29,39%, 31,22% e 27,44%. [Controprove TR](risultati/TR_controprove.csv)
- **Trasferimento.** In USA G, EJ ed EK producono 47,34%, 45,25% e 43,15%. In EU 14,23%, 14,61% e 9,59%. Con BP in TR il CAGR passa dal 22,64% al 23,99% con EJ e al 27,03% con EK. In stress s2 su H TR i CAGR sono 17,03%, 18,65% e 16,79%. Non estendere automaticamente le nuove regole ad altri mercati.
- **Rendimenti elevati.** Nei 34 mesi ripartendo da gennaio 2024 H TR passa da 55,83% a 62,98% con EJ, calo da −25,74% a −25,55%. Tenendo invece ferme le scelte W11 semplificata, EJ porta il 48,77% di F05 a 57,94% su TR e il 100,87% a 100,13% negli USA. Le regole storiche davano [79,60% TR e 100,77% USA](https://github.com/AM1975MA/Test/blob/b00ed830475866fdd208f74c12218728b552421f/research/perseo_20261124/et/f05/storico/README.md).
- **Incertezza.** Nel confronto con G la crescita logaritmica media annua di EJ sul catalogo TR supera il controllo di 3,48 punti, banda simultanea al 95% da −3,16 a +10,12. EK aggiunge 1,42 punti, da −4,59 a +7,44. Le bande comprendono zero. Famiglie separate per domanda e scenario. Le scelte esplorative e tutta la ricerca precedente non sono assorbite dalla correzione. [Bande](risultati/bande_F06C_c1.csv)

Verificare su date nuove, preservando tutti i segnali e anche gli ordini respinti, con catalogo disponibile alla data, prezzi denaro/lettera, orari reali e liquidità documentata. I risultati derivano dallo storico già esaminato e non costituiscono una stima del rendimento futuro.
