# U75 · Ridurre il rischio comune di U44 mantenendo parte dei rialzi

La coppia è quella iniziale U44 già verificata in U74. Una decisione mensile, esecuzione all’apertura locale con informazioni sulle chiusure precedenti. Si parte sempre da U44. La condizione di partenza è la correlazione U74 di almeno 0,80 su 63 sedute, con almeno 50 rendimenti appaiati. I mesi senza coppia documentata restano tutti nel conto. Se i dati aggiuntivi di un filtro mancano, quel filtro si astiene. Nessun parametro per singolo mercato, leva o interesse sulla liquidità.

## Ipotesi fissate prima dei nuovi risultati

| Nome | Decisione nei mesi in cui U74 segnala concentrazione |
|---|---|
| MERCATO · primaria | Dimezzare U44. Investire l'altra metà nell'ETF ampio di riferimento del progetto se l'ultima chiusura mensile completata è sopra la media semplice delle ultime dieci chiusure mensili, altrimenti liquidità. SPY negli USA, SXR8.DE in Europa e lo stesso ISIN IE00B5BMR087 su TR. Si verifica un rendimento sull'indice S&P 500 nella valuta del rispettivo conto. |
| FORZA | Dimezzare U44 e tenere liquidità se il rendimento medio dei due ETF nelle ultime 21 sedute è inferiore o uguale a quello del riferimento locale. Altrimenti mantenere U44. |
| VOLATILITA | Dimezzare U44 e tenere liquidità se la volatilità equiponderata della coppia nelle ultime 21 sedute supera di almeno il 25% quella nelle 126 sedute precedenti la decisione, inclusa la finestra corta. Almeno 17 e 100 rendimenti appaiati. |
| RESIDUI | Dimezzare U44 e tenere liquidità se la correlazione tra i residui dei rendimenti dei due ETF, dopo avere sottratto a ciascuno la propria regressione con intercetta sul benchmark locale, è almeno 0,60 sulle ultime 63 sedute (almeno 50 osservazioni comuni). |
| APPRESO | Stimare quanto vale dimezzare il rischio nei mesi di concentrazione. Riaddestrare mensilmente una regressione ridge usando soltanto gli altri due mercati e mesi ad alta correlazione, con esiti conclusi prima della data del segnale. Servono dodici mesi distinti e dati da entrambi i mercati. Peso totale uno per mese, penalità 8 su intercetta e coefficienti. Feature prefissate e limitate a ±2: forza relativa a 21 sedute divisa per volatilità giornaliera della coppia per radice di 21, log del rapporto di volatilità e correlazione residua. Etichetta log(1+r/2)−log(1+r) dal rendimento netto U44 del mese. Passare al 50% in liquidità solo oltre 25 punti base di vantaggio previsto. Nessuna osservazione del paniere testato entra nel suo fit. |

Le posizioni si modificano solo al cambio di stato. MERCATO può aggiungere un ETF ampio come riserva al portafoglio U44. Nessuna regola modifica la classifica o sostituisce un ETF nei due slot U44. In FORZA i prezzi agli estremi devono essere osservati. La media del benchmark usa mesi civili completati. Ogni ritorno giornaliero richiede prezzi osservati in due sedute consecutive.

## Fonti e interpretazione

- Moreira e Muir (2017), gestione del rischio in base alla varianza realizzata. Bongaerts, Kang e van Dijk (2020), interventi negli stati estremi. La soglia U75 è un adattamento prefissato. [Moreira e Muir](https://www.nber.org/papers/w22208) · [Bongaerts et al.](https://repub.eur.nl/pub/130215/Bongaerts-Kang-van-Dijk-Conditional-volatility-targeting-2020-FAJ.pdf).
- Faber, media mobile delle dieci chiusure mensili per il mercato ampio. Blitz, Huij e Martens, rimozione dei fattori comuni per isolare il movimento residuo. Qui si adatta il principio al confronto fra due ETF. [Faber](https://mebfaber.com/2009/02/19/a-quantitative-approach-to-tactical-asset-allocation-updated/) · [Blitz et al.](https://www.sciencedirect.com/science/article/pii/S0927539811000041).
- Cederburg et al. (2020) documentano instabilità fuori campione nelle strategie gestite sulla volatilità. I risultati altrui motivano le prove e i controlli. [Studio](https://www.sciencedirect.com/science/article/pii/S0304405X2030132X).

## Verifica e decisione

Stessi tre panieri, U44 e U74 riconciliate, dal 2 gennaio 2020 al 13 novembre 2026. Finestre fino al 1º luglio 2026, dal 1º luglio al 13 novembre, 2020–2023 e 2024–giugno 2026. Confrontare CAGR, drawdown e rendimento cumulato. Test separati con 30 pb, con una seduta di ritardo e con entrambi. Nel conto aggregato, 15 pb per lato su ciascuna gamba, due unità di costo fisso per operare su U44 e una per l’ETF ampio; al costo doppio anche questi ticket sono raddoppiati. Sulle 98 aperture TR verificare gli ordini ETF e controllare il guadagno perso nei rimbalzi. Pubblicare tutte le varianti. Stimare intervalli simultanei sul differenziale di CAGR degli 82 mesi tramite blocchi di sei mesi sincronizzati fra mercati e regole.

Conserviamo il criterio U74. Per candidare una regola comune chiediamo un MaxDD recente TR migliore, un MaxDD storico inferiore su tutti e tre i panieri e costo in CAGR non superiore a 2 punti su ciascuno. Riferire anche se migliora il risultato recente di U74 su TR. L’episodio del 2026 e il precedente studio sono già noti. L’esclusione di dati futuri in ogni singola decisione e il confronto cronologico non rendono nuovo lo storico.
