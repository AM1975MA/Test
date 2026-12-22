# ET202B · Uso e ripristino

## Esplorare le liste

Aprire Perseo_ET202B.html in un browser con JavaScript per consultare le 148 settimane storiche TR e filtrare per stato, simbolo, ISIN o nome. Il punteggio è arrotondato a cinque decimali per la vista. Le ammissioni si calcolano a piena precisione. La lista è storica. I CSV in tmp202b includono ammessi_TR e universo_TR per l’ultima lettura, dieci_TR per le graduatorie mensili e piani_TR per le coppie. Le matrici dei permessi sono documentate in [LISTA.md](LISTA.md).

## Ricalcolo su altri dati

Con Python, NumPy, pandas e SciPy, dalla cartella che contiene et202b, preparare queste fonti coerenti con il progetto.

- chiusure.csv e aperture.csv con una riga per seduta effettiva del mercato. Prima colonna di date locali ISO ordinate, una colonna per ticker univoco. Intestazioni uguali, prezzi rettificati e realmente osservati nella medesima unità, vuoto se mancante. Nessuna interpolazione. Controllare calendario e presenza della vigilia alla fonte.
- graduatorie.csv con colonne data,nota_il,ticker,posizione. Una riga per ogni ETF classificato nella graduatoria ORIG dell’area. data coincide con la prima seduta del mese. nota_il deve attestare la disponibilità precedente al piano. Posizione 1 per il migliore. Conservare tutti i candidati, anche esclusi.
- Fornire lo storico dall’inizio di un mese, nel progetto gennaio 2020, per includere tutti gli esiti disponibili. Mantenere fissa la data di avvio delle letture. Aggiornare le serie complete e indicare la prima seduta della nuova settimana. I dati della seduta stessa e quelli successivi sono ignorati.

```bash
python et202b/aggiorna.py chiusure.csv aperture.csv graduatorie.csv 2026-10-26 risultati --inizio 2023-01-01
```

Il comando ricostruisce le letture ed esporta tre CSV datati, registro, ammessi e movimenti. Ripetendo la stessa data nella stessa destinazione si sostituiscono i CSV. Non scarica quotazioni, non genera le previsioni, non invia ordini. La sola funzione per gli aggiornamenti usa le matrici passate in ingresso. La prova automatica richiede le fonti archiviate e il selettore ET182.

## Replica completa

In una cartella lab vuota copiare et202b. Nella cartella sorella input ripristinare gli archivi privati secondo [FONTI.txt](FONTI.txt), verificando i nomi e le impronte. L’archivio ET202A è il predecessore. Usare Linux, Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++, unzip e sha256sum. Da lab eseguire il comando seguente.

```bash
bash et202b/replica.sh
```

Il primo stadio recupera le fonti, prepara le liste, ricostruisce coppie, pesi, avvisi, prezzi nominali e conti e genera le metriche. Il secondo esegue le diagnosi, la revisione, le prove dello strumento su input interi e troncati e il confronto delle impronte di 26 tabelle aggregate, sette CSV privati e HTML. I prezzi originali e i registri simulati restano privati. Indice dei conti 0–89 per i panieri e 90 per il catalogo, poi aggiungere 91 per R e 182 per B.

Per verificare direttamente la copia estratta dall’archivio, usare sha256sum --quiet -c et202b/SHA256SUMS dalla cartella di estrazione, prima di rigenerare file. Una replica può produrre binari diversi su altre piattaforme.
