# Perseo U80 · Kalman e capacità predittiva

**Decisione.** U76 resta il riferimento comune. Per Trade Republic U78 COMPACT125 resta la candidata di ricerca. Il Kalman sui punteggi ha migliorato la precisione della coppia europea e ridotto il suo drawdown storico. Il rendimento economico sul periodo completo è sceso in tutti i panieri quando si filtrano anche i leader USA. La sovrapposizione locale a U78 TR rimane esplorativa.

## Rendimento dei conti

Dal 2 gennaio 2020 al 13 novembre 2026, 83 decisioni per paniere. CAGR annuo in valuta del conto, con commissioni di 15 punti base per lato più 1 per ordine, prima delle imposte. Rosa dei primi dieci locali U76, o graduatoria originaria quando i candidati sono insufficienti. Il filtro del punteggio USA si propaga ai portafogli in euro attraverso le repliche U76.

| Segnale | USA | Europa | TR |
|---|---:|---:|---:|
| U76 | 44,93% | 21,74% | 22,38% |
| Kalman sui ranghi mensili | 27,29% | 20,34% | 19,24% |
| Media esponenziale sui ranghi | 30,98% | 23,71% | 24,11% |
| Trend a 21 sedute da prezzi filtrati | 41,43% | 18,61% | 19,09% |
| Stesso trend da prezzi grezzi | 37,60% | 16,56% | 16,59% |
| Regressione predittiva con coefficienti dinamici | 33,58% | 19,94% | 20,59% |
| Stessa regressione con coefficienti costanti nel modello di stato | 37,67% | 17,61% | 19,70% |

Il Kalman sui prezzi migliora il CAGR rispetto allo stesso trend grezzo di 3,83 punti USA, 2,05 Europa e 2,50 TR. Tutti e tre gli intervalli appaiati al 95% includono zero. Anche la versione filtrata ha un CAGR inferiore a U76 in ciascun mercato. L'estensione con regressione dinamica stima direttamente il rango del mese successivo: supera il controllo statico in Europa e TR e perde negli USA. Entrambe le regressioni aggiornano i coefficienti stimati con gli esiti maturati. Il modello statico assume coefficienti sottostanti costanti. [Conti, periodi, costi e drawdown](results/CONTI.csv) · [Confronti appaiati](results/CONFRONTI_APPAIATI.csv)

## Forecast primario

La precisione dei primi due è la frazione dei due ETF migliori a consuntivo nella rosa di dieci che la coppia scelta ha individuato. Il confronto include solo mesi completi con tutti gli esiti e usa esattamente gli stessi candidati per U76 e Kalman. L'intervallo simultaneo al 95% considera i tre panieri con diecimila bootstrap appaiati a blocchi circolari di sei mesi.

| Paniere | Mesi | U76 | Kalman sui ranghi | Variazione in punti | Intervallo simultaneo in punti |
|---|---:|---:|---:|---:|---:|
| USA | 82 | 24,39% | 25,00% | +0,61 | −7,93 / +9,15 |
| Europa | 75 | 26,67% | 30,67% | +4,00 | −3,71 / +11,71 |
| TR | 82 | 20,73% | 22,56% | +1,83 | −4,14 / +7,80 |

Negli USA il Kalman riduce dal 78,4% al 54,3% la quota di posizioni della coppia che cambiano da un mese al successivo. Lo Spearman nella rosa scende da 0,070 a 0,015 e il rendimento lordo medio della coppia da 3,71% a 3,17% al mese. Il filtro conserva più a lungo i leader precedenti. In Europa lo Spearman passa da 0,079 a 0,085, la precisione sui nuovi vincitori dal 25,44% al 31,58% e il drawdown del conto da −32,18% a −25,83%. Il rendimento lordo medio della coppia europea passa però da 2,15% a 1,97% al mese. Un nuovo vincitore è un ETF tra i due migliori a consuntivo della rosa del mese che non apparteneva ai migliori due della rosa precedente. [Metriche di ranking](results/RANKING.csv) · [Previsioni mensili](results/FORECAST_MENSILI.csv.gz) · [Intervalli della prova primaria](results/INTERVALLI_PRIMARI.csv)

## Quanto conta il trasferimento USA

Mantenendo esattamente i leader USA di U76 e filtrando solo il ranking locale, il CAGR passa dal 21,74% al 21,01% in Europa e dal 22,38% al 21,19% su TR. L'effetto USA è importante per il risultato complessivo, ma la sola correzione locale U76 non migliora i due CAGR.

Applicando il medesimo filtro **direttamente ai punteggi locali U78 COMPACT125**, con gli stessi leader USA di U78 su tutte le 83 date, il CAGR TR passa dal 24,10% al 24,56% a 15 pb e dal 18,61% al 18,98% a 30 pb. La precisione locale sale dal 20,12% al 22,56% sugli stessi 82 mesi. Il massimo drawdown a costo ordinario passa da −32,26% a −32,22%. Il guadagno di CAGR a 15 pb ha un intervallo descrittivo al 95% da −10,22 a +9,24 punti. Sostituendo il solo differenziale del miglior mese (febbraio 2021) con zero, la differenza di CAGR diventa −1,94 punti. È una sensibilità a percorso dato. Nel periodo 1º luglio–13 novembre 2026 il rendimento cumulato passa da −5,13% a −7,73% e il drawdown da −15,01% a −20,52%. [Conti di attribuzione](results/ATTRIBUZIONE_LOCALE.csv) · [Ranking locale](results/FORECAST_LOCALE.csv) · [Parità dei leader USA e verifica degli ordini](results/CONTROLLI_LOCALI.csv)

## Sequenza temporale e riproduzione

Il filtro di livello stima le varianze con osservazioni che precedono il dato da filtrare. L'osservazione corrente aggiorna il livello prima dell'apertura di esecuzione. Il modello predittivo dinamico apprende solo dopo la maturazione del rendimento futuro, con verifica stretta della data. I registri consentono di ricostruire decisioni, punteggi e strumenti selezionati. Le regole di esecuzione e di scelta delle repliche sono quelle di U76, con riaddestramento del veto per il percorso di ciascun conto. Il test copre le linee storiche già disponibili. L'ampliamento alle linee negoziate in USD e la preferenza per una classe ad accumulazione richiedono dati storici idonei. Restano i limiti U76 sulla disponibilità dei dati e del broker alla data, le soglie ereditate e il riutilizzo dello stesso storico.

I tagli 15 giugno 2023 e 15 ottobre 2026 riproducono previsioni e parametri dei sei metodi e i conti del filtro mensile primario fino al taglio. Sono riconciliati gli acquisti e i NAV dei 36 conti principali ai due costi e dei sei conti di attribuzione. Per il filtro primario a 15 pb gli acquisti verificati sono 391 USA, 286 Europa, 377 TR. [Controlli temporali](results/CONTROLLI_TEMPORALI.csv) · [Verifiche acquisti](results/VERIFICA_ACQUISTI.csv)

Usare la radice di lavoro ricostruita per U76 e U78, con le cache verificate in work76, i punteggi U78 in work78/full e i relativi conti in work78/accounts. Il protocollo primario precede le prime simulazioni. L'estensione predittiva e l'attribuzione locale sono state definite e registrate separatamente nel corso dello studio. [Protocollo](PROTOCOLLO.md) · [Estensione](ESTENSIONE.md) · [Controllo locale](ATTRIBUZIONE.md) · [Metodo di filtraggio](https://www.statsmodels.org/stable/statespace.html)

```sh
U80=/percorso/al/clone/Test/research/perseo_20261124/u80
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in USA EU TR; do
    python "$U80/filtri.py" "$m"
    python "$U80/dinamico.py" "$m"
    for cut in 2023-06-15 2026-10-15; do
        python "$U80/filtri.py" "$m" --until "$cut" --out "work80/$cut"
        python "$U80/dinamico.py" "$m" --until "$cut" --scores "work80/$cut" --out "work80/dlm_$cut"
    done
done
for m in USA EU TR; do
    for v in K_RANGO EMA_RANGO K_PREZZO MOM_GREZZO; do python "$U80/replay80.py" "$m" "$v"; done
    for v in DLM DLM_STATICO; do python "$U80/replay80.py" "$m" "$v" --scores work80/dlm; done
    for cut in 2023-06-15 2026-10-15; do
        python "$U80/replay80.py" "$m" K_RANGO --until "$cut" --scores "work80/$cut" --out "work80/prefix/$cut"
    done
done
python "$U80/attribuzione.py" EU
python "$U80/attribuzione.py" TR
python "$U80/attribuzione.py" TR --parent COMPACT125
python "$U80/valuta.py"
python "$U80/verifica_locale.py"
```
