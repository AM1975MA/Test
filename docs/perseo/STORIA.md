[Indice](README.md)

# Prima di Perseo · da Titanium a OLC114

**Quanti dei futuri vincitori erano già nella lista dei candidati?** E quanto rischio si poteva evitare con una riduzione costante dell’esposizione? Le risposte aiutano a scegliere quali prove di selezione e protezione hanno ancora senso per Perseo.

Le cifre sono simulazioni dei rispettivi studi. Il CAGR misura la crescita annua composta, il MaxDD la perdita massima rispetto a un picco precedente. I confronti valgono all’interno della stessa prova. Cambiano strumenti, costi, orari di esecuzione e modalità di calcolo. Gli anni riesaminati più volte restano materiale di ricerca retrospettiva. [Audit trasversale](https://github.com/AM1975MA/Test/blob/45f76a08cfdebf1f44e76c2f71e421be026deb65/audit/20261031/REPORT_IT.md)

## Agosto e settembre 2026 · riprodurre le decisioni

Il [recupero di Titanium V2](https://github.com/AM1975MA/Test/blob/ea7b9de5e8862d7e9dae63bd401c10260e10643b/titanium_v2_recovery_20260817/official/RECOVERY_REPORT.md) ricostruì il primo ETF in tutte le 56.500 decisioni archiviate, su 500 panieri e 113 date. Dal 1° febbraio 2017 al 1° luglio 2026 il CAGR medio dei panieri fu 21,65%. Nel test separato che poteva scegliere fra tutti i 149 ETF con punteggio, il CAGR fu 37,07%. La differenza mostra quanto conti il perimetro di scelta.

La [versione riaddestrata in agosto](https://github.com/AM1975MA/Test/blob/ea7b9de5e8862d7e9dae63bd401c10260e10643b/titanium_v2_recovery_20260817/audit/LIVE_DISCREPANCY_AUDIT.md) aveva una correlazione media di 0,837 con i punteggi originali. Sull’universo intero scelse la stessa coppia in appena 7 date su 113. Anche la composizione di molti panieri era cambiata.

L’[audit delle protezioni Meteor](https://github.com/AM1975MA/Test/blob/f0ed69020784f906a4c282a2761c4e85079f0403/research/dd_guard/audit_20260901/FULL_DD_REFRAMING_AUDIT_AFTER_STEP08M.md) attribuì a FUSION1 un miglioramento del MaxDD medio di 2,78 punti e del CAGR di 0,24 punti sul segmento 2023–luglio 2026. La successiva prova STEP08M perse 2,96 punti di CAGR rispetto a FUSION1 sul diverso segmento 2021–2022.

**Per Perseo.** Conservare per ogni data gli strumenti ammessi, i punteggi, le scelte, gli ordini e il valore del conto. Prima di attribuire un effetto a una modifica, riprodurre le decisioni del riferimento sugli stessi dati.

## Ottobre 2026 · separare dati, graduatoria e rendimento

| Prova | Risultato storico | Conseguenza per il prossimo confronto |
|---|---|---|
| [Original149 Annual V2](https://github.com/AM1975MA/Test/blob/a20c27d6be82aa118c77a732cd81b59cda6d1928/gap_analysis/results/BASELINE_LINEAGE_DECISION.md) | Stesso codice e stesse 2.366 sedute. Cambiando acquisizione dei prezzi, il CAGR passò dal 43,15% al 31,60%. | Archiviare i prezzi usati per ogni stima e identificare le revisioni. |
| [Compact21](https://github.com/AM1975MA/Test/blob/321fceabf4a8703547e192aeb26a88b3c04f8024/forensics_v1/FORENSIC_CONCLUSION_V1.md) | In un’altra prova su tre acquisizioni, bloccando le decisioni la distanza fra CAGR massimo e minimo scese da 4,92 a circa 0,00002 punti. L’addestramento amplificava piccole differenze negli input. | Variare separatamente i dati di addestramento e i prezzi di esecuzione. |
| [Stage19](https://github.com/AM1975MA/Test/blob/f40c16966ebe3be30d8e9bb64626b89725c9f681/STAGE19_BASE_VS_127_CONTROLLED_RESULTS_20261021.md) | Sostituendo solo Compact21 con la versione a 127 foglie, il CAGR medio sulle tre acquisizioni scese dal 31,76% al 25,04%. | Confrontare le revisioni per data comune. Si tratta degli stessi mercati. |
| [Hybrid24](https://github.com/AM1975MA/Test/blob/77f7a4706f934e7061541cd62c1c0ce64ab7135d/etf-trader-v3%20corrected/reports/FULLSTACK/20261022_V3_COMPLETE_HYBRID24_FIRST_RESULTS.md) | Su 500 panieri di 24 ETF il CAGR medio fu 22,18% per V2 e 21,94% per V3 Pair25. L’intervallo della differenza logaritmica includeva zero. | Riutilizzare la stessa composizione dei panieri e distinguere la media dei CAGR dal CAGR del capitale aggregato. |
| [V5 su EU165](https://github.com/AM1975MA/Test/blob/a36a71dc1d02ce6cd54347f61098e5169727b366/etf-trader-v3%20corrected/experiments/etf_v5_hierarchical_factor_forecast_eu165_20261031/README.md) | Nel 2021–2024 lo stesso modello LightGBM rese il 22,06% annuo senza i punteggi V2/V3 e il 22,03% con quei punteggi. Con i punteggi passò dall’1,44% nel 2021–2022 al 43,96% nel 2023–2024. | Separare il contributo dei fattori da quello della scelta degli ETF. Verificare anche i sottoperiodi. |

### Intercettare un vincitore può costare caro

Su 476 decisioni settimanali fra il 2017 e il 2026, [ListMLE](https://github.com/AM1975MA/Test/blob/9f9d2863afb5caaae99b95f4bc7a693dde8b2a5e/tensor149_tcn5d/RESULTS_FULL_20261020.md) recuperò il 18,49% dei cinque ETF migliori a cinque sedute, contro il 13,03% del momentum a 21 sedute. I CAGR netti furono rispettivamente −5,20% e +13,41%. Selezionare per sola volatilità elevata portò il recupero al 19,50% e il CAGR a −6,46%.

Anche un filtro di rischio può scartare futuri vincitori. In [V3 L06](https://github.com/AM1975MA/Test/blob/5752452e565037b790a4099c9d5f8de9d5788509/etf-trader-v3%20corrected/reports/L06/20261021_RISK_POLICY_SKILL.md) il classificatore del peggior decile raggiunse un’AUC di 0,755. Applicando il veto, la quota di casi in cui i tre selezionati contenevano il vincitore del paniere scese dal 42,75% al 20,64%. Lo studio misurava la selezione, senza calcolare il CAGR.

**Per Perseo.** Valutare insieme vincitori inclusi, perdite sulle altre posizioni, rialzi persi ed effetto degli ordini sul conto. Conservare un controllo semplice di momentum e uno basato sul solo rischio.

## Tra ottobre e novembre 2026 · quando cambiare ETF

Nei test OLC su EU165 e USA149, i risultati principali del 2021–2024 e quelli dell’intero percorso da febbraio 2019 alla prima apertura di luglio 2026 hanno durate diverse. Le commissioni seguono le convenzioni dei rispettivi motori. [Rassegna degli esperimenti](https://github.com/AM1975MA/Test/blob/26f962502db9fa3eb527423720fdea65f7698ee2/research/olc111/research/history/PRIOR_RESEARCH_REVIEW.md)

| Decisione | Evidenza | Indicazione per Perseo |
|---|---|---|
| Mantenere il titolo già posseduto | [OLC22](https://github.com/AM1975MA/Test/blob/31630be990982847940c2863a32f3275c5376006/research/olc22_target_hysteresis_20261102/RESULTS.md) provò sei margini positivi per rinviare la sostituzione. Tutti ridussero il CAGR in entrambi i mercati nel 2021–2024, pur riducendo le rotazioni. | Misurare il rendimento perso aspettando, insieme ai costi risparmiati. |
| Stabilire l’apertura utilizzabile | [OLC32](https://github.com/AM1975MA/Test/blob/3717924ef11e58263961d0c98a0b806976a3c8fb/research/olc32_economic_edge_20261103/RESULTS_IT.md) recuperò 278 rendimenti mensili per singolo ETF correggendo due estremi del calendario europeo dal 1° al 2 giugno 2020. Negli USA mancava l’indicazione originale delle quotazioni osservate. | Conservare calendario locale, prezzi osservati e motivi di esclusione. Una quotazione mancante non equivale a rendimento zero. |
| Decidere il peso e la data di ingresso | [OLC70](https://github.com/AM1975MA/Test/blob/f49f5c560d8bf74ba52c314b63b949787cb4492a/research/olc70_common_state_20261107/REPORT_OLC70_IT.md) confrontò quattro azioni a parità di quantità e cassa iniziali. In cinque confronti su sei la previsione del vantaggio risultò meno precisa della media storica. | Lo stato comune permette di attribuire il risultato alla scelta. Il valore della previsione richiede una verifica separata. |
| Ripartire il capitale fra i primi due ETF | [OLC74](https://github.com/AM1975MA/Test/blob/12908133d98dba91d09cdb1a5266a64421d9d075/research/olc109/research/prior_repo/OLC74_REPORT_IT.md) incluse tutte le 45 coppie mensili fra i primi dieci. Nel 2021–2024 la regressione sulle coppie ebbe un errore quadratico medio superiore alla previsione zero in entrambi i mercati. | Dare lo stesso peso totale a ogni mese. Le coppie dello stesso mese condividono gli eventi di mercato. |

### OLC65 · il limite della lista dei candidati

[OLC65](https://github.com/AM1975MA/Test/blob/0cfaec3bc523feabaaffcd565a9d386a54a97340/research/olc65_top2_errors_20261107/REPORT_OLC65_IT.md) osservò 48 segnali mensili per mercato nel 2021–2024. Per ogni segnale identificò a posteriori i due ETF con rendimento maggiore nelle successive 21 sedute. Ogni mercato offre quindi 96 posti da ritrovare.

| Posizione nella graduatoria al segnale | Europa | USA |
|---|---:|---:|
| [Già nei primi due](https://github.com/AM1975MA/Test/blob/0cfaec3bc523feabaaffcd565a9d386a54a97340/research/olc65_top2_errors_20261107/REPORT_OLC65_IT.md) | 10 | 9 |
| [Dal terzo al decimo posto](https://github.com/AM1975MA/Test/blob/0cfaec3bc523feabaaffcd565a9d386a54a97340/research/olc65_top2_errors_20261107/REPORT_OLC65_IT.md) | 25 | 20 |
| [Fuori dai primi dieci](https://github.com/AM1975MA/Test/blob/0cfaec3bc523feabaaffcd565a9d386a54a97340/research/olc65_top2_errors_20261107/REPORT_OLC65_IT.md) | 61 | 67 |

Anche scegliendo perfettamente dentro i primi dieci, si potevano recuperare solo [35 posti su 96 in Europa e 29 su 96 negli USA](https://github.com/AM1975MA/Test/blob/0cfaec3bc523feabaaffcd565a9d386a54a97340/research/olc65_top2_errors_20261107/REPORT_OLC65_IT.md). Eppure la migliore coppia possibile entro quei dieci avrebbe colmato il [60,53% e il 56,69% del divario lordo di rendimento](https://github.com/AM1975MA/Test/blob/0cfaec3bc523feabaaffcd565a9d386a54a97340/research/olc65_top2_errors_20261107/REPORT_OLC65_IT.md) rispetto alla migliore coppia dell’universo. Un sostituto può far guadagnare molto senza essere fra i due migliori in assoluto.

**Per Perseo.** Ricalcolare il limite per ciascun conto, tenendo fermo il primo ETF e applicando i vincoli di esposizione e acquistabilità. Distinguere il vincitore assente dalla lista, quello escluso dai vincoli e quello disponibile ma ignorato. Con la sola lista dei primi dieci si può misurare il risultato interno alla lista. La copertura dell’intero universo richiede anche i rendimenti degli esclusi.

### OLC99 e OLC102 · due modi già provati per cambiare l’ordine

In [OLC99](https://github.com/AM1975MA/Test/blob/12908133d98dba91d09cdb1a5266a64421d9d075/research/olc109/research/prior_repo/OLC99_REPORT_IT.md) una regressione Ridge contribuiva per il 20% all’ordine dei primi dieci ETF. Sull’intero percorso, a esecuzione DELAY3 e pesi uguali, il CAGR scese dal 22,05% al 19,24% in Europa e dal 43,26% al 39,97% negli USA. Anche estendere l’addestramento all’universo intero o usare 1.780 simulazioni alternative dalla stessa situazione iniziale lasciò il rendimento sotto il riferimento.

[OLC102](https://github.com/AM1975MA/Test/blob/12908133d98dba91d09cdb1a5266a64421d9d075/research/olc109/research/prior_repo/OLC102_REPORT_IT.md) mantenne identico l’ingresso alla terza apertura. La media dei ranghi delle tre chiusure con pesi 50%, 30% e 20% portò il CAGR dal 22,19% al 16,17% in Europa e dal 42,81% al 33,53% negli USA.

**Per Perseo.** Un test sulla seconda posizione deve identificare l’ETF sostituito, l’alternativa disponibile e il costo aggiuntivo. Registrare anche i mesi in cui la regola lascia invariata la coppia.

## Novembre 2026 · dal trasferimento su Trade Republic alle prove Xetra

Il [test OLC105](https://github.com/AM1975MA/Test/blob/12908133d98dba91d09cdb1a5266a64421d9d075/research/olc109/research/prior_repo/OLC105_REPORT_IT.md) limitava gli acquisti a 29 nuovi ISIN e utilizzava altri 165 strumenti per costruire il contesto. I soli 29 fondi non soddisfacevano i [requisiti originari dei gruppi](https://github.com/AM1975MA/Test/blob/12908133d98dba91d09cdb1a5266a64421d9d075/research/olc109/research/prior_repo/OLC105_CLUSTER_TRANSFER_ADDENDUM.md). Su [80 cicli da marzo 2020 a novembre 2026](https://github.com/AM1975MA/Test/blob/12908133d98dba91d09cdb1a5266a64421d9d075/research/olc109/research/prior_repo/OLC105_REPORT_IT.md), il modello congelato con ingresso immediato e pesi uguali rese il 5,20% annuo, contro il 14,50% dell’ETF World e il 16,12% del momentum a 252 sedute. I controlli semplici avevano protezioni diverse. Questo universo era distinto dal successivo conto TR di Perseo.

[OLC109](https://github.com/AM1975MA/Test/blob/12908133d98dba91d09cdb1a5266a64421d9d075/research/olc109/RAPPORTO_OLC109_IT.md) passò a un catalogo di 2.096 ISIN quotati in euro su Xetra. Il catalogo corrente espone lo studio al rischio di escludere fondi cessati. Dal 2 marzo 2020 al 30 ottobre 2026 la simulazione all’apertura successiva applicò 15 punti base per lato più un euro per ordine.

Con liquidità e correlazione già controllate, [richiedere un trend positivo al solo sfidante del secondo ETF](https://github.com/AM1975MA/Test/blob/12908133d98dba91d09cdb1a5266a64421d9d075/research/olc109/RAPPORTO_OLC109_IT.md) portò il CAGR dal 17,84% al 25,75%, con MaxDD invariato a −37,92%. In 80 intervalli con lo stesso stato iniziale per entrambe le alternative, il filtro cambiò 40 scelte, di cui 24 favorevoli. Il guadagno medio fu 87,26 punti base sui cambi e 43,63 su tutti gli intervalli. Queste medie non si possono capitalizzare come un conto continuo.

Il candidato emerse dopo [40 configurazioni](https://github.com/AM1975MA/Test/blob/12908133d98dba91d09cdb1a5266a64421d9d075/research/olc109/RAPPORTO_OLC109_IT.md). Ritardando gli ordini di una e due sedute il CAGR scese rispettivamente al 18,65% e al 13,19%. L’esperimento suggerisce di verificare la qualità dello sfidante e la sensibilità all’esecuzione prima di adottare una regola di sostituzione.

## OLC110–114 · uscita, liquidità e rientro

Nello scenario principale di [OLC110](https://github.com/AM1975MA/Test/blob/5752452e565037b790a4099c9d5f8de9d5788509/research/olc110/RAPPORTO_OLC110_IT.md), mantenere il 75% di esposizione ai ribilanciamenti mensili produsse un CAGR del 20,50% e un MaxDD di −31,96%. Superò tutte e nove le protezioni dinamiche su entrambe le misure. Il controllo meccanico rende visibile il beneficio ottenibile riducendo semplicemente il capitale esposto.

Con [OLC111](https://github.com/AM1975MA/Test/blob/26f962502db9fa3eb527423720fdea65f7698ee2/research/olc111/RAPPORTO_OLC111_IT.md) la simulazione principale adottò la chiusura successiva. Il CAGR di riferimento sull’intero periodo divenne 22,57%. Il modello con la struttura per scadenze della volatilità implicita si fermò al 15,95%.

La variante primaria di [OLC112](https://github.com/AM1975MA/Test/blob/26f962502db9fa3eb527423720fdea65f7698ee2/research/olc112/RAPPORTO_OLC112_IT.md) rese il 15,90%. [OLC113](https://github.com/AM1975MA/Test/blob/3fb4b44141bfe18cf8dde771a63e0686d400bdec/research/olc113/RAPPORTO_OLC113_IT.md) individuò una discrepanza decisiva. L’addestramento presupponeva il ritorno alla strategia alla scadenza mensile, mentre il conto in liquidità poteva saltarla indefinitamente. In un episodio saltò 11 scadenze. Ripristinando il ritorno mensile, il CAGR raggiunse il 24,16% con MaxDD quasi identico a quello della base.

[OLC114](https://github.com/AM1975MA/Test/blob/1f212eaa061a01278137b1caeb1313e2da85e060/research/olc114/RAPPORTO_OLC114_IT.md) confrontò piani completi per singola posizione. Dal 4 luglio 2022 al 30 ottobre 2026, quando il modello poteva intervenire, il CAGR salì dal 20,01% al 21,40% e il MaxDD passò da −36,51% a −27,24%. Nell’intero storico il CAGR fu 23,49% e il MaxDD −36,10%. Ci furono solo dieci piani e tre riacquisti. Il miglioramento non superò la soglia prevista dallo studio.

**Per Perseo.** Confrontare le uscite a parità di destinazione della riserva. Per studiare il rientro, fissare le stesse uscite e confrontare attesa mensile, anticipo meccanico e anticipo previsto. Usare lo stesso calendario per costruire gli esiti di addestramento ed eseguire gli ordini. Riportare sia il conto intero sia la finestra in cui il modello poteva agire.
