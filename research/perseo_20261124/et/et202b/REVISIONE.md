# ET202B · Revisione indipendente

## Evidenza temporale

Ho ricostruito la graduatoria mensile dai candidati ORIG, usando l’archivio locale per le date europee coperte. Per ogni ETF ho ricalcolato il prodotto dei percentili centrati con esito a 20 sedute e applicato il decadimento mensile. A ogni apertura settimanale ho incluso soltanto gli esiti chiusi prima della lettura. Ho ricostruito anche il controllo di qualità, eliminando le giornate di copertura anomala e verificando i 64 riferimenti effettivi. Le tre aree presentano [148 letture ciascuna](out/audit_maschere.csv). Coincidono tutti i 308.284 punteggi per ticker e settimana entro 2 × 10⁻¹⁴, i conteggi, le decisioni e i permessi giornalieri. In TR 36 finestre valide oltrepassano almeno una seduta scartata. Due sospensioni conservano la lista e impediscono gli acquisti. R replica i permessi D di ET202A.

I [piani simulati](out/audit_piani.csv) rispettano la lista alla data di selezione e contengono coppie di famiglie distinte. I titolari possono essere cambiati soltanto al nuovo piano. Nessun piano dal 2024 rimane privo di coppia. Rispetto ad A cambiano 25 coppie su 43 nel catalogo TR con R e 18 con B, contando una sola volta gli scambi di titolari e ignorando le inversioni del loro ordine. I risultati valgono sia per UNICA e UO sia per X.

## Prezzi nominali e disponibilità

L’archivio intermedio di ET201 limitava la copertura ai codici già considerati nelle sue strategie. La prima verifica ha identificato 45 nuovi codici unici esclusi da quell'archivio, di cui 28 usati da R e 24 da B. Due riguardano il catalogo B completo. È stata annullata la prima elaborazione dei conti L e P, ricostruita la copertura da OLC108 e ripetuta la simulazione. La verifica impone la presenza di ogni titolare dal 2024 e la corrispondenza delle sue serie con il file originario.

Le [prime dieci posizioni TR](out/audit_primi10.csv) sono verificate anche sui prezzi nominali OLC108, con aperture osservate all’origine e a 20 sedute, volumi positivi, dividendi lordi separati ed esclusione delle finestre con frazionamenti. Nessuna sostituzione per esiti mancanti. Nei 24 mesi con tutte le aperture disponibili, lo scarto B meno A è +1,647 punti medi, contro +1,650 sulle serie rettificate. Il risultato per R è −0,383 punti contro −0,379. Questo riscontro riguarda un paniere teorico a pesi uguali prima degli attriti.

## Eseguiti simulati e conti

Ho verificato i [6.552 percorsi L e P](out/audit.csv), per 1.434.719 eseguiti. Per A coincidono con ET201 patrimonio, distribuzioni, azioni, conteggi e tutti i 500.770 eseguiti. Ho ricostruito prezzi di apertura, stop, costi, capienza, quote, cassa, distribuzioni e patrimonio con errore massimo inferiore a un milionesimo di euro. Ogni acquisto appartiene al paniere, alla coppia prevista dal piano e alla lista valida alla data di esecuzione, anche con una seduta di ritardo.

Il [controllo dei tagli](out/audit_tagli.csv) combina i permessi con il limite di volume delle 20 sedute precedenti. B ferma 9.767 richieste con capienza positiva su L e 10.202 su P. I conteggi comprendono richieste ripetute e percorsi in comune. In entrambi i conti dopo 6.706 delle 9.036 perdite di permesso per un ETF già detenuto con B la posizione è ancora aperta alla fine della seduta. Restano possibili le vendite, comprese 8.042 fuori lista B su L e 7.726 su P.

Nei [conti frazionari D2](out/audit_D2.csv) ho verificato la replica delle metriche A di ET201, il CAGR, il calo e l’ammissibilità di ogni acquisto su TR, EU e USA. Il campione per la quadratura dei saldi comprende il catalogo e il primo paniere di ciascun blocco, 432 percorsi e 202.688 eseguiti. L’errore massimo è inferiore a un milionesimo nelle unità del conto.

## Esito e limiti

Sono riconciliati 90 riepiloghi di CAGR, calo, Sharpe e Sortino nello scenario base e le [30 verifiche economiche](out/audit_soglie.csv). Nessuna soddisfa tutti i criteri del [piano](PIANO.md). Con X, B supera A su 63 panieri TR in L e 77 in P. Sul catalogo in L perde 2,32 punti di CAGR. In P guadagna 5,10 punti, ma il calo massimo peggiora fino a 2,40 punti nel confronto fra scenari. Neutralizzando i tre migliori rapporti mensili tra fattori di crescita il saldo relativo diventa −29,49% in L e −14,51% in P. Questo controllo conserva le decisioni già simulate. Non sostituisce una replica su date nuove.

Da lab, dopo le analisi, eseguire `python et202b/revisore.py`. Il [codice](revisore.py) consente anche `--liste` e `--conti` separati. La revisione usa le stesse serie storiche e le graduatorie congelate del progetto. Verifica la successione temporale rispetto a quei dati, senza ricostruire il catalogo realmente disponibile a ogni data, le revisioni dei prezzi, l’apprendimento, l’intera logica di priorità, ogni ordine omesso, le riscalature diagnostiche o le bande simultanee. Sul catalogo base si osservano sei casi di volume aggregato per titolo e seduta superiore al volume della giornata in L e tre in P, sommando modelli e varianti. L’eseguibilità reale su Trade Republic rimane aperta.
