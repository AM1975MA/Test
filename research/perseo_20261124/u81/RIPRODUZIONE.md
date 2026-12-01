# Riprodurre U81

Usare la stessa radice di lavoro ricostruita per U76–U80. Occorrono Test, gli archivi storici, review_src, i pacchetti di esecuzione U45–U47, le cache work76, i punteggi U78 in work78/full e nei due checkpoint datati, e il conto di riferimento work78/accounts/COMPACT125/TR. Le dipendenze Python sono quelle di U80 (incluso SciPy). L'assenza di aggiornamenti nella fase iniziale o di un'apertura reale rimane gestita dal genitore.

```bash
U81=/percorso/al/clone/Test/research/perseo_20261124/u81
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1

# Prima costruire le previsioni locali. Gli esiti futuri entrano solo negli script di valutazione.
for spec in 'U76 USA' 'U76 EU' 'U76 TR' 'U78 TR' 'U78 USA'; do
    read -r p m <<< "$spec"
    python "$U81/segnali.py" "$m" "$p"
    for cut in 2023-06-15 2026-10-15; do
        python "$U81/segnali.py" "$m" "$p" --until "$cut" --out "work81/$cut"
    done
    if [[ "$m $p" != 'USA U78' ]]; then
        python "$U81/taratura.py" "$m" "$p"
        python "$U81/taratura.py" "$m" "$p" --inerzia --out work81/inerzia
        for cut in 2023-06-15 2026-10-15; do
            python "$U81/taratura.py" "$m" "$p" --until "$cut" --out "work81/calibrati/$cut"
        done
    fi
    if [[ "$m" != EU ]]; then
        python "$U81/segnali.py" "$m" "$p" --grezzo --out work81/grezzo
    fi
done
python "$U81/valuta81.py" --solo-segnali
python "$U81/valuta_taratura.py" --solo-segnali

for spec in 'U76 USA GLOBALE' 'U76 EU GLOBALE' 'U76 TR GLOBALE' 'U78 TR LOCALE'; do
    read -r p m s <<< "$spec"
    for arm in GENITORE AVVERSO PUNTUALE CONFERMA; do
        python "$U81/conto81.py" "$m" "$p" "$arm" "$s"
    done
    for arm in FISSO_PARI TARATO TARATO_ATTIVO; do
        python "$U81/conto81.py" "$m" "$p" "$arm" "$s" --scores work81/calibrati/full --out work81/calibrati/accounts
    done
    python "$U81/conto81.py" "$m" "$p" INERZIA "$s" --scores work81/inerzia --out work81/calibrati/accounts
    for cut in 2023-06-15 2026-10-15; do
        python "$U81/conto81.py" "$m" "$p" AVVERSO "$s" --until "$cut" --scores "work81/$cut" --out "work81/prefix/$cut"
        python "$U81/conto81.py" "$m" "$p" TARATO "$s" --until "$cut" --scores "work81/calibrati/$cut" --out "work81/calibrati/prefix/$cut"
    done
done
for spec in 'U76 EU LOCALE' 'U76 TR LOCALE' 'U78 TR GLOBALE' 'U76 EU SOLO_USA' 'U76 TR SOLO_USA' 'U78 TR SOLO_USA'; do
    read -r p m s <<< "$spec"
    python "$U81/conto81.py" "$m" "$p" AVVERSO "$s"
done
for spec in 'U76 LOCALE' 'U76 SOLO_USA' 'U78 GLOBALE' 'U78 SOLO_USA'; do
    read -r p s <<< "$spec"
    python "$U81/conto81.py" TR "$p" PUNTUALE "$s"
done
for p in U76 U78; do
    python "$U81/conto81.py" TR "$p" GREZZO GLOBALE --scores work81/grezzo
done
python "$U81/valuta81.py"
python "$U81/valuta_taratura.py"
python "$U81/diagnostica.py"
```

I lavori di produzione vengono eseguiti sugli archivi di ricerca con prezzi rettificati, senza richiedere LSEG. Il formato di prezzo segue U76. Il paniere TR include le 1.846 linee storiche già disponibili. L'aggiunta di linee negoziate effettivamente in USD e l'applicazione della preferenza per accumulazione richiedono dati di classe e disponibilità del broker per data. Nessuna di queste estensioni è stata usata per generare il rendimento U81.
