# L03 · Preparazione della verifica futura

Stato del 20 dicembre 2026. Nessun piano futuro acquisito. Nessun avvio di raccolta, ordine o modifica del motore. I mesi del 2024–26 servono solo allo sviluppo. Non riempire a posteriori le date scoperte per farle passare come prospettiche.

La procedura richiede P01 originale, con universo, classi, calendario, segno ET90 e correzioni ET130 ricostruibili alla data. L'utilità dei dati e la marca temporale del deposito sono da verificare separatamente. Una data dichiarata dal produttore o l'orologio locale da soli non dimostrano l'esistenza di una previsione prima dell'apertura.

## Prima della prima apertura

Per il singolo paniere in esame produrre in un percorso nuovo due CSV UTF-8 separati da virgola, decimali con punto. Il primo contiene tutti e soli gli ETF idonei allo stesso istante, con due titolari. Il secondo contiene un'unica riga con il numero di ETF idonei e lo stato ET130. Nessun rendimento futuro.

```text
market,date,ticker,f7,p,down,sign,asof_utc,open_utc
market,cut,last,weight,n,asof_utc,d0,d1,d2,d3,d4,d5,d6,d7,d8,d9
```

Usare USA, EU o TR. Date in formato AAAA-MM-GG. Orari ISO 8601 con offset UTC. f7 booleano. p e down sono probabilità non condizionate, sign è la quota positiva fra gli estremi. cut è il primo giorno del trimestre, last l'ultima maturazione ammessa, strettamente precedente. weight è il peso storico ET130 scelto fra 0, 0.5 e 1. I residui per fascia derivano dai soli mesi maturi. Per la trasformazione continua si usano gli stessi parametri, come in freeze.py. Verificare anche la provenienza dell'universo, della stima e dei dati di chiusura. Il codice controlla la forma e le date, non può certificare il fornitore.

```bash
python et174/forward.py verifica
python et174/forward.py registra piano.csv stato.csv previsione.csv
```

Depositare piano, stato e previsione con l'impronta SHA-256 prima dell'apertura. La data verificabile del deposito deve precedere quella del mercato. Conservare eventuali esclusioni con motivo. Non alterare pesi né titoli.

## Dopo la maturazione

Unire per tutte le chiavi una misurazione di esito P01 completo. relative è la differenza di rendimento aritmetico dalla mediana dei rappresentanti al successivo piano, in frazioni. Non rimuovere le righe non valide. Usare l'impronta di 64 caratteri ricavata dal deposito.

```text
market,date,ticker,end_utc,valid,relative
```

```bash
python et174/forward.py misura previsione.csv IMPRONTA esiti.csv misura.csv
```

Confronti Brier appaiati per mese fra ET90 (A0), ET130 (A1) e continuo (A2), prima sull'universo e quindi sui titolari. Mantenere le bande simultanee di ET174 A sui mesi comuni. Meno di 24 mesi resta descrittivo. Concordare durata e criterio finale prima di avviare la nuova prova. La robustezza di L03 non autorizza da sola un cambio dei pesi.
