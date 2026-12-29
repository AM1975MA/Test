# F14 · Riconciliazione indipendente dei conti

La verifica adatta il riconciliatore per eventi di F13. Non importa il motore, i selettori o gli stimatori. Dalla radice della replica, con Python 3.12, NumPy e asserzioni attive, eseguire

```bash
python3 -B f14/verifica_conto/collaudo.py
python3 -B f14/verifica_conto/verifica.py orig sim8 sim13r sim14 DEST TR USA EU
```

Per ogni area si generano due CSV di controllo. Specificando tutte e tre le aree si produce anche `totali.csv`.

- Il collaudo riconcilia 72 conti dei cataloghi J, K e Z di F13. Prova il caso di pari merito sulle 93 composizioni e introduce 36 errori in memoria tra piani, selettori, date, movimenti e saldi. Richiede che siano rilevati tutti.
- Si controllano il primo ETF, i pesi, le modifiche della quota passiva, la riserva, il secondo titolo e la precedenza della difesa. Per P, G e N si ricalcola la scelta mensile dalle curve interne c1 di Z, J, K e degli otto specialisti con embargo di cinque sedute. Si verificano le scelte nel diario e i piani trasmessi fino alla vigilia dell'ultima valutazione.
- Per ciascuna delle 11 varianti si controllano 128 conti per area, 31 composizioni per quattro scenari e quattro ripartenze del catalogo. Con H e con Z si confrontano movimenti e saldi fino al primo possibile effetto di una divergenza dei piani, saldo all'apertura di quella seduta incluso. Si confrontano anche prefissi tra varianti.
- Si verificano prezzi e commissioni, quantità intere, capienza, disponibilità della cassa prima delle vendite, tetti di peso, stop, protezione del passivo, uscite residue e rientri. Si ricostruisce il saldo a ogni apertura da cassa, titoli e distribuzioni accantonate con scarto assoluto inferiore a 0,0000001 unità monetarie. Si confrontano le metriche complessive e dei sottoperiodi.

Le previsioni, la graduatoria e i dati di mercato restano ingressi esterni. La verifica non ricostruisce le richieste prive di eseguito o tutte le riduzioni temporanee del piano. Le quotazioni aggiuntive rispetto a F06 sono quelle del pannello F08. La replica non certifica disponibilità sul broker, liquidità storica, prezzi disponibili in tempo reale o eseguiti reali.
