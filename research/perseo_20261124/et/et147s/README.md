# ET147S · Apprendimento supervisionato su tutti gli ETF idonei

18 dicembre 2026 · [Protocollo](https://github.com/AM1975MA/Test/blob/0005ee402182a7e95edda36a2970b2d649bbf4f2/docs/perseo/esperimenti/2026-12-18_ET147S_v1.md) · [Blocco prima delle misure](https://github.com/AM1975MA/Test/blob/9bf37623f1353afcbcf755aff69e71fd946c85bf/research/perseo_20261124/et/et147s/lock.csv)

**Decisione.** Nessuna sostituzione di ET145D per la graduatoria. Su Trade Republic (TR) intero la media semplice dei modelli riduce l'errore delle probabilità rispetto a ET144. Da confermare su date nuove. R e gli altri layer, conto, ordini e costi invariati. ET147 A–E rimane una proposta separata.

## Metodo

Pannello di 58.030 ETF-mese idonei dal 2022, una linea per famiglia P01, stime distinte USA in USD, EU e TR in EUR. Da gennaio 2024 a ottobre 2026 inclusi, 34 piani per mercato. A ciascuna data si riaddestra dal primo mese usando solo esiti conclusi prima del piano. Si prevedono tutti gli idonei, inclusi quelli di cui in seguito mancherà l'esito. Graduatoria R congelata senza reintegro. USA 2.343 esiti su 2.414 e 33 mesi, EU 3.545 su 3.548 e 34 mesi, TR 30.069 su 31.557 e 33 mesi. Totale 35.957 su 37.519. I confronti sono mensili con uguale peso per data. Stesse limitazioni di disponibilità storica e rendimenti totali di ET146.

Tre classi ET119, almeno 5 punti percentuali sopra o sotto la mediana dei rappresentanti validi, e classe intermedia. In parallelo rendimento semplice tra aperture e percentile mensile futuro. Per ciascun bersaglio si usano famiglia lineare, Random Forest, Extra Trees, gradient boosting a istogrammi e LightGBM, più la media semplice delle cinque previsioni. LambdaRank LightGBM apprende separatamente la graduatoria con dieci livelli di rilevanza mensile. 31 ingressi, compresi gli assi, gli ottanti, la velocità angolare e il rango R relativo. Normalizzazione e imputazione solo su storico maturo, pesi totali uguali per mese. Configurazioni fisse. Nessuna ricerca dei parametri sulle date di valutazione.

## Ordinamento di tutti gli esiti

Quota media mensile delle coppie con rendimenti diversi ordinate correttamente, con mezzo punto ai pari. 50% indica il caso. Le prime cinque righe usano la previsione del percentile. Le coppie non sono indipendenti.

| Metodo | USA | USA 20 | EU | EU 20 | TR | TR 20 |
|---|---:|---:|---:|---:|---:|---:|
| Ridge | 50,9% | 53,2% | 49,8% | 51,8% | 52,7% | 52,4% |
| Random Forest | 51,1% | 52,5% | 49,4% | 49,7% | 51,2% | 51,9% |
| Extra Trees | 50,4% | 53,0% | 50,3% | 51,7% | 51,5% | 51,9% |
| Gradient boosting a istogrammi | 50,2% | 52,5% | 49,5% | 48,6% | 51,2% | 52,5% |
| LightGBM | 50,0% | 52,1% | 49,4% | 50,4% | 51,6% | 52,6% |
| Media percentile | 50,5% | 52,6% | 49,5% | 49,7% | 51,8% | 52,8% |
| LambdaRank | 50,3% | 51,6% | 49,3% | 48,3% | 52,4% | 49,6% |
| ET145D | 54,0% | 57,0% | 51,0% | 51,8% | 51,9% | 50,5% |
| ET146 con velocità angolare | 53,8% | 56,9% | 51,0% | 51,8% | 51,9% | 50,5% |

### Trasferimento ai primi di R

| Fascia cumulata | USA media / D | EU media / D | TR media / D |
|---|---:|---:|---:|
| 20 | 52,6 / 57,0% | 49,7 / 51,8% | 52,8 / 50,5% |
| 10 | 50,8 / 55,6% | 50,9 / 51,3% | 53,4 / 53,1% |
| 5 | 44,8 / 54,5% | 52,6 / 48,2% | 54,2 / 53,3% |
| 2 | 57,6 / 57,6% | 55,9 / 41,2% | 60,6 / 63,6% |

Nei primi due basta una coppia per mese, quindi appena 33, 34 e 33 coppie. Nessuna scelta di K basata sul massimo storico. Nei primi 20 USA, 6.270 coppie in 33 mesi, correlazione media di Spearman 0,071 per il percentile medio, 0,037 per LambdaRank e 0,192 per D. Ordinando per rendimento stimato medio si ottiene 52,2%, per probabilità rialzo meno ribasso 52,0%. Entro 5 punti di rischio q (2.623 coppie) il percentile medio scende a 50,9% contro 56,1% di D. Limitando a posteriori alle 184 coppie di code opposte su 26 mesi, 57,7% contro 67,3% di D e 74,5% della versione angolare. Quest'ultima percentuale non è impiegabile come previsione di successo su tutte le coppie.

## Probabilità e rendimento

Brier a tre classi come somma degli errori quadratici delle probabilità. Valori minori sono migliori. Riferimento ET144 con AB, fall e probabilità intermedia 1−A. Per rendimento e percentile, errori assoluti medi contro D e C di ET144 rispettivamente.

| Mercato | Brier media / ET144 | MAE rendimento in pp media / ET144 | MAE percentile su 100 media / ET144 |
|---|---:|---:|---:|
| USA | 0,28045 / 0,27789 | 3,75 / 3,70 | 25,15 / 25,34 |
| EU | 0,14597 / 0,14578 | 2,74 / 2,65 | 25,08 / 24,99 |
| TR | 0,18884 / 0,19172 | 3,01 / 2,97 | 25,05 / 24,98 |

Unica differenza robusta tra quelle preregistrate, riduzione Brier su TR intero di 0,00288 (circa 1,5% relativo), banda più ampia 0,00014–0,00562. Nei primi 20 TR il Brier scende da 0,69237 a 0,66688 senza superare tutti i controlli. Il vantaggio sulle probabilità non dimostra un vantaggio direzionale. Bande simultanee max-t al 95% su 18 confronti per mercato, 12.000 bootstrap circolari sincronizzati per blocchi di 3, 6 e 12 mesi, nessuna replica omessa. Risultato richiesto a tutte le durate. Gli altri confronti sono descrittivi. Storico già usato per sviluppare i predittori, nessuna conferma indipendente.

## Controlli e riproduzione

Dalla directory research/perseo_20261124/et del ramo di ricerca usare bash et147s/replica.sh con PERSEO_Q assoluta, ambiente di ET146 e LightGBM 4.7.0. Ripristinare gli input privati e le previsioni ET144–146 come descritto nei relativi rapporti. Le previsioni ET147S sono nel pacchetto in Library. Verificati 102 blocchi, corrispondenza delle date e numerosità con ET144, Brier, medie, concordanza con Kendall corretta per parità e Spearman su 510 sottoinsiemi. Ricalcolo integrale delle metriche a impronte uguali. Ripetuto l'addestramento del primo piano di ogni mercato con esatta corrispondenza delle tre impronte (replay.py). Autocontrollo, senza replica indipendente di tutti gli addestramenti.

[Probabilità ed errori](prob.csv) · [Graduatorie](rank.csv) · [Bande](bands.csv). k=0 indica tutti. cc usa tutti i rendimenti diversi, sim richiede anche distanza q entro 5 punti e opp aggiunge code opposte. rho è Spearman. avg indica media semplice, ref ET144, pct percentile, ret rendimento, net probabilità rialzo meno ribasso. I suffissi months riportano i mesi utilizzabili. Delta positivo nelle bande favorisce il nuovo metodo.