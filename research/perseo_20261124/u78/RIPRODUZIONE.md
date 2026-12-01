# Riprodurre il confronto

Usare la cartella di ripristino U76 secondo [le istruzioni precedenti](../u76/README.md), con le sue tre cache di quotazioni in `work76` e i sorgenti storici delle decisioni in `review_src`. Il ramo U77 fornisce il valutatore presequenziale e le funzioni di riconciliazione. Occorre anche `EU_Original39_RH50_Checkpoint_20261031.zip`, nel percorso `inputs/` oppure `work78/input/` (incluse sottocartelle). Il codice verifica l'impronta SHA-256 di tutti e cinque gli archivi. La copia dell'archivio EU contiene anche i prezzi originali USA.

Il ricostruttore usa Python 3.12, pandas 2.2, NumPy 2.3 e scikit-learn 1.8. Se non ci sono i binari XGBoost, nella copia di lavoro temporanea viene eliminata la sola importazione del trainer XGBRanker, che non è richiamato dalla generazione delle feature. Lo schema e l'hash Git si verificano sul sorgente originale prima di questa modifica. Il modello che impara il contributo incrementale delle colonne è la regressione ridge di U77.

```sh
U78=/percorso/al/clone/Test/research/perseo_20261124/u78
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$U78/pannelli.py" setup
python "$U78/pannelli.py" bridge
for m in USA EU TR; do
    python "$U78/pannelli.py" "$m"
    python "$U78/pannelli.py" "$m" --until 2026-10-15 --out work78/panel_prefix
done
for m in USA EU TR; do
    python "$U78/ricerca.py" "$m"
    python "$U78/ricerca.py" "$m" --until 2023-06-15 --out work78/2023-06-15
    python "$U78/ricerca.py" "$m" --until 2026-10-15 --out work78/2026-10-15 --panels work78/panel_prefix
done
for m in USA EU TR; do
    for v in ML42 COMPACT125 CLUSTER12 TECNICHE8; do
        python "$U78/replay.py" "$m" "$v"
    done
    if [ "$m" != USA ]; then
        python "$U78/replay.py" "$m" ML42_LOCALE
        python "$U78/replay.py" "$m" COMPACT125_LOCALE
    fi
    for d in 2023-06-15 2026-10-15; do
        python "$U78/replay.py" "$m" ML42 --until "$d" --scores "work78/$d" --out "work78/prefix/$d"
    done
done
python "$U78/risultati.py"
```

**Lettura degli output.** In `CONTI.csv` i rendimenti sono in frazione e il drawdown ha segno negativo. I due costi sono in punti base per lato ai quali si aggiunge il ticket 1. `RANKING.csv` confronta la proposta prima del filtro e gli interventi effettivamente applicati sui soli mesi valutabili di ciascun modello. `IC_SIMULTANEI.csv` riporta l'informazione residua della previsione prima del filtro, con intervalli simultanei sui 4 gruppi × 3 panieri, bootstrap per blocchi di 6 mesi sincronizzati. In `INPUT_TOP10_*.csv.gz` i campi y e maturity sono etichette diagnostiche future. Il modello li usa per il training soltanto dopo maturazione. Le colonne source42 e source125 sono le date dei dati nativi. Le tre cartelle zippate EVIDENZE contengono i coefficienti, la graduatoria originale, quella proposta e quella applicata per strumento, oltre al portafoglio e agli ordini ML42. Gli acquisti hanno una motivazione anche nelle settimane di rientro e nella quota di diversificazione.
