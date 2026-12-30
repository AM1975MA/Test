# Alfy · ALFY-01G e ALFY-02B EXPERIMENTAL · ADV21

30 dicembre 2026 · Revisione G2 · Prova di sensibilità su TR, USA ed EU · [Piano iniziale](https://github.com/AM1975MA/Test/blob/8fc9ce6c5fea735fd2f5ef20d4e9da5a0d788ec8/research/perseo_20261124/et/alfy/g01/PIANO.md) · [Replica](REPLICA.md) · [Tabella completa](results/comparison.csv) · [Stato ufficiale](results/gate01G.json)

**Manteniamo ADV21 a 1 milione come riferimento.** Nessuna delle quattro alternative migliora il Rank IC in modo statisticamente convincente nelle 48 verifiche appaiate. Il vantaggio apparente di 500.000 per TR a 21 sedute merita una verifica futura su dati indipendenti. La soglia più alta riduce troppo il numero di osservazioni europee. Questo confronto riutilizza il periodo di F2. L'assenza di significatività non dimostra l'equivalenza delle soglie.

**ALFY-02 ufficiale e ALFY-03 restano sospesi.** Nessuno dei 12 controlli documentali ha ancora un esito positivo esplicito. Le 23 prove preliminari e le 24 verifiche finali superate controllano l'elaborazione. Non dimostrano che le fonti storiche fossero disponibili alle date simulate. Nessun portafoglio, rendimento netto, Sharpe su dati reali o proposta di investimento.

## Cosa cambia al variare della soglia

ADV21 è la media del prezzo di chiusura per le quote scambiate in ciascuna delle 21 sedute fino alla decisione inclusa. Si usa il controvalore in USD per USA e in EUR per TR ed EU. Una soglia di un milione richiede un milione medio al giorno. Un ordine ipotetico di 1.000 in valuta locale corrisponde al massimo allo 0,10% dell'ADV ammesso a questa soglia e allo 0,20% con 500.000. Queste percentuali non misurano il costo all'apertura.

Il modello scelto per il confronto in F2 fa la media dei ranghi di Ridge e LightGBM addestrati sul rendimento residuo dopo tre componenti PCA. Il Rank IC misura la correlazione di Spearman fra ordinamento previsto e rendimento futuro osservato. Valori più alti indicano un ordinamento migliore. Le cifre sono medie fuori campione, senza conversione in rendimenti. Le coppie di valori si leggono nell'ordine **5 / 21 sedute**. ETF indica il numero mediano di strumenti per data dopo la rimozione dei cloni nella versione RESEARCH.

| Mercato | Soglia | ETF | Rank IC RESEARCH | Rank IC STRESS | Date RESEARCH |
|---|---:|---:|---:|---:|---:|
| USA | 100.000 | 564 / 570 | 0,0431 / 0,0462 | 0,0417 / 0,0437 | 290 / 67 |
| USA | 250.000 | 505 / 504 | 0,0424 / 0,0485 | 0,0392 / 0,0443 | 290 / 67 |
| USA | 500.000 | 448,5 / 444 | 0,0430 / 0,0461 | 0,0425 / 0,0390 | 290 / 67 |
| **USA** | **1.000.000** | **384 / 377** | **0,0411 / 0,0404** | **0,0419 / 0,0377** | **290 / 67** |
| USA | 5.000.000 | 230,5 / 228 | 0,0316 / 0,0248 | 0,0389 / 0,0276 | 290 / 67 |
| TR | 100.000 | 303 / 300,5 | 0,0126 / 0,0729 | 0,0247 / 0,0733 | 297 / 70 |
| TR | 250.000 | 223 / 222,5 | 0,0145 / 0,0482 | 0,0150 / 0,0612 | 297 / 70 |
| TR | 500.000 | 156 / 157 | 0,0206 / 0,0820 | 0,0284 / 0,0938 | 297 / 70 |
| **TR** | **1.000.000** | **88 / 86** | **0,0243 / 0,0667** | **0,0258 / 0,0684** | **297 / 70** |
| TR | 5.000.000 | 10 / 10 | −0,0117 / 0,0386 | −0,0474 / −0,0087 | 171 / 37 |
| EU | 100.000 | 323 / 317 | 0,0118 / 0,0600 | 0,0228 / 0,0634 | 297 / 70 |
| EU | 250.000 | 236 / 239 | 0,0113 / 0,0407 | 0,0139 / 0,0502 | 297 / 70 |
| EU | 500.000 | 159 / 159 | 0,0230 / 0,0617 | 0,0290 / 0,0849 | 297 / 70 |
| **EU** | **1.000.000** | **89 / 87** | **0,0250 / 0,0653** | **0,0297 / 0,0769** | **297 / 70** |
| EU | 5.000.000 | 10 / 10,5 | 0,0056 / 0,0218 | −0,0161 / −0,0239 | 184 / 40 |

Le medie del prospetto usano tutte le date valutabili di ciascuna riga. Per il confronto statistico si usano invece [le stesse date](results/paired.csv). A 5 milioni TR ed EU perdono quasi metà delle date, con ulteriore riduzione in STRESS. Le due serie europee condividono gran parte dell'universo Xetra. Al milione la mediana dell'intersezione divisa per l'unione è il 96,8% in RESEARCH per entrambi gli orizzonti. TR ricostruisce uno storico di ricerca, senza assumere la disponibilità effettiva presso il broker.

## La verifica di 500.000 rispetto a un milione

| Prova RESEARCH | Date comuni | Scarto IC | t dello scarto | Scarto sui soli ETF comuni | Scarto STRESS sul paniere |
|---|---:|---:|---:|---:|---:|
| USA 5 sedute | 290 | +0,00191 | 0,55 | +0,00077 | +0,00057 |
| TR 21 sedute | 70 | +0,01523 | 0,98 | +0,02013 | +0,02539 |
| EU 21 sedute | 70 | −0,00363 | −0,19 | −0,00372 | +0,00807 |

- Su TR a 21 sedute la frazione di date con IC positivo passa dal 61,4% al 71,4%. Il t di 3,02 a 500.000 confronta l'IC con zero. Contro il momentum il t scende a 0,97. Contro il milione è 0,98. In STRESS lo scarto contro il milione ha t di 1,66 e p bilaterale grezzo di 0,102. Tra il 2021 e il 2025 il vantaggio medio annuo di IC è positivo in quattro anni su cinque in RESEARCH. Nel 2024 cambia segno fra le due versioni. Il 2020 e il 2026 coprono periodi parziali.
- Negli USA a 5 sedute il beneficio si riduce ulteriormente usando gli stessi ETF. Al milione l'IC ha t di 3,03 rispetto a zero e di 2,46 rispetto al momentum. Questi valori nominali provengono da un campione già esaminato.
- Su EU a 21 sedute lo scarto fra soglie cambia segno passando da RESEARCH a STRESS. Non emerge una conferma europea distinta.

## Liquidità e costi

La stima per lato comprende metà dello spread Abdi–Ranaldo su 21 coppie e 5 punti base di commissioni e slippage. Un punto base corrisponde a 0,01%. Le mediane riguardano le righe ETF-data coperte del paniere. Le stime negative dello spread sono troncate a zero e segnalate. Le osservazioni mancanti restano escluse. Una mediana di 5 punti base può segnalare l'effetto di questo limite. [Costi, copertura e scenari a 1×, 2× e 3×](results/costs.csv).

| Mercato e orizzonte | Soglia | Mediana per lato in pb | Copertura | XLM sui primi dieci in pb |
|---|---:|---:|---:|---:|
| USA 5 sedute | 1.000.000 | 10,75 | 60,65% | n.d. |
| USA 5 sedute | 500.000 | 11,02 | 61,2% | n.d. |
| TR 21 sedute | 1.000.000 | 6,98 | 89,2% | 12,37 |
| TR 21 sedute | 500.000 | 7,94 | 88,6% | 16,87 |
| EU 21 sedute | 1.000.000 | 6,91 | 89,0% | 12,18 |
| EU 21 sedute | 500.000 | 7,86 | 88,5% | 16,14 |

[XLM](XLM.md) misura il costo di andata e ritorno per 100.000 EUR su Xetra. È un confronto separato che incorpora spread e impatto. Non va sommato alla stima OHLC e non si trasferisce direttamente a un piccolo ordine. Su TR a 21 sedute, limitandosi alle 67 date con tutti e dieci gli XLM presenti per entrambe le soglie, la media delle medie giornaliere sale da 17,97 a 22,28 pb. Per la stima OHLC la differenza sugli stessi criteri è appena +0,24 pb su 28 date. Il risultato dipende dalla misura e dalla copertura. [Confronti appaiati dei costi](results/paired_cost.csv).

## Integrità dei dati e limiti

1. Prima della stima sono state controllate 100 simulazioni indipendenti di prezzi casuali con volumi eterogenei. Nove dei 140 test su IC e Sharpe lordo diagnostico hanno p grezzo sotto il 5%. Il minimo è 0,0158 per uno Sharpe negativo. Nessuno supera la correzione di Holm prevista dal piano. L'esito riguarda questa simulazione e non esclude possibili contaminazioni delle fonti.
2. Ricostruiti gli elenchi europei prima del filtro a un milione. Verificate le impronte di 83 registri Deutsche Börse, 359 fotografie ESMA e 57 aggiornamenti. Il catalogo mobile ESMA è cambiato, ma i documenti rilevanti e le finestre coincidono. Le 305.376 ammissioni di riferimento europee coincidono con il filtro precedente. La [replica F2](results/replication.csv) coincide sui 21 file verificati prima della nuova quarantena.
3. Il primo tentativo USA a 100.000 si è fermato su FRAK, con un apparente +889,58% in cinque sedute. [Quarantena](QUARANTENA.md) completa di FRAK, WBND, FFR e BTF a tutte le soglie, inclusa la ricostruzione del milione. È una scelta retrospettiva d'integrità. Il Rank IC USA a 5 sedute al milione passa da 0,04176 a 0,04105 in RESEARCH e da 0,03951 a 0,04189 in STRESS. [Effetto per modello](results/impact.csv).
4. Mancano ancora prove storiche complete per versioni dei dati, uscite e cessazioni, pagamenti, frazionamenti e unità di prezzo. La selezione americana usa anche classificazioni retrospettive. Negli USA si contabilizzano le distribuzioni registrate e resta possibile l'omissione di pagamenti. In Europa gli eventi ignoti bloccano le osservazioni interessate. L'anagrafica mensile europea usa un ritardo convenzionale di 32 giorni e un'età massima di 100. STRESS esclude ulteriori finestre esposte a correzioni o eventi incerti. I cloni sono ricalcolati dopo le esclusioni. Nessuna osservazione soddisfa integralmente lo standard documentale STRICT.

## Protocollo e inferenza

- Dati dal 2019 al 2 novembre 2026. Segnali fuori campione da dicembre 2020 a ottobre 2026, calendari XNYS e XETR. Informazioni alla chiusura di t, rendimento tra le aperture di t+1 e t+1+H con flussi registrati. Minimo 252 rendimenti storici validi. Cloni per componenti connesse della correlazione a 63 sedute sopra 0,98, mantenendo l'ADV massimo. Ranghi e z-score per data e universo dopo le esclusioni. Manca una classificazione storica affidabile per asset class.
- Stesse impostazioni di F2 per tutti i casi. Momentum a 63 sedute, Ridge con penalità 1.000, LightGBM Huber con 40 alberi, profondità 3, almeno 100 osservazioni per foglia, frazione di colonne 0,7, passo 0,04 e seme 42. Ensemble equiponderato dei ranghi. Target alternativi normalizzati per volatilità a 21 sedute o depurati delle tre componenti PCA stimate con 252 rendimenti disponibili a t. Valutazione di tutti i punteggi sullo stesso rendimento futuro.
- Training espansivo con passo H, esclusione dei target non maturi ed embargo di almeno H dopo l'ultimo esito di addestramento. L'ammissibilità precede il controllo degli esiti. La valutazione richiede almeno dieci titoli e l'80% degli esiti. Nel campione USA RESEARCH si perdono due date per orizzonte a ogni soglia. Hit rate come frazione degli IC positivi e ICIR come media divisa per deviazione standard degli IC per data, senza annualizzazione.
- Statistiche t con errori Newey–West a tre ritardi. Fra le 360 combinazioni di modelli e target, 101 superano nominalmente t maggiore di 2 e IC medio maggiore del momentum. In due famiglie separate di 360 test il minimo p corretto è 0,242 rispetto a zero e 1,000 per il confronto con momentum. Nessuna delle 48 differenze fra soglie risulta significativa dopo Holm al 5%, anche ripetendo il confronto sui soli titoli comuni. [Tutti i 420 risultati, incluse le 60 baseline](results/signal.csv) · [Per anno](results/years.csv) · [Finestre temporali](results/folds.csv).

Per la prossima verifica mantenere il milione come configurazione di riferimento e 500.000 su TR mensile come unica ipotesi secondaria da fissare prima di un campione nuovo. Servono in particolare serie riconciliate, prove di disponibilità storica e quotazioni osservate alla dimensione d'ordine effettiva. Finché restano aperti i controlli documentali, la conclusione riguarda solo la sensibilità del segnale.
