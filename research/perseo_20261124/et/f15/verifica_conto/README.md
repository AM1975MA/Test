# F15 · Verifica indipendente dei conti

La verifica adatta il riconciliatore per eventi di F14. Usa gli archivi di mercato, i piani decisi, i movimenti simulati e i saldi. Non importa il simulatore, i selettori o le previsioni. Dalla radice della replica, con le asserzioni di Python attive, eseguire i comandi seguenti.

```bash
python3 -B f15/verifica_conto/collaudo.py
python3 -B f15/verifica_conto/verifica.py orig sim8 sim13r sim15 DEST TR USA EU
```

Per ogni area DEST riceve i riepiloghi conti e piani. Indicando tutte e tre le aree si ottiene anche `totali.csv`.

- Il collaudo usa 72 conti F13 di Z, J e K per i tre cataloghi, verifica la parità fra candidati su 93 composizioni e simula tagli proporzionali e passivi validi. Introduce in memoria 60 errori isolati su saldi, movimenti, piani, maturazione e selettori. Si richiede la rilevazione di tutti.
- I titoli e i pesi di ogni strategia devono coincidere con Z. Per gli specialisti si controllano la prima settimana ammissibile, la costanza del segnale sulle sedute settimanali idonee, la riserva e la dose. W e X riducono la quota indice di 25 punti se presente. Gli altri specialisti riducono proporzionalmente entrambe le componenti di un quarto. Il controllo verifica la subordinazione dei tagli e la coerenza del veto comune di R, M e X.
- P, G e N vengono ricostruiti separatamente dalle curve interne c1 di Z e dei dieci specialisti. Si controllano cinque sedute di embargo, numero e termine dei mesi maturi, mesi forti, ammissibilità, parità, scelte mensili e trasmissione giornaliera fino alla vigilia dell'ultima valutazione.
- Per ciascuna delle 13 regole si verificano 128 conti per area, 31 composizioni per quattro scenari e quattro ripartenze del catalogo. Con H e con Z si confrontano saldi e movimenti fino alla prima possibile esecuzione diversa, incluso il saldo di apertura di quella seduta. Si verificano anche prefissi fra varianti.
- Il riscontro ricostruisce da cassa, quote detenute e distribuzioni accantonate ogni saldo di apertura con scarto assoluto inferiore a 0,0000001 unità monetarie. Verifica prezzi, commissioni, quantità intere, capienza, cassa disponibile prima delle vendite, tetti di peso, stop, protezione del passivo, uscite residue e rientri. Confronta le metriche complessive e dei sottoperiodi.

Restano esterni il calcolo delle previsioni e la verifica delle versioni dei prezzi disponibili a ciascuna data. Il controllo non ricostruisce le richieste prive di eseguito o tutte le riduzioni temporanee del piano. Le verifiche sui dati F08 non certificano la disponibilità storica sul broker, la liquidità effettiva o esecuzioni reali.
