# W10 · Revisione indipendente dei calcoli

Il controllo indipendente usa le tabelle dei punteggi, le serie archiviate e gli ordini. Non richiama il selettore o il motore originale nella prima fase. La seconda fase è una diagnosi aggiuntiva, successiva alla prova, e riutilizza il simulatore del conto. Eseguire dalla radice con `python -B W10/revisione.py` dopo avere generato i tre insiemi di risultati e ripristinato gli input di W09.

## 1 · Decisioni e conti

Le 204 scelte mensili coincidono con il massimo capitale ammesso per ciascuna delle due griglie. Controllate le 1.326 righe interne con data limite alla prima apertura del mese precedente. Nessuno scarto sui prefissi di conto registrati. Nelle 206 stime mensili di Ridge la distanza minima tra ultima etichetta e ordine è di 17 sedute, superiore alle cinque richieste. Questi controlli riguardano il calendario degli esiti e la selezione fra i percorsi predisposti. Non dimostrano che tutte le serie e le classificazioni storiche esistessero già in quella versione.

Ricostruzione delle variazioni giornaliere dalle quantità detenute, dalle differenze tra prezzi di apertura, dagli scarti di esecuzione rispetto all'apertura e dalle spese. Per i conti nominali TR sono inclusi i dividendi lordi. Verificati anche prezzi ordinari, integrità delle quote, date, saldi terminali, CAGR e cali. Differenza massima assoluta sul patrimonio inferiore a 7,3 × 10⁻¹¹ in valuta locale.

| Area | Conti esterni | Movimenti | Mesi in cui il vincolo di calo esclude tutti i quattro percorsi storici |
|---|---:|---:|---:|
| TR | 165 | 35.065 | 14 su 34 |
| USA | 135 | 25.600 | 9 su 34 |
| EU | 135 | 17.687 | 34 su 34 |

Su TR il vincolo esclude i quattro percorsi storici da giugno 2025 a luglio 2026 compresi. Per la scelta di luglio 2026, al 1° giugno, il conto interno di E0414 storico vale 81.548 euro e quello di controllo 26.434. Il calo massimo del primo è 23,55% e il limite fissato dal controllo è 21,22%. Le decisioni dipendono quindi dal vincolo di rischio anche quando il capitale di un candidato è molto superiore. La soglia interna non garantisce il rispetto del calo nel periodo esterno. Le scelte dei due selettori in EU sono identiche per costruzione del filtro sul campione osservato.

## 2 · Dipendenza dal segnale di rientro

Nella ricostruzione W09 il segnale di risalita graduale dopo uno stop deriva da `u93/market.py` e `u24/core24.py`. Usa il recupero del benchmark e il rendimento medio della coppia F7 nelle cinque sedute già concluse. Anche il ramo Locale eredita questo segnale. La dipendenza è da una coppia diversa, con informazioni precedenti alla seduta. Il ricalcolo riproduce il segnale F7 senza scarti sui tre mercati.

Per valutare quanto conta questa dipendenza, ripetuta la selezione usando per ciascuna delle nove regole Ridge la propria coppia al posto della coppia F7 nel solo segnale di rientro. Cambia una scelta mensile su 204 nell'Esteso USA. Il CAGR di quest'ultimo diventa 34,79% rispetto a 33,72%. Su TR non cambiano le scelte e i CAGR sono 28,32% per Ridge, 25,38% per Locale e 30,48% per Esteso. In EU non cambia il risultato. La sensibilità riguarda lo scenario primario e non sostituisce le serie predefinite.

## 3 · Perimetro del giudizio

Le verifiche sostengono la coerenza numerica della selezione e della contabilità. L'uso del prezzo di apertura sia per dimensionare sia per eseguire le operazioni è un'ipotesi favorevole anche con il ritardo. I filtri su volumi passati non garantiscono la liquidità alla singola apertura. Il campione era già stato esplorato. La revisione dei calcoli non costituisce conferma su dati nuovi.
