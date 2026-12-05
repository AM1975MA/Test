# Perseo U104 · Direzione degli ETF con rendimenti estremi

Su Trade Republic U104 intercetta il 20,51% dei vincitori e porta il rendimento annuo composto netto al 9,00%. In Europa e negli USA la correzione sacrifica troppi vincitori. La soglia di cinque punti percentuali di vincitori in più rispetto a U100 resta fuori portata in tutti e tre i panieri.

## Perché U103 perde rendimento negli USA

U103 si addestra a riconoscere il miglior decile del mese successivo. Nelle sue 656 scelte USA compaiono 155 vincitori e 151 ETF del peggior decile. U100 ne aveva rispettivamente 96 e 84. La quota di scelte nel quinto del paniere con la maggiore volatilità già depurata dal momentum passa dal 41,9% all’87,5%. Fra le scelte finite a uno dei due estremi, quelle finite in alto passano dal 53,3% al 50,7%.

Per isolare il ruolo della volatilità nel punteggio ho mantenuto fissi, a ogni data, tutti i coefficienti appresi da U103 e ricalcolato il ranking azzerando il solo contributo della volatilità residua. Cambiano 378 scelte USA su 656 e la concentrazione nel quinto più volatile scende dall’87,5% al 32,6%. È una misura diretta dell’effetto sul ranking. Anche confrontando le sostituzioni nello stesso mese e nello stesso quinto di rischio si osservano più esiti in entrambi i decili estremi. La volatilità spiega quindi parte del comportamento. Il contributo al rendimento di ciascun ticker USA è disponibile come somma di differenze lorde mensili a pesi nominali.

## Un solo cambiamento nell’addestramento

U104 assegna +1 al miglior decile, −1 al peggiore e 0 agli altri ETF del mese seguente. I pari merito sul confine condividono i posti disponibili. Tutti e tre i modelli usano gli stessi cinque segnali individuali di U100, la stessa regressione ridge, lo stesso calendario e lo stesso simulatore. Ogni ETF del decile previsto riceve peso 1/N. Il costo è lo 0,15% per lato. I risultati si riferiscono a 82 intervalli mensili chiusi dal 2 gennaio 2020 al 2 novembre 2026.

Per ogni riga i valori seguono l’ordine **U100 / U103 / U104**. La quota di vincitori misura quale frazione del vero miglior decile il modello intercetta, calcolata per mese e poi mediata. La quota del peggior decile usa lo stesso denominatore. Il CAGR è calcolato sul patrimonio netto composto.

| Paniere | Vincitori intercettati | Peggior decile intercettato | CAGR netto |
|---|---:|---:|---:|
| Europa | 14,78 / 16,60 / 13,68% | 13,56 / 15,31 / 11,70% | 4,66 / 5,98 / 4,79% |
| USA | 14,63 / 23,63 / 12,65% | 12,80 / 23,02 / 11,43% | 10,74 / 8,17 / 8,67% |
| Trade Republic | 18,93 / 18,97 / 20,51% | 18,81 / 18,85 / 17,54% | 6,24 / 6,67 / 9,00% |

Negli USA le scelte nei due decili passano da 155 vincitori e 151 perdenti con U103 a 83 vincitori e 75 perdenti con U104. Nell’Europa la riduzione del peggior decile si accompagna a un rendimento inferiore a U103. Su Trade Republic migliorano entrambe le code e il rendimento.

## Verifiche per periodo

Il 2025 è l’anno di maggior rendimento netto di U104 in tutti e tre i panieri. Lo stesso anno viene escluso dal calcolo di ogni modello. Il CAGR usa i soli giorni inclusi. Lo storico di addestramento continua a contenere le osservazioni effettivamente disponibili a ciascuna data.

| Paniere | CAGR netto senza il 2025, U100 / U103 / U104 | CAGR netto 2024–2026, U100 / U103 / U104 |
|---|---:|---:|
| Europa | 2,57 / 4,92 / 2,60% | 9,39 / 7,32 / 12,15% |
| USA | 8,82 / 9,12 / 5,20% | 18,17 / 16,63 / 16,63% |
| Trade Republic | 4,72 / 5,40 / 7,34% | 11,44 / 9,49 / 15,82% |

Su Trade Republic, escludendo a turno ciascun anno, il vantaggio minimo di CAGR è +2,40 punti su U100 e +0,99 su U103. Sull’intero periodo, l’intervallo descrittivo al 95% della differenza di CAGR è da −0,45 a +6,22 punti su U100 e da −1,65 a +6,19 su U103. Gli intervalli usano 10.000 ricampionamenti appaiati per blocchi di tre mesi. Il progetto ha già utilizzato questi anni per confrontare più ipotesi. La verifica 2024–2026 riguarda 34 mesi di questo stesso campione.

[Dettaglio annuale su tutti i panieri](risultati/annuali.csv) · [Esclusione di ogni singolo anno](risultati/esclusioni.csv) · [Intervalli e sintesi](risultati/sintesi.csv) · [Diagnosi delle selezioni](risultati/diagnosi.csv) · [Attribuzione del rischio USA](risultati/attribuzione_rischio_USA.csv)

## Riproduzione

Dalla radice del repository predisporre CACHE con i tre archivi di barre U92 e WORK come directory temporanea. Gli script importano le implementazioni originali dalle versioni precedenti del progetto.

```bash
P=research/perseo_20261124/u104
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$P/diagnosi.py" "$CACHE" "$P/risultati"
for m in EU USA TR
do
  python "$P/verifica.py" "$m" "$CACHE" "$WORK" "$P/risultati"
done
python "$P/verifica.py" sintesi "$CACHE" "$WORK" "$P/risultati"
```

Per ciascuna variante, l’addestramento incorpora soltanto i mesi il cui esito era già osservabile prima della decisione. Il controllo ha riprodotto i punteggi, le scelte e i 492 rendimenti mensili netti archiviati dei due modelli di confronto. Tagliando fisicamente le barre al 30 giugno 2025 si ottengono gli stessi punteggi fino a quella data per tutte e tre le varianti. I file annuali dei punteggi includono anche la decisione terminale priva di esito, esclusa da ogni misura di rendimento o capacità predittiva.
