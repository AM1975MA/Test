# Verifica dei conti F22

L’audit usa i calendari e il riferimento H di F06, le barre di F08, le distanze da W31, il piano Z di F13 e i registri simulati. La contabilità deriva dai controlli di F17–F21. Le quantità della rotazione vengono calcolate separatamente in [rotazioni.py](rotazioni.py) a partire dall’inventario e dal piano. L’audit non importa il simulatore o gli stimatori.

Dalla radice della [replica](../REPLICA.md) con le asserzioni attive eseguire

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B f22/audit/collaudo.py
python3 -B f22/audit/verifica.py orig sim8 sim13r sim17r sim22 f22/audit TR USA EU
python3 -B f22/audit/origini.py
python3 -B f22/audit/verifica.py orig sim8 sim13r sim17r sim22d f22/audit/distanza TR USA EU
```

Per ripetere soltanto il controllo su Z e g usare `solo-controlli` al posto di `sim22` nella seconda riga Python e scegliere un’altra cartella di uscita. La verifica principale richiede gli archivi privati dei saldi, degli ordini, delle azioni e dei limiti oltre ai CSV degli esiti. Il controllo sulle origini richiede anche gli archivi di stima e dei rami. Nella verifica dell’[appendice D](../DISTANZA.md), la chiave P dei soli file in [distanza](distanza/) descrive il conto D e i controlli Z e g sono ripetuti. Le [misure dell’appendice](distanza/misure.csv) e i suoi [totali](distanza/totali.csv) restano separati.

## [Contabilità ed esecuzioni](totali.csv)

Ogni regola comprende 31 composizioni per quattro scenari e quattro ripartenze del solo catalogo nel 2024. Le copie di Z e g devono riprodurre esattamente ogni saldo e ogni eseguito degli archivi originari. Le 768 repliche dei due riferimenti sono conteggiate una volta sola nella prova principale.

- Si ricostruiscono gli intervalli di possesso, la cassa precedente all’asta, gli stacchi e il valore delle quote in apertura. Per ciascun saldo si richiede uno scarto assoluto inferiore a 0,0000001 unità monetarie locali. Gli esiti vengono riconciliati per periodo.
- Per ogni ordine si verificano quote intere, commissione unica per eseguito, limiti di partecipazione, prezzo massimo di acquisto, ritardo e cassa disponibile senza riciclare il ricavato della stessa asta. Sono inclusi i parziali, le uscite residue e le conferme dei rientri.
- Lo stop giornaliero usa il prezzo di apertura per la nuova entrata, altrimenti il prezzo di vigilia. Su una posizione rimasta aperta dopo l’innesco si controllano la capienza consumata, il primo giorno utilizzabile per l’uscita, il numero di quote e lo slittamento. Gli avvisi della regola J sono riscontrati sugli aumenti di posizione.
- Su ogni proposta registrata si ricostruiscono le quote possedute, la cassa, il capitale di vigilia, il prezzo di prima entrata e le due componenti principali escluse quelle sull’indice. Si verifica la riduzione massima ammessa sul piano libero da blocchi. Si controllano gli obiettivi e l’intervento sulle quantità attive per ciascun giorno di modulazione. Una frazione zero lascia ferme le quote attive, salvo stop. Una frazione del 50% arrotonda il passo verso zero e gli interventi successivi rispettano sia il limite iniziale sia la variazione desiderata nella seduta. Una frazione del 100% lascia in vigore il piano ordinario. La verifica riguarda l’esatto numero di quote cedute con i limiti di volume e il tetto di acquisto, tenendo conto dei possibili acquisti parziali per cassa, prezzo o filtro. Il benchmark rimane autonomo.
- Le colonne ferme, meta e intere sono decisioni registrate. La colonna vincoli conta le singole componenti soggette alla modulazione e vincoli_giorni le sedute interessate. Si richiedono giorni consecutivi con durata massima cinque, a partire dalla prima asta. La modulazione si interrompe dopo un allarme. La colonna ridotte_volumi conta le richieste di vendita già modulate che non vengono eseguite interamente per capienza o disponibilità.
- Per ciascuna coppia fra g e le varianti si riscontrano gli eseguiti fino alla vigilia della prima differenza fra decisioni di modulazione e i saldi fino all’apertura di quel giorno. In assenza di differenze il controllo copre l’intero conto. Su 128 conti il numero di confronti è 128 × 36 per area nella prova principale, 128 nell’appendice. I saldi confrontati in più coppie ricorrono più volte in saldi_comuni.

## [Origini dei cambi](origini.csv)

Nella prova principale, per g si ricontrollano le coppie della stima iniziale sulle due esecuzioni base, imponendo una frazione intera per tutte le proposte. Per le varianti si riscontra di nuovo la plusvalenza rispetto al primo ingresso e la costanza del peso attivo durante l’intervento. Sul catalogo di P i tre percorsi simulati per occasione sono confrontabili con il conto effettivo attraverso il ramo scelto. Si confrontano i saldi fino alla nuova modulazione o fino al decimo saldo successivo se precedente. Altre proposte al 100% non modificano l’esecuzione di g. Per i casi con dieci sedute complete fino alla modulazione successiva si confronta anche la spesa complessiva sullo stesso intervallo. La [revisione delle stime](../revisione/) controlla separatamente le decisioni e i percorsi interni.

## [Misure](misure.csv)

Ogni riga riguarda un catalogo, un’esecuzione e una regola. Gli ordinari brevi sono i mesi locali sotto il 10% del riferimento H da gennaio 2022 a novembre 2023. Gli ordinari lunghi iniziano nel gennaio 2020 e terminano anch’essi a novembre 2023. I forti comprendono tutti i mesi di H con rendimento almeno al 10% negli 82. Si verifica sia il risultato composto sulle date forti sia quante volte il conto osservato mantiene la soglia del 10%. Le commissioni normalizzate sono la somma delle spese dei singoli mesi divise ciascuna per il patrimonio di inizio mese.

La misura stallo82 comprende tutte le sedute dal primo saldo di gennaio 2020 escluso fino al saldo del 2 novembre 2026 incluso, contando quelle con distanza di almeno 63 sedute dal massimo. La misura stallo36 parte dal saldo iniziale di gennaio 2022 escluso fino a quello di gennaio 2025 incluso, conservando il massimo storico. La variante stallo36_locale riparte nel 2022. I massimi includono i pareggi. Le colonne DD36_storico e DD36 misurano il massimo calo della stessa finestra rispettivamente con il picco storico e con il picco ricalcolato da gennaio 2022.

Le colonne sei e nove contano gli obiettivi del [piano](../PIANO.md) soddisfatti rispetto a Z. Le colonne sei30 e nove30 contano quante delle 30 metà della singola area li superano tutti. Criteri e tutti30 con suffisso Z o g si riferiscono invece ai dieci criteri storici di F20, nel catalogo e nei panieri.

## [Collaudo](collaudo.csv) e limiti

Per ciascuna area 40 perturbazioni artificiali introdotte in memoria alterano saldi, ordini, piani, confronti di prefissi o quantità modulate. Si verificano anche le commissioni dei mesi sui due intervalli e la durata dello stallo con contatore sequenziale.

Il controllo di quantità usa il tetto del piano ridotto in caso di allarme sistemico acuto. Non ricostruisce tutte le richieste senza eseguito, le giornate successive di difesa, ogni eventuale blocco dell’indice passivo o tutte le circostanze in cui una proposta avrebbe potuto essere ammessa. L’analisi resta condizionata ai prezzi simulati e alle proposte registrate. Non certifica la disponibilità storica sul broker, l’eseguibilità reale o l’indipendenza statistica del campione.
