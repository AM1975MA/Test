# Il cluster aggiunge informazioni al segnale del ticker?

Fra i candidati USA, aggiungere traiettoria del cluster e concordanza con il ticker porta dal 51,0% al 58,8% la quota di coppie ordinate correttamente. L'incremento è incerto e concentrato nel 2025. In Europa il vantaggio stimato è più piccolo. Su Trade Republic è vicino a zero. La previsione della probabilità di rialzo peggiora in media in tutti e tre i panieri.

## Verifica retrospettiva

Dal 2 gennaio 2024 al 2 novembre 2026. A ogni apertura mensile il modello considera gli ETF del miglior decile del punteggio individuale U100. La selezione precede l'osservazione della conferma. La misura di gruppo richiede due altre famiglie con 22 chiusure consecutive. I modelli confrontati condividono campione, esiti e addestramento. L'analisi usa esclusivamente previsioni, senza calcolare ordini o pesi.

| Modello di previsione | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| Punteggio U100 originale, coppie corrette | 44,3% | 53,7% | 50,2% |
| Base con ticker e controllo di mercato | 50,6% | 51,0% | 51,4% |
| Base + trend del cluster a 21 sedute | 53,0% | 47,0% | 51,4% |
| Precedente + variazione della velocità del cluster | 49,9% | 53,1% | 51,3% |
| Precedente + concordanza fra ticker e cluster | 52,3% | 58,8% | 51,0% |
| Guadagno del modello completo sulla base, in punti percentuali | +1,7 | +7,8 | −0,4 |
| Intervallo al 95% del guadagno, in punti percentuali | [−6,9; +10,5] | [−0,2; +17,7] | [−1,7; +0,9] |
| Mesi con almeno una coppia valutabile | 31 | 31 | 32 |
| Aumento relativo dell'errore di Brier rispetto alla base | 1,9% | 6,7% | 0,3% |

Negli USA il confronto diretto con l'ordinamento U100 originale dà +5,2 punti, con intervallo al 95% da −10,8 a +24,2. Contro la base con i controlli il vantaggio USA è +3,4 punti nel 2024, +17,8 nel 2025 e +0,8 nel 2026. La lettura annuale è descrittiva. La verifica riguarda 154 osservazioni ETF-mese negli USA, 169 in Europa e 2.252 su Trade Republic. Ogni mese ha lo stesso peso.

## Metodo

- La base comprende il punteggio U100 con volatilità neutralizzata rispetto al momentum, il rendimento delle ultime 21 sedute e il cambio di velocità del ticker. Comprende inoltre le corrispondenti misure del resto del mercato, calcolate escludendo il cluster del candidato.
- Per il cluster si aggiungono in sequenza il rendimento mediano dei compagni a 21 sedute, il cambio di velocità fra le prime 16 e le ultime 5 sedute e due indicatori di concordanza di segno. Questi ultimi misurano se ticker e cluster si muovono nella stessa direzione e se entrambi accelerano o rallentano. La velocità è confrontata sulla stessa scala temporale. Le finestre del cluster escludono la famiglia del candidato.
- Ogni mercato ha due regressioni ridge. Una stima il rango relativo del candidato fra gli ETF coperti del mese. L'altra stima la probabilità di chiudere il mese in positivo, limitando la previsione all'intervallo da zero a uno. La penalizzazione è 0,10, con intercetta libera, standardizzazione appresa e uguale peso totale per ciascun mese di addestramento.
- Lo storico di addestramento parte a gennaio 2020. A ogni data comprende solo esiti il cui mese si è chiuso a un'apertura strettamente precedente. Il risultato è misurato fra due aperture mensili successive. La prova su dati troncati al 30 giugno 2025 riproduce esattamente le previsioni fino a quella data.
- Per il ranking si misura la frequenza con cui, presi due candidati nello stesso mese, il modello assegna il punteggio maggiore all'ETF che renderà di più. Un pareggio previsto vale mezzo punto. Le coppie con identico esito realizzato sono escluse. Per la direzione si usa la media mensile dell'errore quadratico sulla probabilità di rialzo (Brier).
- Il confronto appaiato ricampiona i 34 mesi di calendario in blocchi circolari di tre mesi, con 10.000 repliche. Un mese senza dati rimane nella sequenza. Gli intervalli sono descrittivi, senza correzione per i confronti multipli. Il progetto aveva già esaminato la finestra 2024–2026. Questi risultati valgono per il decile selezionato e per gli ETF con copertura.

## Riproduzione

Dalla radice del repository, con le barre U92 nella cartella indicata da CACHE, eseguire il comando seguente.

```bash
P=research/perseo_20261124
OPENBLAS_NUM_THREADS=1 python "$P/u101/informazione/verifica.py" "$P" "$CACHE" "$P/u101/informazione"
```

[Confronti e intervalli](confronti.csv) · [Dati mensili](mesi.csv) · [Copertura](copertura.csv)
