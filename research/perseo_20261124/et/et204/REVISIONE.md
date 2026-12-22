# ET204 · Revisione indipendente dei conti di X

[Protocollo](PIANO.md) · [Verifica dei pesi](RISCHIO.md) · [Codice contabile](revisore.py)

## Repliche e patrimonio

Ho confrontato con OLC108 le otto colonne delle [236 serie nominali TR](out/audit_prezzi.csv) selezionate nei piani dal 2024. Corrispondono ISIN, simboli, aperture, minimi, massimi, chiusure, volumi, dividendi, frazionamenti e indicatore di osservazione. Nessuna serie necessaria assente e nessun frazionamento nel periodo. A e C replicano ET203 esattamente per patrimoni, azioni, conteggi e 309.414 eseguiti L e P più 916.668 eseguiti D2.

Ho ricostruito la cassa e il patrimonio dei [2.912 percorsi a quote intere](out/audit.csv) e dei [4.368 frazionari D2](out/audit_D2.csv), compresa la storia D2 precedente al confronto. Sui 609.138 eseguiti L e P e 1.819.346 D2 ho verificato appartenenza ai panieri, compatibilità degli acquisti con i titolari alla data pertinente, prezzi e attriti. Ho ricavato gli stop attesi dalle posizioni dopo gli scambi di apertura e dalle soglie sulle quotazioni osservate. Coincidono con quelli registrati. Per L e P ho controllato quote intere, margine, [tagli di quantità](out/audit_tagli.csv) e distribuzioni separate. Errore massimo sul patrimonio inferiore a un milionesimo nelle unità del conto.

## Il limite di esecuzione

Il controllo confronta la somma delle quantità assolute scambiate per titolo e seduta con il volume Xetra osservato nello stesso giorno. È una diagnosi successiva alla simulazione. La regola di acquisto usa solo la mediana delle 20 sedute precedenti. Le vendite restano ipoteticamente eseguibili.

- Nel [catalogo base](out/audit_volumi.csv) di P il massimo è 38,43% per A e 7,56% per C, V e F. Su L, A raggiunge il 193,39% il 3 giugno 2025.
- Nei [90 panieri base](out/audit_volumi_panieri.csv) di P, A supera il volume della giornata in 15 panieri. C, V e F raggiungono al massimo il 75% e superano il 10% almeno una volta rispettivamente in 63, 63 e 65 panieri. Su L superano il volume giornaliero 82 panieri con A, 56 con C e 48 con ciascuna tra V e F. Il catalogo da solo sottostima il problema.

## Controlli economici

Ho riconciliato 40 riepiloghi di CAGR, calo massimo, Sharpe e Sortino, le [15 verifiche contro A](out/audit_soglie.csv), i [120 confronti diretti](out/audit_diretti.csv), le [144 diagnosi del catalogo](out/audit_parita.csv) e le [36 bande simultanee](out/bande.csv). Tutte le bande a 3 e 6 mesi comprendono zero. Con blocchi di 12 mesi solo quelle del catalogo L per V e F contro A escludono zero, dal lato negativo.

Nessuna variante supera le [soglie del piano](out/audit_preferenza.csv). Sul conto P V e F riducono la volatilità annua dal 22,80% di C al 16,20% e al 16,36%. Entrambe perdono in tutti i 90 panieri contro C nello scenario base. Tolti i tre mesi più favorevoli di ogni confronto con A, il saldo relativo cumulato di C è −9,09%, quello di V −35,42% e quello di F −35,48%. I piani restano fermi durante le omissioni.

Un effetto dei pesi merita attenzione. La [soglia di shock sistemico](out/audit_shock.csv) usa il divario di apertura ponderato del piano. Sul catalogo TR senza ritardo C la supera l'8 aprile 2025 con −4,61%, V e F restano a circa −2,51%. Nei 90 panieri i casi passano da 413 con C a 55 con V e F. Si contano attivazioni della condizione per piano e seduta. L'effetto economico isolato di tale cambiamento resta da misurare.

Dalla radice della replica eseguire `python et204/revisore.py` dopo analisi e diagnosi. L'opzione `--prezzi` controlla solo OLC108. Restano aperti gli ordini ordinari omessi, le revisioni dei dati, la disponibilità degli strumenti a ogni data, la profondità e l'esecuzione effettiva presso TR.
