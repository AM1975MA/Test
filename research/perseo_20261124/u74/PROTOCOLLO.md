# U44 con riserva temporanea di liquidità

## Ipotesi

Su Trade Republic due coppie diverse hanno perso insieme a settembre e ottobre 2026, senza stop registrati. Una parte del calo si è distribuita tra più sedute. Testiamo se dimezzare il capitale affidato a U44 durante queste discese limita la perdita, quanto costa nei rimbalzi e se l'effetto si ripete negli altri due mercati.

## Regola fissata prima del calcolo

Per ogni mercato si segue in parallelo il patrimonio U44 originale, comprensivo dei suoi costi. Alla prima apertura della settimana si usa **l’ultima apertura della settimana precedente**. Se il valore è almeno l’8% sotto il suo massimo mobile di 63 sedute ed è sotto la media semplice a 20 sedute, si trasferisce in liquidità il 50% del patrimonio. Se, mentre si è in difesa, il riferimento torna sopra la media a 20 sedute, si reinveste tutta la liquidità alla prima apertura della settimana successiva all’osservazione. Si negozia solo al cambio di stato. Nei giorni intermedi quote e liquidità sono mantenute, perciò l’esposizione può allontanarsi dal 50%. All'avvio si attende una finestra di 63 osservazioni. Liquidità infruttifera. Nessun fit e nessun parametro diverso per mercato.

Il modello di conto detiene quote contabili della strategia U44 netta e liquidità, parte da 10.000 e paga sui trasferimenti altri 15 punti base più due unità di commissione per cambio di stato (due ordini stimati). Gli strumenti e i segnali interni U44 sono quelli della sua simulazione originale. La ricostruzione valuta un dimensionamento esterno, con costi incrementali stimati. Non costituisce un replay degli ordini ETF del conto ridimensionato.

## Confronti

- Tre panieri U44, stesse sedute tra riferimento e variante in ciascun mercato. Finestra dei precedenti 82 cicli dal 2 gennaio 2020 al 2 novembre 2026 e prolungamento completo comune fino all’ultima apertura verificabile su tutti e tre. Mostrare a parte luglio–ultimo giorno, compreso novembre incompleto.
- Vantaggi e costi delle singole difese. Controllo a esposizione media simile con quota costante mensilmente ribilanciata. La quota di controllo è stimata ex post e serve solo all’attribuzione.
- Sensibilità al 6% e 10%, ritardo di una seduta, commissioni raddoppiate (anche nel riferimento U44) e quattro ticket per trasferimento. Soglia principale sempre 8%.
- Verifica temporale su prefissi e ricostruzione indipendente del conto. Bootstrap mensile appaiato a blocchi di sei mesi per il differenziale di CAGR dei 82 cicli completi. Le bande sono descrittive per mercato. Il tratto da luglio, già visto nella diagnosi, è retrospettivo.
- Per considerare la promozione generale cerchiamo un drawdown recente TR più contenuto, un drawdown massimo storico inferiore in tutti i panieri e nessuna perdita di CAGR storico superiore a due punti percentuali in alcuno. La decisione riguarda la protezione del capitale.
