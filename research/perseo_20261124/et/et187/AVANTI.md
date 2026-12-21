# ET187 · Prossime osservazioni

**Stato al 21 dicembre 2026. Nessuna osservazione prospettica verificata.** La serie comune finisce all'apertura del 2 novembre 2026. I piani disponibili arrivano a ottobre. Verificati stato Perseo, cartella ETF, archivio originario, ramo Test e ricerca mirata di piani aggiuntivi. La verifica indipendente su nuove date resta aperta. Il controllo L03/P01 segue il suo protocollo separato.

## Cosa osservare

Mantenere selezione e rinnovi previsti dai piani, protezioni giornaliere e valutazione alla prima apertura locale della settimana. Se coincide con un piano si conta soltanto il piano. Sugli altri giorni registrare anche le astensioni, le stime mancanti e i motivi degli eventuali blocchi. In ogni confronto conservare tre conti di ricerca con gli stessi prezzi e stop. Confrontare DIN invariato con i soli sovrappesi tra titolari ammessi dal calendario O_7. Conservare anche O senza calendario per isolare il contributo di questo vincolo. P, RP e combinazioni con la difesa restano diagnosi separate. Il registro conserva il segnale e il lato simulabile. Ogni conto necessita poi di un proprio stato dei vincoli e di una propria contabilità. Il piano operativo resta invariato. Nessun ordine automatico.

## Dati e controllo

Prima dell'apertura servono un piano originario con titolari, orario e ricevuta antecedente alla sua applicazione, stato del conto e dei vincoli, dati disponibili alla chiusura precedente, calendario locale, storia di idoneità, versione del modello e delle soglie, impronte degli input e delle previsioni. Le date del calendario previste per la maturazione servono al registro, mai al calcolo di P, O o della regola di calendario. In caso di evento inatteso conservare con l'esito anche la rettifica datata del calendario. Una lettura incompleta va documentata come mancante, senza sostituire i valori con zeri. Non ricostruire segnali mancanti dopo l'apertura.

Lo strumento registro.py riceve segnali già calcolati. Controlla schema, probabilità, scadenze e impronte, rifiuta inserimenti tardivi e scrive due file distinti senza sovrascrivere. La prima registrazione usa orari UTC e l'orologio locale al momento di scrivere. Occorre conservare separatamente una ricevuta indipendente della registrazione prima dell'apertura. Il programma controlla il riferimento e la coerenza temporale dichiarata. L'autenticità del documento, il calendario, il deposito esterno e la qualità degli input richiedono riscontro alla fonte. Il controllo formale da solo non apre lo studio prospettico e non è un raccoglitore automatico.

```bash
python -B et187/registro.py prima lettura.json /percorso/privato
python -B et187/registro.py dopo esito.json /percorso/privato /percorso/privato/AREA_CONTO_AAAAMMGG.prima.json
python -B et187/test_registro.py
```

Campi del JSON di ingresso e del documento di esito definiti nelle funzioni pre e post. Esempi esclusivamente sintetici nei test. Importi e rendimenti in frazioni. Per l'esito usare sei patrimoni DIN alle aperture dall'origine alla quinta successiva, scarti netti dell'azione isolata fino all'apertura dopo il ripristino, costi e ricevuta. I dati sintetici sono creati in una cartella temporanea e non entrano nelle statistiche. Prima di inferenze future fissare un orizzonte comune e un criterio finale. Nessuna promozione fondata sullo storico riutilizzato.
