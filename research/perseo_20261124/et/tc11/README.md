# TC11 · Quando conviene cambiare ETF

Perseo ETF · 1 gennaio 2027 · Analisi retrospettiva. Restano Z come riferimento e I150 come confronto, in particolare su TR. Le due probabilità forniscono informazioni diverse. Negli USA il modello identifica tutti i picchi osservati, ma la scelta della coppia alternativa produce una perdita media molto alta. In TR la continuità debole distingue meglio i cambi utili di quanto faccia la probabilità stimata. Nessuna regola sul calendario principale supera insieme saldo, ordinari e tutela di ogni picco in TR o USA. In EU manca il campione di picchi al +10%.

## 1 · Cosa ha funzionato nel campione

Conti simulati da 10.000 € il 2 aprile 2024 al 2 novembre 2026. Le percentuali sotto si riferiscono ai 22 mesi delle decisioni, da gennaio 2025 a ottobre 2026. Prima le varianti TC11 replicano Z. I150 è autonomo dall’inizio. I risultati sono composti sui mesi indicati, non annualizzati. Scenario c1. Le righe di approfondimento sono scelte dopo avere esaminato lo storico e non costituiscono un portafoglio combinato tra mercati.

| Area e scelta | Mesi di cambio | Saldo finale | Ordinari | Picchi | Picchi sotto Z |
|---|---:|---:|---:|---:|---:|
| TR · Z | 0 | 35.029 € | −14,78% | +213,92% | 0/7 |
| TR · I150 | — | 36.232 € | −10,33% | +214,44% | 2/7 |
| TR · PC con continuità debole | 7 | 47.594 € | +4,18% | +248,88% | 4/7 |
| TR · PC per cinque sedute con lo stesso segnale | 7 | 42.308 € | −6,92% | +247,11% | 1/7 |
| USA · Z | 0 | 39.130 € | +23,33% | +185,36% | 0/6 |
| USA · A se manca l’allarme di picco | 3 | 40.258 € | +26,71% | +185,74% | 3/6 |
| EU · Z | 0 | 14.780 € | +60,98% | — | — |
| EU · A quando disponibile | 18 | 15.224 € | +65,82% | — | — |

**Come si decide.** Alla vigilia del mese si osserva il piano originale Z. Per ciascuno dei due ETF si attribuisce +1 alle sedute positive, −1 a quelle negative e 0 alle invariate nelle ultime 21 sedute, poi si combinano le medie con i pesi di Z. F consente il passaggio se il risultato è nullo o negativo. Il criterio riguarda gli ETF in programma alla data della stima, non il rendimento cumulato del conto. PC usa i due candidati con maggiore continuità X6B nel quinto con probabilità più alta di movimento estremo. A conserva il primo di Z e usa per il secondo il candidato più continuo, escludendo il primo. La rosa richiede almeno tre candidati, con controvalore medio su 21 sedute di almeno un milione. Se manca o se la scelta iniziale è identica si mantiene Z. La rosa resta fissa per il mese, i pesi, l’indice, gli stop e gli altri vincoli del motore restano attivi. Per questo anche la stessa scelta di Z può dare un rendimento diverso dopo un intervento. Un cambio di regola per un mese può generare più eseguiti. Per PC i nomi possono coincidere parzialmente con Z.

## 2 · Le due previsioni

[Previsioni dei picchi](out/picchi.csv) · [Decisioni e risultati isolati](out/scelte.csv) · [Passaggio dei filtri](out/filtri.csv).

**Picco.** Le stime TC10 usano il modello logistico completo addestrato su finestre di 21 sedute già concluse e un allarme al quarantesimo percentile dei punteggi storici della singola area. L’obiettivo verificato è il rendimento in euro di Z c1 nel mese successivo di almeno +10%. I mesi sono fissati a posteriori per la diagnosi e non entrano nella decisione. La prima apertura del mese successivo chiude la misura. Gli altri mesi, perdite incluse, sono ordinari. Per i casi senza picchi si riporta a parte il +5%.

| Area | Picchi segnalati | Falsi | AUC | Brier / frequenza storica |
|---|---:|---:|---:|---:|
| TR | 6/7 | 14 | 0,429 | 0,258 / 0,249 |
| USA | 6/6 | 11 | 0,833 | 0,170 / 0,217 |
| EU | 0 eventi | 17 | — | 0,007 / 0,003 |

**Vantaggio netto.** Si riparte dallo stesso saldo, posizioni, vincoli e cassa di Z in ciascun mese. Una simulazione prosegue con Z, l’altra cambia. Si misura la differenza a cinque sedute, a fine mese e dopo cinque ulteriori sedute sotto le regole Z ove disponibili. Gli effetti isolati non sono sommabili. La verifica del conto completo include gli effetti successivi di tutte le scelte e ripete il calcolo togliendone una alla volta.

| Area | Alternativa | Vince / confronti | Media netta in pb | Mediana in pb | AUC | Brier / storico |
|---|---|---:|---:|---:|---:|---:|
| TR | A | 13/21 | −68 | +27 | 0,433 | 0,276 / 0,284 |
| TR | PC | 11/22 | −147 | −37 | 0,298 | 0,301 / 0,280 |
| USA | A | 10/19 | +5 | +15 | 0,567 | 0,254 / 0,289 |
| USA | PC | 5/22 | −555 | −339 | 0,541 | 0,209 / 0,188 |
| EU | A | 12/18 | +20 | +44 | 0,625 | 0,236 / 0,269 |
| EU | PC | 11/18 | −42 | +39 | 0,636 | 0,240 / 0,272 |

100 pb equivalgono a un punto percentuale. Per A e PC si contano 120 alternative su 132 combinazioni area, mese e azione, spesso sulla stessa data. Un’AUC di 0,5 corrisponde a ordinamento casuale. Un Brier minore è migliore. La stima del valore, misurata con errore assoluto medio, supera la previsione di zero soltanto in USA per PC. La frequenza di successo da sola non misura il rapporto tra guadagni e perdite.

**Perché il filtro rigoroso resta fermo.** Con la sola probabilità di vittoria oltre il 50% e nessun allarme, in TR passa PC solo a novembre 2025, con saldo 36.081 €, inferiore a I150. Negli USA non passa nulla. In EU A vince le tre volte ammesse in isolamento e porta il conto a 15.031 €. PC sulle stesse date arriva a 14.644 €. Il requisito aggiuntivo di rendimento netto atteso positivo blocca tutte queste scelte. Prima del veto, probabilità e valore concordano sul cambio in zero casi TR, due USA e sei EU. Tutti e otto cadono sotto veto. Il filtro completo replica Z. Questa astensione non dimostra efficacia.

## 3 · Dove nasce il guadagno e dove si perde

**TR.** Su 7 opportunità PC con F non positivo, 6 vittorie e +471 pb medi rispetto allo stesso Z. Sulle 6 con rientro osservabile si passa da +461 a +450 pb medi. Con F positivo, 5 vittorie su 15 e −435 pb medi. Applicare PC a ogni occasione porta i mesi ordinari a +19,53%, i forti a +75,57% e il saldo a 27.479 €. Il filtro F evita gran parte di questo danno.

Nel percorso F_PC, sui sei ordinari con intervento si ottiene +9,10% contro −11,64%. I cinque mesi favorevoli sono febbraio, marzo, novembre e dicembre 2025 e ottobre 2026. Aprile 2025 perde 0,91 punti rispetto a Z. Sui nove ordinari senza intervento −4,51% contro −3,56%. Per anno gli ordinari passano da +15,79% a +33,53% nel 2025 e da −26,40% a −21,98% nel 2026 fino a ottobre. Il calo massimo del conto scende da 23,60% a 15,96% e lo stallo da 175 a 111 sedute.

Sui sei rialzi senza cambio il composto è +166,16% contro +166,54%. Aprile 2026, sfuggito al segnale F, fa +31,08% contro +17,78%. Omettendo davvero quel cambio e ricalcolando le scelte successive, il saldo diventa 42.874 €. Senza aprile 2026, febbraio 2025 e ottobre 2026 restano 37.798 €, ancora sopra I150. Gli ordinari diventano −8,33%. Le omissioni non equivalgono a cancellare i rendimenti di singoli mesi.

**Durata e ritardo in TR.** F_PC a una seduta ha quattro picchi sotto Z, peggiore differenza −0,68 punti. La durata di cinque sedute riduce la perdita peggiore a −0,23 punti in agosto 2026 e lascia un solo picco inferiore. Usando una rosa da 0 a 20 sedute più vecchia, con i quattro scenari, la versione breve supera entrambi i saldi e migliora gli ordinari in 84/84, quella mensile in 65/84. Al ritardo di due sedute entrambe perdono il vantaggio aggregato sui picchi in 42/42. In c2 la versione mensile migliora gli ordinari da −18,07% a +5,86% mentre i forti scendono da +162,35% a +142,62%. A maggio 2026, dopo il rientro, il conto guadagna +12,01% contro +21,68% di Z. Il beneficio di una scelta va verificato anche quando il portafoglio è già tornato a seguire Z.

**USA.** Conservare il primo ETF e cambiare il secondo solo senza avviso completo ha migliorato giugno e agosto 2025, peggiorato ottobre. Nessun nuovo intervento nel 2026. Peggior picco −0,09 punti rispetto a Z. A parità di regola, saldi sopra i riferimenti e ordinari migliori in 84/84, ma togliendo i due cambi migliori restano 39.065 €, appena sotto Z. Applicare lo stesso veto alla coppia intera scende a 28.964 €. Con F_PC come in TR si scende a 28.933 €.

**EU.** A si applica in 18 mesi e batte i due saldi in 83/84 scenari ed età della rosa. Sui cinque rialzi almeno al +5% il composto passa da +43,46% a +46,17% con due inferiori a Z. Gli altri mesi passano da +12,21% a +13,44%. Togliendo gennaio e marzo 2026 il conto scende a 14.742 €. Il filtro completo tarato sull’allarme al +5% raggiunge 15.340 € grazie al solo marzo 2026. Mancano osservazioni per valutarne la ripetibilità.

## 4 · Controlli e ripresa

La seconda previsione è stimata mese per mese sulle tre aree e le due alternative. Origini ogni cinque sedute da aprile 2024, etichette nette tra apertura successiva e apertura 21 sedute dopo, scarto di cinque sedute prima della prima stima del mese. Da 124 a 619 esempi sovrapposti. La probabilità usa logistica L2 con C 0,05, l’importo una regressione ridge con penalità 100 sui punti base. Variabili standardizzate sul passato e limitate a quattro deviazioni standard, identità dell’area e del tipo di cambio, esposizione modificata, direzione e volatilità recenti, ampiezza del mercato e differenze rispetto a Z. Le finestre di addestramento sono approssimazioni del mese di calendario. L’età della rosa sposta i candidati, mantenendo la data di decisione e aggiornando le loro caratteristiche.

Conto in euro con cambio di riferimento USA, quote intere e motore TC09. c1 e c2 a 1 e 2 sedute, fisso 1 in valuta locale e 15 pb per lato, limite ai volumi 10%, scarto stop 10 pb. s1 e s2, 30 pb, 1%, 50 pb. Prezzi di apertura e volumi storici giornalieri simulano le esecuzioni. Non dimostrano liquidità effettiva nella sede del broker. Cataloghi retrospettivi, imposte e costi di conversione esclusi. Saldo a prezzi di apertura, senza liquidazione forzata finale. TR ed EU condividono esposizioni.

- [Piano](PIANO.md), [controlli dopo la diagnosi](ESTENSIONE.md), [verifiche aggiunte dopo i conti](ESTENSIONE2.md). I segnali F, la sola forza e il secondo ETF provenivano già da TC10. Nessun periodo di conferma indipendente. La cadenza mensile con rosa congelata differisce dal rinnovo ogni 21 sedute di TC10.
- [Conti](out/conti.csv) e [mesi](out/mesi.csv). I campi tot_ includono tutti i 31 mesi del conto. In TR sul periodo completo i 22 ordinari passano da −13,96% a +5,19%, i 9 forti da +307,10% a +352,43%. I 22 mesi della prova attiva sono un insieme diverso. I campi persi contano picchi con rendimento inferiore a Z. Sotto10 indica quanti non raggiungono il 10%. Le percentuali dei gruppi si compongono moltiplicando i fattori di crescita.
- [Attribuzione](out/attribuzione.csv), [effetti delle singole scelte](out/effetti.csv), [omissioni](out/omissioni.csv), [tenuta](out/tenuta.csv). T indica ogni occasione, F il segno non positivo, F5 la versione di cinque sedute, SoloP il veto sui picchi, SoloS la probabilità di vantaggio, SoloV il valore previsto, N entrambi i requisiti di convenienza, Due le sole due probabilità, D il filtro rigoroso. D_best sceglie per valore. DF e DForza sostituiscono il veto con continuità e forza, D60 richiede il 60%, DP5 applica il veto al +5%.
- [Bande simultanee](out/bande.csv) con 4.999 ricampionamenti circolari comuni di 42 e 126 sedute sui differenziali logaritmici giornalieri di ciascuna area. I duplicati e le serie costanti non aumentano la statistica massima. Per F_PC TR c1 contro Z, +6,58 pb logaritmici al giorno, intervalli al 95% da −2,49 a +15,65 e da −0,48 a +13,64. Anche le varianti evidenziate su USA ed EU comprendono zero. [Traslazioni](out/traslazioni.csv) del permesso di cambio, con riesame della disponibilità alla nuova data. F_PC TR è secondo su 22, SoloP_A USA primo. Sono ranghi descrittivi dopo la selezione. Le 84 combinazioni condividono lo storico.
- [Verifiche](out/controlli.csv) e [TradingCalc 2.17.0](out/tradingcalc.csv). 31 metodi inclusi i riferimenti, 4 scenari e 3 aree, 372 conti, 220 percorsi distinti contando separatamente gli scenari e 11.532 rendimenti mensili. Verifiche su cassa, ordini e patrimonio. 33 richieste distinte per 42 percorsi inclusi duplicati. 168 confronti su rendimento annualizzato a 252 sedute, calo massimo, volatilità e Sharpe, scarto massimo 2,22 × 10⁻¹⁵. [Seconda esecuzione](replica.txt) su archivio separato, 1.497 array identici. Le righe aggiuntive sono i controlli di SoloP_A e DP5_A. Nessuna prova di validità futura.
- **Ripresa.** Conservare Z e I150. Registrare su date future le due probabilità, la rosa e il veto prima dell’apertura. Seguire in parallelo su TR F_PC mensile e di cinque sedute, su USA SoloP_A e su EU T_A. Misurare l’effetto netto anche cinque sedute dopo il ritorno. Riaprire la scelta solo se regge ordinari e picchi con ritardo effettivo, senza calibrare sulle date di conferma.

## Replica privata

Estrarre il pacchetto in una cartella vuota. I sette archivi elencati in [archivi.sha256](archivi.sha256) sono già conservati separatamente in ETF. Richiesti unzip, Python 3.12.16, numpy 2.3.5, scipy 1.17.0, pandas 2.2.3, scikit-learn 1.8.0 e pyarrow 25.0.1. Dalla radice estratta usare `bash t11/replica.sh /percorso/archivi`. Le risposte private TradingCalc sono incluse. Per rinnovarle nell’ambiente Work si può usare tradingcalc.mjs dopo aver ricreato le richieste. Rigenerare il rapporto con `python t11/rapporto.py Perseo_TC11.html`. Il controllo facoltativo test_html.py richiede Playwright e Chromium. Sono state provate le 348 viste dei 29 metodi alternativi, nelle tre aree e nei quattro scenari, oltre ai filtri di lettura. I dati riservati, i nomi, le posizioni e gli eseguiti restano nel pacchetto privato.
