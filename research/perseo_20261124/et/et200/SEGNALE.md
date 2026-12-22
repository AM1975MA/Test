# ET200 · Affidabilità storica e graduatoria

[Codice](segnale.py) · [Medie su 34 mesi](out/segnale.csv) · [Intervalli appaiati](out/segnale_blocchi.csv) · [Anni](out/segnale_anni.csv)

## Regole prima dell’apertura

ET200 riprende le graduatorie mensili ORIG e le stime storiche congelate di ET199 su TR, EU e USA, separatamente. La verifica della lista esclusa da H di ET199 controlla la coerenza di famiglie, punteggi e numerosità. Nel confronto di segnale di ET200 restano tutte le famiglie classificate. La stessa prima linea di ogni famiglia viene valutata in tutte le varianti.

Fra le famiglie classificate con almeno 12 esiti maturi alla vigilia, il percentile p è il rango crescente del punteggio storico, diminuito di 0,5 e diviso per la numerosità. La parità riceve il rango medio. Un valore elevato indica maggiore accordo storico tra ordinamento e rendimento. Chi ha meno storia non riceve un percentile. Punteggio e rango di famiglia sono riportati su tutte le linee, lasciando intatte le regole ordinarie di idoneità dei singoli strumenti.

- **A** conserva l’ordine ORIG.
- **B** confronta ciascuna famiglia con la successiva, partendo dall’alto. Se entrambe hanno un percentile e il secondo è più alto, si scambiano e si prosegue due posizioni più sotto. Altrimenti si avanza di una sola posizione. Ogni famiglia può muoversi al massimo di un posto.
- **C** aggiunge alla posizione iniziale 5 × max(0, 1 − 2p). I punteggi mancanti ricevono penalità zero. La lista è riordinata per posizione corretta crescente e, in parità, per ordine originale. Una famiglia giovane può avanzare se altre retrocedono.
- **D ed E** conservano il segnale di A. Le eventuali differenze di conto derivano dai passaggi successivi.

## Lettura

Le scelte di gennaio 2024 – ottobre 2026 usano esclusivamente lo storico già maturato. Per ciascun mese si calcola IC come correlazione di Spearman tra ordine orientato al rialzo e rendimento D2 tra l’apertura iniziale e quella di 20 sedute dopo. Contano le famiglie con entrambi i prezzi osservati. IR_IC è la media degli IC divisa per la deviazione standard campionaria. Extra10 è la differenza tra rendimento medio delle prime dieci famiglie e mediana di tutte le famiglie valutabili. Le scelte precedono gli esiti e non si rimpiazzano i prezzi mancanti.

Turnover10 misura la quota di famiglie fra le prime dieci che non erano presenti il mese precedente, su 33 passaggi. Top10_cambiati conta invece quante delle prime dieci differiscono da A nello stesso mese. Sono indicatori di composizione della rosa, separati dal ricambio effettivo degli investimenti.

Le differenze B−A e C−A hanno intervalli puntuali al 95% da 4.000 calendari comuni a blocchi circolari di sei mesi, seme 20261226. Il rapporto IC medio su deviazione si ricalcola in ogni campione. Per il ricambio si ricampionano le transizioni storiche associate alla data d’arrivo, omettendo gennaio 2024 che non ha confronto. Non si creano transizioni artificiali ai confini dei blocchi. Le finestre possono sovrapporsi e le famiglie sono ricostruite a posteriori.

## Esiti

Su TR l’IC medio è 0,122154 per A, 0,122117 per B e 0,122091 per C. Il rapporto IC medio su deviazione standard è rispettivamente 0,34537, 0,34525 e 0,34507. Cambiano le prime dieci famiglie in 9 mesi su 34 per B e in 12 per C. Le variazioni del rendimento dei primi dieci rispetto alla mediana sono −0,118 e +0,106 punti percentuali a 20 sedute. Gli intervalli al 95% vanno da −0,244 a +0,015 per B e da −0,108 a +0,350 per C. La quota di ricambio è 72,12% per A e B e 71,52% per C.

Nelle tre aree gli intervalli delle variazioni di IC e del rapporto segnale/rumore comprendono sempre zero. Nel confronto dei primi dieci, B migliora su EU di 0,068 punti e C peggiora su USA di 0,268 punti, con intervalli puntuali che escludono zero. La direzione dipende dal mercato e i confronti sono multipli. I risultati non giustificano una promozione generale della graduatoria.

Per la replica eseguire dalla cartella lab i comandi `python et200/segnale.py` e `python et200/verifica_segnale.py`. La [controprova](verifica_segnale.py) rilegge direttamente le graduatorie ET182, gli esiti D2 e le stime ET199. Riscontrate 306 graduatorie su 306, incluse le metriche mensili, e 24 intervalli su 24 con ricampionamento esplicito.
