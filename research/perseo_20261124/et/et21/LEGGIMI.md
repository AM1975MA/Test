# Perseo · ET21 · Fase, residuo e riaddestramento

Il PDF espone i risultati in sei pagine. La versione HTML funziona anche offline e aggiunge una tabella interattiva per orizzonte, stimatore, gruppo di ETF e campione. Le tabelle complete in risultati usano punto decimale e frazioni, salvo le colonne esplicitamente in gradi. Un millesimo di Brier corrisponde a 0,001 di errore quadratico sulla probabilità. Un punto percentuale di accuratezza corrisponde a 0,01. Il campione dei modelli, il pannello fuori rosa e i piani della coppia sono distinti.

**Decisione.** Mantenere invariati Q2, Q3, UNICA ed E14. Nessuna promozione o automazione. Il segnale storico D della coppia ET20 rimane da seguire senza adattamenti su 24 nuovi piani per mercato. Le misure di stabilità descrivono il movimento angolare, senza un progresso comune per la previsione del rendimento.

## Origine, limiti e sequenza

Ricerca privata al 14 dicembre 2026. Dati di ET18 e ET20 derivati da F29, Q e D2. Le aperture e le chiusure sono rettificate. La composizione, i delisting, la disponibilità e le revisioni alla data storica non sono certificati. USA in USD, EU e TR in EUR. I dati terminano all'apertura del 2 novembre 2026. Le ultime quattro rose europee usano il recupero di archivio già presente in T00. Il campione comune termina a settembre 2026. Nei risultati dei modelli non ci sono commissioni, imposte, ribilanciamenti effettivi o difese del conto. Non interpretare delta_top2 come incremento di CAGR.

La scheda Protocollo.md e Criteri.md precedono le stime. Estensione.md, Estensione_D.md ed Estensione_E.md sono diagnostiche posteriori, da leggere come tali. I file BLOCCO documentano le impronte locali nell'ordine delle analisi. Sono controlli d'integrità privi di certificazione temporale. Le dipendenze condivise con ET18 ed ET20 conservano anche funzioni storiche non invocate. Avviare replica.sh per il solo esperimento ET21.

## Replica locale

Decomprimere in una nuova directory. Dalla sottocartella et21, su Linux x86-64, Python 3.12 e g++ con C++17 e OpenMP, eseguire i comandi seguenti. La replica sovrascrive i risultati nella copia. Prima di iniziare verificare l'impronta dei file.

~~~sh
sha256sum --quiet -c SHA256SUMS
python3 -m pip install -r requirements.txt
sh replica.sh
~~~

Con le dipendenze disponibili il calcolo è locale. Sono stati usati i caratteri Inter e come alternativa è previsto DejaVu Sans. Alterare versioni, ordinamenti e generatori casuali può modificare decimali e stime. Il modulo cubo.so si compila dai sorgenti. Il file archivio.py documenta la derivazione del pannello da ET20, già inclusa negli input. Per i dieci e i titolari, i dati di ET18 sono integrati con i massimi e minimi di ET20 solo per il registro. La replica usa le 39 variabili originarie già archiviate, i prezzi e i volumi di D2 e i vincoli temporali T00.

Confronto di replica su una seconda estrazione di codice e input. I 41 file di risultati coincidono byte per byte. I modelli replicano Q2 di ET18 su 7.520 righe e il livello base di Q3 su 1.750 a cinque sedute entro 1e−12. Sono state ricalcolate le 30 differenze primarie anche aggregando ogni riga separatamente. La verifica numerica è distinta dalla validazione su dati nuovi.

## Come leggere le misure

- Q2 riprende i 39 segnali di ET18, codifica di lacune, posizione e titolarità. Comprende già mov_residuo21, somma sui 21 giorni sincronizzati dei rendimenti log meno beta a 63 giorni per il rendimento del benchmark. Q3 ha sette variabili di movimento e volume, inclusa mov_residuo21. L'estensione a M segue i piani T00 successivi. La seconda griglia inframensile di Q3 non viene usata.
- Per il residuo ET20, r è il vettore dei 21 rendimenti log. Sottrarre dalla base unitaria dell'ultimo rendimento i pesi esponenziali di emivita 7 normalizzati a somma uno. Dividere per la norma euclidea per ottenere z. Il valore e è il prodotto scalare z per r. Calcolare e per il suo modulo e togliere la proiezione sui segni, pari alla media sulle combinazioni equiprobabili di ε della quantità somma(ε) per f(somma(ε z r)), con f(x) = x per il suo modulo. Il calcolo è esatto a precisione numerica. È una trasformazione del prezzo e non dimostra l'esistenza di una causa esterna. Sono sufficienti almeno 17 valori disponibili inclusa l'ultima seduta. Sulle lacune si ricalcolano i pesi.
- La fase relativa è l'argomento del fasore unitario del residuo per il coniugato del fasore unitario del moto. Periodo di 21 e supporto di 63 osservazioni con almeno 48 valide. Lo spostamento tra due estremi è l'argomento del prodotto del secondo per il coniugato del primo. Il segno di D deriva dalla parte reale della differenza fra il fasore finale e la media degli otto scenari degli ultimi tre scarti. D positivo prevede prosecuzione del verso precedente. D è sensibile al riferimento angolare. Per lo spostamento una rotazione fissa si cancella.
- La stabilità è il modulo della media complessa di sette incrementi unitari di tre sedute, pesati con la media geometrica della qualità dei due estremi. Servono almeno cinque incrementi validi compreso l'ultimo. La persistenza confronta il modulo della somma degli angoli ponderati e la somma dei moduli ponderati. La coerenza di coppia usa il modulo della media dei fasori relativi fra titolari. L'energia usa il prodotto delle ampiezze dei due canali normalizzate tramite la volatilità e la varianza a 63. Il margine è il minimo angolo che annulla uno dei segni di D.
- R1 aggiunge l'ultimo R diviso per la varianza a 63 sedute. R aggiunge anche le medie a 3 e 10, il rapporto tra somma e somma assoluta e il livello medio assoluto. Foto include R, le componenti di fase e l'ultimo spostamento. Tutto aggiunge il movimento su 21 sedute, la regolarità, la persistenza e il filtro. L'elenco dei campi è in movimento.py e stima.py. La proposta R1 include un indicatore di lacuna. Scala e Diretto usano una sola colonna senza indicatore. SolaFase impiega la fase calcolata con il residuo senza i cinque valori diretti. La variabile Errore usa lo scarto dalla media esponenziale, prima della proiezione.
- La famiglia principale usa il massimo scarto centrato in valore assoluto diviso per la deviazione delle repliche, per 30 confronti. In bande.csv selezionare alberi, ORIG, ordinato e blocco 6. Le inferenze sulle altre tabelle sono esplorative. I semi controllano il caso dell'algoritmo sugli stessi dati. Le permutazioni non sono mesi indipendenti.
- Il pannello esteso esclude le dieci linee ORIG quando esiste una rosa nello stesso mese, anche se la data esatta del piano è successiva alla prima apertura. È un controllo storico di trasferibilità, non un universo investibile definito prima dell'apertura. Le righe di partenza di ET20 hanno 86 barre valide e richiedono qui anche 110 rendimenti consecutivi e l'osservazione precedente. Gli estremi del rendimento richiedono prezzi e volumi positivi. Le medie principali sono prima calcolate per mese, poi sui mesi. In trasferimento.csv il campione dieci con periodo Tutte indica i 43 mesi comuni. In rumore.csv la media diretta per osservazione può differire dalla media ponderata per mese di filtro.csv. La correlazione di rango usa zero in caso di previsione costante.

## Guida ai risultati

| File principali | Contenuto |
|---|---|
| variabili, fasori, segnali, esiti, stime | Variabili di vigilia, fasi, base Q, obiettivi e ultime date di stima. Diagnosi_futura non è letta dallo stimatore. |
| previsioni_alberi, previsioni_logistica, previsioni_ridge | Probabilità per titolo e orizzonte, importi con prefisso r_ negli alberi, differenze di rendimento per Ridge. |
| metriche, mensile, annuale, bande, cambi, regressione | Accuratezza, AUC, richiamo delle due classi, precisione dei rialzi e dei ribassi, Brier, RMSE e Spearman. Cambi di coppia sulla combinazione 75% ORIG e 25% rango del modello. |
| semi, casualita, semi_extra, scala, condizionale | Semi di controllo, permutazioni, valore diretto di R e uso dei modelli nella metà stabile. In casualita il seme 0 è la media delle probabilità dei dodici semi, distinta dalla media dei risultati. |
| filtro, rumore, stabilita, trasferimento, copertura, pannello | Rotazione ed errori angolari, controlli per qualità e moto iniziale. In trasferimento, hit indica D, fhit il filtro fisso, ahit l'adattivo, still la fase ferma, copy la ripetizione dell'ultimo passo e atten il passo medio attenuato. I suffissi 0 e 1 distinguono confronto semplice e confronto entro classi. |
| piani, casi, coppia, coerenza, confronti_coppia | Registro storico della coppia, 48 segnali originari, esiti con i filtri. I campioni dei filtri cambiano. |
| parita, parita20, ricalcolo, registro_verificato, verifica_stima | Riscontri di riproducibilità e prova di causalità sulla vigilia e su dieci stime di gennaio. |

## Registro locale per i piani futuri

Con cubo.so compilato dalla procedura, eseguire su un nome di destinazione nuovo.

~~~sh
python3 -B codice/registro21.py esempio/barre.csv 2024-03-04 prova.json
~~~

Usare per ciascun mercato esattamente due ETF già selezionati e 105 date di borsa allineate, incluse eventuali righe con dati mancanti, fino alla chiusura precedente. L'esempio incluso è storico. Il codice non possiede un calendario aggiornato e rifiuta barre coincidenti o successive al piano. Il campo common_ET20.D conserva la regola originaria e le astensioni, gli altri campi sono diagnostici. Sono stati controllati i 246 piani precedenti e l'ulteriore data europea del 2 novembre senza esito. Conservare separatamente i dati ricevuti e il risultato del piano successivo. Non sono attivi collegamenti con broker o programmi di esecuzione automatica.
