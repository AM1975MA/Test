# ET202A · Uso e replica

## Lettura su dati propri

Il prototipo è locale e non invia ordini. Dalla cartella che contiene et202, con Python, NumPy e pandas installati, usare ad esempio la seguente riga.

```bash
python et202/aggiorna.py chiusure.csv 2026-10-26 risultati --inizio 2023-01-01
```

Dare un CSV separato da virgole, con intestazione, prima colonna di date locali ISO ordinate e uniche, poi una colonna per ogni ISIN univoco. Prezzi di chiusura rettificati e osservati con punto decimale. Lasciare vuoti i dati mancanti. Una riga per ogni seduta del mercato, nessun fine settimana sintetico. Conservare tutti i ticker e lo storico per intero a ogni aggiornamento. Servono almeno 64 sedute prima della prima lettura e un calendario completo fino alla vigilia, da verificare alla fonte. Il programma non scarica dati e non riconosce autonomamente se manca un’intera seduta. Specificare la prima apertura locale della settimana. Le righe da quella data in poi vengono ignorate. Lo stato viene ricostruito dal giorno iniziale, che va tenuto fisso.

Il registro mostra anche gli esclusi, gli indicatori Z e la prima lettura debole. Il file ammessi riporta D, il file movimenti gli ingressi e le uscite. Una sospensione conserva lo stato e azzera gli acquistabili. File datati riscritti se si ripete la medesima data nella stessa destinazione. Nello ZIP, tmp202/lista_TR.csv e universo_TR.csv si riferiscono all’ultima lettura storica. Le serie dettagliate sono nelle tre matrici lista_AREA.npz. Il rapporto HTML permette di sfogliare TR senza installazione.

## Replica completa in cartella vuota

Predisporre una cartella lab con et202 e la cartella sorella input. [FONTI.txt](FONTI.txt) elenca percorsi e impronte degli input privati. ET201 contiene i piani e il motore TR. Conservare i nomi degli archivi. Non sovrapporre altre elaborazioni. Ambiente Linux con Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++, unzip e sha256sum. Da lab eseguire le righe seguenti.

```bash
bash et202/replica.sh
python et202/test_aggiorna.py
```

Il primo comando ricostruisce matrici, conti L, P e D2 e confronta le impronte di 17 tabelle aggregate, quattro CSV di dettaglio e del rapporto HTML. Il secondo verifica il prototipo su TR, EU, USA, incluse le sospensioni e l’invarianza al troncamento. Con lo ZIP già estratto, sha256sum --quiet -c et202/SHA256SUMS verifica la copia consegnata. I file binari ricostruiti possono differire fra versioni di librerie. I file privati restano nella Library. Identificatori numerici dei ticker negli eseguiti riferiti alle colonne delle rispettive matrici, conti j da 0 a 89 e catalogo 90, più 91 per Q o 182 per D.
