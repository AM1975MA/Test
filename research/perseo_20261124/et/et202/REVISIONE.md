# ET202A · Revisione indipendente

## Liste settimanali

Ho ricostruito la prima apertura di ciascuna settimana dal calendario locale e usato le 64 sedute precedenti, chiudendo la finestra alla vigilia. Le chiusure rettificate sono filtrate con l'indicatore di minimo osservato del progetto. Il controllo usa differenze dei logaritmi, deviazione campionaria e un contatore delle letture consecutive deboli. Non richiama il generatore delle liste.

Dopo 52 letture iniziali nel 2023 per area, coincidono tutte le [148 letture effettive per area](out/audit_maschere.csv), per 308.284 combinazioni di ticker e settimana. Verificati anche ingressi, uscite, rientri, sospensioni e permessi applicati giorno per giorno. Le due letture sospese su TR mantengono lo stato precedente e bloccano gli acquisti Q e D. I totali Q e D del CSV sommano le autorizzazioni settimanali, contando zero durante le sospensioni.

## Acquisti e saldi

I [6.552 percorsi L e P](out/audit.csv) contengono 1.245.831 eseguiti. Per A coincidono con ET201 patrimonio, distribuzioni, azioni, conteggi e tutti i 500.770 eseguiti. Ho ricostruito prezzi di apertura, stop, costi, capienza, quote, cassa, distribuzioni e patrimonio con errore massimo inferiore a un milionesimo di euro. Ogni acquisto appartiene al paniere, alla coppia prevista dal piano originario e alla lista valida alla data di esecuzione, anche con ritardo.

Il [controllo dei tagli](out/audit_tagli.csv) combina i permessi con il limite di volume delle 20 sedute precedenti. In L, D blocca 63.252 richieste, di cui 62.434 con capienza positiva. In P sono 63.931, di cui 62.485 con capienza. I conteggi comprendono richieste ripetute e percorsi in comune. In entrambi i conti, dopo 9.686 delle 11.114 esclusioni di un ETF detenuto con D, la posizione è ancora aperta alla fine della seduta. Restano possibili le vendite, comprese 10.682 fuori lista D su L e 10.323 su P.

Per i [conti frazionari D2](out/audit_D2.csv) ho verificato la replica delle metriche A di ET201, il CAGR, il calo e l’ammissibilità di ogni acquisto su TR, EU e USA. Il campione per la quadratura dei saldi comprende il catalogo e il primo paniere di ciascun blocco, 432 percorsi e 194.903 eseguiti. Errore massimo inferiore a un milionesimo nelle unità del conto. Nessuno dei 18 confronti D2 supera i criteri congiunti.

## Confronti storici

Nessuna delle dodici combinazioni principali supera i criteri congiunti. Per UO, Q porta il CAGR del catalogo a +0,80 punti rispetto ad A su L e +1,34 su P, con 62 e 67 panieri in miglioramento. Al netto dei tre mesi più favorevoli il saldo relativo diventa −1,21% e −0,06%. Con D il calo massimo si riduce, ma il CAGR diminuisce per tutti e tre i modelli in entrambi i conti, anche sotto stress.

Le [soglie](out/audit_soglie.csv) sono applicate a Q e D separatamente contro A sullo stesso conto e modello, con rendimenti in frazioni. Il controllo ricalcola il CAGR e il calo massimo dai patrimoni giornalieri. Il campo `senza3` moltiplica i 34 rapporti mensili fra fattori di crescita della variante e del riferimento, neutralizzando fino a tre rapporti favorevoli più alti, e sottrae uno. L'omissione misura la concentrazione del vantaggio e conserva le decisioni già simulate. La colonna `passaEconomico` richiede tutte le soglie del [piano](PIANO.md) sul catalogo e almeno 46 panieri in miglioramento su 90.

## Replica e limiti

Da lab, con i file di ET201 e i nuovi registri disponibili, eseguire `python et202/revisore.py`. Il [codice](revisore.py) consente anche `--liste` e `--conti` separati. La revisione usa le stesse serie storiche e i piani congelati del progetto. Verifica la successione temporale rispetto a quei dati, senza ricostruire il catalogo realmente disponibile a ogni data, le revisioni dei prezzi, l'apprendimento, i segnali originali, ogni ordine omesso o le bande simultanee. Gli eseguiti sono simulati. Non si verifica così la reale eseguibilità su Trade Republic.
