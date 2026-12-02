# Perseo U86 · Machine learning per uscita e rientro

**Decisione di ricerca del 2 dicembre 2026. Mantengo U75 come riferimento per la protezione dei tre panieri.** Una foresta di 128 alberi, riaddestrata ogni mese, ha tentato di evitare le perdite e di anticipare i rimbalzi. Sul conto U75 il modello abbassa il CAGR in tutti e tre i mercati. Impiegarlo esclusivamente per scegliere il rientro migliora il risultato rispetto a un riacquisto automatico su Trade Republic, ma il calendario originale di U75 rende di più e ha un drawdown meno profondo.

## Confronti sul periodo in cui il modello poteva operare

Dalla prima apertura di gennaio 2022 all'apertura del 13 novembre 2026. Importi netti dei costi simulati, prima della fiscalità. CAGR annualizzato e massimo drawdown alle aperture locali, ricalcolato all'interno di questa finestra. Anni 2020–21 disponibili per l'addestramento iniziale.

| Paniere | U75 · CAGR / MaxDD | ML decide uscita e rientro | U75 esce, ML anticipa il rientro con metà riserva |
|---|---:|---:|---:|
| USA | 56,77% / −20,76% | 56,41% / −20,76% | 56,77% / −20,76% |
| Europa | 28,13% / −25,64% | 26,23% / −25,64% | 28,20% / −25,64% |
| Trade Republic | 41,30% / −19,00% | 34,88% / −19,00% | 40,16% / −20,46% |

Sullo **storico comune completo dal 2 gennaio 2020** il primo modello ottiene 44,71% USA, 23,83% Europa, 24,36% TR di CAGR contro 44,95%, 25,15% e 28,53% di U75. I MaxDD sono −22,35%, −25,64% e −21,55% in entrambe le versioni. Il periodo completo contiene due anni nei quali le strategie sono uguali per costruzione. [Tutte le finestre, sensibilità e tariffe](results/SINTESI.csv)

## Primo test · Due previsioni con azioni distinte

La foresta ExtraTrees stima congiuntamente il vantaggio di lasciare in cash metà esposizione per dieci sedute al netto del costo indicativo di andata e ritorno e il vantaggio, quando si è già alleggeriti, di ricomprare ora rispetto a fra tre sedute. Parte ridotta soltanto se la prima stima è positiva e la seconda non lo è. Ricompra al primo vantaggio di rientro positivo, comunque entro dieci sedute. Nove input comuni descrivono momentum, drawdown, volatilità e correlazione di strategia e mercato. La ridge di controllo usa gli stessi input, target e regole. Il calendario simulato del portafoglio di partenza rimane osservabile quando il portafoglio gestito è in cash. [Protocollo](PROTOCOLLO.md)

Su U75 si osservano 26 episodi chiusi. Misurando il rendimento della porzione ceduta dal prezzo di uscita al prezzo di rientro, soltanto 7 hanno evitato una perdita superiore allo 0,38% indicativo di andata e ritorno. Il conto economico usa invece il controvalore e le commissioni effettivi della simulazione.

| Paniere | Uscite | Utili al criterio indicativo | Sedute alleggerite | Rientri anticipati rispetto a dieci sedute | Anticipi favorevoli |
|---|---:|---:|---:|---:|---:|
| USA | 10 | 4 | 71 | 6 | 4 |
| Europa | 6 | 0 | 30 | 4 | 3 |
| TR | 10 | 3 | 100 | 0 | 0 |

Su TR il modello ha dimezzato l'esposizione dal 24 novembre all'8 dicembre 2023, mentre U75 guadagnava il 16,73%, e dall'11 al 27 dicembre, mentre guadagnava il 12,03%. Entrambi i riacquisti sono avvenuti alla scadenza. Fra luglio e novembre 2026 la foresta ha calcolato previsioni in tutti i giorni dei tre conti senza generare un segnale d'uscita. [Tutte le date e i rendimenti delle posizioni alleggerite](results/EPISODI.csv)

Dal 2022 a 30 pb per lato, l'effetto sul CAGR del primo modello rispetto a U75 è −0,68 punti USA, −2,09 Europa, −6,40 TR. A 15 pb e con un'apertura supplementare di ritardo è −1,37, −1,34, −7,64. La ridge a parità di target perde −1,82, −0,68 e −4,43 punti. Anche col modello addestrato soltanto sull'altra area geografica il CAGR scende nei tre conti. EU e TR sono tenuti insieme nelle esclusioni geografiche. Su U83, usando i calendari e gli ordini ETF originali e trasferendo la foresta allenata su U75, il CAGR varia di −2,10, −0,54 e −5,61 punti e il MaxDD di TR migliora di 0,44 punti. [Audit](results/AUDIT.csv) · [Intervalli appaiati](results/INTERVALLI.csv)

## Secondo test · Rientrare dopo le protezioni effettive di U75

Dopo la prima prova ho fissato un secondo protocollo. U75 decide tutte le uscite. Una nuova foresta impara quanto il portafoglio U44 renderà nei successivi cinque giorni rispetto alla riserva realmente detenuta, cash o ETF ampio. Dopo almeno due sedute di protezione, ricompra metà della riserva se il differenziale previsto supera lo 0,38%. La quota U44 sale dal 50% al 75% fino al successivo cambio di stato di U75. Il controllo meccanico ricompra la stessa quota appena trascorsa l'attesa minima. [Protocollo di rientro](RIENTRO.md)

La prova su TR ha sei periodi utili, tutti coperti da previsioni. Il modello ha ricomprato in tutti e sei, variando il giorno. Il CAGR arriva al 40,16% contro 38,69% con riacquisto automatico e 41,30% mantenendo U75. I differenziali calcolati prima dell'arrotondamento sono rispettivamente +1,46 e −1,15 punti. Il MaxDD passa dal −22,12% del controllo automatico al −20,46% del ML, contro −19,00% di U75. Sul caso più recente il controllo acquista il 3 settembre 2026, il ML il 25 settembre. Nel periodo dalla prima apertura di luglio all'apertura del 13 novembre il rendimento cumulato TR del conto aggregato è −6,23% con rientro automatico, −4,41% con ML e −0,92% con U75. Il dato storico U75 di −0,62% si riferisce al diverso replay per singolo ETF.

In Europa ci sono due periodi utili, entrambi nel 2023. Il lieve vantaggio sul CAGR contro U75 è +0,07 punti, con il medesimo MaxDD. Negli USA U75 non attiva la riserva e mancano episodi per valutare l'abilità di scegliere il rientro. Sui 58 mesi completi il bootstrap a blocchi di sei mesi dà un intervallo marginale del differenziale di CAGR TR di circa [+0,16; +2,98] punti rispetto al riacquisto automatico e [−3,76; +1,01] rispetto a U75. Sono intervalli descrittivi del campione, con pochi eventi distinti e molte prove precedenti. [Confronti economici](results/RIENTRO_SINTESI.csv) · [Occasioni](results/RIENTRO_OCCASIONI.csv) · [Ordini](results/RIENTRO_ORDINI.csv) · [Intervalli](results/RIENTRO_INTERVALLO.csv)

## Dati e verifiche

- Ogni fit prende soltanto etichette già concluse prima del primo giorno del mese. Stesso algoritmo e soglie in tutti i mercati. Il test esclude ticker e identità del mercato dalle feature. Il benchmark S&P 500 replicato nei conti europei può descrivere solo parzialmente le esposizioni locali.
- Il costo di riferimento per i segnali è congelato. U75 opera sul NAV aggregato del portafoglio, con commissioni e ticket aggiuntivi su ogni variazione. U83 include un controllo con ordini per ETF, due livelli di costo e aperture osservabili. Le quote aggregate U75 introducono un'approssimazione nell'esecuzione di una riduzione dell'intero portafoglio. I MaxDD alle aperture escludono escursioni infragiornaliere.
- Il taglio storico al giugno 2023 riproduce le precedenti previsioni, i segnali e i conti. Per le 72 combinazioni del primo test il massimo scarto NAV misurato sul prefisso è zero alla precisione archiviata. I rendimenti, CAGR e MaxDD sono ricalcolati dai NAV salvati. Il calendario di protezione U75 originario è riprodotto sia a 15 sia a 30 pb. Le etichette future sono archiviate per verifica e non entrano fra i regressori.
- Questo è un test walk-forward retrospettivo. Gli anni sono già stati usati per sviluppare Perseo. Le serie TR ed EU condividono parte delle esposizioni e la disponibilità effettiva di ogni ETF sul broker al giorno storico non è completamente documentata.

## Riproduzione

Dalla radice del repository con la cache work84 preparata come descritto in U84/U85. Python con numpy, pandas, zstandard e scikit-learn (versione usata 1.8.0). Le implementazioni U74, U75 e U84 forniscono i conti genitori.

```bash
python research/perseo_20261124/u86/source75.py
python research/perseo_20261124/u86/ml.py --cache work84
python research/perseo_20261124/u86/validate.py
python research/perseo_20261124/u86/rientro.py score --cache work84
python research/perseo_20261124/u86/rientro.py backtest
```

[Previsioni del primo modello](results/PREVISIONI.csv.gz) · [Fit mensili](results/FIT.csv) · [NAV](results/NAV.csv.gz) · [Ordini](results/ORDINI.csv.gz) · [Previsioni del modello di rientro](results/RIENTRO_PREVISIONI.csv.gz)
