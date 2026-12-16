# Perseo · come scegliere due ETF e stimare il rendimento atteso

> **Disegno storico del 12 dicembre 2026.** Da usare per le repliche di quel ciclo. Per la ripresa consultare [stato](../../perseo/STATO.md) e [priorità](../../perseo/LINEA_RICERCA.md).

[Indice della ricerca](../../perseo/README.md) · [Piano originario](../plans/2026-12-12-perseo.md) · 12 dicembre 2026

**Decisione di progetto.** Misurare prima il valore delle alternative che il sistema può davvero comprare. Confrontare poi due modi di scegliere tra quelle alternative. Uno ordina le sostituzioni in funzione della perdita economica di una scelta sbagliata. L’altro stima in unità di rendimento quanto vale ciascun ETF, tenendo separata la componente comune. Lasciare intatti pesi e difese finché non è chiara l’origine del guadagno.

## Che cosa cambia rispetto ai tentativi precedenti

| Strada | Cosa permette di capire | Criterio di priorità |
|---|---|---|
| A. Ampliare i segnali o la rosa | Manca tra i candidati un’esposizione utile | Solo se il limite superiore della rosa è insufficiente o un dato nuovo supera i controlli di disponibilità |
| B. Migliorare la scelta e la stima sui medesimi nomi | Il beneficio viene dall'ordine, dalla scala delle stime o dalla minore attività | Prima scelta dopo la replica. F24 e F36 danno esiti discordanti tra la media e i primi nomi |
| C. Ottimizzare contemporaneamente nomi, pesi, stop e rientri | Può includere interazioni reali ma rende difficile attribuire un effetto a pochi cambi | Rimandare. Isolare i pesi con i quattro conti F34 e usare un solo esperimento alla volta |

La priorità di B è un’ipotesi confutabile. Il rendimento atteso è una media condizionata. La capacità di ordinare due ETF è un altro obiettivo. Un segnale comune può migliorare la prima grandezza lasciando identico l’ordine. Il rischio di coda resta nella verifica di portafoglio.

## Vincoli comuni

- USA in USD, EU e TR in EUR. Conti separati da 10.000, massimo due posizioni, regola comune senza scelta per mercato.
- F7 storico e U109 congelati. UNICA è il confronto primario per gli interventi, ACCORDO resta in osservazione.
- Nessun ordine reale. Costi base 15 pb per lato più 1 per ordine, stress a 30 pb, ritardo di una seduta, combinato con 10 pb ulteriori sugli stop.
- Il passato osservato è sviluppo retrospettivo. Solo previsioni registrate prima dell’esito e dopo il blocco del protocollo possono costituire conferma futura.
- Nessuna promozione automatica. Archiviare risultati negativi, prove interrotte, date senza segnali e dati mancanti.

## Interfacce da congelare

1. **Dati.** Una riga per conto, istante decisionale UTC e identificativo stabile della linea. Conservare famiglia, cluster, valuta, borsa, calendario, origine, versione, ora di pubblicazione e disponibilità. Il ticker è un attributo storico. Usare le regole del rispettivo conto per accessibilità e famiglia. Documentare la composizione storica, incluse uscite e strumenti cancellati. Se manca, marcare la simulazione condizionata all’universo disponibile.
2. **Piano.** Conservare posizioni prima della decisione, piano base proposto, ordine ORIG dei rappresentanti F32, pesi UNICA, ammissibilità, vincoli e motivi di veto. Gli esiti hanno un archivio separato e una data di maturazione. Mai usare prezzo dell’apertura futura, copertura a posteriori o data effettiva di uscita per filtrare un’azione in anticipo.
3. **Previsioni.** Una tabella per strumento e una per azione. Ogni riga indica versione, trimestre di addestramento, ultima etichetta disponibile, previsione, unità e opzione di ripiego. Il ranking emette un ordine e un punteggio. La regressione emette la media prevista in frazione di uno. L’opzione di conservare il piano è sempre disponibile. Conservare anche le alternative scartate.
4. **Conto.** Un registro degli ordini simulati e un NAV per ogni politica e scenario, con orario locale e UTC, quantità, prezzo effettivo, costi, liquidità, esito di esecuzione, vincoli e recuperi. Attribuire gli effetti persistenti al percorso della politica. Valutare fino alla stessa data finale. Una data senza interventi resta nel confronto.
5. **Rapporto.** Previsioni riferite a tutte le famiglie, ai dieci nomi iniziali e ai vincitori scelti. Stime per conto e per mese, confronto con controlli banali e storici, variazione economica con incertezza, quota mancante e motivo di ogni esclusione. Una statistica su un sottoinsieme non cambia la regola del conto.

## Sequenza e confini

| ID | Input e uscita verificabile | Se fallisce |
|---|---|---|
| P00 | Ripristino F29–F36, hash, 48 curve di controllo nel protocollo storico, tabella prima divergenza | Richiedere la dipendenza precisa o correggere la replica. Restano possibili le sole analisi sui risultati già salvati |
| P01 | Riconciliazione calendario, dati disponibili alla data, composizione e prezzi. Produrre coppie di controlli storici e corretti | Se non cambia nulla, registrare l’uguaglianza. Una differenza non spiegata impedisce la valutazione causale |
| P02 | Misurare quanto è recuperabile con una sola sostituzione a pesi invariati, quanto si perde nella rosa e quanto nella scelta | Se manca spazio nella rosa in un conto, analizzare la copertura prima di accrescere la complessità |
| R01 e E01 | [Ranking](../../perseo/RANKING.md) e [rendimento atteso](../../perseo/RENDIMENTI.md) in parallelo su identiche date, strumenti e azioni. Generare anche i risultati in ombra dei modelli deboli | Fermare le pretese di miglioramento dell’obiettivo fallito. Non ritoccare finestre o soglie |
| C01 | [Conti, inferenza e decisione](../../perseo/PROTOCOLLO.md) con una sola candidatura per metodo e i controlli economici congelati | Se nessuna passa, conservare i riferimenti e registrare il fattore limitante |
| V01 | Registro prospettico e successivo riesame indipendente | Nessun verdetto con prove insufficienti, retrodatate o con soglie scelte dopo i risultati |

### P02 · cosa diagnostica il limite superiore

Per ogni prima decisione attiva mensile F7, usare come base i due titolari con pesi UNICA. Simulare **per una sola finestra** il piano invariato e ciascuna sostituzione ammissibile, dallo stesso saldo ed esposizione, mantenendo l’altra gamba. Applicare esecuzioni e stop nativi. Valutare il patrimonio subito prima dell’esecuzione della successiva decisione F7, vendite terminali solo se previste dal motore. Misurare il log del rapporto di patrimonio rispetto al piano invariato. Un’azione respinta dal motore conserva il suo esito effettivo. Non imputare a zero un prezzo ignoto.

Costruire tre insiemi annidati con mantenimento e gli stessi vincoli, partendo da tutte le famiglie disponibili, restringendo ai primi 20 e ai primi 10 ORIG. Calcolare su date complete i massimi ex post A, B, C e il valore D della decisione del modello nella rosa di dieci. Le perdite di copertura A−B e B−C e la perdita di scelta C−D devono essere non negative e sommare ad A−D. Includere il mantenimento con valore zero anche quando non esistono alternative. Riportare mediana, media, quota di zeri e concentrazione. Con eventi incompleti riportare a parte massimi osservati e quota esclusa.

Per P02 usare la finestra principale dalla prima apertura del 2022 al 2 novembre 2026, con stato ereditato. Contare un mese per conto fino all’ultima finestra mensile integralmente maturata, escludendo solo il tratto terminale abbreviato. Senza opportunità strutturale, il piano è l’unica azione e A = B = C = D = 0. Un difetto di dati non è un’assenza strutturale. Per distinguere i due casi documentare il motivo del blocco. La prima analisi produce A, B, C e il valore D del piano, cioè zero. Ricalcolare D per ciascun modello solo dopo R01 ed E01. Usare il massimo sulle proposte dopo aver applicato a ciascuna singolarmente il veto di riserva, senza ripescaggi.

Se la media di C su tutte le finestre complete moltiplicata per 12 è sotto 0,005 in un conto, fermare il percorso unitario sulla rosa di dieci e analizzare la copertura in quel conto. Soglia proposta di fattibilità logaritmica, distinta dalla soglia di CAGR. Con finestre non ricostruite o perimetro parziale, l’esito di fattibilità resta indeterminato. In tal caso consentire i confronti predittivi esplorativi R01 ed E01, ma sospendere la candidatura a C01 fino alla ricostruzione delle finestre mancanti. Questo limite vale solo per i singoli intervalli condizionati allo stato base. Non annualizzarlo come CAGR realizzabile o come limite matematico al conto dinamico. Mai passare il vincitore ex post al modello.

## Percorso successivo condizionato ai risultati

Se A−B domina, controllare le famiglie mancanti per borsa, storico e negoziabilità. Se B−C domina, proporre separatamente una rosa più ampia, ripetendo P02. Se prevale C−D, concentrarsi sull’errore di confronto dei primi nomi. Se è l’errore del livello comune a dominare, testare unicamente il livello nella regressione. Se un vantaggio lordo scompare dopo i costi, isolare costi e ritardo a segnali fissi. Se una variante supera queste prove, verificare pesi e rischio in una nuova scheda, usando sia i vecchi sia i nuovi nomi con entrambi i pesi. I rientri devono seguire lo stesso obiettivo temporale della previsione.

[Registro pronto all’uso](../../perseo/REGISTRO.md) · [Stato, fonti e limiti](../../perseo/STATO.md) · [Agenti e revisione](../../perseo/AGENTI.md)
