# F11 · Verifica dei piani e dei conti

Il verificatore usa i prezzi, i piani e gli eseguiti simulati. Riprende la contabilità per eventi di F10 senza importare il simulatore. Dalla radice che contiene `orig`, `sim8`, `sim9`, `sim10`, `sim11` e `f11`, con Python 3.12, NumPy e asserzioni attive, eseguire

```bash
python3 -B f11/verifica_conto/collaudo.py
python3 -B f11/verifica_conto/verifica.py orig sim8 sim11 DEST TR USA EU
```

Per il secondo comando la variabile facoltativa `F11_RADICE_CONTROLLI` indica la cartella che contiene `sim9` e `sim10`. Si può passare anche una sola area. Ogni esecuzione scrive i CSV per area. Con tutte e tre le aree si ottiene anche `totali.csv`.

- **Collaudo.** Controllo preliminare con 48 conti J e G di F10. In ciascuna area si modificano separatamente commissione, prezzo, quantità, giorno e saldo su copie in memoria e si richiede che tutti i 15 errori siano rilevati. La parte strutturale usa un caso limite senza cambi di graduatoria. Non produce risultati F11.
- **Piani.** Il primo ETF e i pesi devono coincidere con EJ. La sostituzione del secondo è ammessa solo se entrambi i pesi sono positivi e il secondo non supera il primo. Si controllano costanza mensile delle quote di partenza, date disponibili per i passi settimanali, conservazione della riserva e coerenza dei rientri fra i piani che ricevono lo stesso segnale. Per L, N, O ogni mese deve coincidere interamente con almeno una delle alternative ammesse. Finché mancano dodici mesi maturi si ammette solo J. I conteggi dei mesi univoci indicano quando le istruzioni identificano una sola alternativa.
- **Conti.** Si richiedono 19 varianti, 31 composizioni, quattro scenari e una ripartenza aggiuntiva per il catalogo in ciascuno scenario. Per ogni conto si verificano gli eseguiti comuni con EJ e J fino alla prima seduta influenzabile da istruzioni diverse. Il saldo deve coincidere anche all'apertura di quella seduta. Si verificano anche i prefissi fra varianti collegate.
- **Riconciliazione.** Controlli di prezzi, quote intere, copertura, costi, capienza, disponibilità della cassa prima delle vendite, tetti di peso, stop, protezione del passivo, uscite in attesa e rientri. Il saldo a ogni apertura deriva da cassa, titoli e distribuzioni accantonate. Scarto assoluto richiesto inferiore a 0,0000001 unità monetarie. Si confrontano anche le metriche complessive e dei sottoperiodi.

Il riscontro assume le previsioni come dati di ingresso. Le verifiche strutturali non stimano la graduatoria e non attribuiscono una scelta univoca quando più piani coincidono. La contabilità non ricostruisce le richieste prive di eseguito o tutte le riduzioni temporanee del piano. Le quotazioni aggiuntive rispetto a F06 sono assunte dal pannello F08. La replica non certifica disponibilità sul broker, liquidità storica o eseguiti reali.
