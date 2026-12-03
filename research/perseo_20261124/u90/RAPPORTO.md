# Perseo U90 · Quanto vale il momentum sui pesi dal 2020?

**Cataloghi storici USA149, EU165 e TR1846.** Il progetto ha corretto la geografia dei panieri con U91. I rendimenti riportati qui si riferiscono alla composizione precedente. [Panieri attivi e verifica delle rotazioni](../u91/README.md)

**Trade Republic è il risultato più promettente.** Dal 2 gennaio 2020 all'apertura del 13 novembre 2026 la ponderazione guadagna 3,38 punti di CAGR e riduce di 1,36 punti il massimo drawdown. Negli USA guadagna 2,40 punti di CAGR con un drawdown peggiore di 0,35 punti. In Europa perde 0,67 punti di CAGR. Dopo il test il progetto ha promosso U90 su tutti e tre i panieri. [Decisione del 3 dicembre 2026](../U90_PROMOZIONE.md)

| Paniere | CAGR U75 | CAGR momentum | Δ CAGR | MaxDD U75 | MaxDD momentum | Capitale finale da 10.000, U75 → momentum |
|---|---:|---:|---:|---:|---:|---:|
| USA | 44,95% | 47,35% | +2,40 pp | −22,35% | −22,70% | 127.822 → 143.101 |
| Europa | 25,32% | 24,65% | −0,67 pp | −25,64% | −24,71% | 47.070 → 45.380 |
| Trade Republic | 28,63% | 32,01% | +3,38 pp | −21,55% | −20,19% | 56.295 → 67.262 |

Simulazione con 15 punti base per lato più una unità monetaria per ordine, prima delle imposte. Il MaxDD misura la perdita massima da un precedente picco alle aperture. I punti di differenza sono calcolati prima dell'arrotondamento.

[Risultati anno per anno e origine del divario europeo](europa/RAPPORTO.md)

## Quanto cambia includendo il biennio iniziale

| Paniere | CAGR U75 2020–21 | CAGR momentum 2020–21 | Δ 2020–21 | Δ CAGR da gennaio 2022 | Rotazioni con pesi modificati, 2020–21 / intero periodo |
|---|---:|---:|---:|---:|---:|
| USA | 19,85% | 17,65% | −2,20 pp | +4,92 pp | 21/24 · 76/83 |
| Europa | 18,28% | 15,84% | −2,44 pp | +0,14 pp | 16/24 · 51/83 |
| Trade Republic | 2,24% | 3,06% | +0,82 pp | +4,79 pp | 16/24 · 61/83 |

Entrambi i sottoperiodi usano il saldo del conto continuo alla prima apertura del 2022. I guadagni USA si concentrano dal 2022. TR è l'unico paniere con un vantaggio in entrambi i sottoperiodi. Nel gennaio 2020 la coppia disponibile negli USA era UNG/USL e il segnale favoriva USL. Europa e TR hanno avuto la prima coppia riponderabile il 3 febbraio 2020.

## Sensibilità ai costi, al ritardo e al campione

Differenza di CAGR in punti tra momentum e U75, applicando le stesse ipotesi a entrambi i conti.

| Paniere | 15 pb | 30 pb | 15 pb, ritardo di una seduta | 30 pb, ritardo di una seduta |
|---|---:|---:|---:|---:|
| USA | +2,40 | +2,13 | +2,31 | +2,06 |
| Europa | −0,67 | −0,71 | −1,42 | −1,43 |
| Trade Republic | +3,38 | +3,19 | +2,15 | +2,02 |

Su TR, ritardando di una seduta a 15 pb, il MaxDD passa dal −20,27% di U75 al −22,13% del momentum. Il vantaggio storico di drawdown dipende quindi dall'esecuzione.

Su 82 cicli mensili completi, differenza media di rendimento mensile e intervallo bootstrap appaiato al 95%, in punti percentuali: USA +0,139 [−0,257; +0,576], Europa −0,031 [−0,174; +0,116], TR +0,245 [−0,097; +0,626]. L'ultimo mese parziale è incluso nel CAGR e nel MaxDD. Gli intervalli mensili comprendono lo zero in tutti e tre i panieri. Le tre serie condividono periodi ed esposizioni. Il risultato storico giustifica l'osservazione separata di TR e USA. L'Europa manca la soglia economica per l'adozione comune fissata nel protocollo.

## Riproduzione

Ogni mese la regola assegna due terzi del capitale della coppia all'ETF con il momentum più alto nelle 63 sedute precedenti e un terzo all'altro. Il conto conserva le proposte del nucleo, i vincoli di selezione e il calendario della riserva di U75. Il motore riesegue stop, rientri, quantità e costi per titolo. La storia dei prezzi inizia il 1º febbraio 2019. Le decisioni, inclusi i mesi con dati insufficienti o senza coppia, registrano l'ultimo prezzo utilizzato. Le coppie erano già state selezionate dalla strategia storica di progetto e il catalogo TR è quello ricostruito dal progetto. Nessun parametro è stato stimato sul biennio aggiunto.

Il replay di controllo con la ponderazione dal 2022 riproduce la NAV U89 pubblicata entro 0,000001 unità ogni giorno. Le 24 curve di capitale sono state ricostruite indipendentemente da quantità scambiate, prezzi di apertura e commissioni con errore assoluto massimo inferiore a 0,0000001 unità.

Con Python 3.12, pandas, NumPy e le dipendenze del motore nativo U47, preparare i sette archivi con hash documentati in U76, le quotazioni U87 e i tre contesti U88 come nelle istruzioni U89. Dalla directory U90 eseguire:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for mercato in USA EU TR; do
  python momentum.py "$quote" "$native" "$native/inputs" "$ctx" "$mercato" || exit 1
done
python verifica.py "$ctx"
```

[Protocollo fissato prima del replay](PROTOCOLLO.md) · [Quotazioni, hash e preparazione dei contesti](../u89/RIPRODUZIONE.md) · [Codice del test](momentum.py) · [Calcolo indipendente dei saldi](verifica.py) · [Segnali, operazioni, NAV e metriche](risultati/)
