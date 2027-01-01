# Perseo ETF · Si poteva anticipare il calo della continuità?

**X7G · 1 gennaio 2027 · Pipeline quantitativa ETF.** La continuità misura quanto spesso un ETF sale rispetto a quanto spesso scende. Sulle settimane USA il suo contributo, una volta tolti rendimento passato, volatilità e beta, era sceso da +0,0930 nel 2025 a −0,0733 nel 2026 disponibile. La nuova prova chiede se i risultati già osservabili avrebbero avvertito in tempo.

**Risposta.** Nessun allarme affidabile con i metodi provati. Il primo avviso della media del contributo parziale arriva il 20 maggio. La regola che segue il confronto fra continuità e momentum cambia il 3 giugno. Ridge dà la preferenza al momentum già il 2 gennaio, ma sceglie peggio della continuità sull’insieme delle 190 date del 2026. Non usare queste regole per cambiare ETF. F13 Z e I150 invariati.

## 1. Quanto era riconoscibile l’indebolimento?

Usiamo l’IC parziale come misura del contributo della continuità all’ordinamento degli ETF, dopo avere tolto da entrambi i ranghi gli effetti di momentum, volatilità e beta. Lo stimatore P prevede difficoltà quando la media dei contributi già maturati nelle 126 sedute di riferimento è nulla o negativa. La sensibilità misura quanti casi di IC non positivo vengono rilevati. L’accuratezza bilanciata dà uguale peso ai due segni.

| USA, 5 sedute | Date | Allarmi | Casi non positivi rilevati | Accuratezza bilanciata |
|---|---:|---:|---:|---:|
| Tutta la serie utilizzabile | 3.402 | 921 | 444 su 1.577 | 51,01% |
| 2025 | 250 | 49 | 24 su 97 | 54,20% |
| 2026 fino al 23 ottobre | 190 | 95 | 52 su 105 | 49,47% |

Nel 2026 il contributo medio è −0,1122 quando P lo prevede positivo e −0,0344 quando dà allarme. La direzione della separazione è opposta a quella cercata. Sull’intera storia la differenza è −0,0048, intervallo simultaneo a 126 sedute [−0,0804, +0,0708]. Nessuna giustificazione per capovolgere la regola. Gli IC sono correlazioni, non percentuali di rendimento.

A 21 sedute USA l’accuratezza bilanciata è 47,29% su 3.372 date. In TR le stime a 5 e 21 sedute sono 52,04% e 47,06% su 616 e 525 date. Gli allarmi TR sono solo 37 e 20, sotto il minimo di 63 per effettuare il contrasto condizionato. In EU il quinto selezionato non raggiunge il minimo per l’IC parziale. Le celle mancanti non sono zeri.

[Ipotesi di controllo, successiva alla lettura del confronto fra i due segnali](https://github.com/AM1975MA/Test/blob/8932fde1e08dbf361f10960685a2fc80408f4bdb/research/perseo_20261124/et/rd_x7g/PARZIALE.md) · [Allarmi](out/allarmi.csv) · [Intervalli](out/bande_allarmi.csv)

## 2. Quando è convenuto cambiare punteggio?

F è il saldo normalizzato di giornate positive e negative. M è il rendimento sulla stessa finestra di 231 sedute, chiusa 21 sedute prima della previsione. L sceglie F se il suo vantaggio medio di IC su M è positivo nelle 126 sedute con risultati già conoscibili, M altrimenti. S è la sensibilità a passo H. K usa Ridge per prevedere la differenza di IC, con il vantaggio recente e tre indicatori disponibili alla chiusura. R sceglie F quando più di metà dell’universo è in rialzo a 21 sedute, M negli altri casi.

| Area e H | Selettore | Date appaiate | IC selettore | IC F | IC M | IC R |
|---|---|---:|---:|---:|---:|---:|
| USA 5 | L | 4.608 | 0,0431 | 0,0500 | 0,0400 | 0,0565 |
| USA 5 | K | 4.426 | 0,0451 | 0,0461 | 0,0349 | 0,0524 |
| USA 21 | L | 4.515 | 0,0711 | 0,0809 | 0,0593 | 0,0974 |
| USA 21 | K | 3.949 | 0,0903 | 0,0862 | 0,0555 | 0,1006 |
| TR 5 | L | 616 | 0,0477 | 0,0654 | 0,0357 | 0,0691 |
| TR 5 | K | 434 | 0,0407 | 0,0601 | 0,0370 | 0,0638 |
| TR 21 | L | 525 | 0,0718 | 0,1045 | 0,0120 | 0,0717 |
| TR 21 | K | 0 | — | — | — | — |
| EU 5 | L | 853 | 0,0525 | 0,0339 | 0,0431 | 0,0467 |
| EU 5 | K | 704 | 0,0237 | 0,0247 | 0,0367 | 0,0305 |
| EU 21 | L | 793 | 0,1079 | 0,1185 | 0,0221 | 0,0736 |
| EU 21 | K | 283 | 0,2509 | 0,2509 | 0,2640 | 0,2100 |

La copertura varia. Ciascuna riga confronta gli stessi ETF nelle stesse sedute. In TR 21 K non produce previsioni con il minimo di 24 date di addestramento non sovrapposte. In EU 21 K coincide con F sulle date valutabili. **Nessuna delle dodici combinazioni si qualifica**. Dieci hanno tutte le verifiche di soglia, due sono incomplete.

In USA 5 L sceglie il segnale con IC migliore nel 49,59% dei casi, con mezzo punto per parità. Lo scarto rispetto a F è −0,00690, banda simultanea a 126 sedute [−0,0221, +0,0083]. Con S lo scarto è −0,00370. K sceglie correttamente nel 50,26% dei casi. Il suo errore quadratico medio è 0,10433 contro 0,10378 della media espansiva. Il selettore può ottenere un IC positivo grazie ai due segnali componenti anche quando la scelta fra loro non aggiunge informazione.

[Protocollo iniziale](https://github.com/AM1975MA/Test/blob/e060f1acb571f8032e466aa0941c8123563f1b91/research/perseo_20261124/et/rd_x7g/PIANO.md) · [Sintesi e ICIR](out/sintesi.csv) · [Bande](out/bande.csv) · [Soglie](out/criteri.csv) · [Copertura](out/copertura.csv)

## 3. Perché il miglioramento del 2026 inganna

Negli USA a cinque sedute L rimane su F in tutte le 102 date valutate da gennaio a maggio. Nel 2025 lo aveva scelto nel 76,8% dei giorni e nel 2026 nel 78,4%. Sull’intero 2026 osservabile L fa meglio di F per 0,0380 di IC. Dei dieci mesi disponibili, giugno sottrae vantaggio, luglio e ottobre lo aggiungono. Negli altri sette la regola rimane su F. **Ottobre da solo spiega l’89,6% dell’incremento**.

| USA 5, L contro F | Scarto di IC | Differenza media lorda del primo ETF |
|---|---:|---:|
| 190 date 2026 | +0,0380 | +28,33 pb |
| Senza le 17 date di ottobre | +0,00434 | −12,34 pb |

L’esclusione di un mese alla volta è una diagnosi a posteriori senza riaddestramento. Questi rendimenti a cinque sedute si sovrappongono e non si sommano. Sull’intera storia il confronto L contro F è sfavorevole in tutte e cinque le fasi sia per IC sia per il rendimento medio del primo ETF. Le cinque fasi condividono la stessa storia.

[Primo cambio](out/primo_cambio.csv) · [Mesi](out/mesi_USA_5.csv) · [Omissioni](out/omissioni.csv) · [Composizione](out/scomposizione.csv) · [Anni](out/anni.csv) · [Periodi](out/periodi.csv) · [Fasi](out/fasi.csv)

## 4. Verifiche, limiti e replica

- Il 2026 era già noto. La prova principale segue [X7](https://github.com/AM1975MA/Test/blob/900d1fc5d6097a779b99ac6b7e52a69a7cfbf249/research/perseo_20261124/et/rd_x7/README.md), gli allarmi P e la concentrazione sono approfondimenti successivi. Non viene riaperto il portafoglio di [X8](https://github.com/AM1975MA/Test/blob/db537df0344024fe4c5871b4ba81afe102ba47a4/research/perseo_20261124/et/rd_x8/README.md). X9 sul secondo ETF rimane distinta.
- Prezzi fino al 2 novembre 2026, calendari separati, ADV21 almeno un milione, famiglie W17 e ulteriore deduplica 63 sedute sopra 0,98 ereditate da X6. Quinto a maggior rischio stimato da X5. Non è un campione di tutti gli ETF del mercato. Cataloghi incompleti e storici già riutilizzati. TR ha un tratto valutabile molto più corto degli USA. La condizione di almeno otto ETF si applica al contributo parziale, tre alla graduatoria. Un esito mancante nell’universo valido esclude la data dall’analisi. Le scelte precedono questa esclusione.
- Decisione a chiusura t, rendimenti tra aperture t+1 e t+1+H con H pari a 5 o 21. Ultima origine usabile t−H−22. Servono almeno 63 differenze valide su 126. Ridge viene ristimato ogni 21 sedute, dati distanziati di H, penalità pari alla numerosità, standardizzazione solo sul passato. Ricostruzione delle sei celle X7, tre prefissi per cella, alterazione degli esiti futuri e 444 riscontri di rango. Ricampionamento circolare con 4.999 repliche per ciascuna lunghezza 42 e 126, intervalli simultanei per area e famiglia. Le fasi non equivalgono a campioni indipendenti.
- [Rumore iniziale](out/rumore.csv) su 128 repliche, 24 controlli, minimo p dopo Holm 0,226. Per due IC Ridge con p grezzo inferiore a 0,05 è stato [fissato un controllo aggiuntivo](https://github.com/AM1975MA/Test/blob/5a3c945e0dfa12444cbe16880b6a9955d1812e72/research/perseo_20261124/et/rd_x7g/CONTROLLO.md). In [512 repliche indipendenti](out/rumore512.csv) i rispettivi p sono 0,424 e 0,603. Altri [128 percorsi](out/rumore_p.csv) per il contributo parziale, minimo p dopo Holm 0,322. Corretto prima di questo calcolo un errore nel nome della lista di raccolta. I test sintetici usano un gruppo dato, il filtro a monte era stato verificato in X6.
- [TradingCalc 2.17.0](out/tc.csv) e Python riportano entrambi −3,7531 punti base di differenza media nella fase zero su 918 osservazioni per gruppo, scegliendo il primo ETF di L contro il primo di F. Il servizio riceve solo numeri anonimi, controllo F in ordine permutato, 10.000 permutazioni, p 0,848. L’ordine casuale non rende indipendenti due serie appaiate. Serve come controllo della media. Prezzi di apertura teorici, nessun rendimento netto di portafoglio o ordine effettivo.
- Per riprodurre le tabelle usare Python 3.12 con [queste versioni](requirements.txt). Nella cartella di lavoro collocare x7g e, se presente, la ricevuta private7g/tc_out.json. Eseguire `bash x7g/run.sh /directory/archivi` con i due [archivi di origine](fonti.sha256). Lo script controlla gli hash, ricostruisce le tabelle e non invia dati. Il pacchetto privato Perseo_X7G.zip conserva anche previsioni e risposte. La replica in seconda directory usa gli stessi input estratti e la ricevuta originale. [Impronte delle 17 tabelle](attesi.sha256).
- Decisione di ricerca. Archiviare il cambio di segnale guidato dagli errori recenti. Riaprire solo con osservazioni successive raccolte prima dell’esito e una variabile esplicativa nuova. In nessun caso ottimizzare sulla svolta del 2026.

[Smart Wiki ETF](https://chatgpt.com/space/page_6b1e61953e948191969383f7fd01e41d) · [Repertorio](https://chatgpt.com/space/page_15bf2392bf7c8191813f92d0c43c376f)
