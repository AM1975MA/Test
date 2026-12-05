# Perseo U105 · Tenuta del primo rimbalzo

Negli USA gli ETF che conservano una quota maggiore del primo rimbalzo mostrano un vantaggio nel ranking. Nel portafoglio U105 entrano due vincitori netti in più ed escono due perdenti netti rispetto a U103. Il CAGR netto passa dall’8,17% all’8,15%. In Europa e su Trade Republic, il coefficiente che il modello assegna al segnale resta a zero in tutti gli 82 mesi. U105 resta una verifica di ricerca.

## Confronto tra ETF simili

A ogni apertura mensile abbiamo confrontato ETF dello stesso paniere, nello stesso terzile di volatilità già depurata dal momentum e nello stesso terzile di momentum. La tabella mostra di quanti punti percentuali cambia la frequenza dei due esiti passando dal terzo con minore tenuta al terzo con maggiore tenuta. Le etichette sono i decili del rendimento all’apertura mensile successiva.

| Paniere | Tenuta osservabile, scelte possibili | Miglior decile 2020–23 | Peggior decile 2020–23 | Miglior decile 2024–26 | Peggior decile 2024–26 |
|---|---:|---:|---:|---:|---:|
| USA | 52,4% | +2,37 | −3,26 | +4,42 | −5,77 |
| Europa | 51,4% | −0,15 | +1,85 | −2,44 | −1,93 |
| Trade Republic | 52,2% | −0,16 | −0,19 | +0,87 | −0,71 |

Negli USA il confronto copre tutti gli 82 mesi. La differenza nell’intero periodo è +3,22 punti per il miglior decile e −4,30 per il peggiore. I rispettivi intervalli descrittivi al 95% vanno da −0,23 a +6,90 e da −8,16 a −0,40 punti. Per le sole scelte U103 i confronti USA tra ETF simili sono possibili in 45 mesi su 82, con appena 67 coppie equivalenti. Il 2024–26 è una verifica cronologica su anni già utilizzati nel progetto.

## Effetto sul portafoglio

Il confronto comprende 82 intervalli chiusi dal 2 gennaio 2020 al 2 novembre 2026. A novembre 2026 si osserva l’esito di ottobre. Tutti i modelli selezionano ogni mese il decile previsto, equiponderato, con ordini alle aperture e costi dello 0,15% per lato. I vincitori intercettati sono la quota del vero miglior decile presente nelle scelte, mediata per mese.

| Paniere | Vincitori U103 → U105 | CAGR netto U103 → U105 | Sostituzioni | CAGR netto U100 | CAGR netto U104 |
|---|---:|---:|---:|---:|---:|
| USA | 23,63% → 23,93% | 8,17% → 8,15% | 13 su 656 | 10,74% | 8,67% |
| Europa | 16,60% → 16,60% | 5,98% → 5,98% | 0 su 872 | 4,66% | 4,79% |
| Trade Republic | 18,97% → 18,97% | 6,67% → 6,67% | 0 su 6.099 | 6,24% | 9,00% |

Delle 13 sostituzioni USA, i titoli entrati comprendono 3 vincitori e 2 perdenti, quelli usciti 1 vincitore e 4 perdenti. Il totale passa da 155 a 157 vincitori e da 151 a 149 perdenti. La sostituzione con il maggiore impatto economico avviene nel maggio 2020. U105 sceglie UNG (−18,62%) al posto di XLB (+8,81%). Con ciascun ETF al 12,5%, l’effetto lordo sul portafoglio in quel mese è −3,43 punti. Per la differenza di CAGR USA fra U105 e U103 l’intervallo descrittivo al 95% va da −1,32 a +1,00 punti.

### USA anno per anno

| Anno di decisione | Mesi | Vincitori U103 → U105 | Rendimento netto del periodo U103 → U105 |
|---|---:|---:|---:|
| 2020 | 12 | 19,79% → 19,79% | 13,75% → 11,15% |
| 2021 | 12 | 22,92% → 22,92% | 18,15% → 19,84% |
| 2022 | 12 | 26,04% → 26,04% | 2,55% → 2,55% |
| 2023 | 12 | 17,71% → 17,71% | −19,76% → −19,22% |
| 2024 | 12 | 29,17% → 30,21% | 13,10% → 13,42% |
| 2025 | 12 | 21,88% → 21,88% | 2,75% → 2,11% |
| 2026 | 10 | 28,75% → 30,00% | 33,06% → 33,70% |

### Esclusione dell’anno migliore

Per ogni paniere si esclude per entrambi i modelli l’anno civile di inizio intervallo con il rendimento netto U105 più elevato. È un controllo sulla concentrazione del risultato. Ogni previsione conserva lo storico disponibile alla propria data.

| Paniere | Anno escluso | Vincitori U103 → U105 | CAGR netto U103 → U105 |
|---|---:|---:|---:|
| USA | 2026, 10 mesi | 22,92% → 23,09% | 4,27% → 4,17% |
| Europa | 2021 | 15,87% → 15,87% | 3,75% → 3,75% |
| Trade Republic | 2020 | 18,44% → 18,44% | 4,87% → 4,87% |

[Sintesi](risultati/sintesi.csv) · [Confronti annuali completi](risultati/annuali.csv) · [Ogni anno escluso a turno](risultati/esclusioni.csv) · [Diagnosi con intervalli](risultati/diagnosi.csv) · [Sostituzioni USA per ticker](risultati/sostituzioni_USA.csv)

## Metodo e controlli

Il protocollo fissa prima della misura soglie, segno atteso e criterio per procedere al test sul portafoglio. Le conferme sui prezzi di ciascun ticker sono in ordine temporale. Il sistema registra il minimo della prima correzione raggiunto fino alla data del segnale, anche se il rimbalzo fallisce e la tenuta diventa negativa. Una correzione ancora assente, troppo vecchia o priva di almeno tre osservazioni confrontabili nella cella dà contributo zero. Per esempio, un movimento 100 → 110 → 107 conserva il 70% del rialzo.

La base del ranking è U103. Una regressione ridge univariata aggiunge un coefficiente non negativo al rango di tenuta standardizzato nella cella. L’obiettivo è l’errore della previsione U103 di appartenenza al miglior decile, archiviata al momento della decisione. Il coefficiente apprende solo da mesi conclusi prima dell’ordine, dopo la maturazione del modello di base. Mantiene la penalizzazione 0,10, il peso mensile e la soglia iniziale della regressione U103. Gli intervalli descrittivi usano 10.000 ricampionamenti appaiati per blocchi di tre mesi.

Sui tre panieri sono verificati 76.082 punteggi originali U103 incluse le origini terminali, tutte le selezioni e 246 rendimenti mensili netti contro l’archivio. Una seconda esecuzione su barre troncate fisicamente al 30 giugno 2025 riproduce esattamente tenuta, punteggi e coefficienti fino a quella data.

[Protocollo](protocollo.md) · [Misura della traiettoria](tenuta.py) · [Riaddestramento e verifica](ranking.py)

Dalla radice del repository, con le tre serie di barre U92 in CACHE e una directory temporanea WORK:

```bash
P=research/perseo_20261124/u105
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in USA EU TR
do
  python "$P/tenuta.py" "$m" "$CACHE" "$P/risultati"
done
python "$P/tenuta.py" sintesi "$CACHE" "$P/risultati"
for m in USA EU TR
do
  python "$P/ranking.py" "$m" "$CACHE" "$WORK" "$P/risultati"
done
python "$P/ranking.py" sintesi "$CACHE" "$WORK" "$P/risultati"
```
