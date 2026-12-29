# F13 · Verifica indipendente dei conti

La verifica riprende la contabilità per eventi di F12 e ricostruisce le istruzioni F13 dal diario, senza importare il simulatore, i selettori o gli stimatori. Dalla radice di replica con Python 3.12, NumPy e asserzioni attive eseguire

```bash
python3 -B f13/verifica_conto/collaudo.py
python3 -B f13/verifica_conto/verifica.py orig sim8 sim11 sim13 DEST TR USA EU
```

Per la curva EJ (H) è richiesta anche `sim3`, nella cartella che contiene `sim8` oppure indicata dalla variabile `F13_SIM3`. Si può specificare una sola area. Ogni esecuzione scrive due CSV per area. Con tutte e tre le aree si produce anche `totali.csv`.

- **Collaudo.** 48 conti T e Q di F11 con 15 perturbazioni di commissione, prezzo, quantità, giorno e saldo. Su 93 composizioni si verifica anche il caso limite senza interventi e con tutti i piani a pari merito. Sui tre cataloghi si introducono altri 21 errori nei piani, nei selettori e nella data di rientro. Il collaudo richiede di riconoscerli tutti.
- **Istruzioni.** Si verifica l'identità del primo ETF attivo, la conservazione della riserva esplicita, l'esposizione passiva e la corrispondenza delle modifiche con i segnali mensili registrati. I primi due segnali settimanali devono cadere sulla prima seduta della settimana nel mese corretto. Per V si controllano anche i pesi attivi effettivi prima delle difese. La conservazione del primo ETF non implica che l'importo investito in quel titolo resti invariato.
- **Obiettivo congiunto.** A ogni apertura mensile si ricalcolano P, G e N dalle sole curve c1, con maschera ricavata da H, esiti conclusi da almeno cinque sedute, soglie di numerosità, ordine di preferenza e protezione degli eccezionali di P. Si confrontano le opzioni scelte e i piani giornalieri sino alla vigilia dell'ultima valutazione.
- **Conti.** 14 varianti per 31 composizioni e quattro scenari, più quattro ripartenze del catalogo per variante. Si richiede parità con H e T degli eseguiti fino alla prima seduta influenzabile da istruzioni diverse, del saldo fino alla sua apertura inclusa. Si controllano anche prefissi fra varianti collegate.
- **Contabilità.** Si verificano prezzi, quote intere, copertura, costi, capienza, disponibilità della cassa prima delle vendite, tetti di peso, stop, protezione del passivo, uscite residue e rientri. Si ricostruisce il saldo a ogni apertura da cassa, titoli e distribuzioni accantonate con scarto assoluto inferiore a 0,0000001 unità monetarie. Si confrontano anche le metriche complessive e dei sottoperiodi.

I segnali e le serie di ingresso sono assunti dagli archivi. Non si ricostruiscono le richieste prive di eseguito o tutte le riduzioni temporanee del piano. Le quotazioni aggiuntive rispetto a F06 sono quelle del pannello F08. La replica non certifica disponibilità sul broker, liquidità storica, prezzi disponibili in tempo reale o eseguiti reali.
