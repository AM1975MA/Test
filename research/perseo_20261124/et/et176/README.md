# ET176 A–E · Vantaggio relativo netto e debolezza dei due ETF

20 dicembre 2026 · Chat ETF dopo ET175 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/63ad1ffdf27dfdf8c0805baed30848f30406e452/docs/perseo/esperimenti/2026-12-20_ET176ABCDE_v1.md) · [Scelte prima degli esiti](https://github.com/AM1975MA/Test/commit/7f489f60d784f302f9895ec25267f69d341032d5) · [Conti](https://github.com/AM1975MA/Test/commit/86a08248d96f3f29d9bd4dd7d151f2fcfe587c7c) · [Conteggio dei piani attivi](https://github.com/AM1975MA/Test/commit/a8fd5f5f78e21b278ab10e4543f7935400c2cd49) · [Rapporto interattivo](Perseo_ET176.html)

**Esito economico RESPINTO per A, B e AB.** Conservare UNICA. E14 resta candidata. Nessuna modifica operativa. Il potere predittivo di A resta inconclusivo. Questa specifica difesa non migliora il CAGR. Lo storico è già stato esplorato. L03 su piani nuovi resta separato.

## 1. Conviene trasferire il peso verso l’ETF con vantaggio stimato?

Le coppie F7 restano quelle di UNICA. Il modello antisimmetrico A stima direttamente il rendimento del compagno meno quello del favorito, con probabilità di coda, segno, ampiezza, trend, accelerazione, volatilità e correlazione. In ciascun paniere impara da coppie di famiglie distinte, con 36 stime trimestrali complessive e solo esiti già maturi. La stima viene confrontata con il costo nominale di andata e ritorno su un decimo del patrimonio noto. Se supera la soglia si spostano 10 punti della massa attiva, nella direzione indicata. I costi nel conto sono quelli simulati sulle transazioni. Si veda [PIANO.md](PIANO.md) per parametri e soglie.

| Area | Stime su 34 | Proposte | Pesi variati | Maturi fra i variati | Direzione giusta | Oltre costo | Vantaggio atteso / osservato¹ |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 34 | 22 | 21 | 20 | 5 | 5 | +11,3 / −61,0 pb |
| EU | 32 | 16 | 15 | 15 | 10 | 9 | +6,9 / −9,6 pb |
| TR | 28 | 13 | 12 | 11 | 5 | 5 | +9,9 / −17,2 pb |

¹ Differenza media di patrimonio su una quota teorica del 10%, al netto della soglia e sui soli cambi effettivi con esito mensile misurabile. Sono esclusi gli ultimi esiti P01 USA e TR. L’orizzonte locale e quello effettivo divergono quando un rinnovo nativo extra TR interrompe il piano. I nove rinnovi sono rimasti nel conto. Riserve, ordini compensati e stop possono cambiare gli esiti.

Su 33 / 32 / 27 coppie valutabili, l’errore quadratico medio in radice di A è 16,411 / 5,243 / 10,954 punti di rendimento. Con scarto previsto zero è 16,207 / 5,181 / 10,924, con M2 ET174 è 16,229 / 5,197 / 10,917. Nessun vantaggio rispetto ai controlli. Tutte le bande simultanee dell’errore comprendono zero sui 26 mesi comuni. In TR non si ottiene alcuna coppia di formazione valida per febbraio 2024 dopo i requisiti di disponibilità. [Stime](plans.csv) · [Diagnosi A](diagnosis_A.csv) · [Stime trimestrali](training.csv).

## 2. Conviene dimezzare l’esposizione quando peggiorano entrambi?

Al rinnovo e ogni cinque sedute, il ritmo logaritmico a cinque sedute di ciascun fondo deve essere negativo e inferiore al ritmo delle quindici precedenti. B dimezza l’esposizione residua per un massimo di cinque sedute. L’allarme successivo può prolungarla. I nuovi piani fanno ripartire il controllo. Fra 479 finestre, 465 hanno dati sufficienti. Le 98 segnalate formano 80 episodi contigui per paniere, senza assumere indipendenza fra aree.

| Area | Allarmi | Sedute | UNICA positiva | Entrambi in calo dopo¹ | Rendimento medio UNICA con / senza segnale² | Ordini aggiuntivi |
|---|---:|---:|---:|---:|---:|---:|
| USA | 32 | 135 | 21 | 9 su 32 | +0,32% / +1,20% | 56 |
| EU | 33 | 156 | 23 | 6 su 31 | +0,74% / +0,36% | 83 |
| TR | 33 | 149 | 20 | 8 su 33 | +0,75% / +1,01% | 70 |

¹ Aperture valide dei due fondi indispensabili. ² Media per finestra osservabile, durate da una a cinque sedute. È una misura descrittiva. In ciascuna area i guadagni persi nelle finestre positive superano il risparmio in quelle negative. In TR il calo massimo migliora di 4,09 punti ma il CAGR scende di 7,60 punti. [Finestre](signals.csv) · [Diagnosi B](diagnosis_B.csv) · [Attribuzione](attribution.csv).

## 3. Qual è il CAGR prima separatamente e poi insieme?

Q D2 dal 2020, confronto dal 2 gennaio 2024 al 2 novembre 2026, 34 mesi di sviluppo. CAGR dopo attriti prima delle imposte. Pesi di UNICA, incluse le riserve datate EU, ricostruiti come in ET175. Conto base con 15 pb per lato più 1 per ordine. F7 è un controllo separato. Calo massimo sulle aperture. Nessuna aggregazione dei panieri.

| Paniere | UNICA | A | B | AB | ΔA | ΔB | ΔAB | Interazione |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 67,57% | 59,25% | 63,48% | 56,85% | −8,33 | −4,09 | −10,73 | +1,69 |
| EU | 28,08% | 28,34% | 21,36% | 21,46% | +0,26 | −6,71 | −6,62 | −0,17 |
| TR | 65,43% | 64,99% | 57,83% | 57,91% | −0,44 | −7,60 | −7,52 | +0,52 |

Differenze in punti percentuali su valori non arrotondati. Interazione pari a AB − A − B + UNICA. Aggiungere B ad A costa 2,40 / 6,88 / 7,08 punti. Aggiungere A a B cambia il CAGR di −6,63 / +0,09 / +0,08 punti. Su 45 finestre teoriche comuni, 40 hanno almeno una seduta col peso effettivamente cambiato. Le sovrapposizioni sono 76 / 59 / 47 sedute.

| Calo massimo | UNICA | A | B | AB |
|---|---:|---:|---:|---:|
| USA | −24,84% | −29,63% | −24,67% | −27,11% |
| EU | −18,83% | −20,02% | −20,34% | −21,37% |
| TR | −26,31% | −26,29% | −22,23% | −22,20% |

Il +0,26 di A in EU scende a −0,20 omettendo il 1° aprile 2025, a −0,06 con una seduta di ritardo e a −0,44 sui primi 24 mesi. Anche A peggiora il calo massimo europeo di 1,19 punti. I nove confronti delle tre varianti su UNICA nei primi 24 mesi sono negativi. Negli stress completi solo A in EU a costi maggiorati conserva un incremento su UNICA. [Conti](accounts.csv) · [Variazioni](gains.csv) · [Interazioni](interaction.csv) · [Singole omissioni](omissions.csv) · [Anni](years.csv).

## Controlli e decisione

- Stesse scelte nei quattro scenari e in AB. Si modificano solo peso e moltiplicatore, poi si ricalcolano ordini, stop, rientri, cassa e posizioni. Le prove con costo variabile a 30 pb, con una seduta di ritardo e con entrambi più 10 pb sugli stop sono confrontate con la stessa versione di UNICA.
- 60 conti, 14.206 eseguiti simulati dal 2024, 24 controlli confrontati giornalmente e ordine per ordine con Q, misure dei controlli identiche a ET175. Cassa ricostruita dagli ordini, errore massimo inferiore a 5 × 10⁻¹¹. In base, posizioni detenute con aperture mancanti 0 / 1 / 2 per conto. Nessuna esecuzione con volume segnalato come non valido. Restano aperti disponibilità storica originaria, sopravvivenza e trattamento delle distribuzioni. [Parità](parity.csv) · [Rilettura](checks.csv) · [Interventi](activity.csv).
- 298 ricalcoli con omissione. La revisione indipendente locale ha segnalato tre proposte inattive su A, ripetute anche su AB, e il conteggio della sovrapposizione teorica. USA 3 dicembre 2024, EU 2 settembre 2025, TR 3 febbraio 2026. Corrette le statistiche e il controllo di attività. Per B si richiede capacità residua positiva nella finestra. Restano i sei controlli senza effetto. Stime, conti, bande e giudizio sono identici. La revisione locale non autenticava il remoto. Le verifiche del deposito sono svolte separatamente.
- Bootstrap circolare sincronizzato su mesi comuni, 12.000 repliche, seme 20261212. Famiglie distinte di 6, 9, 6 e 3 confronti. Nessun limite inferiore simultaneo positivo per i nove conti, 34 mesi. Il danno per EU emerge con blocchi di sei mesi su B e AB e persiste anche a tre e dodici per B. Le bande economiche sono per differenze di log rendimenti annualizzati, non ΔCAGR. [Bande](intervals.csv) · [Robustezza](robust.csv) · [Decisioni](decision.csv).
- Tutte le varianti falliscono già la soglia di +0,50 punti di CAGR per ciascun paniere. Non ricomporre la strategia. Riesaminare su nuovi dati solo un’ipotesi distinta, per esempio la persistenza della perdita fino all’effettivo rinnovo dopo i costi di uscita e rientro. Nessuna raccolta aggiuntiva avviata.

## Replica riservata

Usare la radice del pacchetto privato Perseo_ET176.zip, Python 3.12.16 con NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 e dipendenze del motore Q. Eseguire `python et176/replica.py` senza ottimizzazione. Per il rapporto usare `python et176/report.py` e `python et176/validate_report.py` con lxml. Il codice impiega il simulatore Q del 13 dicembre e le versioni ET119, ET173–175 elencate in [inputs.sha256](inputs.sha256). Ripristinare gli stessi percorsi dalla copia privata, verificare gli hash e ricostruire gli input Q con lo script. Replicati 43 input, 6 impronte di congelamento e 48 risultati. I sei file modificati per distinguere proposte e attività sono stati ricalcolati e verificati sulle due copie.

Test conserva la procedura e le misure aggregate. [Ordini simulati](events.csv.gz) riporta giorno, simbolo, tipo, lato e segnali senza quotazioni né quantità. Le serie richieste per la replica, le tabelle con prezzi o rendimenti dei singoli strumenti, gli eseguiti dettagliati e i conti giornalieri sono nel pacchetto privato. [Impronte dei segnali](frozen.sha256) · [Impronte dei risultati](outputs.sha256).
