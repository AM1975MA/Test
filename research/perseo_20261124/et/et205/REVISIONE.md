# ET205 · Revisione indipendente dei conti

[Piano](PIANO.md) · [Codice indipendente](revisore.py) · [Percorsi appaiati](out/audit_percorsi.csv) · [Recupero e interazione](out/audit_recupero.csv)

**Esito.** Ripristinare gli allarmi di C sui pesi di V riduce il calo massimo in 70 panieri P e migliora il CAGR in 48. Sul catalogo recupera lo 0,455% del divario annuo fra C e V. La soglia del 50% resta lontana. Il risultato è interno allo storico già osservato.

## Dati e contabilità

- Ho verificato in OLC108 le [236 serie nominali TR](out/audit_prezzi.csv) selezionate dal 2024. Corrispondono ISIN, simboli, quattro prezzi, volumi, dividendi, frazionamenti e stato di osservazione. Nessuna serie necessaria assente e nessun frazionamento nel periodo.
- Per A, C e V ho confrontato i percorsi ET205 con ET204. Corrispondono esattamente patrimoni, azioni, conteggi, crediti L e P, riepiloghi D2, 458.028 eseguiti a quote intere e 1.365.106 frazionari.
- Ho ricostruito la cassa e il patrimonio dei [3.640 percorsi a quote intere](out/audit.csv) e dei [5.460 frazionari D2](out/audit_D2.csv), inclusa la storia precedente al confronto per D2. Sui 758.679 eseguiti L e P e 2.259.868 D2 ho verificato panieri, compatibilità degli acquisti con i titolari, prezzi, costi e stop attesi dalle posizioni dopo gli scambi di apertura. Per L e P ho controllato quote intere, margine, [tagli di quantità](out/audit_tagli.csv) e distribuzioni separate. Lo scarto contabile massimo è inferiore a 3 × 10⁻¹⁰ nelle unità del conto.
- Per V contro S e C contro T ho verificato i patrimoni fino alla prima differenza fra gli eseguiti o per tutta la durata se identici. La verifica iniziale di uguaglianza esatta ha rilevato in D2 TR scarti di arrotondamento fino a 3,64 × 10⁻¹². Li ho conservati in [audit_percorsi.csv](out/audit_percorsi.csv) con tolleranza 10⁻⁸. Prima della prima differenza i patrimoni coincidono esattamente su P e L.

## Dal segnale al conto

Sul catalogo P base, la prima differenza fra gli eseguiti S e V arriva il 9 aprile 2025. In entrambi i casi due acquisti sono chiusi dagli stop in giornata. Dai quattro eseguiti del giorno in ciascun conto, in tmp205/P.npz, gli acquisti totalizzano 1.853,46 euro per V e 735,04 per S. Il saldo netto dei flussi del giorno passa da −25,29 a −12,73 euro. Il saldo finale di S supera V di 57,22 euro, inclusi gli effetti successivi. Il numero totale di eseguiti sul catalogo resta 212 per entrambe.

Su 90 panieri P base cambiano gli eseguiti in 86 casi. S migliora il CAGR in 48, lo peggiora in 38 e rimane pari in 4. In tutti i 48 favorevoli il calo aggiuntivo resta entro un punto. Il calo massimo migliora in 70 casi, peggiora in 3 e resta invariato in 17. Nel controllo frazionario D2 EU gli eseguiti coincidono in tutti i panieri, mentre negli USA cambiano in 54. I due cataloghi EU e USA non cambiano.

Sul catalogo P S meno V vale +0,108 punti di CAGR, C meno T +0,015 e l'interazione +0,093. A rilevatore C fermo S perde 23,568 punti contro C. Il recupero resta inferiore all'1% del divario C meno V in tutti e tre gli stress P. L'identità delle differenze è stata controllata per ciascun paniere prima di calcolare le mediane.

## Robustezza

Ho riconciliato 50 riepiloghi di CAGR, calo massimo, Sharpe e Sortino, [20 verifiche contro A](out/audit_soglie.csv), [200 confronti diretti](out/audit_diretti.csv) e [240 diagnosi del catalogo](out/audit_parita.csv). Nessuna variante supera tutte le condizioni economiche. Sul catalogo P resta −35,26% relativo cumulato per S contro A neutralizzando i tre mesi più favorevoli a S.

Ho ricostruito le [48 bande contro A](out/bande.csv) e le [12 bande S contro V](out/bande_sv.csv) dai rapporti mensili dei patrimoni. Tutte le bande della seconda famiglia comprendono zero. Sul catalogo P con blocchi di sei mesi i limiti S meno V sono −0,091 e +0,306 punti di CAGR. Per la mediana dei 90 scarti P sono −0,719 e +1,356 punti. Contro A, solo le bande a 12 mesi per V e S nel catalogo L escludono zero, dal lato negativo.

## Limiti di esecuzione

Il controllo successivo confronta le quantità assolute scambiate per titolo e seduta con il volume Xetra della giornata. Per gli acquisti il motore usa invece la mediana delle 20 sedute precedenti. Le vendite sono considerate eseguibili.

- Nel [catalogo P base](out/audit_volumi.csv) il massimo è 38,43% per A e 7,56% per C, V, S e T. Su L, A raggiunge il 193,39% il 3 giugno 2025.
- Nei [90 panieri P base](out/audit_volumi_panieri.csv) A supera l'intero volume della giornata in 15 panieri. C, V, S e T arrivano al 75% e superano il 10% almeno una volta in 63 panieri ciascuna. Su L il volume giornaliero viene superato in 82 panieri con A, 56 con C e T, 48 con V e S.

Dalla radice della replica eseguire `python et205/revisore.py` dopo analisi e diagnosi. La verifica dei conti non copre gli ordini ordinari omessi, le revisioni dei dati, la negoziabilità storica puntuale o l'esecuzione presso Trade Republic. I segnali sono oggetto di verifica separata.
