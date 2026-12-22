# ET204 · Verifica indipendente dei pesi

[Protocollo](PIANO.md) · [Codice indipendente](verifica_pesi.py) · [Verifiche per piano](out/audit_pesi.csv)

Eseguire `python et204/verifica_pesi.py` dalla radice dopo la costruzione dei piani. Il controllo non importa il generatore ET204. Usa prezzi, osservabilità e calendario originari, le graduatorie F29, i dati di ET202B e i piani congelati di ET203 come punti di confronto.

**Esito positivo.** Tutti i 111 piani corrispondono alla regola depositata. Su 195.741 righe giornaliere per variante, lo scarto assoluto massimo sul singolo peso è zero per V e 2,22 × 10⁻¹⁶ per F, entro la tolleranza di 2 × 10⁻¹². Ho confrontato anche la storia precedente al primo piano. A e C coincidono con ET203. Per V e F restano invariati identificativi, calendario, avvisi, modalità e presenza delle singole gambe. La somma dei pesi di ciascun obiettivo non supera quella di C.

## Informazioni disponibili alla decisione

Ho ricostruito la sequenza delle letture settimanali, le sospensioni per copertura e la qualità Q a partire dalle ultime 64 sedute idonee. Per ciascuna lettura ho ricalcolato il numero degli esiti e il punteggio storico da graduatorie datate e variazioni tra aperture osservate. Entra soltanto un esito maturato prima della lettura. Il massimo scarto assoluto dai punteggi archiviati è 8,33 × 10⁻¹⁷. Per il rango uso i punteggi archiviati, così gli ex aequo restano quelli della fonte.

Il calendario dei piani coincide con gli eventi archiviati. In TR si contano 43 piani in 34 mesi, inclusi nove aggiuntivi. EU e USA ne hanno 34 ciascuno. I valori di Q e il punteggio provengono dall'ultima lettura valida alla data del piano. Le 63 differenze logaritmiche impiegano esclusivamente chiusure C finite e positive con entrambi gli estremi osservati, fino alla vigilia del piano. Per la sola ricostruzione di Q resta valida la maschera specifica di ET202B.

## Copertura e attivazione

| Area | Piani | Minimo ETF idonei al rango | Vettori attivi | Gambe neutre per non idoneità | Minimo rendimenti | Righe per variante | V diverse da C | F diverse da C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TR | 43 | 870 | 4.062 | 23 su 7.920 | 55 | 65.520 | 35.066 | 64.518 |
| EU | 34 | 122 | 3.397 | 11 su 6.435 | 61 | 65.520 | 17.306 | 62.479 |
| USA | 34 | 74 | 3.463 | 115 su 6.538 | 63 | 64.701 | 33.352 | 61.655 |

Ogni vettore di pesi attivi distinto è contato una sola volta entro il singolo piano e paniere. Nessuno richiede il dimezzamento per storico corto. Le righe per variante contano separatamente tutte le sedute dal primo piano, sul catalogo e sui 90 panieri. Una differenza di peso superiore a 10⁻¹² su almeno una gamba conta una riga modificata. Più righe possono rappresentare lo stesso obiettivo invariato. Queste frequenze non misurano il numero di ordini.

## Perimetro

Il controllo riguarda i pesi obiettivo prima delle protezioni. L'eventuale ridistribuzione di O_7, i vincoli del conto e gli eseguiti simulati possono cambiare il rischio effettivo. Il 20% è la soglia annualizzata di una stima storica congelata a ogni piano. Restano i limiti del catalogo retrospettivo e della fonte dei prezzi rettificati.
