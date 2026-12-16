# Perseo · Quanto reggono gli ultimi risultati?

**AD01 · 16 dicembre 2026 · USA, Europa e Trade Republic (TR)**

**Conclusione.** Mantengo UNICA come riferimento di ricerca. E14 resiste a costi e ritardi. Pochi mesi spiegano quasi tutto il vantaggio e su TR la protezione precedente, Freno, ottiene già lo stesso risultato. Nessuna estensione esaminata dimostra un miglioramento predittivo robusto nei tre mercati. L'indizio più interessante riguarda la capacità di scegliere la coppia. Rimane molto più incerto quale dei due ETF sovrappesare.

**Condivisibile con riserve · verifica parziale.** Revisione indipendente di calcolo con Data, con controlli tecnici separati di conti, cronologia e statistica. Ho aggiunto prove, codice, tabelle e grafici senza modificare strategie, parametri od ordini. V01 resta ferma. Lo storico è già stato esaminato molte volte. Mancano dati futuri intatti e una certificazione esterna della disponibilità dei dati all'epoca.

[Revisione ET55–58C esaminata](https://github.com/AM1975MA/Test/tree/e00ae74848ec40ce6d7b12889f3a395113084b85/research/perseo_20261124/et/et55) · [ET46–54](../et46/README.md) · [ET35–39](../et35/README.md) · [Protocollo](../../../../docs/perseo/PROTOCOLLO.md) · [Risultati](out/)

## 1. Robustezza e attribuzione

Dal 3 gennaio 2022 all'apertura del 2 novembre 2026, 58 mesi. CAGR simulato dopo gli attriti e prima delle imposte. Scarti calcolati prima dell'arrotondamento, in punti percentuali (pp). E14 aggiunge a Freno le correzioni di sospensione, rientro e limite al superstite scelte dopo aver esaminato le prove individuali.

| Paniere | UNICA | Freno ET08 | E14 | Δ su UNICA | Δ sul solo Freno |
|---|---:|---:|---:|---:|---:|
| USA | 50,30% | 53,73% | 56,87% | +6,57 | +3,14 |
| Europa | 24,36% | 24,61% | 25,16% | +0,80 | +0,55 |
| TR | 43,69% | 54,44% | 54,44% | +10,76 | 0,00 |

**Su TR E14 e Freno coincidono a ogni apertura** nello scenario base, con costi maggiorati, con ritardo e nella prova congiunta. Il 42,65% di UNICA nei vecchi rapporti diventa 43,69% sui prezzi aggiornati D2. Freno passa invece da 55,28% a 54,44%. Il confronto qui usa solo D2.

| Paniere | Calo massimo UNICA → E14 | Peggior ΔCAGR nei cinque stress | CAGR E14 con stress congiunto | Media del peggior 5% di sedute UNICA → E14 |
|---|---:|---:|---:|---:|
| USA | −24,84% → −20,98% | +5,49 pp | 50,82% | −3,56% → −3,72% |
| Europa | −18,83% → −17,33% | +0,78 pp | 19,13% | −2,65% → −2,66% |
| TR | −26,31% → −26,25% | +4,10 pp | 39,27% | −3,31% → −3,34% |

E14 conserva un vantaggio in tutti i 15 stress contro UNICA e il calo massimo non peggiora mai. La perdita media nelle sedute peggiori aumenta nei tre panieri. Negli USA la seduta peggiore passa da −6,87% a −7,78%. I 15 stress condividono la stessa storia.

[Attribuzione](out/freno.csv) · [Mesi di Freno](out/freno_months.csv) · [Rischio e griglie](out/freno_risk.csv) · [Stress](out/stress.csv)

![Quota del vantaggio E14 spiegata da tre mesi per paniere](concentrazione.svg)

Per sommare i contributi uso 100 volte la differenza dei logaritmi dei fattori di crescita. La linea tratteggiata azzera i tre differenziali migliori di ogni paniere a operazioni invariate. Un conto che avesse saltato quei mesi avrebbe potuto prendere decisioni diverse.

| Paniere | Tre mesi migliori rispetto a UNICA | Quota del vantaggio | Saldo log totale → senza i tre | Mesi sopra +1 pb / sotto −1 pb |
|---|---|---:|---:|---:|
| USA | feb 2026, apr 2026, gen 2022 | 90,1% | +20,66 → +2,05 | 23 / 12 |
| Europa | giu 2024, mag 2026, giu 2022 | 96,0% | +3,08 → +0,12 | 5 / 0 |
| TR | feb 2026, gen 2022, mag 2026 | 87,3% | +34,87 → +4,41 | 11 / 4 |

Togliendo gli stessi tre mesi per tutti, scelti sullo scarto medio, restano +2,05, +3,08 e +7,04 punti log. Cambiando le date dalle prime aperture mensili a quelle dei piani, l'omissione individuale lascia +1,15, +0,12 e +9,45. Rispetto al **solo Freno**, togliendo i tre contributi migliori del confronto specifico, a E14 restano −1,70 punti log negli USA, +0,03 in Europa e zero su TR.

| Scarto log E14 meno UNICA | 2022 | 2023 | 2024 | 2025 | 2026 fino a ottobre | Media annualizzata e banda simultanea 95% |
|---|---:|---:|---:|---:|---:|---:|
| USA | +5,49 | −0,32 | +0,45 | +3,00 | +12,04 | +4,27 [−4,75 a +13,29] |
| Europa | +0,19 | +0,001 | +1,83 | +0,09 | +0,97 | +0,64 [−0,57 a +1,84] |
| TR | +7,53 | +1,82 | +0,03 | +0,03 | +25,45 | +7,21 [−7,75 a +22,18] |

Le bande riguardano il differenziale log medio mensile moltiplicato per 12. Il ΔCAGR iniziale misura un'altra quantità. Anche le bande individuali di E14 includono zero con blocchi di sei mesi.

[Serie del grafico](out/months.csv) · [Anni](out/years.csv) · [Omissioni](out/shared_months.csv) · [Date](out/check_account.csv) · [Confronti](out/economics.csv) · [Bande](out/simultaneous.csv)

## 2. Overfitting

Ho selezionato la regola con la crescita log media maggiore nel 2022–23 e valutato la stessa regola nei 34 mesi successivi. Le 23 regole di stima di ET46 più due locali di ET55 danno 24 percorsi distinti. LX e LKX coincidono. Le regole continuano ad aggiornarsi secondo la definizione originaria.

| Paniere | Prima nel 2022–23 | Posizione dal 2024 su 24 | Correlazione fra classifiche | Vincitrice sotto la mediana nelle partizioni |
|---|---|---:|---:|---:|
| USA | LKX | 14ª | −0,28 | 135/252 · 53,6% |
| Europa | H | 23ª | −0,42 | 196/252 · 77,8% |
| TR | C | 2ª | −0,13 | 5/252 · 2,0% |

Il trasferimento del vincitore è debole soprattutto in Europa. TR è il controesempio, anche se il resto della classifica si rimescola. Per l'ultima colonna ho diviso la serie in dieci blocchi contigui, scegliendo cinque blocchi in tutti i modi possibili e valutando il vincitore sugli altri cinque. Le partizioni si sovrappongono e possono invertire l'ordine temporale. Le percentuali misurano instabilità interna, senza stimare la probabilità futura di fallimento.

Includendo anche 100/0, 90/10, UNICA ed E14 le frequenze diventano 62,7%, 44,4% e 11,5%. Fra queste 28 regole la vincitrice USA del primo periodo è E14 e passa al 27° posto. L'esito dipende dall'insieme dei concorrenti.

Tra 96 specifiche di previsione del rendimento M4 la prima per correlazione di rango passa rispettivamente al 43°, 89° e 49° posto. Nessuno dei 288 risultati sui 38 mesi comuni ha limite inferiore simultaneo positivo a sei mesi. Selezione a posteriori, cambiamenti di mercato e rumore possono tutti contribuire all'instabilità.

[Regole](out/paths29.csv) · [Graduatorie](out/ranks_period.csv) · [Stabilità](out/selection.csv) · [Partizioni](out/splits.csv) · [M4](out/grid_stability.csv) · [Bande M4](out/grid_bands.csv)

## 3. Capacità predittiva

### Quanto destinare al secondo ETF

LBON aggiunge a LKX locale i rapporti HYG/LQD, LQD/IEF e TIP/IEF a parità di coppia. Misuro il beneficio netto del 90/10 rispetto al 100/0, la probabilità di beneficio positivo e la perdita di peso ET37, che penalizza maggiormente gli errori gravi sul confronto 50/50 contro 100/0 considerando anche il minimo del ciclo.

| LBON rispetto a LKX | USA | Europa | TR |
|---|---:|---:|---:|
| Variazione errore quadratico medio sul beneficio (MSE) | +1,26% | +0,60% | +2,38% |
| Variazione errore della probabilità (Brier) | +1,02% | +0,20% | +3,45% |
| Variazione perdita di peso ET37 | +2,52% | −2,96% | +5,93% |
| Differenza di CAGR | +0,08 pp | +0,23 pp | −1,11 pp |
| Saldo log relativo senza i tre contributi migliori | −1,83 | −0,18 | −4,41 |

Per gli errori un aumento è sfavorevole. Il [CSV](out/credit.csv) misura la riduzione con segno opposto. Il beneficio europeo sul peso coesiste con un errore superiore sull'importo e sulla probabilità. Su S175 e S191 anche la perdita di peso europea peggiora dell'1,43% e dell'1,75%.

Su dodici combinazioni fra quattro modelli BASE e tre panieri, dieci hanno MSE peggiore della previsione di beneficio nullo. Tutte hanno Brier peggiore della frequenza storica progressiva sui soli esiti maturi. Con soglia 50%, LBON indovina 31, 29 e 27 decisioni su 58. Dire sempre «nessun vantaggio dal 10%» ne indovina 36, 35 e 30. La frequenza ignora l'entità dei guadagni e delle perdite.

La riduzione della perdita ET37 su TR è −5,93%. Ho riprodotto la banda ET57 da −11,14% a −0,73% mantenendo fisso il denominatore. Ristimandolo in ogni campione, la banda del rapporto va da −12,84% a +0,98% e include zero anche a 3 e 12 mesi. Il segno puntuale rimane sfavorevole.

[Errori](out/prediction.csv) · [Riferimenti progressivi](out/expanding.csv) · [ET37](out/loss_bands.csv)

### Scelta della coppia e scelta del favorito

![Vantaggio della coppia e del favorito su 51 mesi comuni](coppia.svg)

Diagnosi successiva alla lettura dei risultati. Confronto la coppia già selezionata, equiponderata, con la media della rosa F159 censita alla data del piano. Poi confronto i due ETF fra loro. Rendimenti semplici lordi tra le aperture D2 dei piani principali, senza commissioni, stop, riserva o sostituzioni intermedie. Servono almeno dieci esiti della rosa ed entrambi i titolari quotati, anche esterni alla rosa. Nessun prezzo sostituito.

| Media in pp per piano, 51 mesi comuni | Coppia meno rosa e banda 95% | Favorito meno secondo e banda 95% | Favorito meno secondo senza i tre migliori |
|---|---:|---:|---:|
| USA | +2,48 [+0,53 a +4,44] | +2,40 [−4,06 a +8,87] | −0,11 |
| Europa | +1,64 [+0,51 a +2,77] | +0,83 [−1,08 a +2,75] | −0,01 |
| TR | +1,96 [−0,93 a +4,84] | −0,88 [−4,36 a +2,59] | −2,23 |

Tolti i tre migliori differenziali della coppia le medie restano +1,30, +1,30 e +0,93 pp. Con blocchi di 3 e 12 mesi il limite inferiore rimane positivo in USA ed Europa. Tutte le bande sul favorito contengono zero. Le bande sono simultanee sui sei confronti di questa diagnosi.

Su D2 sono utilizzabili 58, 51 e 56 date per mercato. Imponendo entrambi i nomi nella rosa e identica fine ciclo nativa restano 58, 42 e 34 date, di cui 28 comuni. Su queste il vantaggio della coppia è +2,32, +1,62 e +1,99 pp. Solo la banda europea esclude zero, appena per 0,002 pp con blocchi di 12 mesi. Il risultato USA dipende dal campione. Il confronto dipende dalla copertura e dal rischio assunto, senza stabilire il numero ottimale di ETF o un rendimento investibile.

[Serie del grafico](out/sensitivity_bands.csv) · [Date](out/sensitivity_dates.csv) · [Omissioni](out/sensitivity.csv) · [Criterio restrittivo](out/names_dates.csv) · [28 mesi](out/names_bands_same_end.csv) · [Calcolo](coverage_d2.py)

### Dal ranking alle scelte di F7

L'IC è la correlazione di Spearman fra punteggio e rendimento successivo nella stessa data. Uso sezioni attive con almeno dieci esiti, un voto per mese anche con revisioni TR.

| Paniere | Mesi disponibili | IC Ridge | IC su 38 mesi comuni | CAGR F7 nativo, 159 → 175 → 191 |
|---|---:|---:|---:|---:|
| USA | 45 | 0,068 | 0,056 | 46,73% → 41,27% → 39,85% |
| Europa | 40 | 0,042 | 0,037 | 23,79% → 23,79% → 23,79% |
| TR | 42 | 0,033 | 0,020 | 41,47% → 40,37% → 35,89% |

I 38 mesi comuni includono un solo mese del 2025. Per Ridge, Top e D_LIST ho misurato IC e differenziale log dei primi due rispetto alla sezione disponibile. Nessuno dei 18 intervalli esclude zero a sei mesi. Solo il differenziale dei primi due Ridge europei risulta positivo a dodici mesi. Cambiando calendario in D159, l'IC USA di Ridge dal 2024 passa da 0,0582 a 0,0009.

**Europa.** Sui titoli originali comuni in 47 date con punteggio, anche fuori dalle decisioni attive, l'IC Ridge sale da 0,0433 a 0,0578 e 0,0658. Eppure F191 dispone di 28 piani con previsioni di coppia, 23 proposte dopo i filtri di rischio, 15 calibrabili e zero accettate. D191 effettua due sostituzioni e scende al 23,00%. Sul conto D2, S175 ottiene 26,81% contro 25,16% di E14 ma senza i tre mesi migliori perde 6,87 punti log relativi. S191 scende al 22,86%.

**TR.** Fra F175 e F191 differisce un solo piano, il 4 dicembre 2023. F191 accetta una proposta priva di esito valutabile all'origine. L'ordine simulato è del 7 dicembre e il patrimonio diverge dall'8. Al 3 gennaio lo scarto è −13,65 punti log sui −15,66 complessivi, con un ΔCAGR finale di −4,48 pp. La perdita del conto è misurabile. Il diverso calendario D2 non autorizza a riempire il dato F7.

**USA.** Il riaddestramento condiviso cambia anche le scelte americane. Delle tre offerte accettate da F191 una ha esito positivo. La media è −7,13 punti log. Tre osservazioni bastano per rendere il conto vulnerabile a singoli eventi ma sono poche per valutare la regola.

[Ranking](out/rank_summary.csv) · [Mesi comuni](out/rank_common.csv) · [Bande](out/rank_bands.csv) · [Intersezione EU](out/common_EU.csv) · [Proposte](out/proposals.csv) · [F7](out/native.csv) · [Piano TR](out/TR_event.csv) · [Operazioni TR](out/december_tr.csv)

**Estensione AD01E.** Al [deposito intermedio ET61](https://github.com/AM1975MA/Test/commit/5eb7cb63aca9f3e72893f4807df9a779c079fca5) ho riconciliato i conteggi per fondo e per origine. Le righe TR con stesso ISIN, data e scadenza in Europa passano da 114.489 a 148.753 su 983.455 (11,64% → 15,13%). Fra le ultime, 94.141 hanno rendimento uguale entro la tolleranza. Le caratteristiche non coincidono integralmente. I mercati condividono informazione. La verifica non misura il danno di eventuali duplicazioni. Gli esiti economici di ET59–62, in corso al deposito considerato, sono fuori perimetro. [Conteggi](out/overlap.csv) · [Verifica](check_overlap.py)

## 4. Controlli e replica

Il codice di revisione non importa il motore originale. Usa i piani e i dati archiviati. La verifica riguarda i passaggi indicati, senza ricostruire da zero la selezione storica U109. La disponibilità degli strumenti all'epoca, i fondi esclusi in seguito, le revisioni dei prezzi, le ore di pubblicazione e la sequenza intragiornaliera degli ordini restano da certificare.

- [Cronologia e pesi](out/check_dates.csv). Etichette ricavate dai percorsi ET35, stima progressiva escludendo il mese precedente, esiti già maturi. Riprodotte 928 previsioni con scarto massimo sui pesi inferiore a 6 × 10⁻¹⁵. Controllate le date di 876 stime di ranking e coppia e la numerosità di 300 stime di coppia. Nessun uso di esiti futuri rilevato nei passaggi verificati. [Parità M4/M5](out/archive_parity.csv) su 75.476 righe.
- [Conti](out/check_stress.csv). Dal 2 gennaio 2020 ogni conto parte con 10.000 unità, USD negli USA ed EUR in Europa e TR. Stato ereditato nel 2022. Liquidità infruttifera, frazioni, 15 pb per lato più 1 per ordine. Stress con 30 pb, ritardo di una seduta, entrambi con altri 10 pb sugli stop, quote intere e primo stop differito. CAGR sui giorni effettivi con anno di 365,2425 giorni. Calo massimo fra aperture prima degli ordini.
- [Eseguiti](out/check_fills.csv). Per 156 curve D2 e 468 finestre annidate, ricostruiti 270.888 patrimoni da posizioni, cassa e prezzi, scarto massimo sotto 3 × 10⁻⁸ unità. Sui 69.542 ordini, 64.140 ribilanciamenti corrispondono all'apertura e 5.402 stop sono compatibili con gli estremi osservati prima dello slittamento. Cambiando la valorizzazione delle aperture assenti delle aggiunte EU dall'ultima apertura alla chiusura precedente, scarto massimo 60,61 pb sul patrimonio senza effetto sul calo massimo a ordini fissi. Per F7 ricalcolati CAGR e cali su 45 curve native e 90 finestre.
- [Inferenza](audit.py). 12.000 campioni circolari appaiati per lunghezza, blocchi di 6 mesi con sensibilità 3 e 12, seme 20261216. Stessi indici temporali per mercati e modelli. Quantile 95% del massimo assoluto degli scarti dalla stima divisi per la deviazione standard delle repliche di ciascuna colonna. I 66 confronti principali comprendono 33 predittivi e 33 economici, inclusi tre reciproci che non cambiano il massimo. Nessuna banda interamente favorevole alle tre lunghezze. A 12 mesi una sola interamente sfavorevole, MSE di LBON contro zero su TR. [Replicate separatamente le bande economiche ET55](out/check_bands.csv). La correzione non copre tutte le varianti passate. [Harvey, Liu e Zhu](https://www.nber.org/papers/w20592) discutono la molteplicità dei test.

### Qualità e utilità del rapporto

Il numeratore conta gli elementi con difetti osservati ancora aperti. Il denominatore include gli elementi nel perimetro anche se verificati solo in parte. Uno zero significa assenza di difetti rilevati. Le righe si sovrappongono.

| Categoria | Difetti osservati | Valutazione |
|---|---:|---|
| Utilità e completezza | 0 / 3 | Tre domande trattate per ciascun mercato. |
| Chiarezza | 0 / 3 | Risultati storici, ipotesi e limiti distinti. |
| Coerenza visiva | 0 / 2 | Due grafici statici controllati. |

### Correttezza e robustezza

| Categoria | Difetti osservati | Valutazione |
|---|---:|---|
| Attendibilità delle fonti | 0 / 7 | Impronte dei sei archivi verificate. Disponibilità originaria dei dati non certificata. |
| Accuratezza numerica | 0 / 9 | Conto D2, pesi e conto F7 in ciascun mercato. Per F7 controllo sul patrimonio archiviato. |
| Coerenza nei grafici | 0 / 2 | Serie, legende e unità allineate alle tabelle. |
| Dettagli delle fonti | 0 / 2 | Entrambi i grafici rinviano a dati e metodi. |
| Coerenza fra studi | 0 / 6 | Conti comuni tra ET12–14 ed ET55 e fra ET46 ed ET55. |
| Qualità dei dati | 1 / 3 | In F191 manca l'esito di una proposta accettata su TR. |
| Conclusioni | 0 / 3 | Circoscritte alla storia esaminata. |

### Problemi e correzioni in ordine di priorità

1. **Riutilizzo dei 58 mesi.** Prima di ulteriori decisioni congelare il confronto UNICA, Freno ed E14 e registrare segnali ed esecuzioni sulle nuove date. La soglia simultanea storica per avviare V01 resta insoddisfatta. Rispettare il protocollo su potenza, numerosità delle vere divergenze e unico riesame.
2. **Copertura e calendari.** Separare data del segnale, prima apertura disponibile e data di fine esito. Conservare il motivo di ogni esclusione e confrontare calendari su identiche storie di calibrazione.
3. **Attribuzione.** Valutare in futuro scelta dei nomi contro rosa investibile a pari rischio, ordine fra i due, pesi contro pesi fissi e protezioni contro Freno, sempre dopo i costi.
4. **Correzioni effettuate.** I campi proposed_a/b dei piani ET55 riportano le identità dopo il filtro. Ho separato [offerte originarie e scelte](out/offers_reconciled.csv). Nella prima diagnosi una coppia priva di esito poteva essere sostituita da una peggio classificata. Ora fisso la selezione prima di leggere l'esito lasciando mancante lo scarto in 21 combinazioni di catalogo, mercato e data. Le bande sui singoli ETF e i conti restano invariati. [Correzione](https://github.com/AM1975MA/Test/commit/49c64f3cc7d5f569671579e1e9122ccb5192eae4) · [Dettaglio](out/rank_by_date.csv)

### Replica

[AD01](../../../../docs/perseo/esperimenti/2026-12-16_AD01_v1.md) · [B, ranking e stress](../../../../docs/perseo/esperimenti/2026-12-16_AD01B_v1.md) · [C, coppia](../../../../docs/perseo/esperimenti/2026-12-16_AD01C_v1.md) · [D, Freno](../../../../docs/perseo/esperimenti/2026-12-16_AD01D_v1.md) · [E, sovrapposizioni](../../../../docs/perseo/esperimenti/2026-12-16_AD01E_v1.md). Le estensioni seguono la lettura di parte degli esiti e rimangono esplorative.

Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8. In una directory esterna predisporre gli ZIP originali ET12_ET14, ET20, ET46-54, M4 e M5 con i nomi delle [impronte di origine](../et55/inputs.sha256), più [Perseo_ET55-58C_Eseguiti.zip](../et55/private.sha256). Usare solo copie autorizzate e fidate. Prezzi ed eseguiti privati restano fuori da Git. Dalla radice del ramo di revisione eseguire

~~~bash
cd research/perseo_20261124/et/audit_data_20261216
python replica.py /percorso/archivi
~~~

Con il solo repository si può ripetere il calcolo principale tramite python audit.py. [Replica integrale](replica.py) · [Impronte aggiuntive](inputs.sha256) · [93 tabelle ET55](../et55/SHA256SUMS) · [Log](replica.log) · [46 CSV e due grafici](outputs.sha256).

[Fonti ET46](../et46/Fonti.md). Prezzi giornalieri ETF, distribuzioni alla data di stacco e cambi acquisiti il 15 dicembre 2026. **Powered by [Bigdata.com](https://bigdata.com)**.

Simulazioni a fini di ricerca. Le performance passate non garantiscono rendimenti futuri. Nessun ordine reale o consiglio di compravendita.
