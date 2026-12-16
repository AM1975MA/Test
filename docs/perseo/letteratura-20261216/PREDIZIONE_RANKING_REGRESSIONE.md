# Perseo · Predizione, ranking e regressione degli ETF

**16 dicembre 2026 · Rassegna SciSpace e ordine dei test.** [Catalogo dei 16 lavori](fonti_predizione.csv) · [Prima rassegna](README.md) · [Rilettura precedente](RILETTURA.md) · [Stato](../STATO.md) · [Registro](../REGISTRO.md)

**Domanda.** Al rinnovo mensile, quali modelli aiutano a scegliere ETF acquistabili in USA, Europa e Trade Republic (TR), a prevederne i rendimenti e a riconoscere una sostituzione che ripaga i costi?

**Decisione di ricerca.** Prima attribuire il vantaggio della coppia alle esposizioni e ai singoli fondi. Il primo modello da provare è una regressione trasversale mensile ispirata a Han e colleghi. In seguito stimare probabilità, mettere alla prova l’ordine dei candidati e correggere il margine del vincitore. Sono cinque passaggi prioritari. I tre successivi richiedono dati ulteriori. L’ordine è il mio giudizio su utilità, rischio di ripetizione e fattibilità. Nessun articolo esaminato convalida direttamente la scelta mensile di due ETF long-only di Perseo al netto dei suoi costi.

Le sigle S01–S16 identificano le fonti della presente rassegna. I numeri 1–8 indicano priorità, senza assegnare nuovi ID sperimentali. Nessun calcolo di performance nuovo, nessuna preregistrazione, modifica a UNICA, promozione di E14 o avvio di V01. Phase1 resta sospesa. Per il numero di posizioni resta valida [D01-K](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/research/perseo_20261124/et/et28/README.md). Il 50/50 fra i due titolari serve a confrontare i nomi mantenendo fissi i pesi.

## Cosa determina l’ordine

| Dai risultati esistenti | USA | EU | TR |
|---|---:|---:|---:|
| ET63 · coppia meno alternative simili, punti lordi per piano | +1,99 | +1,55 | +1,21 |
| ET63 · limite inferiore simultaneo al 95%, blocchi di 6 mesi | +0,22 | +0,46 | −0,47 |
| ET63 · favorito meno secondo, punti lordi senza i 3 contributi migliori | −0,11 | −0,01 | −2,23 |
| M6 · vantaggio medio previsto della proposta selezionata, punti | +3,496 | +2,172 | +3,385 |
| M6 · vantaggio medio realizzato della proposta selezionata, punti | −1,238 | −0,908 | −0,016 |

[ET63](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/research/perseo_20261124/et/et63/README.md) ha 51 mesi comuni, con copertura variabile negli abbinamenti. Con i due titolari nella rosa e scadenza coincidente ne restano 30. Solo l’Europa conserva il vantaggio sulla coppia simile con blocchi di 3, 6 e 12 mesi. I riferimenti di [M6](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/docs/perseo/MODELLI.md) sono diversi e i risultati non vanno sommati. [RR1](https://chatgpt.com/library?file_id=libfile_fde3_f-ebd2e6c3e47c8191a54e018dae036487_549d1bce98388191a0aeb13709c4eff9&account_id=personal) riguardava cinque sedute. La riduzione dell’errore di Q2 rispetto a una previsione uguale per tutti i titoli era −0,142% USA, +0,082% EU e +0,130% TR sulla griglia mensile. Una buona stima del mercato può quindi convivere con un ordine poco informativo.

[FI01–04](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/research/perseo_20261124/et/fi01/README.md) ha già esteso la continuità a tutte le coppie. I 33.154.355 confronti provengono da appena 55 mesi comuni per l’errore. In [ET73–75B](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/research/perseo_20261124/et/et73/README.md) DUE cambia due scelte su 174 rispetto a NETTO. La [scheda ET76–78](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/docs/perseo/esperimenti/2026-12-16_ET76-78_v1.md) e le [tabelle ET78B](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/research/perseo_20261124/et/et76/out/groups.csv) separano già margine, probabilità e veto di stabilità. Questa rassegna non riapre quella ricerca sui pesi. Al [commit preso in esame](https://github.com/AM1975MA/Test/commit/4c96dd8fed77ec810f4c10fce86f7f77451027ea) i risultati ET76–78B non avevano ancora un verbale conclusivo nella relativa cartella. La successiva [scheda ET78C](https://github.com/AM1975MA/Test/blob/1e6cc7d960bed9100fda4b975216fa1b84916f1b/docs/perseo/esperimenti/2026-12-16_ET78C_v1.md) chiude il filone dei confronti casuali. Qui si propongono medie esatte e controlli deterministici.

## Quali risultati scientifici cambiano la scelta

1. **Prevedere gli ETF.** S01 ha un bersaglio direttamente utile. Nella tabella 2 il primo decile rende l’1,02% lordo al mese e l’ultimo lo 0,26%. Lo scarto dello 0,76% non misura il guadagno incrementale dei due migliori su F7. Nel solo 2016–22, periodo confrontabile, la foresta addestrata su azioni produce uno scarto dello 0,64%, quella su ETF dello 0,58%. Sei punti base di differenza aritmetica, senza prova qui della loro significatività. In tabella 4 lo scarto è 0,73% sugli ETF esposti all’Europa e 0,48% sugli USA. L’area d’investimento non coincide con la sede di negoziazione o il broker. I risultati sui fondi meno liquidi richiedono una verifica sui prezzi eseguibili.
2. **Regressione e affidabilità.** S03 estende Fama–MacBeth e verifica se le previsioni contengono informazione che manca al riferimento. S05 e S06 motivano controlli semplici contro l’eccessiva ampiezza della stima. Derivano da azioni o indici. Stimare la correzione sulle sole proposte selezionate in passato è un’ipotesi specifica di Perseo. Moltiplicare tutte le stime per uno stesso numero positivo non ne cambia l’ordine. Il punto utile è la soglia economica del cambio.
3. **Ranking.** S04 studia l’ordine appreso su coppie o liste. S14 applica un secondo ordinamento probabilistico a previsioni esistenti, con risultati anche su portafogli di soli acquisti. Le osservazioni sono giornaliere e i pesi cambiano. Per isolare il valore dell’ordine in Perseo si bloccheranno rosa, informazioni e pesi. Il filtro di ammissibilità precede il confronto. Valutare solo gli acquisti già approvati cancellerebbe i falsi rifiuti.
4. **Informazione fra settori.** S07–S10 motivano una prova con legami direzionali, distinta dai rendimenti di fondi correlati. S11 è il confronto più vicino sul piano della frequenza e degli strumenti. L’ordine medio, misurato con la correlazione di rango, passa da 0,009 a 0,052 rispetto alla media mobile. La direzione sale dal 51,50% al 53,38% contro le Ridge separate. Sono confronti diversi. Il rango zero viene scelto nel 36,2% dei mesi. Le evidenze a 36 mesi non reggono a 48 o 60 e le strategie economiche hanno anche una gamba corta.
5. **Quando rinviare.** S02 è un documento di lavoro sul momentum pluriennale. Il rischio di escludere fondi giovani giustifica un controllo su date identiche. S12 trasferisce modelli alle criptovalute. S13 richiede partecipazioni e consensi storici ancora da verificare in H4. S15 e S16 riguardano flussi distinti. I rimborsi aggregati e la componente inattesa giornaliera possono dare segnali diversi. Dopo [U88, U89 e H5–H6](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/docs/perseo/SEGNALI.md) lascerei in attesa i flussi finché non siano ricostruibili osservazione, orario e orizzonte.

## Sequenza vincolante per la proposta di ricerca

La graduatoria specifica l’ordine raccomandato. Prima di ogni calcolo occorre depositare la scheda della singola prova. Una bocciatura impedisce di utilizzare quella modifica a valle come se fosse approvata. Il successivo modello indipendente conserva il proprio controllo congelato. Se mancano dati, annotare il blocco e proseguire solo con verifiche indipendenti.

### 1 · Che cosa sa scegliere Perseo?

**Attribuzione della coppia · S01, S02.** Separare il valore dell’esposizione da quello dello strumento.

ET63 ha abbinato volatilità e momentum a 63 sedute. Restano settore, valuta, leva, liquidità, somiglianza tra le due posizioni e costo di rotazione. FI01 mostra quanto cambia il risultato togliendo i duplicati.

**Prova.** Riprodurre ET63 sul calendario originario. Fissare prima di vedere i rendimenti le coppie alternative negoziabili. Costruire due confronti annidati. Il primo pareggia rischio stimato, momentum, leva, valuta, liquidità e correlazione di coppia. Il secondo aggiunge l’esposizione economica di ciascuna gamba, con ISIN e famiglie distinti. Mantenere anche il confronto con i primi due per momentum.

**Misura primaria.** Sulla stessa maschera, misurare il rendimento della coppia originale di ET63 al 50/50 meno la media delle alternative del secondo gruppo. La differenza fra i due gruppi stima la parte associata alla scelta delle esposizioni. È una scomposizione descrittiva. Usare medie esatte delle alternative disponibili e un controllo deterministico a rotazione comparabile, con costi simulati.

**Quando fermarsi.** Se mancano alternative comparabili, dichiarare il mese non identificabile. Se il margine si perde solo abbinando il settore, dare priorità economica alla scelta dei settori. Se rimane, studiare lo strumento. Nessuna ipotesi che due fondi siano sempre ottimali.

### 2 · Quanto renderà ogni ETF?

**Regressione relativa · S03.** Misurare separatamente il rendimento del mercato e lo scarto del singolo fondo.

In RR1 la media di Q2 spiegava quasi tutto il miglioramento a cinque sedute. In ET55–58C un ordine migliore non ha prodotto un cambio europeo accettato. La prova deve isolare l’informazione specifica al rinnovo.

**Prova.** Partire dagli otto campi F32 di E01 su un rappresentante per famiglia. Per ogni mese maturo stimare regressioni trasversali univariate sugli scarti dalla media di quella data. Mediare i coefficienti delle sole date passate. Combinare le otto previsioni con LASSO su previsioni storiche prodotte fuori campione, penalità scelta solo su blocchi precedenti. Ricentrare gli scarti e riaggiungere lo stesso livello comune di E01.

**Misura primaria.** Misurare la riduzione dell’errore quadratico medio sullo scarto relativo dei dieci ORIG rispetto a Ridge E01. Controlli con scarto zero e media semplice delle otto previsioni. Sul rendimento totale confrontare anche zero e media locale. Pubblicare errore assoluto, distorsione dei primi due, differenziale sfidante–titolare e R² fuori campione.

**Quando fermarsi.** Se migliora soltanto il livello comune, nessun credito al ranking. Se vince la media semplice, conservare quella come riferimento. Questo è un adattamento ridotto di Han e colleghi, non una replica dell’E-LASSO originale.

### 3 · Chi batterà la mediana?

**Predizione probabilistica · S01.** Verificare se le probabilità distinguono davvero gli ETF all’interno dello stesso mese.

Gong e Müller classificano gli ETF in base alla probabilità di superare la mediana. Un fondo può farlo anche perdendo denaro. La probabilità di battere la mediana è diversa da quella di battere uno specifico titolare.

**Prova.** Usare lo stesso universo e gli stessi campi della prova 2. Confrontare una foresta casuale poco profonda con una logistica regolarizzata. In questa fase entrambi imparano soltanto dagli ETF. Etichetta positiva se il rendimento futuro supera la mediana dei rappresentanti con esito valido. Registrare i pareggi e la frequenza effettiva. Ogni mese pesa uguale.

**Misura primaria.** Misurare la riduzione del Brier sui dieci ORIG rispetto alla logistica. Verificare anche 50%, frequenza progressiva locale, perdita logaritmica e calibrazione. Confrontare con la medesima probabilità media assegnata a tutti gli ETF del mese. Ordinare i fondi per probabilità e misurare i due acquistabili come esito separato.

**Quando fermarsi.** Se il guadagno sparisce contro la media mensile delle probabilità, manca prova di discriminazione tra i nomi. Se batte la logistica ma peggiora i due acquisti, resta una previsione descrittiva. Le probabilità non diventano pesi.

### 4 · Quale ETF merita il secondo posto?

**Ranking utile alla decisione · S04, S14.** Imparare l’ordine fra un titolare e uno sfidante che può effettivamente sostituirlo.

FI02 ha considerato milioni di coppie. M5 ha ottimizzato la lista. Qui conta l’errore nella piccola parte della lista in cui una modifica è ammissibile, compresi i titolari fuori dai primi dieci.

**Prova.** Congelare le azioni R01. Confrontare, a parità di caratteristiche, due modelli logistici sulle differenze fra ETF. Il primo impara su tutti i duelli della rosa, il secondo soltanto su sfidanti e titolari che possono essere scambiati prima dei veti. Un peso totale per evento, vincolo di simmetria e parità risolta a favore del piano. In questa fase scegliere i nomi a pesi uguali.

**Misura primaria.** Misurare la riduzione del rimpianto lordo medio rispetto al modello su tutti i duelli. Il rimpianto è quanto si perde rispetto alla miglior coppia ammissibile a posteriori, usata solo per il punteggio. Controllare F7, ORIG, D_LIST e gli ordini diretti delle prove 2 e 3. Riportare anche secondo contro primo escluso, NDCG@2 e correlazione di rango.

**Quando fermarsi.** Se aumenta la correlazione generale ma manca un vantaggio sulle scelte discordanti, fermare la modifica. Separare il costo di non cambiare da quello dei cambi errati. R01 ottimizza direttamente il rimpianto netto e resta un confronto distinto.

### 5 · Il cambio ripaga i costi?

**Regressione dopo la selezione · S05, S06, S03.** Ridurre l’ottimismo che può nascere scegliendo la previsione più alta fra molte.

M6 ha sovrastimato i vantaggi delle coppie selezionate. Una correzione uniforme positiva delle previsioni mantiene l’ordine lordo. Può cambiare la decisione quando ogni sostituzione ha un costo specifico.

**Prova.** Sulla migliore proposta lorda della Ridge E01, già fissata per ciascun evento, stimare un unico fattore fra 0 e 1 minimizzando l’errore sui margini lordi delle sole proposte passate selezionate fuori campione e mature. Confrontare con la stessa stima su tutte le proposte, pesando una volta ogni data. Applicare poi il peso della gamba e sottrarre il costo incrementale preventivato.

**Misura primaria.** Misurare la riduzione del MSE del margine sulla proposta congelata rispetto alla stima grezza. Controlli con scarto lordo zero, dimezzamento fisso e media locale. Misurare il vantaggio netto della decisione contro mantenimento, anche sui rifiuti. Ricostruire poi il conto con i costi di esecuzione una sola volta.

**Quando fermarsi.** Se manca storia utilizzabile conservare il piano. Se il fattore stimato su tutti i candidati fa altrettanto bene, manca evidenza di un problema specifico di selezione. Se basta omettere una decisione per invertire il guadagno, nessuna promozione.

### 6 · Quali settori anticipano gli altri?

**Segnale economico aggiuntivo · S07, S08, S09, S10.** Cercare informazione esterna al percorso del singolo ETF.

ET27 usava quattro rapporti a uno e cinque intervalli. AFFINI guardava i titoli correlati. Qui si prova una relazione direzionale fra attività economiche su scala mensile.

**Prova.** Fissare settori e legami da una tavola degli scambi già pubblicata alla data. Creare un solo segnale, la media ponderata dei rendimenti relativi del mese precedente dei settori fornitori. Escludere settore proprio ed esposizioni sovrapposte. Aggiungerlo alla Ridge della prova 2, con regola immutata nei tre panieri.

**Misura primaria.** Misurare la riduzione del MSE relativo a parità di copertura contro Ridge senza rete. Confrontare anche una media di tutti i settori, i legami invertiti e legami uniformi con gli stessi settori. Verificare margine dei primi due e ritardo di una seduta.

**Quando fermarsi.** Senza classificazione e tavola storica verificabili rinviare la prova. Se l’effetto è uguale con i legami uniformi o sparisce allineando i fusi, scartare l’interpretazione economica.

### 7 · Pochi fattori bastano a ordinare i settori?

**Regressione a rango ridotto · S11.** Valutare quante dimensioni comuni servono a prevedere i rendimenti relativi.

Puertas-Vilchis e León-Castro trovano due confronti favorevoli su sei. Il vantaggio dipende dalla finestra e cambia con la metrica. Il rango è il numero di direzioni previste dal modello, distinto dalla posizione di un ETF in classifica.

**Prova.** Riprodurre prima il disegno su settori USA e SPY se sono disponibili le sorprese originali. Nel trasferimento a Perseo usare esposizioni stabili per ciascun paniere e un riferimento locale fissato. Prevedere rendimenti relativi con Ridge multivariata a rango ridotto, ammettendo rango zero. Scegliere rango e penalità solo nella storia passata.

**Misura primaria.** Misurare l’aumento della correlazione di rango contro media mobile. Separare il confronto con Ridge indipendenti sugli stessi dati e quello con i livelli macro. Misurare direzione e MSE separatamente. Finestra di 36 mesi e verifiche a 48 e 60, senza scegliere la migliore dopo il test.

**Quando fermarsi.** Mancando consenso precedente e prima pubblicazione, una prova coi soli prezzi verifica l’architettura e va etichettata a parte. Se il risultato dipende da una finestra o dal solo lato venduto, fermarsi.

### 8 · Le azioni insegnano a scegliere ETF?

**Trasferimento da azioni a fondi · S01, S12.** Distinguere il valore di una storia più lunga da quello di un modello più complesso.

Gong e Müller affrontano la storia corta degli ETF usando le azioni. Sul periodo comune 2016–22 la differenza fra i due metodi è molto più piccola di quanto suggerisce il risultato principale.

**Prova.** Confrontare la foresta della prova 3 addestrata su ETF con la medesima foresta addestrata su azioni e validata su ETF. Stessi indicatori compatibili, stesso obiettivo rispetto alla mediana, stesse date di valutazione e identico budget di taratura. Includere società cessate. Separare l’effetto della storia lunga con un controllo a pari periodo di addestramento.

**Misura primaria.** Misurare la riduzione del Brier rispetto alla foresta ETF. Verificare separatamente i due ETF comprati, strumenti liquidi, spread e costi. Applicare la previsione solo a ETF azionari. Tracciare le esclusioni e il risultato del piano originale nelle altre classi.

**Quando fermarsi.** Senza storico azionario verificabile o se il vantaggio viene solo dalla coda venduta o dalle linee illiquide, rinviare. Tenere separata questa direzione dal test inverso in cui si applica Perseo alle azioni.

## Come rendere falsificabili le proposte

**Calendario ed esiti.** Conservare per la prova 1 la scadenza mensile di ET63. Per 2–8 produrre la previsione al primo piano mensile attivo. Valutare dal primo prezzo d’apertura eseguibile all’apertura del rinnovo mensile seguente. Registrare separatamente il rendimento fino alla successiva decisione F7 anche inframensile, come in [E01](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/docs/perseo/RENDIMENTI.md). Quella data diventa nota solo dopo la scelta. È una verifica di trasferibilità alla durata effettiva. Distinguere le repliche dei lavori, ad esempio chiusura–chiusura in S11, dalle prove adattate. Il nuovo confronto su E01 richiede ristime a pari scadenza. Nessun riuso silenzioso di stime a cinque o 21 sedute.

**Pannello e qualità dei dati.** [U91](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/research/perseo_20261124/u91/cataloghi.py) fornisce ISIN, esposizione e gruppo. [ET63](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/research/perseo_20261124/et/et63/panel.py) ricostruisce titolari e ammissibili. [ET59](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/research/perseo_20261124/et/et59/overlap.py) aiuta a identificare gli strumenti condivisi. [FI01](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/research/perseo_20261124/et/fi01/common.py) tratta le famiglie e l’estensione europea, da mantenere fuori dal confronto base a 159. Questi riferimenti documentano il codice, senza certificare dati storici, liquidità, leva o classificazione alla data. Non inferire la valuta dell’esposizione dalla valuta di quotazione. Preservare i tre conti separati e deduplicare l’informazione ripetuta durante l’apprendimento condiviso. Per settori e titoli senza comparabili pubblicare copertura e cause. Separare i mesi TR di novembre e dicembre 2023 nella sensibilità già motivata da ET63B.

**Procedura di stima.** Per le prove trasversali usare un rappresentante per famiglia alla data e il campione comune di E01, almeno 20 rappresentanti e 80% di esiti validi per la stima. La verifica di S11 su 9–11 settori ha un universo proprio. Selezionare i dieci ORIG senza conoscere la disponibilità dell’esito e mantenere i due titolari nel registro anche se esterni. Mai sostituire ex post un prezzo mancante. Verificare quotazioni, distribuzioni, frazionamenti e cambi una volta sola. Distinguere esplicitamente rendimento di prezzo e totale. Congelare prima degli esiti la famiglia di modelli, periodo minimo, regolarizzazione, iperparametri, soglie, campi mancanti e ripiego. Validazione cronologica annidata sui soli esiti maturi, senza finestre che attraversino la data della previsione.

**Quattro misure da non confondere.**

| Domanda | Misura e unità | Che cosa può ingannare |
|---|---|---|
| Quanto renderà? | Errore quadratico sul rendimento semplice in valuta del conto e sullo scarto dalla media del paniere. R² relativo = 1 − somma degli errori quadratici del modello / somma di quelli del controllo, solo con denominatore positivo. | Un mercato intero che sale può migliorare la stima assoluta senza distinguere i fondi. |
| Quale probabilità? | Brier = media di (probabilità − esito binario)². Ripetere per superamento della mediana e, come prova distinta, per successo netto di un cambio. | Probabilità di rialzo, superamento della mediana e vittoria sul titolare sono eventi diversi. Non riusare la stessa probabilità. |
| Chi dovrebbe essere acquistato? | Rimpianto sul set ammissibile, precisione dei due acquisti e NDCG@2 con rilevanza pari al percentile di rendimento realizzato. Misurare i primi due anche contro il secondo e il terzo iniziali. | Un IC più alto può derivare dalla coda degli esclusi. La classifica ideale è nota solo a posteriori. |
| Vale la pena cambiare? | Margine netto in punti del capitale iniziale e conto continuo con esecuzioni. Su ogni data registrare sia acquisti sbagliati sia opportunità perse. | Un singolo mese o un costo contato due volte può ribaltare il giudizio. |

**Dettagli decisivi.** Per 1 scrivere C per il rendimento dei due titolari, B per il controllo comparabile per rischio e S per il controllo che abbina anche il settore. Usare esattamente le stesse date. Allora C − B = (C − S) + (S − B). La prima parte misura la scelta dentro il gruppo. La seconda isola la differenza associata alle esposizioni. Mantenere anche il vecchio controllo ET63 in parallelo e documentare lo sbilanciamento residuo delle caratteristiche. Per 2 i campi sono ORIG, top2, top10, VOL, mom21, MOM, mom126 e distance. Per 4 assegnare alle alternative lo scarto logit fra sfidante e uscente, con valore zero al piano. Mantenere il piano se nessuno lo supera. Usare i medesimi vincoli di [R01](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/docs/perseo/RANKING.md) e fissare prima i criteri di parità. Nel confronto a parità di pesi il valore della sostituzione è metà della differenza dei rendimenti. Per 5, dati i differenziali lordi previsti x e realizzati y delle sole proposte maturate, usare il coefficiente somma(xy) / somma(x²) limitato a [0,1]. Con denominatore nullo conservare il piano. Costo preventivato per scegliere, effettivo per contabilizzare. Una correzione negativa stimata non giustifica invertire il segnale.

**Inferenza e conto.** Una unità per mese, con pesi uguali fra date. Intervalli simultanei al 95% con 12.000 ricampionamenti di blocchi di sei mesi sincronizzati fra panieri e sensibilità a tre e dodici. Meno di 24 mesi comuni oppure varianza nulla comportano solo descrizione. Congelare l’insieme dei confronti prima dell’esito. Per un verdetto comune accorpare tutti i contrasti primari effettivamente candidati e i mercati su supporto comune. Evitare di scegliere il miglior esito tra famiglie separate. I test già svolti sullo stesso periodo rendono esplorativo anche un successivo risultato positivo. Contare i mesi discordanti, omettere una decisione alla volta e i tre mesi più favorevoli. Privilegiare confronti deterministici sulle azioni praticabili. Nessun nuovo sorteggio di portafogli. Conservare scelte, rifiuti e motivi di mancata esecuzione.

Per una modifica alla strategia usare il [protocollo del conto](https://github.com/AM1975MA/Test/blob/4c96dd8fed77ec810f4c10fce86f7f77451027ea/docs/perseo/PROTOCOLLO.md) con UNICA e F7 nelle rispettive funzioni, E14 come candidata separata, costi base di 15 pb per lato più 1 per ordine, stress a 30 pb, ritardo di un’apertura e stress congiunto. Riprodurre prima i rispettivi controlli. Riportare crescita annualizzata, peggior perdita dal massimo, rotazione e costi oltre alla misura predittiva. Nessuna promozione in base al solo CAGR. Nessuna validazione futura senza registrazione delle previsioni prima dell’apertura, stima di potenza e riesame prestabilito. Il risultato può restare inconcludente.

## Tracciabilità della ricerca

Rassegna mirata SciSpace del 16 dicembre 2026. Tre ricerche, 140 risultati restituiti e 133 identificativi distinti. Un ID non equivale necessariamente a un lavoro distinto. Per i 16 inclusi ho controllato i DOI, accorpato le versioni e confrontato il catalogo precedente. S01 e S04 riprendono i numeri 5 e 9 della prima rassegna. Gli altri 14 sono aggiunte rispetto a quel catalogo. Non ho trattato i documenti di lavoro come articoli sottoposti a revisione. Nel CSV sono distinti testo, sintesi e abstract. Ho preferito il testo editoriale alle sintesi automatiche nei casi di divergenza. Per S01, ad esempio, la tabella 2 riporta 0,62% dopo la correzione per il mercato in valuta locale.

Ho mantenuto lavori con un bersaglio misurabile e un controllo realizzabile o con un limite utile a evitare una prova ridondante. Ho escluso dal piano immediato le sole previsioni del livello del prezzo, gli studi intragiornalieri senza ipotesi mensile e i risultati su reti complesse privi di un confronto pertinente. SciSpace ha fornito i record e l’estrazione mirata di metodi, limiti, orizzonte e confronto. Ho approfondito su otto studi l’oggetto della previsione e l’eventuale prova sui primi due acquisti. Il testo consultabile varia per fonte. La ricerca è mirata, senza pretesa di esaustività o metanalisi.

<details>
<summary>Interrogazioni SciSpace</summary>

- Which signals predict the cross-section of equity exchange-traded fund (ETF) returns and sector ETF rotation out of sample at a one-month horizon, including ETF-specific flows, mispricing, momentum and machine learning? limit:50
- Which predictive models improve monthly cross-sectional ranking of asset returns out of sample with few observations, including panel return forecasting, Bayesian shrinkage, forecast combinations, empirical Bayes and cross-sectional learning to rank? limit:50
- How can the cross section of monthly stock or industry portfolio returns be predicted using common factor momentum, residual momentum, lead-lag economic links and returns of peer firms with machine learning? limit:40

</details>

## Bibliografia ragionata

Il titolo rimanda alla scheda SciSpace. Il collegamento DOI identifica la versione del lavoro. Gli adattamenti proposti sono valutazioni per Perseo.

**S01 · [On the predictability of ETF returns with technical predictors](https://scispace.com/papers/on-the-predictability-of-etf-returns-with-technical-6313gsn6gg07?utm_source=chatgpt&utm_medium=tool)**  
Zihan Gong, Sebastian Müller (2026). *Journal of Empirical Finance*. [DOI 10.1016/j.jempfin.2026.101729](https://doi.org/10.1016/j.jempfin.2026.101729) · [Riscontro](https://www.sciencedirect.com/science/article/pii/S0927539826000447). Testo editoriale, §§ 2–3 e tabelle 2 e 4.  
ETF azionari internazionali, previsione mensile. Una foresta addestrata su azioni stima la probabilità di superare la mediana. Nel 2011–22 il decile alto rende 1,02% al mese e il basso 0,26%, lordi in valuta locale. Lo scarto dello 0,76% comprende la vendita allo scoperto. Segnale più forte dove la liquidità è bassa. Confrontare due acquisti con F7, a identiche date e liquidità.

**S02 · [ETF Momentum](https://scispace.com/papers/etf-momentum-lbegty9xuln8?utm_source=chatgpt&utm_medium=tool)**  
Frank Weikai Li, Melvyn Teo, Chunliu Yang (2019, rev. 2020). *SSRN · documento di lavoro*. [DOI 10.2139/ssrn.3468556](https://doi.org/10.2139/ssrn.3468556) · [Riscontro](https://ink.library.smu.edu.sg/lkcsb_research/6446/). Abstract SSRN e scheda istituzionale.  
ETF, formazione del momentum su 2–4 anni. L’ordinamento pluriennale mostra uno scarto fra estremi, concentrato anche in fondi con alta volatilità specifica. Documento di lavoro. Usare l’anzianità come controllo di copertura. Aggiungere i 36 mesi solo come sensibilità definita prima, a campione invariato.

**S03 · [Cross-sectional expected returns: new Fama–MacBeth regressions in the era of machine learning](https://scispace.com/papers/cross-sectional-expected-returns-new-fama-macbeth-282cnuklum7q?utm_source=chatgpt&utm_medium=tool)**  
Yufeng Han, Ai He, David E. Rapach, Guofu Zhou (2024). *Review of Finance*. [DOI 10.1093/rof/rfae027](https://doi.org/10.1093/rof/rfae027) · [Riscontro](https://revfin.org/cross-sectional-expected-returns-new-fama-macbeth-regressions-in-the-era-of-machine-learning/). Abstract e sintesi degli autori sulla rivista.  
Azioni, oltre 200 caratteristiche, verifica mensile 1970–2021. E-LASSO combina previsioni da regressioni trasversali e verifica quanta informazione rimane rispetto ai concorrenti. Migliora l’accuratezza fuori campione nell’applicazione. Storia assai più lunga di Perseo. Con pochi predittori la selezione può aggiungere solo rumore. Isolare lo scarto relativo e misurarlo sui primi dieci fissati prima.

**S04 · [Building Cross-Sectional Systematic Strategies by Learning to Rank](https://scispace.com/papers/building-cross-sectional-systematic-strategies-by-learning-46lmy28g7i?utm_source=chatgpt&utm_medium=tool)**  
Daniel Poh, Bryan Lim, Stefan Zohren, Stephen J. Roberts (2021). *The Journal of Financial Data Science*. [DOI 10.3905/jfds.2021.1.060](https://doi.org/10.3905/jfds.2021.1.060) · [Riscontro](https://arxiv.org/abs/2012.07149). Abstract della rivista e versione degli autori.  
Momentum azionario trasversale, ordinamento di coppie e liste. Gli autori confrontano algoritmi che apprendono direttamente l’ordine con criteri tradizionali. Il loro portafoglio ha ampiezza diversa. Verificare se serve concentrare il confronto sulle sostituzioni praticabili invece di ripetere M5 o FI02.

**S05 · [Shrinking return forecasts](https://scispace.com/papers/shrinking-return-forecasts-v326ln2k?utm_source=chatgpt&utm_medium=tool)**  
Li Liu, Zhiyuan Pan, Yudong Wang (2022). *The Financial Review*. [DOI 10.1111/fire.12297](https://doi.org/10.1111/fire.12297). Abstract bibliografico e scheda SciSpace.  
Previsione dell’indice S&P 500. Gli autori avvicinano la stima di un modello a quella di riferimento, con riscontri in simulazione e sull’indice. La correzione dopo la selezione di un vincitore è un adattamento. Va confrontata con zero e media storica su proposte identiche.

**S06 · [Forecasting stock returns with model uncertainty and parameter instability](https://scispace.com/papers/forecasting-stock-returns-with-model-uncertainty-and-3hv1nyoq99?utm_source=chatgpt&utm_medium=tool)**  
Hongwei Zhang, Qiang He, Ben Jacobsen, Fuwei Jiang (2020). *Journal of Applied Econometrics*. [DOI 10.1002/jae.2747](https://doi.org/10.1002/jae.2747). Sintesi editoriale.  
Rendimenti azionari aggregati, valutazione mensile. Una combinazione semplice è competitiva. Incorporare la media storica e l’instabilità cambia il confronto fra modelli. Nessuna prova diretta sulla coppia selezionata. Confrontare anche una miscela fissa, evitando la ricerca del peso migliore.

**S07 · [Industry Return Predictability: A Machine Learning Approach](https://scispace.com/papers/industry-return-predictability-a-machine-learning-approach-5e2kjgb2fw?utm_source=chatgpt&utm_medium=tool)**  
David E. Rapach, Jack Strauss, Jun Tu, Guofu Zhou (2019). *The Journal of Financial Data Science*. [DOI 10.3905/jfds.2019.1.3.009](https://doi.org/10.3905/jfds.2019.1.3.009) · [Riscontro](https://ink.library.smu.edu.sg/lkcsb_research/7672/). Abstract e archivio istituzionale.  
Portafogli di industrie, rendimenti ritardati. I rendimenti di altri settori contengono informazione previsionale. Lo studio esamina anche selezione e test multipli. Rotazione con vendite allo scoperto. Provare la parte acquistabile a parità di settore, escludendo sovrapposizioni e asincronie.

**S08 · [Cross-Predictability of Industry Return in Trade Network: Using LASSO](https://scispace.com/papers/cross-predictability-of-industry-return-in-trade-network-1msz4v2ctl?utm_source=chatgpt&utm_medium=tool)**  
Rasha Ashraf (2019). *The Journal of Investing*. [DOI 10.3905/joi.2019.1.095](https://doi.org/10.3905/joi.2019.1.095). Abstract SciSpace e riscontro bibliografico.  
Industrie, stima 1990–2010, verifica 2011–16, dati mensili. Il LASSO seleziona relazioni fra industrie collegate dagli scambi. Gli autori trovano prevedibilità nel campione esaminato. La rete economica deve esistere alla data. Un ritardo fra due ETF correlati non dimostra lo stesso meccanismo.

**S09 · [Cross-stock momentum and factor momentum](https://scispace.com/papers/cross-stock-momentum-and-factor-momentum-3pzjk05cns?utm_source=chatgpt&utm_medium=tool)**  
Jingda Yan, Jialin Yu (2023). *Journal of Financial Economics*. [DOI 10.1016/j.jfineco.2023.103716](https://doi.org/10.1016/j.jfineco.2023.103716). Abstract editoriale.  
Azioni, legami direzionali fra rendimenti. L’asimmetria fra chi anticipa e chi segue distingue l’effetto da un semplice movimento fattoriale. ETF molto sovrapposti possono ripetere lo stesso fattore. Confrontare legami diretti, invertiti e comune esposizione.

**S10 · [Production complementarity and information transmission across industries](https://scispace.com/papers/production-complementarity-and-information-transmission-2u6usiqkvk?utm_source=chatgpt&utm_medium=tool)**  
Charles M.C. Lee, Terrence Tianshuo Shi, Stephen Teng Sun, Ran Zhang (2024). *Journal of Financial Economics*. [DOI 10.1016/j.jfineco.2024.103812](https://doi.org/10.1016/j.jfineco.2024.103812). Abstract e passaggi del testo editoriale.  
Imprese di settori diversi, complementarità produttiva. Gli autori trovano trasmissione ritardata di informazione fra imprese complementari. Richiede dati sulla struttura produttiva. Un gruppo creato dalle sole correlazioni non ricostruisce la misura degli autori.

**S11 · [Macroeconomic Information and the Relative Predictability of U.S. Sector Returns](https://scispace.com/papers/macroeconomic-information-and-the-relative-predictability-of-8bl8cwubmi2i?utm_source=chatgpt&utm_medium=tool)**  
Carlos Puertas-Vilchis, Ernesto León-Castro (2026). *Mathematics*. [DOI 10.3390/math14193508](https://doi.org/10.3390/math14193508) · [Riscontro](https://www.mdpi.com/2227-7390/14/19/3508). Testo editoriale, §§ 3–6 e verifiche sulle finestre.  
9–11 ETF settoriali USA contro SPY, 279 mesi da marzo 2003 a maggio 2026. La Ridge a rango ridotto con sorprese macro supera due confronti su sei, con controlli diversi per ordine e direzione. Il vantaggio non regge a 48 o 60 mesi. Nessuna verifica del portafoglio solo acquistato. Provare rango zero e controlli separati.

**S12 · [Transfer Ranking in Finance: Applications to Cross-Sectional Momentum with Data Scarcity](https://scispace.com/papers/transfer-ranking-in-finance-applications-to-cross-sectional-393os9nm?utm_source=chatgpt&utm_medium=tool)**  
Daniel Poh, Stephen Roberts, Stefan Zohren (2023). *Journal of Systematic Investing*. [DOI 10.52354/jsi.3.1.ii](https://doi.org/10.52354/jsi.3.1.ii) · [Riscontro](https://oxford-man.ox.ac.uk/daniel-poh-stephen-roberts-and-stefan-zohren-release-their-new-publication/). Abstract e scheda Oxford-Man Institute.  
Trasferimento di modelli, applicazione a dieci criptovalute. Due moduli collegati sfruttano un campione più ricco per apprendere l’ordine in uno più corto. Evidenza indiretta. Verificare prima il trasferimento con un modello semplice senza aggiungere una rete.

**S13 · [Economic Links and Cross-Predictability of Stock Returns: Evidence from Characteristic-Based “Styles”](https://scispace.com/papers/economic-links-and-cross-predictability-of-stock-returns-42gpcir8ob?utm_source=chatgpt&utm_medium=tool)**  
Sebastian Müller (2019). *Review of Finance*. [DOI 10.1093/rof/rfx033](https://doi.org/10.1093/rof/rfx033). Abstract editoriale e scheda SciSpace.  
Azioni con stili simili, sorprese sugli utili. Le sorprese di imprese con caratteristiche simili possono anticipare rendimenti di stile. Servono partecipazioni pubblicate all’epoca e consenso antecedente agli utili. H4 rimane un controllo dei dati.

**S14 · [Sequential asset ranking in nonstationary time series](https://scispace.com/papers/sequential-asset-ranking-in-nonstationary-time-series-1c7xxg0i?utm_source=chatgpt&utm_medium=tool)**  
Gabriel Borrageiro, Nick Firoozye, Paolo Barucca (2022). *ACM ICAIF · atti, versione arXiv consultata*. [DOI 10.1145/3533271.3561666](https://doi.org/10.1145/3533271.3561666) · [Riscontro](https://arxiv.org/abs/2202.12186). Versione arXiv, §§ 2–3 e tabelle 1–2.  
378 azioni dello S&P 500, frequenza giornaliera. Il riordino bayesiano sequenziale basato su previsioni pregresse riduce i costi simulati rispetto all’ordinamento diretto. È presente una prova di soli acquisti. Selezione per storia di scambio. Giorni, pesi e frequenza divergono da Perseo. Usare l’idea del confronto a previsioni ferme. Rinviare l’adattamento dinamico.

**S15 · [ETF Arbitrage, Non-Fundamental Demand, and Return Predictability](https://scispace.com/papers/etf-arbitrage-non-fundamental-demand-and-return-4jb59uy5j5?utm_source=chatgpt&utm_medium=tool)**  
David C. Brown, Shaun William Davies, Matthew C. Ringgenberg (2021, online 2020). *Review of Finance*. [DOI 10.1093/rof/rfaa027](https://doi.org/10.1093/rof/rfaa027). Abstract editoriale.  
Mercato primario ETF, creazioni e rimborsi. Un portafoglio che acquista i bassi flussi e vende gli alti mostra un differenziale mensile positivo. Flusso complessivo e profitto sui soli acquisti sono oggetti diversi. U88, U89 e H5 invitano a non ripetere il flusso grezzo.

**S16 · [Are the flows of Exchange‐Traded funds informative?](https://scispace.com/papers/are-the-flows-of-exchange-traded-funds-informative-2l7myqxw?utm_source=chatgpt&utm_medium=tool)**  
Liao Xu, Xiangkang Yin, Jing Zhao (2022). *Financial Management*. [DOI 10.1111/fima.12396](https://doi.org/10.1111/fima.12396). Testo editoriale, introduzione e risultati.  
366 ETF, giorno successivo. La componente inattesa anticipa positivamente il rendimento giornaliero, quella legata all’arbitraggio ha segno opposto. Il giorno seguente non è il mese. H6 richiede quote, rettifiche, disponibilità e dati di mercato per isolare le componenti.
