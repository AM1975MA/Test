# Perseo U44 · Veto economico sul secondo ETF USA

28 novembre 2026

**Il veto principale migliora U38 nel replay storico e nel tratto successivo al 1º luglio.** Sullo storico esegue quattro sostituzioni e dodici mantenimenti. Dopo il 1º luglio interviene due volte, tenendo per cinque sedute USO a settembre e ICLN a novembre. La verifica successiva al 1º luglio sostiene quindi la selezione dei momenti in cui tenere il titolo uscente. La scelta del sostituto richiede nuovi episodi in cui il modello autorizzi effettivamente un cambio.

## Protocollo

Si lascia il primo ETF alla proposta U38. Ogni decisione parte da uno stato del conto U38 con quote, liquidità, ordini e blocchi. Si confrontano il secondo ETF ordinario, il titolo uscente per cinque sedute quando ammissibile, e i sostituti dal terzo al decimo posto della graduatoria nativa. Un sostituto resta proposto fino alla rotazione successiva. I titoli effettivamente eseguiti attraversano stop, blocco e rientro. Trailing sulle proposte U38, difesa macro e modalità di isolamento dello stop sono quelli della strategia di riferimento. Il test riguarda un override del target a parità di protezioni, con quest'ultima assunzione documentata esplicitamente.

Il modello stima valore economico, probabilità che un'azione perda oltre l'1% logaritmico nel ciclo e probabilità che la mediana dei sostituti batta la proposta nativa di almeno 25 punti base. Il valore economico somma 40% dell'incremento netto a cinque sedute, 60% di quello a fine ciclo e un quarto del miglioramento nel MaxDD del ciclo. La regola richiede almeno 20 pb di utilità prevista e probabilità di grave perdita sotto il 35%. Le sostituzioni richiedono anche almeno il 55% di probabilità di proposta debole. Il controllo economico usa le stesse variabili del modello completo e omette l'ultimo filtro. Il controllo nativo usa solo i dati della graduatoria. Il protocollo è stato scritto e verificato con SHA256 prima dei replay.

Le stime storiche usano soltanto esiti maturati strettamente prima dell'apertura valutata e richiedono almeno 24 mesi maturi per il modello necessario. Il primo mese valutabile è giugno 2022. I risultati dei modelli successivi sono congelati al 1º luglio 2026. I prezzi successivi al taglio erano già stati raccolti e studiati in altri test. Novembre è un ciclo parziale fino al 25. Si conservano due conti separati, uno per lo storico e uno che parte dallo stato comune del 1º luglio. Il costo ordinario usa un'unità monetaria per ordine e 15 punti base per lato. Il test a 30 punti base usa i modelli stimati sui rami ordinari.

## Conti USA

| Regola | CAGR / MaxDD · giugno 2022–1º luglio 2026 | Rendimento / MaxDD · 1º luglio–25 novembre 2026 |
|---|---:|---:|
| U38 | 54,48% / −26,49% | −20,70% / −36,66% |
| U42 · sempre cinque sedute quando ammissibile | 50,37% / −26,00% | −13,25% / −31,34% |
| Primo sostituto eleggibile dal terzo posto | 45,82% / −25,38% | −21,86% / −41,14% |
| Modello con score nativi | 53,44% / −26,49% | −19,33% / −36,76% |
| Modello economico | 47,10% / −20,34% | −2,47% / −24,24% |
| **Veto con variabili di mercato e del conto** | **60,10% / −20,33%** | **−12,41% / −31,34%** |

Il vantaggio ordinario del veto è +5,62 punti di CAGR e +6,15 punti di MaxDD nello storico confrontabile. A 30 pb resta +5,45 punti di CAGR e +5,94 punti di MaxDD. Agli stessi costi il rendimento dopo luglio passa da −22,61% a −14,39%. Un giorno di ritardo sul piano di azione già deciso lascia un vantaggio di circa +5,81 punti di CAGR nello storico. Con 30 pb, ritardo, 100 pb supplementari sugli stop e conferma del rientro ritardata, passa da 37,87% a 46,38% di CAGR. In questi stress le date slittano e si verifica ancora la fattibilità dell'azione, mantenendo la decisione presa alla data ordinaria.

Il modello economico ottiene il miglior rendimento sui cinque mesi successivi al 1º luglio. Interviene con tre sostituzioni nel conto continuo e perde sullo storico ai due costi. Il risultato è una prova descrittiva delle azioni recenti e della dipendenza dal periodo.

## Cambi sbagliati e capacità predittiva

Nelle 48 decisioni storiche con stato comune e modelli disponibili, il controllo economico interviene 22 volte. Undici azioni perdono contro U38 a fine ciclo e nove perdono più di 100 pb. Il veto interviene 16 volte. Sei azioni perdono e cinque superano la soglia di 100 pb di perdita. La perdita aggregata sui soli cambi peggiori di U38 scende da −5.386 a −1.669 pb logaritmici nel confronto appaiato. Una parte di questa riduzione è dovuta al numero minore di interventi. Fra le quattro sostituzioni del veto, tre aggiungono rendimento e una lo riduce. L'utilità per decisione, inclusi i casi in cui si conferma U38, è +43,5 pb. La migliore azione a posteriori all'interno dello stesso menu vale +386,4 pb di utilità media, un confronto per stato e senza capitalizzazione fra i rami.

La previsione di proposta debole, sulle 48 rotazioni, ha AUC **0,504** e Brier **0,249**. La frequenza di proposte deboli stimata dai soli dati maturi ha Brier **0,228**. Il veto dà sette allerte oltre soglia, di cui tre corrette, su 16 proposte effettivamente deboli secondo la definizione. Sul tratto successivo, la probabilità stimata supera la soglia in un solo caso, novembre, e il modello sceglie di tenere ICLN. Cinque osservazioni danno una verifica preliminare. Il vantaggio contabile storico del modello va tenuto distinto dalla calibrazione della probabilità di proposta debole.

## Attribuzione e robustezza

Rigiocando soltanto i dodici mantenimenti del piano principale, lo storico a 15 pb fa **57,90% di CAGR e −26,49% di MaxDD**. Rigiocando soltanto le quattro sostituzioni, fa **56,64% e −20,33%**. L'attribuzione riesegue le azioni scelte e riconosce gli effetti del nuovo stato del conto. A 15 pb i dodici sostituti casuali sulle stesse date vanno dal 51,71% al 60,40% di CAGR, con mediana 55,15%. Un placebo supera il CAGR del modello e nessuno supera insieme CAGR e MaxDD. A 30 pb resta un placebo con CAGR superiore. Si tratta di controlli sullo stesso calendario già selezionato dal modello.

Togliendo la sostituzione più influente del 3 marzo 2025, il CAGR ordinario resta a **56,98%** e MaxDD torna a **−26,48%**. Rieseguendo il piano senza le tre azioni individualmente più favorevoli, due mantenimenti e quella sostituzione, si scende a **53,16% e −26,49%**, contro 54,48% e −26,49% di U38. A 30 pb il risultato scende al 46,35%, contro il 47,55% di U38. Le omissioni sono prove d'influenza a posteriori.

Il confronto conserva **U38 come riferimento**. Il candidato da congelare è l'intervento selettivo sul secondo ETF. Il tratto dopo il 1º luglio sostiene soltanto le due decisioni di tenuta e offre poche osservazioni. Per verificare la parte predittiva che autorizza le sostituzioni servono rotazioni nuove e scelte effettive, confrontate anche con un concorrente fisso o casuale sulle stesse date. Il criterio decisivo è il valore netto dei rami in cui si interviene e la dimensione della perdita quando il cambio è sbagliato.

## Verifiche e riproduzione

83 rotazioni nominali, 78 rami ordinari riprodotti con parità esatta, 666 rami alternativi, 24 conti principali, 24 placebo e 8 replay di omissione isolata. L'analisi supplementare contiene 12 ablazioni, 32 omissioni individuali e quattro stress di ritardo. Le serie U43 di U38 e del mantenimento a cinque sedute coincidono nelle prove USA dopo luglio. La perturbazione delle quotazioni da luglio in avanti lascia identici i vettori dei 74 stati antecedenti o contemporanei alla prima apertura di verifica. Alterare gli esiti non maturati prima di luglio non cambia le previsioni congelate. La parità di bilancio e il controllo diretto della maturazione sono nei CSV e in `QA.json`.

Ripristinare il checkpoint U20–U27 e U30 e lo stesso albero `review_src` e `review_inputs` descritto nel Riesame del 28 novembre. Il runner importa il caricatore di `review_src/perseo_revisione/review_selection.py`. Nell'albero servono U42 e U43, il raccordo U31, le barre U35, le routine USA U39 e la graduatoria OLC99/OLC100. L'archivio U43 contiene le impronte dei prezzi e dei ranking usati per il raccordo. Da quella cartella eseguire i comandi seguenti.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python u44_veto/run44.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python u44_veto/robust44.py
```

`RAMI.csv` e `DECISIONI_APPAIATE.csv` quantificano le scelte dallo stesso conto. `CONTI.csv`, `NAV.csv` e `AZIONI.csv` documentano i replay continui. `VETO_METRICHE.csv` e `VETO_PREVISIONI.csv` contengono la calibrazione del veto. `ABLAZIONI.csv`, `OMISSIONI_PIANO.csv` e `STRESS_RITARDO.csv` conservano le prove supplementari senza una nuova taratura.

[Riesame precedente e caricatore](https://chatgpt.com/library?file_id=libfile_fde3_f-b90ccb2bc6fc8191b393a457ec90e1b1_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [U42](https://chatgpt.com/library?file_id=libfile_fde3_f-5c227b635b3081919ae23f1740b6e274_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [U43](https://chatgpt.com/library?file_id=libfile_fde3_f-99b193c278c88191814e160a7e1bed9f_549d1bce98388191a0aeb13709c4eff9&account_id=personal)
