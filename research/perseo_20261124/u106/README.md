# Perseo U106 · Come usare la tenuta del rimbalzo vicino alla soglia di acquisto

## Perché U105 cambia 13 scelte USA su 656

- La tenuta del primo rimbalzo è osservabile in 401 delle 656 posizioni che avrebbe comprato U103. Delle 401, solo 336 ricevono una correzione diversa da zero. Sulle altre la misura coincide con il centro della cella oppure nella cella ci sono meno di tre ETF con tenuta osservabile. In tutto, 320 delle 656 posizioni ricevono esattamente il punteggio originale.
- L’effetto stimato su tutto il paniere è piccolo. Il coefficiente mediano sui mesi di decisione è 0,00216 in unità di punteggio per una deviazione standard della forza relativa. I 171 mesi già maturi all’inizio del 2020 davano un coefficiente di 0,00198. Anche rimuovendo matematicamente la regolarizzazione da quegli stessi dati, arriverebbe soltanto a 0,00243. Il coefficiente calcolato a posteriori sui soli esempi con decisione dal 2020 e utilizzabili prima dell’ultima previsione è 0,00560. Quest’ultimo numero serve a descrivere il campione.
- Fra i primi sedici candidati lo spostamento assoluto medio del punteggio è 0,00101. La distanza mediana fra ottavo e nono è 0,00205. È il movimento relativo ai due lati della soglia che determina l’acquisto. In 17 degli 82 mesi neppure la combinazione più favorevole degli spostamenti osservati poteva superare quel distacco. In altri 53 mesi nessun escluso supera effettivamente l’ultimo selezionato. Restano 12 mesi con 13 sostituzioni.

[Diagnosi mese per mese USA](risultati/diagnosi_USA.csv) · [Copertura](risultati/copertura_USA.csv) · [Contributo della storia all’apprendimento](risultati/apprendimento_u105.csv)

## Confronto diretto U106

Ogni mese U106 confronta i K ETF selezionati da U103 con i K immediatamente successivi. Il numero di ETF dipende dalle dimensioni del paniere ed è otto negli USA. Per ogni possibile scambio con tenuta misurabile stima dalle sole osservazioni già maturate il vantaggio atteso nel trovare un vincitore e quello nel rendimento lordo. Per operare richiede entrambi positivi e un vantaggio economico superiore allo 0,30%, quanto una vendita e un acquisto. Il portafoglio conserva il decile equiponderato, i pesi 1/K, le aperture e le commissioni effettive dello 0,15% per lato. I costi entrano nel conto economico una volta sola. L’analisi copre gli 82 intervalli chiusi tra il 2 gennaio 2020 e il 2 novembre 2026.

| Paniere | Vincitori U103 / U105 / U106 | CAGR netto U103 / U105 / U106 | Scambi U106 rispetto a U103 |
|---|---:|---:|---:|
| USA | 23,63 / 23,93 / 23,93% | 8,17 / 8,15 / 8,24% | 19 |
| Europa | 16,60 / 16,60 / 16,60% | 5,98 / 5,98 / 5,98% | 0 |
| Trade Republic | 18,97 / 18,97 / 18,97% | 6,67 / 6,67 / 6,67% | 0 |

Negli USA le 19 sostituzioni U106 introducono 4 vincitori e 3 perdenti ed eliminano 2 vincitori e 5 perdenti. Restano 157 vincitori e 149 perdenti, gli stessi conteggi di U105. Il vantaggio di CAGR è +0,075 punti su U103 e +0,087 su U105. L’intervallo al 95% della differenza rispetto a U103 va da −1,10 a +1,05 punti di CAGR e da −0,30 a +1,07 punti di vincitori. La soglia economica cambia l’esito della prova. Negli USA il confronto basato soltanto sul numero di vincitori fa 58 sostituzioni, intercetta 152 vincitori e porta il CAGR netto al 5,79%. In Europa questo controllo produce zero scambi. Su TR ne produce sei, con 18,99% di vincitori e 6,70% di CAGR.

Nel periodo 2024–2026 U106 raggiunge negli USA un CAGR del 17,25% contro il 16,63% di U103. Nel 2020–2023 raggiunge il 2,28% contro il 2,55%. Escludendo il 2026, anno di maggior rendimento U106 pur comprendendo solo dieci mesi, il CAGR USA è 4,29% contro 4,27% di U103 e 4,17% di U105. Escludendo invece il 2024, U106 perde 0,11 punti di CAGR rispetto a U103. In Europa, tolto il 2021, entrambi restano al 3,75%. Su TR, tolto il 2020, entrambi restano al 4,87%.

## Memoria di cinque anni

La seconda prova cambia solo il periodo da cui U106 apprende se scambiare i due ticker. Ad ogni data conserva le origini degli ultimi cinque anni di calendario i cui esiti sono già maturati. Il ranking U103 che genera i candidati continua a usare il proprio storico originario. La scelta dei cinque anni è successiva alla prima prova e non è stata ottimizzata confrontando più finestre.

| Paniere | Vincitori U105 → U106 a 5 anni | CAGR netto U105 → U106 a 5 anni | Scambi rispetto a U103 |
|---|---:|---:|---:|
| USA | 23,93% → 23,78% | 8,15% → 8,67% | 19 |
| Europa | 16,60% → 16,70% | 5,98% → 6,08% | 1 |
| Trade Republic | 18,97% → 18,97% | 6,67% → 6,67% | 0 |

Negli USA si intercettano 156 vincitori e 147 perdenti. Con U105 erano 157 e 149, con U103 erano 155 e 151. Il CAGR migliora di 0,52 punti rispetto a U105 e di 0,51 rispetto a U103. L’intervallo al 95% della differenza di CAGR va da −1,08 a +2,70 punti contro U105 e da −0,80 a +2,08 contro U103. Il confronto con U100, che nello stesso simulatore raggiunge il 10,74%, chiarisce la distanza dalla migliore base USA per rendimento.

Togliendo il 2026, migliore anno della variante anche se parziale, negli USA restano il 23,26% dei vincitori e il 4,90% di CAGR. U105 ha il 23,09% e il 4,17%, U103 il 22,92% e il 4,27%. Il vantaggio di rendimento sui sette campioni ottenuti eliminando un anno alla volta resta positivo contro U103, mentre contro U105 diventa negativo di 0,27 punti togliendo il 2020. In Europa il risultato dipende da una sola decisione, a giugno 2026. S7XE.DE (+6,67%) sostituisce EL4C.DE (−1,06%). Togliendo il 2021, anno migliore, il CAGR europeo è 3,86% contro 3,75%. Su Trade Republic rimane il risultato U103 e U104 resta il riferimento economico al 9,00%.

## Lettura dei risultati e riproduzione

La quota di vincitori è la frazione del vero miglior decile presente nella selezione, calcolata prima per mese e poi mediata. Il CAGR compone il patrimonio dopo costi e usa i giorni effettivi dei mesi inclusi. L’esclusione di un anno riguarda la valutazione e conserva lo storico realmente disponibile al momento della decisione. Gli intervalli descrittivi usano 10.000 ricampionamenti appaiati per blocchi di tre mesi. Il progetto ha già utilizzato questi anni per confrontare più ipotesi.

Per ciascuna variante i punteggi e le decisioni sono verificati anche dopo il taglio fisico delle barre al 30 giugno 2025. Le 76.082 righe dei punteggi U103 e U105 corrispondono alla ricostruzione e i 492 rendimenti mensili delle due basi riproducono gli archivi. I log delle coppie consentono di ricostruire gli ordini dal decile U103 e di controllarne, per ogni mese, l’effetto sui vincitori e sui perdenti.

[Sintesi con intervalli](risultati/sintesi.csv) · [Confronti anno per anno](risultati/annuali.csv) · [Esclusione di ciascun anno](risultati/esclusioni.csv) · [Scambi USA](risultati/scambi_USA.csv) · [Protocollo delle due prove](protocollo.md)

Dalla radice del progetto, con le barre U92 in CACHE e una directory temporanea WORK:

```bash
P=research/perseo_20261124/u106
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in USA EU TR
do
  python "$P/diagnosi.py" "$m" "$CACHE" "$WORK" "$P/risultati"
  python "$P/confronto.py" "$m" "$CACHE" "$WORK" "$P/risultati"
done
python "$P/sintesi.py" "$P/risultati"
```
