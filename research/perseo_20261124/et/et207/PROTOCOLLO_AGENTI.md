# Perseo · Istruzioni per ripetere la verifica di liquidità

Da applicare con il registro unico di progetto. Ogni incarico rimane separato dalla decisione del coordinatore. Nessun accesso al conto o invio di ordini. Non condividere identificativi personali.

1. **Storico.** Prima dei risultati annotare modello, capitale, istante del segnale, piano effettivamente disponibile, origine e date dei dati. Separare le 82 decisioni mensili dalle revisioni. Un disaccordo fra previsione salvata e riprodotta va localizzato, senza correggere retroattivamente la previsione. Controllo di riferimento con C, CM, AM, A.
2. **Dati.** Per ogni ISIN distinguere ammissione al catalogo, quotazione di sede esterna, prezzo eseguibile nell’app alla quantità voluta, eseguito. Registrare valuta, sede, lato, ora con fuso, quantità e prezzo. Un volume giornaliero noto a fine giornata non decide l’acquisto all’apertura. Una proposta non costituisce esecuzione. Tenere separati acquisti e vendite, stop, rifiuti e parziali.
3. **Conto.** Conservare due conti affiancati per gli stessi segnali. Il primo usa i dati storici. Il secondo usa i prezzi e le quantità riscontrati con un residuo in cassa esplicito. Prezzo medio di eseguito ponderato per le quantità. Per il costo di esecuzione in pb, usare 10.000 × segno × (prezzo eseguito / prezzo medio denaro-lettera alla decisione − 1), segno positivo in acquisto, negativo in vendita. Aggiungere i costi espliciti una sola volta. Per le quantità inevase misurare anche il costo opportunità fino alla decisione successiva. Congelare i dati prima di osservare l'esito.
4. **Revisione.** Riprodurre il conto dai movimenti indipendentemente da chi ha costruito la variante. Verificare assenza di leva, saldi, stop, date, dati mancanti e commissioni. Pubblicare primo disaccordo e quota di controvalore coperta. Non aggregare sedi o istanti diversi come se fossero una singola offerta.

## Casi di controllo già disponibili

- I profili devono distinguere 95 ISIN di C da 139 dell’unione C e A. I 90 sottopanieri contengono ulteriori ISIN.
- Con 10.000 € iniziali la verifica C U-A senza tetto deve produrre 482 ordini e 70.193,45 € finali. P stress 484 e 42.662,35 €. Confondere il solo margine di cassa con l’1% sui volumi invalida il confronto.
- Le 7 eccedenze Xetra e le 7 di Stoccarda hanno intersezione vuota. Nessuna autorizza a marcare un ordine come eseguito o ineseguito dal broker.
- Consegnare separatamente dati verificati, ipotesi e criticità. Non trasformare una vittoria storica o una soglia di stress in regola operativa.
