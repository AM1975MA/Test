# Perseo · Promozione di U90 sui tre panieri

Il 3 dicembre 2026 il progetto adotta **U90 come riferimento di ricerca per USA149, EU165 e TR1846**. I prossimi esperimenti si confrontano con la curva `MOMENTUM_2020` del rispettivo paniere. U75 è il controllo per misurare il contributo dei pesi. La configurazione promossa è quella riprodotta nel commit `47ffd50f82470f702c3932f9d08e332a7cfdd00f`.

Alla rotazione mensile U90 assegna due terzi del capitale della coppia all’ETF con il momentum maggiore nelle 63 sedute precedenti e un terzo all’altro. Entrambi devono avere peso base positivo. Con meno di 50 osservazioni comuni valide o con momentum pari entro la tolleranza del protocollo, si applicano i pesi U75. Selezione, riserva, stop e rientri seguono le regole del replay U90.

| Paniere | Δ CAGR rispetto a U75 | Δ massimo drawdown rispetto a U75 |
|---|---:|---:|
| USA | +2,40 punti | peggiora di 0,35 punti |
| Europa | −0,67 punti | migliora di 0,93 punti |
| Trade Republic | +3,38 punti | migliora di 1,36 punti |

Il backtest copre il periodo 2 gennaio 2020–13 novembre 2026 alle aperture, con 15 punti base per lato più una unità monetaria per ordine. La decisione adotta una regola comune e accetta il minor CAGR europeo in cambio del minore drawdown osservato. Il criterio originario di almeno due punti di CAGR aggiuntivo in ciascun paniere è soddisfatto in USA e TR. Gli intervalli al 95% della differenza media mensile comprendono zero in tutti e tre i panieri. Su TR una seduta di ritardo conserva +2,15 punti di CAGR e peggiora il drawdown di 1,87 punti rispetto a U75. La verifica prospettica del vantaggio resta aperta.

[Protocollo originale](u90/PROTOCOLLO.md) · [Rapporto storico](u90/RAPPORTO.md) · [Segnali, ordini e curve di capitale](u90/risultati/) · [Configurazione del riferimento di ricerca](riferimento_ricerca.json)
