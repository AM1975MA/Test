# W19 · Quanto pesa la scelta mensile del modello?
27 dicembre 2026 · Perseo ETF. Chat «A me preoccupa tanto il −2,18%» e «Esclusione e nuova scelta mensile del modello». Diagnosi storica. [Piano registrato](https://github.com/AM1975MA/Test/blob/2405009ef8039f86a59ef95f34f8c0ab77b414ea/research/perseo_20261124/et/w19/PIANO.md) prima dei nuovi esiti, con W18 già noto. [Supplemento](DIAGNOSI.md) successivo ai primi risultati per isolare l'effetto S11. Nessun aggiornamento operativo.

## 1. I 13 percorsi e l'origine del −2,18%

W18 è replicato fino ai movimenti sul catalogo TR senza i tre maggiori contributori osservati a posteriori (due ETF sulle miniere aurifere e uno sui semiconduttori). Usa il codice X123 in W19 con le altre aree invariate. I risultati si riferiscono al periodo gennaio 2024–ottobre 2026. CAGR annualizzato dal 2 gennaio 2024 al saldo di apertura del 2 novembre 2026. Importi simulati al netto dei costi ipotizzati, prima delle imposte.

|Regola su TR ridotto|CAGR|Calo massimo|Capitale finale su 10.000 €|
|---|---:|---:|---:|
|Stessa sequenza di modelli del catalogo intero, G0|37,46%|−26,02%|24.634 €|
|Nuova scelta mensile W11 graduale, G|−2,18%|−36,97%|9.396 €|
|Solo capitale, L|−2,36%|−35,38%|9.346 €|
|Ridge 0,1 + UNICA|14,70%|−30,19%|14.751 €|
|Stabilità, S|7,22%|−30,69%|12.183 €|
|Combinazione, C|22,72%|−21,54%|17.863 €|

G0 è un confronto diagnostico che conserva informazioni del catalogo completo. G cambia modello nove volte. Tutti i 13 percorsi mantenuti singolarmente hanno CAGR positivo, da +0,63% a +41,41%. Concatenare i soli rendimenti mensili dei conti singoli scelti da G dà già −1,51% annuo. Il conto continuo aggiunge −0,67 punti, un residuo che comprende posizioni, protezioni, arrotondamenti e costi. R01_E0414, il migliore dei 13 a consuntivo, viene scelto solo a giugno 2026, quando perde l'11,77% sul conto singolo. Il risultato dipende da quali mesi si affidano a ciascun modello. Vedi [T123](T123.csv) e [decisioni mensili](T123_mesi.csv).

I nove Ridge incrociano tre penalità (R01 0,01, R10 0,1, R100 1) con UNICA, E0013 ed E0414. Gli altri quattro impiegano il ranking storico H con quelle tre gestioni e S11. Ogni conto singolo mantiene la regola e aggiorna le stime. [Base](base.csv) riporta i 13 e i confronti, con risultati per anno, rischio e costi. Sui 30 panieri senza esclusioni di ciascuna area, H_S11 ha CAGR mediano 38,79% TR, 39,75% USA e 13,24% EU. H_E0013 supera G in 29 dei 30 panieri TR. Le date sono le stesse e i risultati dipendono anche dai segnali storici.

## 2. Cosa escludere e cosa si può dedurre

Per ciascuno dei 3 cataloghi e dei 90 panieri W17, E è ciascuna delle 7 combinazioni da uno a tre ETF fra i primi tre contributori monetari del conto interno Ridge 0,1 + UNICA. F e S indicano le prime 1, 2 o 3 famiglie W17 e i primi 1, 2 o 3 temi per contributo aggregato. I contributi sono calcolati da aprile 2022 alla prima apertura di dicembre 2023, prima delle operazioni del giorno. Questi 13 stress usano le informazioni interne precedenti al 2024. Le 7 combinazioni X sui maggiori contributori finali di G sono esclusivamente retrospettive. Totale 1.860 esclusioni più 93 basi. Le terne possibili del catalogo non sono state enumerate.

Le etichette tematiche sono approssimazioni statiche da denominazioni e classificazioni. Copertura di 314 ETF TR su 1.848, 35 USA su 76 e 46 EU su 159. La revisione ha corretto 23 etichette TR e tutte le simulazioni settoriali sono state rifatte. In EU 15A il terzo tema ha contributo nullo ed è assegnato per ordine alfabetico tra i residui eleggibili. [Esclusioni](esclusioni.csv) e [categorie](categorie.csv) separano le famiglie di stress.

Sul catalogo TR completo G rende 79,25% annuo di partenza. Con esclusioni contemporanee nelle tre aree, togliendo i primi tre ETF individuati prima del 2024 rende 84,41%, togliendo le prime tre famiglie 84,41%, togliendo i tre temi 48,45%. Togliere i tre vincitori a consuntivo in ogni area dà −2,80% su TR. La differenza dal −2,18% di W18 è spiegata dal percorso S11 che impara su più mercati. Cambiano le scelte TR di luglio, settembre e ottobre 2026. Nelle prove isolate le altre due aree restano intatte.

## 3. Confronti sullo stesso paniere

G sceglie sul capitale logaritmico interno penalizzato per il calo eccedente quello di Ridge 0,1 + UNICA. L usa solo il capitale. S usa la mediana dei rendimenti log dei semestri interi disgiunti meno la deviazione assoluta mediana. G9 limita G ai nove Ridge. C combina giornalmente i pesi obiettivo dei 13, conserva i due ETF di maggior peso aggregato e la liquidità media, con decisione a maggioranza per modalità e freno. M abbina la coppia con momentum a sei mesi alla gestione di G. Il suffisso 0 indica la scelta originaria sul paniere ridotto. La colonna scenario S indica settori e la colonna metodo S indica stabilità.

|Area, 390 casi per riga|CAGR mediano G → C|Calo massimo mediano G → C|Conti in perdita G → C|G sotto tutti i 13|G negativo con tutti i 13 positivi|
|---|---:|---:|---:|---:|---:|
|TR|22,97% → 27,09%|−27,39% → −22,27%|7 → 1|72|3|
|USA|15,00% → 17,37%|−26,12% → −21,94%|49 → 13|57|22|
|EU|10,50% → 11,32%|−17,59% → −14,48%|24 → 5|72|10|

Esclusioni simultanee note prima del 2024, 30 panieri per 13 scenari. Su TR ricalcolare G rispetto a G0 guadagna 0,81 punti mediani ma G scende sotto i 13 in 18 panieri distinti. Eliminando le esclusioni identiche nelle tre aree restano 65 casi sotto tutti su 352 e 3 perdite con tutti positivi. Limitando il cambiamento a TR come in W18, 70 su 390 sotto tutti, 12 perdite e 6 con tutti positivi. Dopo deduplicazione locale 60 su 336, 11 perdite e 6 con tutti positivi. Vedi [conteggi](conteggi.csv), [robustezza](robustezza.csv) e [deduplicazione](deduplica.csv).

Su TR C supera G in 219 casi su 390, con mediana degli scarti appaiati +1,52 punti e intervallo simultaneo al 95% da −12,81 a +15,85. Senza esclusioni vince 18 volte su 30, +5,50 punti da −9,75 a +20,75. La differenza fra mediane si calcola diversamente. Sul catalogo TR intero senza esclusioni C scende al 50,64% rispetto al 79,25% di G. S chiude in perdita in 48 stress TR. [Confronti](confronti.csv) e [intervalli di stress](stress_intervalli.csv) usano 10.000 ricampionamenti sincronizzati di blocchi circolari di 6 mesi e massimi standardizzati entro famiglie di confronti, senza ristima. Sono intervalli descrittivi condizionati allo storico. Gli scenari sovrapposti non sono prove indipendenti.

## 4. Walk-forward annidato, limiti e replica

In ciascuna area, catalogo intero e 15 suddivisioni in due metà complementari per famiglia. Per ogni esclusione si ricostruiscono anche i conti interni, i ranking, i pesi e la selezione. Nei 34 mesi esterni il selettore usa i conti progressivi da aprile 2022 alla prima apertura del mese precedente, almeno 18 sedute prima dell'applicazione. Ridge usa almeno 12 gruppi di date ed esiti a 21 sedute maturati da almeno 5 sedute, minimo effettivo 17. S11 stima trimestralmente su soli esiti maturi. Conti da 10.000 euro su TR ed EU e dollari su USA, quote intere sul 95%, ticket 1, 15 punti base per lato e 10 aggiuntivi sugli stop. TR usa prezzi nominali e dividendi separati.

I [controlli](controlli.txt) includono repliche W17 e W18, 134.106 stime Ridge, 9.300 simulazioni interrotte, oscuramento dei dati futuri, verifiche S11, ordini e saldi. I 46.407 conti del disegno principale e i 44.640 dei controlli isolati includono ripetizioni. Nessun uso del futuro rilevato nei calcoli riverificati. Resta aperta la provenienza completa dei punteggi esterni U109, F7 e U76 e dei segnali comuni che possono risentire degli esclusi. Le regole e i cataloghi sono retrospettivi. Stessa apertura per dimensionamento ed esecuzione simulata, condizioni reali e liquidità da verificare.

**Decisione.** Mantenere Ridge 0,1 + UNICA come riferimento. C è candidata per una prova su date intatte con segnali ricostruiti indipendentemente e prezzi eseguibili. Nessuna superiorità statistica dimostrata e nessuna promozione.

### Come verificare

- Nel pacchetto privato eseguire dalla cartella che contiene W19 `sha256sum -c W19/esiti.sha256` e `sha256sum -c W19/privati.sha256`. I CSV principali sono leggibili subito. `privato/prima` conserva la versione settoriale superata, esclusa da ogni sintesi.
- Per le matrici eseguire `python W19/archivio.py estrai` e per il PDF `python W19/rapporto.py`. L'indice di matrici.zip consente di ricostruire 6.417 file a partire da 106.569 matrici distinte. La verifica riguarda i valori e i byte delle matrici interne, la compressione NPZ può cambiare.
- Per ripetere da zero usare una copia pulita del solo codice W19 e delle impronte, senza privato, e i 14 archivi originali di [input](input.sha256) in una cartella separata. Eseguire `bash W19/replica.sh /percorso/archivi` su Linux dalla cartella superiore. Ambiente della prova Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8 e dipendenze delle repliche precedenti. Il pacchetto W19 non ridistribuisce i 14 archivi. La seconda esecuzione indipendente ha coperto il campione indicato nei controlli.
