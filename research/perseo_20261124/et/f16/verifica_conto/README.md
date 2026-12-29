# F16 · Riconciliazione indipendente

Il controllo adatta il riconciliatore per eventi di F15. Non importa il simulatore, i selettori o le previsioni. Dalla radice di replica con le asserzioni di Python attive e la cartella sim15b a fianco di sim16, eseguire i comandi seguenti.

```bash
python3 -B f16/verifica_conto/collaudo.py
python3 -B f16/verifica_conto/verifica.py orig sim8 sim13r sim16 DEST TR USA EU
```

Per ogni area DEST riceve i riepiloghi dei conti e dei piani. Indicando tutte e tre le aree si ottiene anche `totali.csv`.

- Il collaudo usa 48 conti realizzati in simulazione da Z e h, prova la trasmissione dei piani su 93 composizioni e introduce 69 perturbazioni isolate in memoria. Si richiede la rilevazione di tutte.
- Per a e o il piano deve replicare Z, per b, d ed e deve replicare h. Si verificano giornalmente entrambi gli indicatori, cassa separata e ottimizzazione. Per r, v e x si controllano la prima settimana ammissibile, la costanza settimanale sulle sedute idonee, la riserva, il taglio di 25 punti dalla sola quota indice e la subordinazione dei tagli.
- Per N, L, C e P si confrontano i diari con le sedute del mese fino alla vigilia dell'ultima valutazione. Si riscontrano cinque sedute di embargo, conteggi, ultima data e ritorno a Z in caso di storia insufficiente. Sui mesi forti di H c1 si verifica la compatibilità della scelta con il veto in c1 per C e in entrambi i ritardi per P.
- Si controllano 128 conti per ciascuna delle 12 regole e per area, 31 composizioni per quattro scenari e quattro ripartenze del catalogo. Con H, Z, h e fra ogni coppia di regole si confrontano movimenti e saldi fino alla prima esecuzione diversa possibile, incluso il saldo di apertura di quella seduta. Una differenza di modalità di finanziamento o ottimizzazione interrompe il prefisso.
- Ogni saldo di apertura è ricostruito da cassa, titoli e distribuzioni accantonate con scarto assoluto inferiore a 0,0000001 unità monetarie. Si verificano prezzi, commissioni, quantità intere, capienza, cassa totale precedente alle vendite, tetti di peso, stop, protezione del passivo, uscite residue e rientri. Si ricontrollano le metriche e i sottoperiodi.

Restano esterni il calcolo delle previsioni, i punteggi di selezione, i budget separati, l'ottimalità delle richieste, gli ordini senza eseguito e le versioni storiche dei dati. Questi controlli su una simulazione non certificano la disponibilità sul broker o le esecuzioni reali.
