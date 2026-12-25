# ET208 · Conto e controlli degli orologi

Il capitale iniziale è 10.000 €. Ogni simulazione riparte liquida il 2 gennaio 2020. L'apertura del 2 novembre 2026 serve solo per la valorizzazione. I rendimenti sono al lordo delle imposte. I dividendi lordi si accumulano fuori dalla cassa impiegabile. Nessun ordine reale.

## Segnali ed esecuzione

Il modulo motore.py usa i C++ et182/trail.cpp ed et207/conto.cpp compilati in una directory temporanea. Usa interi, 1 € per eseguito, margine provvisorio del 5%, 15 punti base per lato e 10 aggiuntivi sugli stop. Costi doppi significa 30 e 20 punti base con ticket invariato. Ritardo sposta di una seduta il segnale. Insieme applica entrambe le variazioni. Stress limita i soli acquisti all'1% della mediana delle 20 sedute passate. Le sigle caro e P usate nel solo controllo di parità replicano ET207 con 30 e 10 punti base o tetto 1% e maggiorazione sulle grandi vendite.

Il favorito è calcolato sul rendimento scomposto in 63 sedute della coppia prima di F7. La conferma usa i differenziali a 21 e 126 sedute sulla coppia risultante. La riserva dimezza la quota se la correlazione a 63 sedute raggiunge 0,80, salvo entrambe le famiglie nelle prime dieci. Le correlazioni per modalità di rischio e la gestione del profitto si fermano alla chiusura precedente. La gestione delle uscite da shock usa i gap passati. Il minimo giornaliero può attivare lo stop solo dopo l'ordine all'apertura. La data registrata rappresenta la seduta e manca la sequenza intraday.

Per gli esperimenti autonomi la lettera P nel parametro ramo indica il freno ET08 stimato da prezzi, indipendente dalle scelte di A e C. È una variante di ammissione. Si conservano regressione multinomiale, regolarizzazione fissa, normalizzazione nel campione, ponderazione per data e stop fra 5,5% e 12%. Per ogni evento servono una chiusura precedente rilevata e 100 rendimenti validi nei 126 passati, entro la finestra dati di EQ12. Gli eventi possono cominciare nel 2019. A inizio mese si usano solo esiti a cinque sedute già scaduti entro la fine del mese precedente, da USA, EU e TR. Prima di 40 date e tre classi si usa 5,5%. Primo fit in aprile 2020. Il freno resta una regola congelata senza scelta interna di iperparametri. I confronti A e C originali mantengono le rispettive ammissioni storiche. UNICA usa sempre 5,5%.

Per replicare ET207 si ipotizza di osservare la prima quotazione e di eseguire al medesimo prezzo. Questa idealizzazione non prova l'eseguibilità di un ordine prima dell'asta. La quantità in acquisto è ridotta per rispettare la cassa residua. Il volume consuntivo del giorno è usato esclusivamente in diagnosi. Non sono disponibili prezzi TR per la quantità richiesta né universi certificati all'epoca.

## Verifiche

- replica.csv confronta 924 casi presenti in ET207. Scarto finale massimo inferiore a 0,00000001 €. U-A C ha 482 eseguiti e 70.193,45 € finali. A ne ha 431 e 19.562,87 €. Si confrontano anche ID, pesi e modalità di rischio di A e C sulle 182 traiettorie prima dell'apertura di sola valorizzazione.
- orologi.csv ricalcola gli otto regressori del freno dai prezzi anteriori su 9.277 eventi ammissibili e su 87.847 proiezioni TR campionate. Massimo errore assoluto inferiore a 8 × 10⁻¹². freno_test.csv verifica 18 stime e relative distanze su tagli annuali e due date intermedie, troncando gli esiti e sostituendo quelli successivi con valori estremi.
- controllo_conto.csv copre ML0 e NE1, catalogo e maschere 71, 171 e 271. Nove tagli, base, insieme e stress. Prefissi troncati e mutazioni dei valori successivi per un totale di 432 confronti con ordini identici prima dell'ultima apertura utile e scarto massimo nullo sul patrimonio. I test su selettore e freno sono separati. Queste verifiche intercettano dipendenze temporali nel calcolo e non certificano la data di pubblicazione dei dati originari.
- esecuzione.csv aggiunge dopo il piano 1.638 simulazioni U-A su sei regole nei 91 universi. La quantità e la priorità fissate all'ultima chiusura, con rifiuto integrale in caso di cassa insufficiente all'apertura, portano NE1 dall'1,06% a −2,28% di CAGR complessivo sul catalogo, con 53 blocchi. Un secondo controllo diagnostico esclude a posteriori le barre a volume nullo senza modificare i segnali e vale 1,09%. Questa informazione giornaliera è indisponibile all'apertura e non entra nel caso base. Le due prove misurano rischi diversi.

## Replica

Dalla radice della replica ET207, con la preparazione EQ13 già eseguita, eseguire i comandi seguenti. I controlli usano file temporanei in workconto. Per prefissi.py occorre et208/piani.npz e per esecuzione.py occorre et208/conti.csv generato da simula.py.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B et208/conto/freno.py
python -B et208/conto/orologi.py
python -B et208/conto/verifica.py
python -B et208/conto/prefissi.py
python -B et208/conto/esecuzione.py
```
