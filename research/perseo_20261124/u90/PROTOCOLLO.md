# Perseo U90 · Pesi momentum dal gennaio 2020

Protocollo del 3 dicembre 2026, fissato prima del nuovo replay. Genitore U89 `2c9ad34d06d8708e2e3853f00baa73301c2f6949`. Domanda: applicare la stessa ponderazione dalle prime rotazioni del 2020 migliora il conto U75 netto in USA, Europa e Trade Republic? È un'estensione storica di una regola già esaminata. Il periodo successivo al 2021 è già stato utilizzato per valutare la ponderazione.

Alla rotazione mensile si usano i due ETF di U75 e il punteggio MOMENTO_TUTTE di U89. Per ciascun ETF si sommano i rendimenti logaritmici notte e seduta, ciascuno limitato a ±0,10, nelle ultime 63 sedute di calendario precedenti all'ordine. Servono almeno 50 osservazioni comuni valide. Finché entrambi hanno un peso base positivo, la coppia assegna 2/3 del proprio capitale al più forte e 1/3 all'altro. In caso di dati insufficienti o parità entro 1e-12 restano i pesi U75. Si conservano proposte e calendario della riserva U75 e si rieseguono stop, rientri, ordini e commissioni per titolo nel motore nativo. Il segnale non apre posizioni escluse dal portafoglio.

Confronto continuo all'apertura dal 2 gennaio 2020 al 13 novembre 2026. Riportare CAGR e MaxDD, e gli stessi valori nel 2020–21 e dal gennaio 2022, dividendo alla prima apertura del 2022. Prezzo di riferimento per i costi: 15 punti base per lato più una unità per ordine. Stress a 30 punti base e/o con un'apertura di ritardo secondo U89. Controllare NAV U75 contro il riferimento pubblicato e replica del vecchio avvio 2022 contro il conto U89, giorno per giorno. Intervallo descrittivo al 95% della differenza media mensile con 5.000 bootstrap appaiati a blocchi circolari di sei cicli completi.

Criterio economico storico ripreso da U89: almeno +2 punti di CAGR con peggioramento del MaxDD di al massimo 1 punto in ognuno dei tre panieri. Una promozione richiede anche stabilità e verifica su dati futuri. Nessuna taratura sul biennio aggiunto.

[Metodo U89 e input](../u89/RIPRODUZIONE.md) · [Ponderazione congelata](../u89/pesi_nativi.py) · [Motore U88](../u88/flussi/motore.py)
