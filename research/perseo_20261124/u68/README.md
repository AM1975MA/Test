# Perseo U68

Il [rapporto](RAPPORTO_PERSEO_U68.md) riporta i risultati individuali e per coppia. Il [protocollo iniziale](PROTOCOLLO.md) fissa la definizione di successo, il modello probabilistico, le condizioni selezionabili e la stima dell’incertezza. Il [protocollo della rosa](PROTOCOLLO_TOP10.md) fissa il secondo esperimento dopo l’esame della capacità retrospettiva delle rose della base.

## Riproduzione

Richiede Python 3, NumPy, pandas, SciPy e scikit-learn (versione usata 1.8.0), e le cartelle U64–U67 nel checkout. Dalla directory U68 eseguire:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python probabilita.py
python statistica.py
python rosa.py
python controllo.py
```

Per ricostruire gli input aggiuntivi dai prezzi U64, aggiungere a probabilita.py e controllo.py l'opzione --prezzi con il percorso al prices.npz di U64. FEATURE_EXTRA.npz include per famiglia e mese i due percentili di forza normalizzata, la quota di sedute in rialzo a 21 sedute, il segnale dei tre vicini e le due variabili di mercato. In mancanza di tre vicini confrontabili si imputa conferma 0,50. FIT.csv conta ogni caso. La classificazione sul quarto migliore segue il percentile centrato fra le osservazioni valide di U67. Entrata e uscita sono a chiusure successive al segnale e vengono spostate entrambe di una seduta nello scenario di sensibilità.

PREVISIONI.csv riporta i nomi, le probabilità del modello, le due etichette valutate e il cluster per ogni mese e ritardo. Per la riga BASE, p_A e p_B sono le probabilità del nuovo modello applicate ai nomi scelti dalla base. Il modello originale non produce tali probabilità. Per la curva di calibrazione aggregare CALIBRAZIONE.csv sommando numeratori e denominatori. Le colonne decile rappresentano intervalli assoluti di probabilità 0,00–0,10 ecc. TASSI.csv contiene successi grezzi e percentuali per operatività continua, soglia e condizione congelata. La prima verifica inizia il 2 gennaio 2024 e finisce con il ciclo di ottobre 2026, concluso il 2 novembre. Il risultato parziale di novembre è escluso. I 26 cicli di sviluppo maturi al segnale del 29 dicembre 2023 determinano la condizione per il 2024. SCELTA_CONDIZIONE.csv documenta il limite di tempo e ogni regola candidata.

ORACOLO.csv e ORACOLO_DETTAGLIO.csv rendicontano l’ipotetico selettore con conoscenza del futuro. In assenza di due cluster distinti in una rosa l'intero mese dà zero successi sul denominatore di calendario, in analogia al veto cash. Nei mesi con esiti mancanti sono indicate le due ipotesi limite. Per costruzione il limite descrive la disponibilità di due famiglie in cluster diversi e non una graduatoria acquistabile con un punteggio già noto. DISCRIMINAZIONE_ROSA.csv misura l'AUC per data soltanto se esistono entrambi i tipi di esito. CASO_CLUSTER.csv calcola esattamente il controllo casuale sulle famiglie valutabili senza considerare indipendenti i due cluster.

Controlli di integrità: confronto con tutte le coppie U67 e relativi esiti a entrambi i ritardi, assenza di famiglie o cluster duplicati, verifica indipendente dei massimi per rosa, due stime su prefissi cronologici e confronto dei segnali ricostruiti dai soli prezzi anteriori al taglio informativo.

[Validazione temporale e origine mobile](https://otexts.com/fpp3/tscv.html) · [Ricampionamento a blocchi per serie temporali](https://otexts.com/fpp3/bootstrap.html)
