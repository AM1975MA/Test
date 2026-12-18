# ET134 · Replica indipendente dei primi due posti

18 dicembre 2026 · [Protocollo registrato](https://github.com/AM1975MA/Test/commit/d873ccb4e7542e04fa30b3997fc123cf51080e87) · [Graduatorie congelate](https://github.com/AM1975MA/Test/commit/b01e24cabff403cd527f89ed09bc6d89386f9404)

**H non supera il criterio in nessuno dei tre panieri.** In USA e in Europa, fra i due primi posti, la diminuzione dei ribassi vale più dei rialzi persi nel punteggio T2. In Trade Republic H perde rialzi e aggiunge ribassi. La NDCG@10 scende in tutti i panieri malgrado i dieci nomi identici a R.

| Paniere | Mesi T2 | T2 R | T2 H | Rialzi R → H | Ribassi R → H | Mesi NDCG | NDCG@10 R → H |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 33 | 0,0303 | 0,0978 | 20 → 18 | 18 → 12 | 32 | 0,3610 → 0,3463 |
| EU | 34 | 0,0361 | 0,0721 | 13 → 12 | 11 → 8 | 30 | 0,3306 → 0,3135 |
| TR | 28 | 0,0553 | −0,0657 | 27 → 22 | 23 → 25 | 28 | 0,4338 → 0,4154 |

Il campione di T2 include un mese USA e quattro EU senza vincitori forti. La media di NDCG usa le date informative di ET133. I conteggi sommano occorrenze mensili. T2 applica uno sconto alla seconda posizione e può differire dal saldo semplice.

## Robustezza

| Paniere | Δ H − R | Banda simultanea 95%, blocchi 6 | Δ H − R senza i 3 mesi migliori | Δ H − L07 senza i 3 migliori | Δ H − U senza i 3 migliori |
|---|---:|---:|---:|---:|---:|
| USA | +0,0675 | [−0,1584, +0,2934] | −0,0333 | −0,0311 | −0,0032 |
| EU | +0,0361 | [−0,1255, +0,1976] | −0,0250 | −0,0301 | −0,0052 |
| TR | −0,1210 | [−0,2683, +0,0264] | −0,1509 | −0,2336 | −0,1509 |

Si escludono separatamente i tre mesi più favorevoli a H per ogni confronto. Le 18 bande a 3 mesi e le 18 a 6 mesi includono zero. A 12 mesi due bande sono interamente negative, entrambe su TR, H contro R e contro U. L’ampiezza dei blocchi incide sulla conclusione statistica.

| Condizione | USA | EU | TR |
|---|---|---|---|
| Almeno 24 mesi | Sì | Sì | Sì |
| Vantaggio T2 di almeno 0,01 su R e L07 | Sì | Sì | No |
| Entrambi i limiti inferiori positivi a ogni blocco | No | No | No |
| Entrambi i vantaggi positivi senza i tre mesi migliori | No | No | No |
| Ribassi non superiori a R nei primi due | Sì | Sì | No |
| Rialzi almeno pari a R nei primi due | No | No | No |
| NDCG@10 almeno pari a R | No | No | No |
| Vantaggio robusto su U con meno ribassi | No | No | No |

**Limite dell’interpretazione della penalità.** H e U condividono caratteristiche e finestre ma la differenza di etichette rende utili per H alcuni mesi che hanno peso nullo per U. L’ultima stima usa 55 contro 48 mesi negli USA, 51 contro 40 in EU e 47 contro 40 in TR. Il confronto include l’effetto dell’aumento dei mesi informativi. ORIG registra un T2 descrittivo di 0,1838, 0,0949 e 0,1947 rispettivamente. Le graduatorie di ORIG possono selezionare ETF esterni ai dieci di R. Un vantaggio di ORIG su H potrebbe dunque dipendere anche dalla selezione.

## Riproduzione

Dalla cartella `research/perseo_20261124/et`, `python -B et134/review.py` ricostruisce le posizioni usando soltanto esiti maturi per le stime. Con `--score` si controllano anche le misure e le bande dopo il blocco degli ordini.

- I dati provengono dal lettore indipendente di ET132. L’ordine R viene ricostruito dal prodotto intero dei ranghi, con spareggio ET90. Le scadenze di 166 piani esaminati per la stima rispettano il vincolo trimestrale. Sono controllati anche i mesi privi di coppie utili.
- La stima indipendente usa Newton con Hessiana esplicita. Per 120 vettori l’errore assoluto massimo sui coefficienti è 7,01 × 10⁻⁹ per eccesso. Corrispondono tutte le 116.060 posizioni H e U in 174 piani.
- Il controllo della misura ricalcola T2, i conteggi e NDCG@10. Il bootstrap conta le ripetizioni dei singoli mesi di calendario in ogni estrazione sincronizzata, con un massimo standardizzato per i 18 confronti a ogni lunghezza.
- I riscontri riguardano il ranking. Il riuso dello storico e le date di disponibilità dei dati impediscono di considerarli una validazione su nuovi mesi.
