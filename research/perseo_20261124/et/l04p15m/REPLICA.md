# L04P15M · Esecuzione e dizionario

Estrarre l’archivio mantenendo la cartella p15m. Eseguire i comandi dalla sua directory superiore. Versioni in versions.txt. I nomi delle colonne dei file di audit loss01, loss1, loss_one, loss_ten indicano le quattro penalità 0,01 / 0,1 / 1 / 10 in ordine.

## Punteggi sui file congelati

```bash
sha256sum -c p15m/manifest.sha256
sha256sum -c p15m/locked.sha256
python p15m/score.py
python p15m/diagnostics.py
```

La sottocartella p14 include i mercati settimanali aggregati necessari a verificare le parità e a ricostruire le probabilità. Per ricalcolare le probabilità a partire dai dati aggregati eseguire anche il ciclo seguente prima dei punteggi.

```bash
for ar in TR USA EU; do python p15m/fit.py "$ar"; done
```

## Dalle fonti originali

Per rigenerare anche i pannelli aggregati e i mercati delle rose, affiancare gli originali privati di EQ17, L04P10 e i relativi estratti indicati in input.sha256. I file pannelli sono i tre NPZ di EQ17, priv2 contiene le tre matrici con date, names, X e bits di L04P10. Conservare una copia dei file congelati per i confronti. In un ambiente diverso confrontare le probabilità con tolleranza 1e−10 prima di accettare eventuali differenze di serializzazione. L’audit controlla le impronte del run originale.

```bash
sha256sum -c p15m/input.sha256
for ar in TR USA EU; do
  python p15m/data.py "$ar"
  python p15m/fit.py "$ar"
done
python p15m/audit.py
python p15m/score.py
python p15m/diagnostics.py
```

## Lettura

- *_data contiene famiglie, copertura, variabili ed esito M2. *_locked contiene previsioni senza esito. Collegare su area, index e t distinguendo mode. *_audit registra limiti temporali e scelta interna. I valori cut, train_end e val_end sono posizioni delle sedute EQ17. Le scadenze ammesse devono essere strettamente inferiori a cut.
- R indica i rendimenti. G indica il giorno, V la volatilità e P la partecipazione. I aggiunge interazioni, C stima il segno direttamente. Freq è la frequenza dei rialzi già osservati, Day la frequenza per giorno, Flat la costante 0,50. all indica il catalogo, ex l’indice che esclude i gruppi candidati.
- metrics riporta un voto per data. BA e richiami sono frazioni. tn sono ribassi corretti, false_alarm sono rialzi classificati come ribassi. day0 è lunedì, day4 venerdì. joint combina prima volatilità e poi partecipazione con 1 sopra soglia. same_dates usa le date settimanali con modello giornaliero. P14 usa il modello settimanale con parità esatta.
- bands, monthly e gates riportano errore del riferimento meno errore del modello e criteri. contrasts confronta il guadagno fra fasce. rates confronta le frequenze osservate. paired misura il vantaggio del settimanale sul riferimento indicato. ties conserva pM originale, weeklyP ricalcolata e due convenzioni di soglia. matched confronta i modelli sulle stesse chiusure settimanali dopo il riscontro L04P16.
- roses contiene i rendimenti delle 90 rose a ogni data ammissibile. basket e basket_summary riepilogano la sensibilità. checks e coverage documentano controlli e date mature. Nessun risultato è un rendimento di conto.
