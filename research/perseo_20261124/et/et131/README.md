# ET131 e ET131B · L04, il segno a rischio simile

18 dicembre 2026 · [Protocollo ET131](../../../../docs/perseo/esperimenti/2026-12-18_ET131_v1.md) · [Protocollo ET131B](../../../../docs/perseo/esperimenti/2026-12-18_ET131B_v1.md) · [Rapporto da aprire in locale](Perseo_ET131.html) · [330 confronti in CSV](Perseo_ET131_confronti.csv)

**Quale ETF si collocherà nella coda positiva a parità di rischio stimato?** In Trade Republic la nuova regressione P ordina meglio gli estremi opposti. Il confronto si inverte nel 2026 e il miglioramento sul segno del singolo ETF è molto più piccolo. Negli Stati Uniti la differenza di ordine è minima. In Europa la stima principale peggiora su pochi mesi. **Nessuna sostituzione del modello.** Conservare P per una verifica su mesi nuovi di TR. L01–03 e L05–15 congelati. Nessun aggiornamento di UNICA, E14 o V01 e nessun nuovo conto.

## Confronto principale fra coppie

Primo piano mensile, da apertura ad apertura. Il segno è quello dello scarto dalla mediana dei rappresentanti P01 del paniere. Le due code iniziano a +5 e −5 punti percentuali. Un ETF può avere rendimento positivo ed essere nella coda negativa. I confronti sono a rischio simile entro tolleranze, con una differenza massima del 5% fra volatilità relative a 63 sedute rispetto alla minore e di un punto percentuale nella probabilità di estremo ET90. Quest’ultima dipende dalla volatilità. I vincoli sono correlati. La stima sperimentale di L03 di ET130 viene utilizzata solo per un controllo più restrittivo, senza nuova stima.

Le coppie idonee appartengono a famiglie diverse e sono individuate prima dell’esito. La misura primaria considera quelle che finiscono in code opposte. Assegna un punto se il modello assegna la probabilità più alta alla linea nella coda positiva, mezzo per una parità. Ogni mese informativo ha lo stesso peso. Sviluppo iniziale nel 2022–23, verifica interna da gennaio 2024 fino ai piani di settembre 2026 negli USA e in TR e di ottobre in EU, dove valutabili.

| Paniere | Coppie idonee | Con esiti validi | Opposte | Mesi utili | N di ET122 | L04 di ET130 | Nuova P | P − N in punti |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 5.316 | 5.316 | 106 | 25 | 61,21% | 56,58% | 61,46% | +0,25 |
| EU | 28.744 | 28.626 | 77 | 17 | 63,01% | 64,48% | 45,45% | −17,56 |
| TR | 2.351.312 | 2.227.530 | 10.302 | 33 | 51,34% | 53,35% | 57,63% | +6,29 |

In TR solo lo 0,46% delle coppie con esiti validi arriva a estremi opposti. Al momento del piano la futura appartenenza a questo sottoinsieme è ignota. Una linea ricorre fino a 53 volte in un mese. Usare il numero di coppie come numerosità indipendente sovrastimerebbe la precisione della stima.

### Come è cambiato L04

P parte da metà del logit del riferimento N e impara dalle differenze nelle coppie storiche con segni estremi opposti. Le sei variabili descrivono tre finestre disgiunte di rendimento relativo, la persistenza, l’accelerazione e lo scarto fra andamento intragiornaliero e notturno. Per data si rimuove la componente lineare associata al logaritmo della volatilità e alla probabilità di estremo. Ogni trimestre la regressione usa solo esiti conclusi strettamente prima del trimestre. Stessa specifica nei tre panieri. Vedere [previsioni](freeze.py), [coefficienti](lock/fit.csv), [calendario](lock/clock.csv) e [impronte degli abbinamenti](lock/matches.csv).

- **TR.** La sola volatilità ottiene il 51,59%. Dimezzare il logit di N mantiene il 51,34%. Le sei variabili senza N raggiungono il 57,43%. Il guadagno osservato è quindi quasi interamente riprodotto dal confronto direzionale. Limitando ogni famiglia a una coppia prima degli esiti si ottiene 57,14% contro 50,37% su 200 coppie discordanti in 30 mesi. Fra i soli rappresentanti P è vicina a ORIG, 56,97% contro 56,59%. Nel 2024, 2025 e 2026 parziale P ottiene 67,90%, 49,78% e 54,42% contro 52,82%, 42,08% e 61,72% di N.
- **USA.** Il Brier di coppia migliora da 0,24034 a 0,22764. Quello individuale su tutti gli estremi peggiora da 0,23712 a 0,24270. Senza i tre mesi più favorevoli P perde 9,39 punti di accuratezza su N.
- **EU.** I 17 mesi disponibili consentono solo una descrizione. Restringendo le tolleranze al 2% e a mezzo punto il confronto si inverte su appena 36 coppie in 12 mesi. Fra i soli rappresentanti ORIG ottiene il 71,31% su 47 coppie. Mantenere il confronto con N e ORIG su dati nuovi.

**Incertezza.** Le 36 bande simultanee del confronto principale includono zero. Con blocchi di sei mesi gli intervalli al 95% per P meno N in punti sono da −19,83 a +20,34 in USA, da −50,66 a +15,54 in EU e da −4,59 a +17,17 in TR. In TR P migliora in 18 mesi su 33. Omettendo i tre mesi più favorevoli restano +1,38 punti. Il metodo usa 12.000 ricampionamenti circolari sincronizzati su 34 mesi di calendario, blocchi di 3, 6 e 12 mesi e 12 confronti simultanei per lunghezza. [Sintesi](out/summary.csv) · [Mesi](out/monthly.csv) · [Numerosità](out/support.csv) · [Copertura](out/coverage.csv) · [Bande](out/intervals.csv) · [Tutti gli estremi](out/sign.csv) · [Verifica separata](revisione.md)

## ET131B · Controllo sul singolo ETF

Controllo esplorativo registrato dopo la lettura di ET131. Ogni estremo con almeno un altro ETF comparabile ex ante entra una volta nel mese, qualunque sia il successivo esito del vicino. Una differenza di punteggi non identifica il livello comune. La versione C aggiunge al logit di P una costante trimestrale per paniere, stimata sui soli segni già osservabili e regolarizzata con sei mesi neutri. F usa soltanto la frequenza storica con la stessa regolarizzazione. Valori di Brier inferiori indicano probabilità più precise. Il riferimento del 50% fisso vale 0,25000.

| Paniere | Estremi con vicino | Brier N | Brier P | Brier C | Brier F | Accuratezza bilanciata N → P |
|---|---:|---:|---:|---:|---:|---:|
| USA | 396 | 0,23397 | 0,24198 | 0,23292 | 0,23606 | 53,99% → 55,82% |
| EU | 377 | 0,25563 | 0,25546 | 0,25773 | 0,25220 | 58,01% → 55,15% |
| TR | 4.919 | 0,23908 | 0,23888 | 0,23816 | 0,24548 | 52,95% → 56,38% |

L’accuratezza bilanciata attribuisce metà peso a ciascun segno nei mesi in cui entrambi sono presenti. In TR quella ordinaria passa dal 59,07% al 59,09%. C migliora il Brier rispetto al 50% in USA e TR a tutte le lunghezze di blocco. Le bande contro N e F comprendono zero in ogni paniere. Negli USA C indica il segno positivo nel 90,40% medio dei casi, con accuratezza bilanciata del 48,34%. Nessuna promozione della correzione. [Modello](level.py) · [Intercette](b/level.csv) · [Sintesi](b/summary.csv) · [Mesi](b/monthly.csv) · [Bande](b/bands.csv) · [Verifica separata](b/verifica.md)

## Tracciabilità e replica

[Protocollo ET131](https://github.com/AM1975MA/Test/commit/146ad79b55ca933f5a88427861d1882d3f676907) · [Previsioni ET131](https://github.com/AM1975MA/Test/commit/8aa7f5b32796db05dda6866416e893e19d38c029) · [Misure ET131](https://github.com/AM1975MA/Test/commit/b2791c4c9953fc22b405b63d26c8120ea8853651) · [Protocollo ET131B](https://github.com/AM1975MA/Test/commit/b71a7b512aaa2a7ed1ed0d28fce65ceaae382515) · [Intercette ET131B](https://github.com/AM1975MA/Test/commit/d466a123097a350224d312ec0c77413fad16326e) · [Misure ET131B](https://github.com/AM1975MA/Test/commit/bb307e2ab53c8f7bd3c862df25e8e11ba97798b3)

Dalla cartella `research/perseo_20261124/et` di questa revisione, usare [le versioni indicate](environment.txt) e ripristinare dall’archivio privato autorizzato la copia Q del 13 dicembre 2026 in `inputs/ETF/Perseo_Q_Ricerca_20261213.zip`. SHA-256 `471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424`. Eseguire `bash et131/replica.sh` in una copia di lavoro. Lo script verifica le impronte ET130, i [60 ingressi](inputs.sha256), le [previsioni](locked.sha256), le [misure](outputs.sha256), le [intercette](b/locked.sha256), le [misure aggiuntive](b/outputs.sha256) e i [rapporti](report.sha256). Le impronte binarie dipendono anche dall’ambiente numerico e dalla compressione.

La seconda implementazione ricostruisce i riferimenti e le 84.278 terne di previsioni con scarto massimo inferiore a 8,25 × 10⁻⁹. Il controllo aggiuntivo verifica 174 righe di piano, 1.000 righe mensili e 3.359.450 confronti ex ante sull’intera storia inclusa la fase di sviluppo. Nessun ordine di coppia cambia con C. [Replica di ET131](review.py) · [Replica di ET131B](review_b.py)

Lo storico è già stato utilizzato. La replica riduce il rischio di errori di calcolo. Resta da verificare la generalizzazione su mesi successivi, con disponibilità originaria e rendimenti totali certificati. Nessuna inferenza su rendimenti o ordini investibili.
