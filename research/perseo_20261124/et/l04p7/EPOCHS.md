# L04P7 · Che cosa impara la rete nella prima epoch?

24 dicembre 2026 · Chat ETF «Verifica se il test delle reti neurali è concluso». Replica tecnica del [risultato L04P7](https://github.com/AM1975MA/Test/blob/53b123988e2c346a2c84986b220448f3243d7e02/research/perseo_20261124/et/l04p7/README.md) e diagnosi esplorativa aggiuntiva L04P7-E sul medesimo storico. [Piano originale](PIANO.md). Il confronto esteso è retrospettivo.

**Mantenere S su A2.** La prima epoch aggiorna i pesi, ma il miglioramento esterno è troppo piccolo e incerto per attribuirle un vantaggio affidabile. Su TR, anche dopo 24 epoch, la rete non evita alcun falso cambio. Nei casi in cui può bloccare S, l'errore medio peggiora proseguendo l'addestramento.

## 1. Perché veniva scelta una sola epoch?

A ogni data si riparte dai pesi iniziali. Adam aggiorna i pesi una volta per passaggio completo su tutto il training set. Le due reti con semi diversi sono addestrate separatamente e le probabilità vengono mediate. Le 34 date esterne sono rinnovi mensili da gennaio 2024 a ottobre 2026. A ogni rinnovo cambia il campione ammesso.

Il minimo selezionabile originario era una epoch. Abbiamo ammesso anche zero, conservando l'architettura e il learning rate già scelti a ciascuna data. Si parte dall'errore a pesi iniziali e si ripristina il miglior punto dopo quattro passaggi consecutivi senza un miglioramento di almeno 0,0001. Il confronto usa le previsioni interne progressive già mature. Non ridefinisce la selezione delle architetture.

| Area | Scelte di 1 su 34 nel test originale | Scelte di 0 su 34 ammettendo 0 | Brier medio interno a 0 | A 1 | A 24 |
|---|---:|---:|---:|---:|---:|
| TR | 34 | 34 | 0,24017 | 0,24061 | 0,25265 |
| USA | 22 | 19 | 0,24272 | 0,24247 | 0,26020 |
| EU | 34 | 34 | 0,24087 | 0,24172 | 0,25801 |

Su TR in 28 rinnovi su 34 il primo passo peggiora la validazione interna. Nei restanti sei il guadagno non basta per superare la tolleranza. Le finestre condividono parte dello storico. La scelta di zero indica che l'addestramento non ha superato quel criterio, senza dimostrare la superiorità generale dei pesi casuali.

## 2. Cosa accade fuori campione?

Brier più basso indica un errore minore. Ogni data utile pesa uno. La probabilità riguarda un'inversione condizionata a un nuovo movimento di almeno il 3% in modulo. Il riferimento storico usa solo esiti conclusi. La previsione costante del 50% ha sempre Brier 0,25000.

| Campione | Casi / date | 0 epoch | 1 epoch | 24 epoch | Frequenza storica |
|---|---:|---:|---:|---:|---:|
| TR catalogo | 5.120 / 31 | 0,23897 | 0,23870 | 0,23584 | 0,24585 |
| USA catalogo | 578 / 30 | 0,24225 | 0,24114 | 0,23893 | 0,25230 |
| EU catalogo | 630 / 31 | 0,24811 | 0,24820 | 0,25090 | 0,24852 |
| TR cambi proposti su A2 | 302 / 30 | 0,26187 | 0,26182 | 0,26469 | 0,24684 |
| USA cambi proposti su A2 | 13 / 8 | 0,24832 | 0,24598 | 0,21588 | 0,25030 |
| EU cambi proposti su A2 | 37 / 14 | 0,24957 | 0,24984 | 0,24543 | 0,25516 |

La colonna 1 fissa una sola epoch anche sugli USA, dove la selezione originale ammette fino a quattro e dà 0,24077 sul catalogo. Il sottoinsieme A2 comprende le decisioni in cui S aveva colto il segno precedente e ora proponeva un cambio. Per il Brier serve un secondo esito estremo. Per i conteggi delle transizioni A2 serve invece che entrambi gli estremi appartengano ad A2. I due denominatori differiscono.

**TR.** Il primo aggiornamento sposta le probabilità in media di 0,263 punti percentuali in valore assoluto. Migliora il Brier in 18 date su 31. Il 96,2% del vantaggio osservato rispetto alla frequenza era già presente all'inizializzazione. La differenza a 1 rispetto a 0 è −0,000271 sul catalogo e −0,000053 sui cambi A2. Le rispettive bande a sei mesi comprendono zero, da −0,001129 a +0,000783 e da −0,000733 a +0,000600.

**Controllo su 12 ulteriori coppie di semi.** A una epoch tutte migliorano sul catalogo TR rispetto ai propri pesi iniziali e solo due battono la frequenza. A 24 epoch nove battono la frequenza. Sui 302 cambi A2 nessuna delle dodici batte la frequenza né a 1 né a 24. Qui il Brier medio delle coppie passa da 0,25143 a 0,25146 e poi a 0,25635. I semi misurano la sensibilità all'inizializzazione sullo stesso campione.

## 3. Falsi cambi e inversioni

| TR A2 | Interventi | Falsi | Dannosi | Esatte | Perse rispetto a S | Nuove |
|---|---:|---:|---:|---:|---:|---:|
| S | 0 | 325 | 148 | 146 | 0 | 0 |
| Rete selezionata | 0 | 325 | 148 | 146 | 0 | 0 |
| Rete a 24 epoch, diagnosi | 2 | 325 | 148 | 146 | 0 | 0 |
| Ridge | 0 | 325 | 148 | 146 | 0 | 0 |
| Random Forest | 1 | 325 | 148 | 146 | 0 | 0 |
| XGBoost | 12 | 321 | 144 | 142 | 8 | 4 |
| CatBoost | 0 | 325 | 148 | 146 | 0 | 0 |
| PM di L04P6 | 29 | 308 | 131 | 155 | 1 | 10 |

I 325 falsi di S su 852 coppie stabili includono 177 correzioni di errori precedenti. Per le 584 inversioni reali occorre cogliere entrambi i segni. La perdita di una singola inversione di S resta visibile anche se compensata. XGBoost interviene solo il 2 febbraio 2024. Su USA ed EU i cinque metodi lasciano A2 invariato, rispettivamente 21 e 29 falsi, 6 e 16 esatte. Per tutte le durate fisse da 0 a 24 le soglie sono ricalcolate sui soli esiti interni con la regola originale. Nessuna durata riduce i falsi in alcuna area.

**Limite e seguito.** Le statistiche esterne non servono a scegliere oggi la durata migliore. Per riesaminare il filtro servono date nuove e una prova focalizzata sui cambi di S, con zero epoch e frequenza come controlli. Tenere invariati S, F7 e UNICA. Nessun test di rendimento o ordine operativo.

## Riproduzione

Dalla radice dell'archivio privato Perseo_L04P7.zip con i risultati originali verificati, copiare in p7 i file epoch_fit.py, epoch_fit.sh ed epoch_score.py di questo supplemento. Eseguire `bash p7/epoch_fit.sh`, poi `python -B p7/epoch_score.py` e `sha256sum --quiet -c p7/epoch.sha256`. I dati originali provengono da Perseo_L04P6.zip, SHA-256 668fbffa052d6eb1fec63cfcfd9e7bd431ee2af0679a4c1065d1084dd97d3c89. Le previsioni individuali restano private, rigenerabili con semi 147 e 347 e dodici coppie (900…911, 1100…1111). I calcoli originali sono stati rifatti da P6. Le impronte dei percorsi, dei modelli classici e delle uscite congelate coincidono. Le 126 righe di summary.csv coincidono con il conteggio ricostruito dalle regole P6.

- [Curve 0–24](epochs.csv). La colonna fit media il Brier di addestramento delle singole reti sulle origini esterne con candidati. Le colonne brier e avg12 riportano l'errore esterno della coppia principale e la media degli errori delle 12 coppie aggiuntive. pooled24 aggrega le 24 reti aggiuntive prima di misurare l'errore.
- [Scelte interne](epoch_inner.csv), [conteggi A2](epoch_decisions.csv) e [valori mensili](epoch_monthly.csv). La voce allow0 include l'epoca zero. La voce original riproduce le decisioni congelate.
- [Incertezza](epoch_bands.csv). Bootstrap appaiato sulle 34 date, 10.000 repliche circolari a blocchi di 3 e 6 mesi. Bande al 95% con Bonferroni sui cinque confronti per mercato, campione, serie e blocco. −1 indica la frequenza. Il controllo è esplorativo e non corregge per tutte le ipotesi esaminate in Perseo.
