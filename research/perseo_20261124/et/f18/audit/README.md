# Verifica dei conti F18

Il controllo usa il calendario F06, le barre di F08, le distanze da W31 e i piani ed eseguiti conservati per F13 Z, F17 g e F18. Il calcolo per eventi deriva dal verificatore del supplemento F17 e non importa il motore di simulazione. Dalla radice della replica eseguire con le asserzioni attive

```bash
python3 -B f18/audit/collaudo.py
python3 -B f18/audit/verifica.py orig sim8 sim13r sim17r sim18 f18/audit TR USA EU
```

Per ripetere soltanto il controllo su Z e g usare `solo-controlli` al posto di `sim18` e scegliere un’altra cartella di uscita. Sono richiesti gli archivi dei piani, dei saldi e degli ordini. Se presenti, i CSV degli esiti permettono un ulteriore riscontro delle statistiche finanziarie.

## Cosa viene ricalcolato

- [Totali per area e regola](totali.csv). A partire dagli eseguiti, il controllo ottiene gli intervalli di possesso, la cassa precedente all’asta, gli stacchi e il valore delle quote in apertura. Verifica ciascun saldo con tolleranza assoluta inferiore a 0,0000001 unità locali. Ogni regola comprende 31 composizioni per quattro scenari e quattro ripartenze del solo catalogo nel 2024.
- Riconciliazione di quote intere, commissioni, limiti di partecipazione, divieto di finanziare gli acquisti con le cessioni della stessa asta, prezzo massimo di acquisto, ritardi, stop, uscite residue e conferme di rientro. Per il limite sulle quantità si usa il tetto del piano, ridotto in caso di allarme sistemico acuto. Non si ricostruiscono tutte le richieste rimaste senza eseguito né tutti i giorni di difesa successivi.
- Controlli strutturali sulle differenze dei piani e confronto dei saldi e degli ordini nel prefisso comune a Z e alle varianti F18, inclusa la ricomposizione di P. La regola g ha facoltà di rinviare singole tranche anche a parità di pesi e perciò è esclusa dal confronto dei prefissi.
- [Misure dei cataloghi e numero di metà che superano i dieci criteri](misure.csv). Il filtro dei mesi forti deriva da H c1 nell’archivio F06. I rendimenti composti sono ricalcolati moltiplicando i rapporti tra saldi. I costi sono le somme delle commissioni rapportate al saldo iniziale di ciascun mese, in punti percentuali. Le colonne ord22 e ord47 usano le finestre comuni, con numero di mesi ordinari locale riportato in n22 e n44. A parità esatta un controllo supera sei criteri su dieci perché per due rendimenti e due costi è richiesto un miglioramento stretto.
- [Collaudo](collaudo.csv). In ciascuna area 17 perturbazioni artificiali introdotte in memoria alterano saldi, prefissi, ordini o istruzioni del piano. Si controllano anche le commissioni dei mesi sui due intervalli.

La verifica è condizionata alle barre e ai piani congelati. Non certifica la disponibilità storica sul broker, l’eseguibilità reale né l’indipendenza statistica del campione.
