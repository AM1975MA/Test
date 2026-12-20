# ET178 A–E · 20 dicembre 2026 · Imparare il beneficio netto della difesa

Chat ETF dopo ET177. Proposta accettata dall’utente e richiesta di mantenere la wiki aggiornata con tutti i risultati della chat. Base 77d33ba5401537eafac4fa6ed9bfad41290327e2. AD05 studiava il recupero sul conto ombra di E14. Q2 riduceva il rischio per cinque sedute con previsioni sui primi dieci ETF. ET176 stimava lo scarto fra i fondi o reagiva al loro calo simultaneo. ET177 distingueva perdita persistente, semplice e doppia, ma il modello non anticipava il taglio congiunto nei 12 episodi. Ora si stima quanto cambia il patrimonio già protetto di UNICA con una decisione alternativa. Storico di sviluppo già letto. E14 resta candidata, V01 e phase1 sospese. Nessun ordine reale.

## A · Cinque scelte sulla stessa origine

Ricostruire tutte le origini di ET177 dal 2020, all’inizio di ogni piano F7 nativo e ogni cinque sedute locali fino al rinnovo. Tre conti separati e regole identiche. Il confronto del periodo gennaio 2024–ottobre 2026 comprende 479 origini. Per ogni origine partire dal medesimo stato di UNICA D2 base prima dell’apertura, anche se mancano regressori. Simulare indipendentemente cinque scelte fino al successivo piano nativo, con stop, protezioni, cassa, commissioni e rientri del motore.

- 0. Mantenere UNICA, beneficio zero.
- 1 o 2. Dimezzare la quota del primo o del secondo ETF nel piano, lasciando intatta la quota dell’altro e portando la differenza in liquidità. Come ET177 S, il motore applica le difese sulla proposta aggiornata.
- 3. Dimezzare l’esposizione residua di entrambi dopo le difese, come ET177 H.
- 4. Portare a zero l’esposizione residua, senza leva né liquidità remunerata.

Al rinnovo successivo ripristinare UNICA. Bersaglio di ciascuna azione = log del rapporto fra patrimonio alternativo e patrimonio UNICA alla prima apertura successiva a quella del rinnovo. Include le esecuzioni del rinnovo e una seduta di gestione successiva. Conservare anche il dato all’apertura del rinnovo prima dei nuovi ordini. Se non c’è un rinnovo più un’apertura entro il 2 novembre 2026, solo misura troncata fino a fine conto. Escludere tali casi dal fit e dalla valutazione locale, mantenere tutte le decisioni nel conto. Nessuna deduzione di costi teorici dal bersaglio. Verificare che ogni ramo di controllo replichi UNICA e confrontare con il ricalcolo integrale almeno una volta per azione e paniere, oltre ai tagli confrontabili di ET177.

## B · Stima del beneficio

Stima trimestrale espansiva per paniere da gennaio 2024. Piani dal 2020. Solo etichette con data finale strettamente precedente all’inizio del trimestre. Nessun input relativo alla data del rinnovo futuro, alle esecuzioni del giorno o allo stato di un’alternativa. L’esito del trimestre in corso può diventare esempio soltanto dopo maturazione. Stesso peso per mese di origine e per finestra all’interno del mese. Scambio dei due ETF e delle etichette 1 e 2 a metà peso. Regressione ridge multirisposta dei quattro vantaggi log, intercetta libera, penalità 0,25 per la somma dei quadrati per risposta sull’errore quadratico medio. Standardizzazione e medie su storico di formazione. Nessuna ricerca di coefficienti di penalità.

Regressori ET177 a 21 chiusure, correlazione, co-debolezza, età e pesi iniziali CERTEZZA. Aggiungere peso per trend a 5 e 20 giorni, stato del riferimento UNICA all’ultima data nota (quota investita dopo le operazioni, stop degli ultimi cinque giorni, rendimento a cinque sedute e distanza dal massimo delle ultime venti aperture). All’avvio usare solo la storia disponibile e la cassa iniziale. Dati mancanti ET177 implicano mantenimento. Verificare l’invarianza al troncamento e alla sostituzione del futuro sugli input delle previsioni, separando il controllo del motore da quello della stima.

## C · Decisioni congelate prima della misura

Regola primaria V. Scegliere il massimo strettamente positivo fra i quattro benefici stimati e 0. A parità entro 1e−12 preferire 0, poi l’ordine 1, 2, 3, 4. Valutare ogni origine senza imporre un calo precedente. Per il conto applicare la prima azione diversa da zero di ciascun piano e mantenerla fino al rinnovo, senza ulteriori segnali sullo stesso piano. Il nuovo piano può disporre un’altra azione. Non eliminare decisioni che non incidono sulle quantità. Confronti diagnostici nello stesso calendario e con lo stesso criterio di scelta.

- N. V senza possibilità di uscire interamente.
- S. Solo mantenimento o riduzione di un ETF.
- H e X. Solo mantenimento o rispettivamente dimezzamento congiunto o uscita intera.
- C. Accettare la scelta di V soltanto se il suo beneficio stimato resta positivo in entrambe le metà cronologiche dei mesi maturi. Riaddestrare separatamente la stessa ridge, dando il mese dispari alla seconda metà. Nessun ripiego sulla seconda azione.
- T. Confronto indiretto con le previsioni dei rendimenti ET177. Per uno slot beneficio approssimato da metà peso per l’opposto del rendimento meno il costo proporzionale di due lati a 15 pb e due ticket sul capitale ridotto come in ET177. Per 3 sommare i due benefici, per 4 usare i pesi pieni, ancora due ticket per ETF. Massimo di questi quattro valori e zero. Nessuna penalità ripetuta nel conto.

Controlli nativi UNICA, F7 e J di ET177. Bloccare stime e azioni prima di aggregare esiti e conti. Misurare localmente errore quadratico medio sulle quattro alternative contro zero, medie storiche e T. Misurare il beneficio dell’azione prevista e la distanza dal massimo conoscibile solo a posteriori, contro mantenimento e T. Separare tutte le opportunità dalle prime scelte effettivamente ammesse per piano. Separare il sottoinsieme dei 98 allarmi simultanei ET176, senza adattare le regole.

## D · Confronto dei conti

Motore Q D2 dal 2020, finestra economica 2 gennaio 2024–2 novembre 2026, 34 mesi, CAGR netto di attriti prima delle imposte su 365,2425 giorni e massimo calo alle aperture. Base 15 pb per lato e 1 per ordine, stress costo 30 pb, ritardo una seduta, congiunto entrambi più 10 pb sugli stop. Scelte e durata fissate nel tempo dei segnali. Conti completamente ricalcolati, massimo due posizioni. Confronto giornaliero e ordini con i controlli ET177, tolleranze 1e−7 su conto e ordini e 1e−10 su pesi. Verificare esposizione, stop, rientri, rotazione, commissioni, concentrazione per anno e per decisione. Ricalcolare il conto base di V, N e C togliendo una singola azione per volta, senza ripescare segnali saltati. Mostrare anche primi 24 mesi e risultati senza i tre mesi più favorevoli.

## E · Robustezza e decisione

Stessi mesi nei tre panieri, bootstrap circolare sincronizzato, seme 20261212, 12.000 repliche, massimo standardizzato assoluto simultaneo al 95% per famiglia, blocchi 6 con sensibilità 3 e 12. Famiglie previsive distinte per errore medio e vantaggio locale scelto. Ripetere alle sole origini di inizio piano. Famiglia economica V contro UNICA, F7, J e T. Seconda famiglia per le alternative diagnostiche contro UNICA. Scarti log mensili annualizzati. Sotto 24 mesi comuni o in assenza di variazione, solo descrizione. Nessuna indipendenza presunta tra finestre o mercati.

Per sostenere la previsione richiedere riduzione dell’errore rispetto ai tre controlli e vantaggio locale su 0 e T in tutti i panieri, almeno un limite inferiore simultaneo positivo per famiglia senza danni significativi. Per candidare V occorrono azioni effettive e Δ CAGR ≥+0,50 punti su UNICA in ogni area, nessuna regressione contro F7, J o T in base o contro UNICA negli stress, peggioramento del calo massimo entro un punto, robustezza a ogni omissione e ai tre mesi migliori, almeno un limite inferiore positivo su UNICA e nessun danno significativo. Nessuna scelta a posteriori dei parametri o dei mercati. Nessuna promozione da questo storico.
