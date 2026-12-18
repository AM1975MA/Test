# ET132 · Replica indipendente L07

18 dicembre 2026 · Da `et/` eseguire `python -B et132/review.py --score`. Il programma legge gli archivi originali senza importare i moduli di misura. La verifica delle classifiche può essere isolata con `--orders`.

**Esito.** L07 non supera la regola di avanzamento comune. Con blocchi di 3 e 6 mesi tutte le bande dei contrasti variabili comprendono zero. Con blocchi di 12 mesi, due bande USA sono interamente negative, L07 contro ET90 [−0,077903, −0,005193] e L07 contro VOL [−0,069794, −0,001067]. Il segnale dipende dalla lunghezza del blocco. In TR le graduatorie coincidono per tutti i 28 mesi dell’analisi.

| Paniere | Mesi dal 2024 | Δ NDCG@10 L07 − ET90 | Banda simultanea 95%, blocchi 6 | Δ senza i 3 mesi migliori | Ribassi in più nei primi 10, totale |
|---|---:|---:|---:|---:|---:|
| USA | 32 | −0,041548 | [−0,096228, +0,013132] | −0,061591 | −2 |
| EU | 30 | +0,033134 | [−0,074035, +0,140303] | −0,013164 | +1 |
| TR | 28 | 0 | Identità | 0 | 0 |

## Controlli

- Verificate le 60 impronte del manifesto ET131, le chiavi e la corrispondenza delle date con il primo piano mensile. Ricalcolate le volatilità relative su 63 sedute anteriori all’apertura e le etichette delle 170 scadenze complete, usando prezzi di apertura, volumi e mediana di tutti i rappresentanti validi. Quattro piani senza esito completo sono rimasti fuori dalla misura.
- Riprodotte 95 AUC per ciascuno dei quattro metodi, le 174 scelte storiche L07 secondo le sole scadenze già maturate a inizio trimestre e 232.120 posizioni per 58.030 rappresentanti idonei. Nessun recupero di posti mancanti dopo l’esito.
- Verificate le 680 righe mensili, le 6 tabelle dei passaggi e le 45 righe delle bande con tolleranza assoluta di 10⁻¹². Il calcolo alternativo somma gli sconti nelle posizioni occupate dai rialzi, raggruppa i punteggi per le parità in AP e AUC e conta le ripetizioni dei mesi nei campioni bootstrap sincronizzati. Le bande sono riferite ai contrasti variabili, con 12.000 estrazioni per ciascuna lunghezza di blocco.

## Calendario e limiti

Per EU la chiusura locale del 2 gennaio 2023, del 2 settembre 2024 e del 1º settembre 2025 precede l’apertura del piano ma segue la data `known` del piano originario. Escludendo dalla sola misura le due date del periodo principale, su 28 mesi EU il vantaggio rispetto a ET90 resta +0,031256. Rispetto a ORIG è circa +0,000006. Si tratta di una sensibilità aggiuntiva, senza nuova stima delle scelte. L’archivio riutilizzato consente una verifica di coerenza interna. Restano aperte disponibilità storica effettiva dei dati, rettifiche e rendimenti totali.
