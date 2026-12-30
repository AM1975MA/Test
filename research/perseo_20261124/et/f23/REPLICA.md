# Replica di F23

30 dicembre 2026. La [prova principale](https://github.com/AM1975MA/Test/blob/b8dfce3753d99b822c9c7964357f53a9dfc25f02/research/perseo_20261124/et/f23/PIANO.md) precede il calcolo. La [diagnosi aggiuntiva](https://github.com/AM1975MA/Test/blob/da0318bf47c5598817b51c0467de5b9eed7afb86/research/perseo_20261124/et/f23/DIAGNOSI.md) è stata definita dopo aver letto E. Nessun aggiornamento degli ingressi di F22. Il confronto non costituisce un nuovo campione.

## Archivi

La cartella f23 contiene programmi e statistiche aggregate. Il pacchetto privato Perseo_F23.zip contiene anche i tracciati sim23, la verifica supplementare sim23x, Perseo_F23.html, Perseo_F23_log.png e CONTENUTI.sha256. Le impronte [principali](privati.sha256) e [supplementari](doppia/privati.sha256) si riferiscono ai file prodotti in questa esecuzione. Le versioni di librerie e i metadati dei file possono cambiare le impronte di una rigenerazione. Verificare anche la corrispondenza numerica.

Per controllare il pacchetto già estratto, dalla cartella che contiene f23 e sim23, usare `sha256sum --quiet -c CONTENUTI.sha256`. Il rapporto HTML è autonomo. La replica da zero richiede anche i 13 [archivi di origine](archivi.sha256) privati. Lavorare in una nuova cartella con la sola directory f23. Esportare ARCHIVI con il percorso assoluto della cartella che li contiene. Ambiente usato Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e Matplotlib 3.10.8.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash f23/ripristina.sh "$ARCHIVI"
for m in TR USA EU
do
  python3 -B f23/rami.py "$m"
  python3 -B f23/apprendi.py "$m"
  python3 -B f23/conto.py "$m"
  python3 -B f23/audit/verifica.py orig sim8 sim13r sim17r sim23 "tmpver23/$m" "$m"
done
python3 -B f23/audit/collaudo.py
python3 -B f23/audit/unisci.py sim23 tmpver23 f23/audit
python3 -B f23/revisione/maturazione.py
python3 -B f23/diagnostica.py
python3 -B f23/tempi.py
python3 -B f23/stallo.py
python3 -B f23/revisione/stallo.py --confronto
python3 -B f23/analisi.py
bash f23/doppia.sh
python3 -B f23/grafico.py
python3 -B f23/esplora.py
```

Per collaudare la vista con Node.js, Playwright e Chromium impostare CHROMIUM sul percorso del binario e avviare `node f23/test.cjs`. Sono state verificate le 720 configurazioni generate per 393 e 1.120 pixel di larghezza. Le curve HTML sono mensili, il grafico statico è giornaliero. Si usano solo aggregati e nessuna dipendenza esterna nel rapporto.

## Come leggere i risultati

- [rami.py](rami.py) riparte dallo stato di g alla prima asta utile. Le alternative modulano tutto il cambiamento attivo. Attendere limita il piano per massimo cinque aste con le interruzioni già previste. Sono possibili eseguiti parziali. Non è un confronto tra due ETF detenuti immutati per 63 sedute.
- [collettivo.py](collettivo.py), [stima.py](stima.py) e [apprendi.py](apprendi.py) producono le stime. Gli esiti sono raggruppati per mese del piano per addestrare e per mese dell’asta per descrivere le proposte. I campioni includono la parte disponibile per ogni orizzonte. Stime e conteggi sono stati ricalcolati su sei tagli dei cataloghi. I conti deterministici sulle metà possono riutilizzare un tracciato solo dopo aver verificato la coincidenza di tutte le decisioni sul percorso.
- [Audit dei conti](audit/README.md) e [revisione delle stime](revisione/README.md) descrivono i limiti dei riscontri. I sette confronti sulle proposte includono C isolata. La sigla H di F23 indica il controllo a 26 ingressi. I mesi forti sono definiti con H storico di F07.
- [diagnostica.py](diagnostica.py) riporta i risultati comuni di cambio intero rispetto all’attesa e le decisioni in punti base di capitale di vigilia. K26 applica il medesimo stimatore di C isolata ai soli 26 ingressi. La colonna stato uguale a distanziate richiede 21 sedute fra aste successive per evitare la sovrapposizione degli intervalli di rendimento. Il Brier confronta la probabilità di vantaggio strettamente positivo con l’esito binario. I quantili pubblicati sono medie dei quantili condizionati per proposta.
- [tempi.py](tempi.py) aggiunge un controllo esplorativo dopo il primo risultato. Allena direttamente la variazione tra 5 e 21 con gli stessi ingressi C e i soli esiti maturi a 21. La differenza fra due previsioni con scadenze distinte usa invece tutti gli esiti maturi per ciascuna scadenza. La scomposizione dell’errore tiene il termine incrociato.
- [doppia.sh](doppia.sh) riutilizza le stime e cambia una sola condizione. In sim23x e nelle tabelle doppia/stallo, misure e totali, E è la variante supplementare X. Le sette altre regole sono copie di controllo. [contrasto.py](contrasto.py) confronta le misure e verifica che X riduca solo in presenza di entrambe le condizioni. Nei file azioni, costi, mensili, annuali e nei grafici viene usato il nome X.
- In [quadro](risultati/quadro.csv), ord47 conta solo gli ordinari dei primi 47 mesi, 44 su TR. Il costo normalizzato è la somma delle spese mensili rapportate al saldo iniziale di ciascun mese. Lo stallo usa il massimo storico anche nella finestra del triennio. Le prime 62 sedute di ogni fase sotto il massimo non contano come stallo. Le bande su meno di 24 mesi hanno solo valore descrittivo.
