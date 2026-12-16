# ET79–82 · Quanto aggiunge la previsione rispetto alla graduatoria esistente?

16 dicembre 2026 · USA, Europa e Trade Republic (TR). Ricerca retrospettiva. [Perseo_ET79-82.pdf](https://chatgpt.com/library?file_id=libfile_fde3_f-d0c7c5fe7f1881918cbb09bddb07916e_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Sintesi numerica](out/summary.csv) · [Controlli](out/verification.csv) · [Protocollo](../../../../docs/perseo/esperimenti/2026-12-16_ET79-82_v1.md).

**Decisione.** Evidenza predittiva aggiuntiva inconclusiva. Respinte le regole comuni di sostituzione. UNICA resta il riferimento ed E14 la candidata. Nessun aggiornamento operativo. Le simulazioni di portafogli casuali restano sospese.

## Origine dei dati e metodi

Dal primo piano attivo di ogni mese all’apertura del primo piano del mese seguente. Un rappresentante P01 per famiglia. Stime trimestrali su dati dal 2020 con scadenza strettamente precedente al trimestre. Ogni data ha pari peso. Il riferimento Ridge E01 combina i tre mercati a pari peso. I modelli aggiuntivi sono locali per contenere le duplicazioni tra EU e TR. I campi sono ORIG, top2, top10, VOL, mom21, MOM, mom126 e distance. Il punteggio ORIG ordina i candidati, F7 identifica i titolari del piano e UNICA è il confronto del conto. Sono tre riferimenti distinti.

Da gennaio 2022 a ottobre 2026, 58.244 previsioni ETF su 174 piani e 2.619 alternative incluso il mantenimento. [Copertura](out/coverage.csv) minima di 20 rappresentanti, 80% di rendimenti osservabili e otto esiti sui dieci ORIG. Le aperture D2 e i volumi devono essere positivi agli estremi. USA e TR non hanno la scadenza di ottobre 2026. A novembre e dicembre 2023 TR ha solo 23/715 e 26/727 esiti. Questi quattro casi restano nel conto ed escono dal punteggio. Per la graduatoria servono dieci esiti su dieci, perciò su TR si escludono altri quattro mesi. I test sui cambi richiedono anche i titolari osservabili e le alternative ammesse. Ultima valorizzazione il 2 novembre 2026.

Ho adattato i metodi della [rassegna S01–S16](../../../../docs/perseo/letteratura-20261216/PREDIZIONE_RANKING_REGRESSIONE.md). Da Han, He, Rapach e Zhou (S03) vengono la stima trasversale e la combinazione delle previsioni. Da Gong e Müller (S01) deriva la probabilità di superare la mediana, qui stimata sugli ETF. Da Poh et al. (S04) il confronto a coppie, qui limitato anche alle sostituzioni praticabili. Da Liu, Pan e Wang (S05, scheda bibliografica) la riduzione della previsione verso un riferimento, qui applicata dopo la scelta del candidato. S06 e S14 motivano i controlli sulla combinazione semplice e sulla sequenza delle stime. Universo, obiettivo, modelli e vincoli sono specifici di Perseo.

## ET79 · Rendimento del singolo fondo meno media del paniere

In tabella la riduzione percentuale dell’errore quadratico medio sui dieci rispetto alla previsione di scarto nullo. Per la probabilità, Brier minore è migliore e 0,25 è la previsione costante del 50%.

| Paniere | Mesi | Ridge E01 | Media di 8 | LASSO | Brier foresta | Brier logistica |
|---|---:|---:|---:|---:|---:|---:|
| USA | 57 | +0,935% | +0,311% | 0% | 0,25133 | 0,24834 |
| EU | 58 | −0,448% | +0,007% | 0% | 0,25182 | 0,25392 |
| TR | 55 | +0,553% | +0,200% | 0% | 0,25006 | 0,25192 |

Tutti i 60 vettori LASSO sono nulli. A pari punteggio l’ordine ORIG si conserva meccanicamente. Nella [diagnosi di scala ET79B](out/scale_summary.csv) la penalità relativa validata su tutto il paniere resta inattiva in USA e TR. In EU lavora in tre trimestri su venti, riduce l’errore rispetto a zero dello 0,11% e perde 0,29 punti mensili sulla coppia ORIG. [Errori](out/reg_summary.csv) · [Probabilità](out/prob_summary.csv) · [Calibrazione](out/calibration.csv).

## ET80 · Scelta della coppia e valore del cambio

| Paniere | Mesi completi | IC ORIG → Ridge | Precisione dei primi due | Inversioni favorevoli | Coppie diverse senza top2 | Scarto senza top2 | SWAP meno ALL | SWAP meno F7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 57 | 0,082 → −0,001 | 29/114 | 13/29 | 55 | −2,16 | +0,31 | −1,20 |
| EU | 58 | 0,135 → 0,051 | 36/116 | 16/35 | 55 | −0,78 | −0,11 | −1,18 |
| TR | 51 | 0,070 → 0,105 | 19/102 | 15/28 | 49 | −0,21 | +0,02 | −1,61 |

L’IC è la correlazione media di Spearman fra punteggio e rendimento sui dieci. La precisione conta quanti ETF selezionati finiscono tra i migliori due della stessa rosa. Ridge replica la coppia ORIG 166 volte su 166. Delle 92 inversioni, 44 favoriscono il nuovo primo. Conteggi descrittivi a posteriori da [classifiche](out/ranking.csv) e [risultati per nome](out/top10.csv.gz), calcolati in [report.py](report.py). Con pesi 50/50 l’inversione ha effetto nullo. Il numero di ETF resta una questione distinta.

Gli scarti sono punti percentuali lordi per piano. [ET80B](out/ablation_summary.csv) ristima la Ridge senza il campo top2, noto al momento della selezione. Il confronto con ORIG include anche i mesi senza cambio. Togliendo tutti i campi di rango gli scarti diventano −1,60, −0,70 e −0,79. La dipendenza da top2 non costituisce di per sé uso di informazione futura.

[SWAP](out/duels.csv) apprende dalle sole sostituzioni ammesse prima dei veti. ALL apprende da tutti i duelli. Le ultime due colonne riguardano 45, 56 e 47 piani. Il 4 gennaio 2022 SWAP cede 27,29 punti al mantenimento negli USA e 4,04 in TR. In EU guadagna 2,68 punti il 1° febbraio e ne perde 1,47 il 1° marzo. [Altri confronti](out/duel_summary.csv) · [Controllo M5](out/dlist.csv).

## ET81 · Margine della singola sostituzione dopo la selezione

Una proposta a massimo vantaggio lordo ponderato, poi correzione locale verso zero dai soli vincitori passati con esito disponibile. Almeno 12 date mature. Nessun secondo tentativo. La stima del costo orienta la decisione e il conto addebita una sola volta gli oneri simulati. Questa prova riguarda il cambio di nome. Il sovrappeso del secondo ETF di MARGINE era oggetto di [ET78C](../et78c/README.md).

| Paniere | Proposte con esito | Riduzione MSE vs grezzo / zero | Cambi / ordini totali | CAGR UNICA → corretto | Δ massimo drawdown¹ | Δ CAGR peggiore fra scenari | Δ CAGR senza il miglior cambio |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 32 | +5,02% / 0,00% | 4 / 417 | 50,30% → 46,15% | −0,003 | −4,15 | −3,60 |
| EU | 42 | +10,20% / −0,02% | 7 / 256 | 24,36% → 17,46% | −3,002 | −7,35 | −7,79 |
| TR | 34 | −0,97% / −0,23% | 6 / 412 | 43,69% → 39,06% | −2,063 | −4,63 | −4,82 |

¹ Differenze in punti percentuali contro UNICA nello stesso scenario. Drawdown espresso con segno negativo, più basso indica una perdita maggiore. Il miglior cambio è quello la cui omissione produce il saldo più basso, anche quando tutti i contributi sono negativi. I costi base sono 15 punti base per lato più una unità monetaria per ordine. Controlli a 30 punti base, ritardo di un’apertura e stress congiunto con altri 10 punti base sugli stop. Imposte escluse. USA in USD, EU e TR in EUR.

In 4/4, 7/7 e 1/6 cambi il preventivo era inferiore al costo del piano. Un vantaggio previsto quasi nullo può così passare il filtro. I 17 casi di omissione singola e i tre con omissioni congiunte restano tutti sotto UNICA. [Margini](out/margins.csv) · [80 conti simulati](out/accounts.csv) · [Ordini, decisioni e NAV](out).

## ET82 · Diagnosi europea

F7 supera la media delle coppie di profilo simile in EU in 36 mesi su 49, di 1,01 punti lordi per piano e di 0,72 senza i tre migliori mesi. Primo controesempio a luglio 2022, −2,36 punti. In USA la media è +0,95 su 40 mesi e in TR +1,91 su 49. [Abbinamenti](out/attribution.csv) per macroclasse, titolari conservati e prossimità in momentum, rischio, liquidità e correlazione. La macroclasse TR discrimina poco. Valuta di esposizione, leva e classificazioni storiche restano da certificare. Confronto descrittivo.

In EU la Ridge riduce l’errore del 3,27% sui primi due e lo aumenta dell’1,45% sui successivi otto. Da −1,32% nel 2022–23 passa a +0,21% dal 2024. [Sezioni](out/slices.csv) con 473 presenze su 580 condivise con TR per ISIN. Le finestre complete non coincidono. [ET82B](out/shared_summary.csv) conserva il tratto comune per 56 mesi con 81,4 ISIN medi. A parità di esiti EU, IC Ridge 0,115 con segnali EU e 0,098 con segnali TR. R² rispettivamente −0,075% e +0,175%. Le informazioni disponibili alla data di stima possono ancora differire.

## Limiti, registrazioni e riproduzione

Solo 25 mesi comuni ai 12 contrasti primari. [Intervalli simultanei al 95%](out/intervals.csv) su 12.000 ricampionamenti sincronizzati a blocchi circolari di sei mesi, tutti comprendenti zero. Stessa conclusione a tre mesi. Due confronti TR passano soltanto a dodici mesi. Dati di sviluppo già osservati, rendimenti di prezzo e disponibilità storica incompletamente certificata. Servono nuove date. Controlli interni, nessuna validazione indipendente.

- [Protocollo principale](https://github.com/AM1975MA/Test/commit/fa5f5463bb5d914beb60190af508f3731679a59e) e [stime congelate](https://github.com/AM1975MA/Test/commit/61f1c4138c9a086c05bc671273780e606215f92b).
- [ET79B](https://github.com/AM1975MA/Test/commit/118da90c78bdc44f595c66ec6d79b80f057fcbae) e [stime di scala](https://github.com/AM1975MA/Test/commit/eec6a26b79c015259c80e14926a12f8cfaa253b8). [ET80B e ET82B](https://github.com/AM1975MA/Test/commit/98bd5df61741ad5f92e379c59a69029244bc7f64) e [nuove graduatorie](https://github.com/AM1975MA/Test/commit/cb2ce14ccc60d2697640c255783f9a639a7a9e31). Diagnosi successive ai primi risultati.
- [Codice e misure](https://github.com/AM1975MA/Test/commit/3632fd63cf983b91d4c08951a4bfb9e4950dd5d1). [18 verifiche temporali](out/prefix.csv) con esiti futuri alterati e [24 controlli di ordini e saldi](out/account_checks.csv) su F7 e UNICA. Per EXSA.DE il calendario è ricostruito con F29 e le sedute P01 Xetra. La seconda esecuzione integrale ha riprodotto le 70 impronte di [outputs.sha256](outputs.sha256).

Dalla radice del repository, il primo comando di verifica usa le tabelle archiviate. Per il ricalcolo completo, in una copia di lavoro, collocare i due archivi privati Perseo_Q_Ricerca_20261213.zip e Perseo_M5_Listwise_Top2_20261211.zip in inputs/ETF sotto la cartella et secondo le [impronte ET55](../et55/inputs.sha256). Le quotazioni originali restano private.

```bash
cd research/perseo_20261124/et
bash et79/replica.sh
bash et79/replica.sh full
python3 et79/report.py Perseo_ET79-82.pdf
```

Ambiente verificato con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, ReportLab 4.4.10. INTER_DIR indica la cartella di Inter_400Regular.ttf e Inter_700Bold.ttf. Impronta SHA-256 del rapporto privato `9ac7c35a452c249227aa1e7f79fa9f6397d56912bf54f743d5888a40f5a6cf68`.
