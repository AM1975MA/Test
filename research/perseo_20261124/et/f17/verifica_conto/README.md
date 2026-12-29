# F17 · Riconciliazione indipendente

Controllo per eventi adattato da F16. Si usano gli archivi di F06, F08, F13 Z e F17 senza importare il simulatore o le funzioni di previsione. Dalla radice di replica con le asserzioni di Python attive eseguire i comandi seguenti.

```bash
python3 -B f17/verifica_conto/collaudo.py
python3 -B f17/verifica_conto/verifica.py orig sim8 sim13r sim17 DEST TR USA EU
```

Per ogni area DEST riceve i riepiloghi dei conti e dei piani. Indicando tutte e tre le aree si ottiene anche `totali.csv`.

- Il collaudo riconcilia 24 conti storici simulati di Z, verifica gli intervalli di addebito e una trasmissione sintetica per ognuna delle 93 composizioni. Introduce 75 anomalie isolate in memoria e richiede di rilevarle tutte.
- Le dodici regole devono mantenere strumenti, pesi e quote di Z. Si verifica il codice giornaliero del criterio di esecuzione nell’ordine Z M S A B D V X Y R. Per N, C e P il diario deve coincidere con il piano trasmesso in ciascuna seduta fino alla vigilia della valutazione finale.
- Si ricalcolano le finestre mature con cinque sedute di embargo e il ripiego su Z se mancano dodici mesi o due rialzi forti. Per C e P è richiesto un risparmio medio su Z superiore a 10⁻¹², salvo il ripiego su Z. Si sommano le commissioni per mese di esecuzione e si dividono per il capitale iniziale mensile in c1, dando ugual peso alla media uniforme e a quella esponenziale con dimezzamento a dodici mesi. Per P il fattore cumulato dei mesi forti già maturi deve essere almeno il 99% di quello di Z sia in c1 sia in c2. Si ricontrolla anche il numero di candidati ammessi per P.
- Si controllano 128 conti per ciascuna regola e area, cioè 31 composizioni per quattro scenari e quattro ripartenze del catalogo. Con H, Z e fra ogni coppia si confrontano movimenti e saldi fino alla prima potenziale esecuzione diversa, incluso il saldo di apertura di quella seduta. Una differenza di codice giornaliero interrompe il prefisso anche se non ha comportato un ordine diverso.
- Ogni saldo di apertura è ricostruito da cassa, titoli e distribuzioni accantonate con scarto assoluto inferiore a 0,0000001 unità monetarie. Si verificano prezzi, commissioni, quantità intere, capienza, cassa disponibile prima delle vendite, tetti di acquisto, stop, protezione del passivo, uscite residue e rientri. Si ricontrollano le metriche e i sottoperiodi.

Restano esterni i modelli, i punteggi usati per scegliere fra candidati ammessi, le richieste non eseguite e il motivo del ridimensionamento dei singoli ordini. La riconciliazione non certifica la disponibilità storica delle informazioni o le condizioni effettive del broker.
