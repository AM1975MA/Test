# U84 · Uscite e rientri sulle posizioni U83

Punto di partenza: U83 TOTALE sul genitore U76, nei tre mercati, dal 2 gennaio 2020 all'apertura del 13 novembre 2026. Si mantengono le scelte di ETF, i ribilanciamenti e gli stop del conto U83 osservato, applicando le nuove decisioni di esposizione in un conto distinto per singolo ETF. Il riferimento storico U44 e il risultato TR di U75 saranno riportati separatamente. La ricerca precedente ha già utilizzato questi anni.

## Ipotesi fissate prima del calcolo

1. **Debolezza dell'ETF.** La chiusura segna un minimo rispetto alle 20 chiusure precedenti e si trova sotto la media semplice a 63 sedute. Dimezzare la posizione all'apertura successiva. Il rientro rapido richiede una chiusura sopra la media esponenziale a 5 sedute e sopra la chiusura precedente. Il rientro lento richiede il superamento del massimo delle 10 chiusure precedenti.
2. **Protezione di un guadagno.** Il massimo di chiusura delle ultime 20 sedute supera di almeno il 10% la chiusura di 63 sedute prima. La chiusura si trova almeno il 5% sotto quel massimo e sotto la media esponenziale a 10. Dimezzare. Confrontare gli stessi due rientri. Queste regole seguono il prezzo locale dell'ETF anche prima del suo ingresso. In una seduta il segnale di uscita ha precedenza sul segnale di rientro.
3. **Conferma dal mercato.** Combinare la prima uscita con l'indice S&P 500 quotato nel mercato locale sotto la propria media a 63 sedute. Stessi due rientri.
4. **Sensibilità.** Per ciascuna coppia di regole, ripetere vendendo tutta la posizione a rischio. Due livelli di costo per esecuzione (15 o 30 pb sul controvalore più 1 per ordine, anche per gli acquisti). Liquidità a rendimento zero. Ritardare di una seduta le decisioni dei tre modelli a rientro rapido e mezzo investimento come prova di esecuzione. Nessuna ottimizzazione specifica per paese. Ogni variante viene archiviata.

I calcoli usano esclusivamente chiusure disponibili prima dell'apertura di esecuzione, con almeno le osservazioni richieste. Se manca la chiusura, lo stato persiste. Nessun ordine su aperture mancanti. Una sospensione della gamba non chiude gli altri ETF. Il denaro liberato è riservato al rientro in quella gamba fino al successivo ordine di ribilanciamento del genitore o al suo stop. Gli ordini simultanei sono compensati per ticker. Il conto senza interventi deve riprodurre le aperture del genitore entro 0,001 unità monetarie.

## Valutazione

Riportare CAGR e massimo drawdown sulle aperture, finestre 2020–23 e 2024–26, fase dal luglio 2026, episodi di intervento e confronto a costi raddoppiati. Scomporre il differenziale economico in perdite evitate, rialzi persi e scarto commissionale, precisando l'unità. Confrontare rientro rapido e lento a parità di uscita. Verificare su prefissi la causalità dei segnali. Considerare una candidata comune solo se migliora entrambi gli indicatori nei tre mercati, mantiene il segno del vantaggio di CAGR con costi maggiorati e mostra tenuta nel periodo più recente 2024–26. Nessuna finestra già consultata costituisce un test prospettico.
