# Perseo · Dai titoli dell’universo alla decisione sui primi due

16 dicembre 2026 · [Fonti e versioni originarie](articoli.csv) · [Scheda FI01–04](../esperimenti/2026-12-16_FI01-04_v1.md) · [Risultati](../../../research/perseo_20261124/et/fi01/README.md)

## Correzione della priorità

La [prima rassegna](README.md) suggeriva uno spareggio a momentum simile. La [nota successiva](PREDITTIVITA.md) è passata direttamente alla coppia in carica per rispondere alla debolezza osservata in ET63. Questa scelta ha cambiato l’universo, la variabile e l’orizzonte insieme. I cinque cambi di direzione di ET64 misurano il contributo della frequenza relativa a 21 sedute sui due titolari. Lasciano aperta la domanda su chi avrebbe dovuto arrivare ai primi due posti. Anche un ordine debole tra due ETF simili può coesistere con una buona selezione tra centinaia.

### Che cosa fa Frog in the Pan

[Da, Gurun e Warachka, testo degli autori](https://academicweb.nd.edu/~zda/Frog.pdf), §1, eq. 1, §2, tabella 2A e regressione 10. Campione azionario statunitense 1927–2007, filtro di prezzo di 5 dollari, dati CRSP con rettifiche per delisting. Per ciascun titolo si misura il rendimento composto di formazione PRET e si calcola **ID = segno(PRET) × (quota di ribassi − quota di rialzi)**. Un ID basso indica maggiore continuità nella direzione del rendimento cumulato. Anche una discesa regolare ha un ID basso.

Si ordina l’intero universo per PRET in cinque gruppi. In ciascuno si ordinano di nuovo i titoli per ID, ottenendo 25 portafogli. Per ogni livello di ID si calcola il rendimento dei vincitori meno quello dei perdenti. Nel campione dal 1927 la differenza tra vincitori continui e discreti è +2,03 punti. Quella tra perdenti è −5,98 punti. La tabella riporta +5,94% nel gruppo continuo e −2,07% nel discreto, differenza di 8,01 punti **su sei mesi**. Sono portafogli con una gamba corta. In questo caso circa il 75% del divario deriva dai perdenti. Per chi compra soltanto è essenziale leggere la gamba dei vincitori da sola. I controlli nell’articolo includono ordinamento indipendente, gestione dei giorni piatti, dimensione dei movimenti e aggiustamento per mercato. La regressione considera l’interazione di ID con PRET.

Esempio didattico, due titoli con PRET positivo e otto rialzi su dieci hanno entrambi ID −0,60 in assenza di zeri. Uno potrebbe comunque battere l’altro in nove giornate su dieci. I due ID da soli non danno quel conteggio. Viceversa una giornata con entrambi i fondi in ribasso può essere una vittoria relativa. La matrice dei confronti giornalieri e il doppio ordinamento rispondono a domande diverse.

## Nuovo ordine delle prove

1. **FI01, prima la fonte.** Doppio ordinamento su tutti gli ammissibili. Separare effetto complessivo, acquisti e perdenti. Verificare che il risultato sopravviva al passaggio da sei mesi a uno. Sensibilità per famiglie e catalogo.
2. **FI02, poi la proposta su tutte le coppie.** Per ciascun mese confrontare ogni ETF ammesso con ogni altro. Prima calcolare le previsioni, poi ricavarne la classifica, infine osservare separatamente i due titolari originali e la nuova testa della lista. Una buona media può nascondere errori proprio dove si compra.
3. **FI03 e FI04, attendibilità.** Misurare se i risultati già maturati sulle alternative escluse aiutano sui titolari. Distinguere la dispersione della stima, a nomi fissi, dalla frequenza con cui una nuova selezione conferma gli stessi nomi.
4. **Dopo un vantaggio predittivo robusto.** Una prova separata su sostituzione, costo, esposizione e numerosità richiede un motore di conto coerente con tutti i nuovi nomi. Il criterio di accesso viene fissato prima degli esiti. La ricerca qui non modifica UNICA o E14.

## Le 18 fonti riesaminate per decisione

I numeri rimandano alla rassegna. “Testo” indica verifica mirata dei passaggi pertinenti della versione accessibile. “Sintesi” indica abstract, scheda dell’autore o estratti indicizzati. Nessun rendimento di un articolo è attribuito a Perseo.

| N. e fonte | Perimetro verificato | Conseguenza per il test |
|---|---|---|
| [14 · Da, Gurun e Warachka](https://academicweb.nd.edu/~zda/Frog.pdf) | Testo, §1–2 e tab. 2 | Effetto condizionato al momentum su titoli individuali. FI01 tiene distinte le due gambe. |
| [9 · Poh e colleghi](https://arxiv.org/pdf/2012.07149) | Testo del preprint, modelli e metriche | I metodi pairwise imparano l’ordine usando coppie. Quelli listwise usano la lista. Il nostro conteggio dei confronti giorno per giorno è una nuova variabile. Nessuna equivalenza con RankNet o con il loro taglio ai primi 100. |
| [5 · Gong e Müller](https://doi.org/10.1016/j.jempfin.2026.101729) | Sintesi editoriale e confronto con la scheda precedente | La predizione trasferita da azioni agli ETF riguarda uno spread lordo tra portafogli ordinati. Leggere separatamente il rendimento degli acquisti, la coda evitata e l’ordine dei primi. Per replicare il trasferimento servirebbero anche le azioni cessate. |
| [17 · Du, Denning e Zhao](https://doi.org/10.1057/JAM.2014.24) | Testo indicizzato, campione settoriale | La debolezza del momentum negli ETF settoriali dopo il 2000 rende indispensabile il controllo sul solo momentum. |
| [8 · Huang](https://doi.org/10.1093/RFS/HHAB093) | Abstract editoriale | Il gap tra vincitori e perdenti di formazione misura lo stato della strategia. La distanza fra i primi due è una quantità diversa. |
| [15 · Gulen e Woeppel](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/pricepath-convexity-and-shorthorizon-return-predictability/02CDE05B2C35A6D8E7581851B690F35D) | Abstract editoriale | La curvatura di breve periodo ha una relazione negativa con i rendimenti azionari successivi. Non misura la frequenza dei segni. Prima conciliare con gm21. |
| [6 · Sanderink](https://arxiv.org/abs/2611.27992) | Abstract indicizzato del preprint, versione integrale non verificata | Distinguere incertezza della singola previsione e deterioramento del modello. In FI03 usare solo esiti già maturi e togliere le esposizioni in esame. Nessuna soglia importata. |
| [1 · Allena](https://doi.org/10.1093/rfs/hhaf087) | Abstract editoriale | Precisione del premio previsto per le azioni. La variabilità del margine tra due ETF con ristime accoppiate è una nostra estensione. |
| [7 · Liu e colleghi](https://arxiv.org/pdf/2601.00593) | Testo del preprint | Una parte importante del beneficio riportato deriva da minore volatilità. Controllare il rischio e misurare direttamente gli errori. |
| [4 · Ferrari, Fulci e Paterlini](https://arxiv.org/html/2510.14988v1) | Testo, versione 1 | Un insieme di scelte equiponderate compatibili con l’ottimo dipende dalla funzione di perdita. La frequenza di selezione di FI04 non ha tale garanzia di copertura. |
| [3 · Cirulli, Kobak e Ulrych](https://infoscience.epfl.ch/entities/publication/0b7716c3-dac6-48a3-aa55-4e793896210a) | Sintesi EPFL | Il clustering gerarchico riguarda la costruzione del portafoglio. Le famiglie censite di indice e copertura sono solo un controllo delle duplicazioni. |
| [2 · Pavlović, Korenak e Balaban](https://library.ien.bg.ac.rs/index.php/ea/article/download/1936/1530/10140) | Testo, specificazione settoriale | Con pesi geometrici cambiano insieme numero e concentrazione. Isolare i due effetti prima di scegliere quanti fondi comprare. |
| [10 · Novy-Marx e Velikov](https://rpc.cfainstitute.org/research/financial-analysts-journal/2019/0015198x-2018-1547057) | Sintesi CFA Institute | Soglie diverse per comprare e mantenere modificano la rotazione. Servono per un futuro confronto con il mantenimento. |
| [11 · Jensen e colleghi](https://academic.oup.com/rfs/article/39/10/3035/8524346) | Sintesi editoriale | La frontiera implementabile incorpora costi e rischio. Misure sui prezzi da sole non giustificano una politica di conto. |
| [12 · Hellum e colleghi](https://www.aqr.com/Insights/Research/Working-Paper/How-Global-is-Predictability) | Sintesi AQR | Apprendere una parte globale e una locale richiede un controllo sullo stesso campione. TR condivide strumenti con EU. |
| [13 · Cakici e Zaremba](https://www.sciencedirect.com/science/article/pii/S0378426626000324) | Abstract editoriale | Il beneficio aggiuntivo dei dati globali varia tra mercati. Qui i modelli sono locali, con ricampionamento sincronizzato. |
| [16 · Freyberger e colleghi](https://www.nber.org/papers/w30761) | Sintesi NBER, versione di lavoro | Il trattamento dei predittori mancanti non autorizza a inventare aperture o rendimenti realizzati. Documentare la copertura. |
| [18 · Hansen, Lunde e Nason](https://doi.org/10.3982/ECTA5771) | Testo, introduzione | Un insieme di modelli compatibili con il migliore può essere ampio. Usiamo le bande simultanee del protocollo Perseo, senza presentarle come Model Confidence Set. |
