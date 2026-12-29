# F12 · Verifica indipendente dei conti

La verifica riprende la contabilità per eventi di F11 senza importare il simulatore o gli stimatori. Con Python 3.12, NumPy e asserzioni attive, dalla cartella con gli archivi estratti eseguire

```bash
python3 -B f12/verifica_conto/collaudo.py
python3 -B f12/verifica_conto/verifica.py orig sim8 sim11 sim12 DEST TR USA EU
```

Per le curve H e I è richiesta anche `sim3`, nella cartella che contiene `sim8` oppure indicata dalla variabile `F12_SIM3`. Si può specificare una sola area. Ogni esecuzione scrive due CSV per area. Con tutte le aree si produce anche `totali.csv`.

- **Collaudo.** 48 conti T e Q di F11. Si alterano separatamente commissione, prezzo, quantità, giorno e saldo su copie in memoria di T per ciascuna area. Sono richiesti 15 rilevamenti.
- **Piani.** I pesi devono coincidere con T. Si confrontano i dieci piani di graduatoria con le coppie già stimate e si verificano le sostituzioni di P, S, U, O e l'incremento dell'indice in Y. Lo stallo è ricostruito dalle 63 aperture precedenti. Per M, F e N si ricalcolano scelte e disponibilità cronologica dai saldi c1 senza leggere i voti originali. Si confrontano il diario mensile e tutte le istruzioni fino alla vigilia dell'ultima valutazione.
- **Conti.** 18 varianti per 31 composizioni e quattro scenari, più le quattro ripartenze del catalogo per variante. Si richiede parità con H e T degli eseguiti fino alla prima seduta influenzabile da istruzioni diverse, del saldo fino alla sua apertura inclusa. Si controllano anche prefissi fra varianti collegate.
- **Contabilità.** Si verificano prezzi, quote intere, copertura, costi, capienza, disponibilità della cassa prima delle vendite, tetti di peso, stop, protezione del passivo, uscite residue e rientri. Si ricostruisce il saldo a ogni apertura da cassa, titoli e distribuzioni accantonate con scarto assoluto inferiore a 0,0000001 unità monetarie. Si confrontano anche le metriche complessive e dei sottoperiodi.

Le previsioni in ingresso sono assunte dagli archivi. Non si ricostruiscono le richieste prive di eseguito o tutte le riduzioni temporanee del piano. Le quotazioni aggiuntive rispetto a F06 sono quelle del pannello F08. La replica non certifica disponibilità sul broker, liquidità storica o eseguiti reali.
