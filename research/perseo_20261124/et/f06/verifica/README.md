# Verifica dei conti, delle uscite e dei rientri F06

29 dicembre 2026 · Verifica distinta dai programmi di simulazione. La base F05 è conservata nella [revisione di confronto](https://github.com/AM1975MA/Test/tree/b00ed830475866fdd208f74c12218728b552421f/research/perseo_20261124/et/f05). Il [programma di controllo](verifica.py) non importa i motori di F05 o F06. I risultati si riferiscono agli eseguiti simulati sui conti dei tre cataloghi e delle 90 metà, con prove brevi e controlli fra strategie sui soli cataloghi interi. Comprendono ripetizioni su dati comuni.

## Esito per blocco

| Fase | Conti | Saldi | Movimenti | Allarmi | Uscite urgenti in sospeso alla fine |
|---|---:|---:|---:|---:|---:|
| F06 · [TR](verifica_TR_test.csv) · [USA](verifica_USA_test.csv) · [EU](verifica_EU_test.csv) | 2.844 | 4.772.948 | 2.751.702 | 100.988 | 403 |
| F06B · [TR](verifica_TR_extra.csv) · [USA](verifica_USA_extra.csv) · [EU](verifica_EU_extra.csv) | 2.856 | 4.781.560 | 2.791.347 | 95.918 | 160 |
| F06C · [TR](verifica_TR_rischio.csv) · [USA](verifica_USA_rischio.csv) · [EU](verifica_EU_rischio.csv) | 1.224 | 2.049.240 | 1.015.534 | 39.669 | 70 |
| Totale | 6.924 | 11.603.748 | 6.558.583 | 236.575 | 633 |

Coincidono con F05, movimento per movimento e saldo per saldo, tutti i 408 percorsi C. L'errore massimo di ricostruzione dei saldi dell'intero esercizio è sotto 1,17 × 10⁻¹⁰ unità monetarie. Gli eseguiti rispettano il volume cumulato, il limite di acquisto e le disponibilità. Il margine più basso su TR per gli acquisti eseguiti, valutati al prezzo limite più commissioni, è circa 0,0000101 €. Arrotondamenti e impegni effettivi del broker possono modificare l'esito.

## Riscontri distinti

- **Conti.** Riscontro delle date e dei dati dei piani con le serie sottostanti. Valorizzazione prima degli ordini a ciascuna apertura, con dividendi maturati tenuti separati su TR. Riscontro di quantità intere, commissioni, nessuna posizione negativa, nessun saldo di cassa negativo fuori dalla tolleranza, raccordo tra acquisto e nome attivo nel piano ritardato, costi, CAGR e calo massimo. Sulle operazioni eseguite la chiusura di riferimento coincide con l'ultima disponibile secondo il controllo separato. Per la copertura della cassa considero i soli eseguiti a limite, senza usare i proventi della stessa seduta.
- **Stop e coda.** Dalle quote residue e dalle vendite per stop ricostruisco il portafoglio dopo i movimenti ordinari e prima degli stop. Per E e relative estensioni uso il prezzo di apertura solo se la posizione parte da zero. Per gli incrementi rimane la chiusura di riferimento. La distanza dipende dal piano applicato e dalla data ritardata. Confronto gli allarmi, il prezzo di vendita, il tetto di volume cumulato, la parte da rinviare e le uscite successive giorno per giorno fino a esaurimento o fine del periodo. Le attivazioni con coda possono avere anche un eseguito parziale immediato. Le 633 uscite urgenti residue sono posizioni ancora da completare su traiettorie ripetute. L'ultima apertura serve solo a valorizzare il conto.
- **Rientri.** Ricalcolo la condizione di recupero dai prezzi e dalla performance relativa al riferimento, usando le date delle chiusure osservate. Classifico separatamente scadenze, conferme valide e premature. Le 2.154 riammissioni premature riguardano solo C, con 494 casi TR, 1.214 USA e 446 EU. Una riammissione non implica un acquisto eseguito. Nessun acquisto risulta anticipato rispetto all'autorizzazione della variante. Su E e derivati nessuna nuova posizione è già oltre la barriera all'acquisto. Restano possibili perdite successive durante la seduta.
- **F06C.** Su EJ ricalcolo gli avvisi e controllo l'assenza di acquisti durante il blocco. Su EK verifico il prezzo della vigilia contro il primo acquisto della posizione per ciascun aumento. Su EX verifico al massimo due posizioni anche contando insieme quelle della vigilia e i nuovi ingressi. Sui cataloghi controllo inoltre giorni, titoli, quantità già presenti e prezzo dei rinvii registrati. I file dei confronti puntuali su un singolo ingresso TR sono esterni al conteggio.

## Limiti

La verifica parte dai piani già costruiti. Non ristima la scelta dei nomi e dei pesi e non ricostruisce tutte le richieste che non hanno prodotto eseguiti. Per le metà gli allarmi e gli sblocchi sono ricostruiti e verificati nei conteggi e negli effetti sugli ordini. Per i cataloghi, che hanno il giornale degli eventi, verifico anche data, strumento e livelli di ciascuna attivazione e riammissione. Si contano 6.432 sedute-titolo in posizione senza un'apertura osservata, di cui 408 TR e 6.024 EU, con valorizzazione riportata secondo il relativo archivio. Il volume finale è osservabile solo dopo la seduta. Una barra giornaliera non prova la sequenza, la liquidità o il prezzo effettivo ottenibile sul mercato. La verifica di coerenza dei conti non dimostra l'efficacia fuori campione.

## Replica

Impostare W sulla radice privata di lavoro F03, U sulla cartella con piani, esiti, eventi, saldi e ordini F06, R su tmp05/run del fascicolo F05, V sulla cartella di questa verifica e O su una nuova directory di uscita. Usare percorsi assoluti. Python 3.12, NumPy e pandas con asserzioni attive.

```bash
set -eu
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for blocco in test extra rischio
do
  for area in TR USA EU
  do
    python3 -B "$V/verifica.py" "$W" "$U" "$R" "$O" "$area" "$blocco"
    diff "$V/verifica_${area}_${blocco}.csv" "$O/verifica_${area}_${blocco}.csv"
  done
done
python3 -B "$V/totali.py" "$O"
```
