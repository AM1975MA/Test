# ET174 A–F · Dalla probabilità di uno scarto ai pesi di UNICA

**20 dicembre 2026 · Ricerca storica. Conservare UNICA.** La calibrazione continua L03 supera il criterio predittivo di sviluppo. L05 è inconclusiva. Le due regole di peso sono respinte per la ricomposizione. E14 rimane candidata. Nessun aggiornamento di produzione. La verifica prospettica su P01 è aperta.

[Rapporto HTML](Perseo_ET174.html) · [Scheda A–E](PIANO.md) · [Scheda F](PIANO_F.md) · [Verifica futura](AVANTI.md) · [Criteri A–E](gates.csv) · [Criteri F](f_gates.csv)

## Mandato e cronologia

Chat ETF dopo ET173. Ricercare le tre migliorie e ricomporre i pesi solo con esiti favorevoli. [Base](https://github.com/AM1975MA/Test/commit/82b7215ff27c992c93ae77a0452e029283824963) · [Piano A–E](https://github.com/AM1975MA/Test/commit/f13081ff6cca58596f5ebdf777412686f39e0aff) · [Congelamento A–E](https://github.com/AM1975MA/Test/commit/e6fd543eb02ed8026761fc3959b0c9788bb0f216) · [Risultati A–E e piano F](https://github.com/AM1975MA/Test/commit/bf874aef35b5e0f747c2fb7ef05cf506f79d41ef) · [Congelamento F](https://github.com/AM1975MA/Test/commit/b4e62dc6c382331bb3f4450f81c0803021f53064) · [Verifiche](https://github.com/AM1975MA/Test/commit/01a5de435f7a6f5714818de04f4313c850af237a).

A–E sono registrati prima dei nuovi calcoli su date già esaminate. F è una verifica aggiuntiva decisa dopo aver visto A–E. L'ultimo piano mensile P01 archiviato è ottobre 2026. Non sono state create previsioni retrodatate per novembre o dicembre.

## 1 · Che cosa migliora

Riduzione percentuale degli errori. Positivo indica minore errore. Medie mensili equiponderate sui mesi valutabili di ciascun paniere. Brier per L03, errore quadratico medio in punti² per L05. [Punteggi](local.csv) · [Bande](bands.csv) · [Stabilità](stability.csv) · [Per anno](year_agreement.csv).

| Paniere | Validi | L03 su ET90 | L03 su ET130 | L03 titolari su ET130 | Casi L05 | L05 su ET130 |
|---|---:|---:|---:|---:|---:|---:|
| USA | 2.508 | +3,50% | +0,33% | −0,46% | 191 | +2,57% |
| EU | 5.044 | +3,09% | +1,09% | +2,44% | 182 | +1,73% |
| TR | 44.718 | +4,66% | +1,35% | +1,09% | 1.779 | −3,54% |

**L03.** Universo ET119 e segno ET90 congelati. Evento pari a uno scarto aritmetico di almeno 5 punti in valore assoluto dalla mediana dei rappresentanti. L03 continua interpola una proiezione monotona delle correzioni ET130 sui centri delle fasce. Le correzioni hanno sei mesi neutri e usano solo esiti conclusi prima del trimestre. Il vantaggio rispetto a ET90 ha limite inferiore simultaneo positivo ovunque. Su ET130, solo TR ha un intervallo principale interamente favorevole, da +0,000482 a +0,001776 Brier, confermato con blocchi di tre e dodici mesi. Il vantaggio medio rimane positivo in tutti i panieri senza i tre mesi più favorevoli. Sui soli titolari, in EU il confronto con ET90 grezzo è ancora sfavorevole.

**L05.** La miscela continua tra scala di volatilità e media fissa riduce l'errore rispetto alla sola scala ET122 del 3,65 / 6,61 / 15,54%. Contro la scelta trimestrale ET130 peggiora in TR. In USA ed EU si inverte togliendo i tre mesi migliori. Nessuna banda principale esclude zero. Sono sottoperformance rispetto alla mediana. Un guadagno assoluto può rientrare nella coda negativa. I ribassi assoluti dei due fondi sono separati in [choice_effects.csv](choice_effects.csv). Tra i titolari si osservano appena 9 / 5 / 7 casi di coda.

**Copertura.** Su 55.088 previsioni, 1.651 mancano di endpoint mensile completo, ottobre 2026 negli USA e TR. Altre 1.167 non hanno prezzo o volume valido a entrambi gli estremi. Valutabili 33 / 34 / 33 mesi, con 33 / 29 / 33 mesi contenenti almeno una coda negativa. La valorizzazione economica del 2 novembre è distinta dall'esito P01. [Copertura](coverage.csv) · [Stato trimestrale](training.csv).

## 2 · Il passaggio alla decisione

**H22.** Il danno atteso di coda equivale alla probabilità di estremo moltiplicata per la probabilità condizionata di segno negativo e per la magnitudine condizionata. Se la differenza tra favorito e compagno supera 0,003, il sovrappeso si dimezza rispetto al 50/50. Per esempio, 75/25 diventa 62,5/37,5. Si interviene su coppie attive, con massa e riserve di piano invariate. Questo confronto modifica il peso, non il nome dei fondi. [Piani](plans.csv) · [Decomposizione](decomposition.csv) · [Effetti](choice_effects.csv) · [Cronologia dei cambi](audit.csv).

In 20 / 7 / 14 piani c'è conflitto. Il favorito originario vince 13 su 19 / 4 su 7 / 9 su 13 conflitti valutabili. Su tutti i piani completi, scegliere il compagno nei conflitti indica il vincitore nel 45,45 / 61,76 / 33,33% contro 66,67 / 64,71 / 48,48% del favorito. H22 riduce il peso, l'inversione è solo diagnostica. Per C le bande si riferiscono alla regola sull'intera sequenza mensile. Il confronto condizionato ai conflitti è descrittivo, solo due mesi sono comuni ai tre mercati. Nove piani intermedi TR azzerano la modifica, quattro abbreviano interventi H22. L'esito P01 misura il mese originario, il conto applica i piani intermedi.

I modelli aggiornati modificano appena cinque decisioni rispetto a H11. H22 e H21 coincidono su tutte le date. A probabilità continua la nuova stima di entità non dà alcun incremento alla strategia di pesi. Le prime cifre dopo H o P codificano L03, le seconde L05. 0 indica ET90 o ET122, 1 indica ET130, 2 indica la nuova versione. H dimezza il sovrappeso e P lo annulla nel conflitto. I22 inverte i pesi nel conflitto. HALL dimezza sempre nei piani P01. Le varianti con identica matrice obiettivo riutilizzano lo stesso percorso dopo controllo di uguaglianza elemento per elemento. [Equivalenze](identity.csv).

**M2.** Contributo dei rialzi, dei ribassi e della zona centrale secondo le tre stime di entità ET130. Si varia solo L03. La stessa soglia di 30 pb scatta 6 / 3 / 1 volte. Rispetto a M1 cambiano solo due decisioni in EU. L'errore quadratico sul differenziale della coppia sale rispetto a M1 nei tre mercati. Rispetto a prevedere differenziale zero migliora solo TR. [Stime](balance_plan.csv) · [Confronti locali](f_local.csv) · [Bande](f_bands.csv) · [Per anno](f_annual.csv).

## 3 · Il conto

Dal 2 gennaio 2024 al 2 novembre 2026, 34 mesi di sviluppo. CAGR dopo gli attriti e prima delle imposte. Controllo Q D2 dal 2020 con pesi di slot e difese di UNICA. Riserve EU recuperate dai pesi obiettivo datati come in ET173. Stato patrimoniale, stop e rientri ricalcolati. Base 15 punti base per lato più 1 per ordine. Gli stress portano la componente proporzionale a 30 pb, ritardano l'esecuzione di un'apertura oppure combinano le due condizioni aggiungendo 10 pb sugli stop. [Scenari A–E](gains.csv) · [Scenari F](f_gains.csv) · [Anni e frazioni di anno](annual.csv) · [Omissioni H22](omissions.csv) · [Omissioni M2](f_omissions.csv).

| Paniere | UNICA | F7 | H22 | Δ su UNICA | M2 | Δ su UNICA | Calo max UNICA → H22 |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 67,57% | 61,51% | 58,95% | −8,63 pp | 64,98% | −2,59 pp | −24,84% → −26,18% |
| EU | 28,08% | 27,55% | 28,42% | +0,34 pp | 27,76% | −0,32 pp | −18,83% → −17,99% |
| TR | 65,43% | 63,46% | 63,14% | −2,29 pp | 65,26% | −0,17 pp | −26,31% → −25,78% |

Le differenze utilizzano le cifre complete. Tutte le bande principali economiche rispetto a UNICA includono zero. Omettendo il 1° luglio 2024, il ΔCAGR EU di H22 diventa −0,04 punti. Omettendo il 5 gennaio 2026, lo svantaggio USA resta di 4,83 punti. Nessuna regola raggiunge la soglia richiesta di +0,50 su ciascun paniere. Scartata la ricomposizione dei layer in base a questi risultati.

**Incertezza.** 12.000 bootstrap circolari sincronizzati, seme 20261212, massimo standardizzato assoluto nelle singole famiglie di sei confronti. Nessun controllo globale su tutte le ricerche storiche. Blocchi 6 e sensibilità 3 e 12 sui mesi comuni disponibili. In B i mesi privi di coda non entrano nella sequenza. A / B / C / D hanno rispettivamente 33 / 28 / 33 / 34 mesi comuni. In bands.csv D e in f_bands.csv econ esprimono differenze medie logaritmiche annualizzate. Non sono differenze di CAGR. Le metriche puntuali usano invece tutti i mesi ammessi del singolo paniere.

## 4 · Controlli e replica

- Il profilo di revisione indipendente ha ricostruito la cronologia A–E e i confronti. In risposta ai rilievi si è verificato anche l'allineamento originario ET122 con la rigenerazione integrale ET130. Tutte le 174 impronte, le scelte e i residui originari coincidono. Errore massimo nel nuovo raccordo inferiore a 1e−12. [Riscontro](check130.csv).
- I 24 controlli originali UNICA e F7 coincidono per 41.616 righe giornaliere e 12.670 eseguiti. Verifica diretta di commissioni, saldo, CAGR e calo su 336 percorsi comprendenti controlli ripetuti e configurazioni equivalenti, più 51 ricalcoli di omissione singola. [Parità](parity.csv) · [Rilettura dei conti](check.csv). Nel periodo di misura, aperture con quotazioni non aggiornate in base per UNICA e H22 pari a 0 / 1 / 2. Restano aperte disponibilità originaria, distribuzioni, rendimenti totali e conferma esterna dei prezzi.
- Il repository conserva gli eventi simulati [senza quotazioni né volumi](events.csv.gz) per i percorsi distinti del periodo. I libri completi e i dati con eventuali limiti di redistribuzione restano nell'archivio privato autorizzato Perseo_ET174.zip, cartella ETF. Il pacchetto contiene tutti gli input senza richiedere altri archivi. Nel repository le impronte dei dati di partenza e di tutte le uscite permettono il ripristino selettivo.
- Estrarre in una cartella di lavoro nuova. Dalla radice contenente et174, usare Python 3.12.16 con [dipendenze](requirements.txt) e lanciare il comando seguente. Il programma verifica 61 input più 6 file per il riscontro ET130, estrae Q, riesegue le stime e i conti e confronta le impronte. Provato in una seconda directory pulita con 87 file di uscita identici. Le impronte dei CSV compressi possono dipendere dalla versione di Python e zlib.

```bash
python et174/replica.py
python et174/public.py
python et174/forward.py verifica
python et174/report.py
python et174/validate_report.py
```

**Ripresa.** Usare [AVANTI.md](AVANTI.md) per preparare il confronto ET90, ET130 e continuo su piani nuovi, con valutazione distinta sui titolari. Non selezionare un metodo per singolo mercato dai massimi osservati. ET73–75B e AD04 restano separati. V01 resta ferma, phase1 e portafogli casuali sospesi. Nessun ordine reale.
