# F15 · Controprova indipendente del supplemento condizionato

La replica legge i saldi c1 congelati di F13 Z, I e H. Usa la partecipazione settimanale della prova F15 già verificata a partire dalle barre e dai cataloghi. Riprende dalla revisione iniziale le funzioni indipendenti di calendario, costruzione degli stati e calcolo delle etichette. Non importa lo stimatore del progetto.

Le decisioni usano dati fino all'apertura h−1. Una coda rilascia gli esiti alla prima revisione da h+27, cinque sedute dopo la fine dell'orizzonte. La frequenza generale usa tutti gli avvii già maturi. La stima condizionata richiede almeno 26 osservazioni mature e quattro avvii deboli maturi, anche se precedenti al termine dell'avviamento generale. La memoria temporale decade sulle settimane trascorse, incluse quelle escluse dal sottocampione.

Una seconda coda raccoglie fino a 26 errori di previsione su avvii deboli già maturati. Da sei errori disponibili si sceglie una memoria per obiettivo. Prima si mediano le quattro versioni. Si controllano anche le condizioni di rientro e le undici regole da a a k sui diari. Per i si confronta la probabilità condizionata stimata per Z con la frequenza generale del suo ribasso. Le regole j e k possono intervenire con 26 osservazioni complessive anche senza quattro avvii deboli maturi.

## Riscontro

Su 93 composizioni e 31.899 revisioni si contano 5.332 avvii deboli dopo l'avviamento generale. Si ottengono 5.270 previsioni, delle quali 5.208 valutabili. Le 4.464 revisioni con validazione interna sufficiente producono 40.176 scelte sui nove obiettivi. Il margine minimo è cinque sedute. Nessuna difformità di date, numerosità, decisioni o scelte. Lo scarto massimo delle previsioni selezionate è inferiore a 1,91 × 10⁻¹⁴. La tolleranza assoluta sui decimali è 2 × 10⁻¹².

Nel catalogo TR si contano 53 avvii con previsioni, tutti valutabili, di cui 45 con una scelta interna della memoria. Le prime stime su TR ed EU cadono il 4 ottobre 2021 e sui mercati USA il 24 gennaio 2022. La prima selezione della memoria cade il 9 maggio 2022 per TR ed EU e il 2 maggio 2022 per gli USA.

I conti, la traduzione dei segnali in quote e la combinazione mensile richiedono un controllo distinto. La conferma numerica non elimina la dipendenza fra settimane e fra panieri e non costituisce una validazione su nuovi dati. Il supplemento usa uno storico già esaminato e resta condizionato alla disponibilità reale delle serie e delle composizioni.

## Replica

Dalla radice della prova con Python e NumPy, mantenendo le asserzioni attive, la revisione iniziale in `f15/revisione/verifica.py` e DEST impostata sulla cartella di uscita, eseguire il comando seguente.

```bash
python3 -B f15/revisione_condizionata/verifica.py sim3 sim13r sim15 sim15b "$DEST"
```

Per ciascuna area si genera una tabella con le sole misure aggregate della verifica.
