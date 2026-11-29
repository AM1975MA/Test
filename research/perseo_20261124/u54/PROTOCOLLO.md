# Perseo U54 · Quando riacquistare lo stesso ETF dopo uno stop

29 novembre 2026. Protocollo fissato prima dei replay U54. Il riferimento è U44 locale al commit `1c4d5017b8f466058dec7d87da6ff8ee1673847d`. Si usano gli stessi cataloghi USA149, EU165 e TR1846, con periodo comune 2 gennaio 2020–apertura del 1º luglio 2026. La domanda è se trattenere brevemente in liquidità la quota già liberata dallo stop migliori il rientro sullo stesso ETF.

## Politiche

- **U44** applica il primo rientro consentito da SHOCK_DEPTH e lo stesso nastro dei target U44 usato in U53.
- **ATTESA_1** rinvia di una seduta l'acquisto dopo l'apertura di rientro U44.
- **ATTESA_3** rinvia di tre sedute.
- **CONFERMA_1_3** può riacquistare da una a tre sedute dopo l'apertura U44. Rientra alla prima apertura in cui l'ultima variazione giornaliera disponibile è positiva e superiore a quella del riferimento del paniere. Alla terza seduta scatta la scadenza. Servono due chiusure osservate sia per l'ETF sia per il riferimento. Lo scenario di ritardo informativo usa una chiusura in meno.

L'evento è il tentativo effettivo di riacquistare un ETF primario azzerato da uno stop, con sblocco confermato e peso positivo. Se ci sono più ETF ammissibili, si rinvia quello con la quota più grande. Non si richiede la rosa di alternative U53. La quota iniziale resta nel saldo cash del motore e le altre quote lorde sono conservate. Il riacquisto usa il peso che il motore U44 prescrive alla nuova apertura. L'attesa si conclude anche se scatta un nuovo piano mensile o il peso primario si annulla. Un nuovo piano mensile può comprare l'ETF secondo le regole ordinarie. Si gestisce al massimo un rinvio per volta. Durante il rinvio l'ETF primario non può essere acquistato prima del rilascio. Se lo stesso ETF compare nella quota difensiva, il rinvio si chiude e il motore esegue il proprio piano. L'apertura osservata è richiesta per iniziare il rinvio e per attribuire un riacquisto eseguibile. Se manca una quotazione richiesta al rilascio, il motore U44 mantiene la propria gestione delle aperture mancanti e il primo ordine effettivo viene registrato a parte. Nessuna soglia viene calibrata.

## Confronti e decisione

Si eseguono i quattro scenari U53. I conti continui rilevano le opportunità dal proprio stato. Stop, quote effettive, costi e liquidità evolvono contabilmente. I replay appaiati partono dallo stesso stato pre-ordine U44 e applicano un solo rinvio. I due orizzonti sono 5 e 21 sedute. Si registra l'età dello stop, la profondità, la data effettiva d'ordine e il contributo dei mesi migliori. Si verificano parità delle dodici curve U44, riconciliazione contabile, parità dei rami senza intervento e invarianza del segnale rispetto ai prezzi non ancora osservabili.

Il confronto di conto primario è su CAGR e MaxDD nei quattro scenari e in tutti i panieri, con intervalli simultanei a blocchi di sei mesi e sensibilità senza i tre contributi mensili maggiori. Per attribuire un vantaggio al segnale di conferma servono esiti appaiati positivi a 21 sedute contro U44 e contro entrambi i ritardi fissi. Il confronto appaiato riporta anche l'effetto omettendo i tre episodi migliori. La selezione dei rientri usa un solo episodio per apertura e riporta quanti orizzonti si sovrappongono. Lo storico riutilizzato è una prova di sviluppo. La regola U53 per l'Europa resta candidata alla verifica prospettica con identità, prezzi e stato U44 documentati alla data.
