# ETF-UNI-01 · Una strategia per TR, USA ed EU

**Decisione dell’utente del 1 gennaio 2027, dopo KR31–40.** Il progetto cerca una strategia unica. La stessa procedura deve produrre le decisioni in tutti e tre gli universi e nelle 90 metà. L’identità del mercato non può attivare manualmente una variante specifica. Pesi, numero di titoli ed esposizione possono differire perché i dati osservati sono diversi. A parità di informazioni e vincoli, cambiare l’etichetta del mercato deve lasciare la decisione invariata. Restano valide le decisioni su [numero di ETF variabile](ETF-OP3-K.md).

## 1. Che cosa deve generalizzare?

Valutare ogni regola sui tre universi, mostrando anche il risultato più debole. Per proporre una strategia comune occorre evidenza favorevole in ciascun universo sui dati successivi, con obiettivi e confronti fissati in anticipo. Un mercato sfavorevole o inconcludente impedisce di dichiarare raggiunto l’obiettivo. Una singola perdita non prova assenza di informazione. Una strategia di selezione deve ordinare o scegliere bene fra le alternative, incluse quelle da scartare. Non è richiesta una previsione corretta per ciascun ETF in ogni periodo.

Separare due giudizi. Per il segnale confrontare fuori campione l’accuratezza rispetto a un riferimento semplice, coerente con il bersaglio. Esempi sono graduatoria dei rendimenti futuri o probabilità di perdita rispetto alla frequenza storica. Per il portafoglio confrontare con Z a rischio e capitale comparabili i rendimenti netti, i mesi ordinari, i singoli picchi, lo stallo e la sensibilità a costi e ritardi. Conservare le situazioni senza osservazioni sufficienti come inconcludenti. Le metà sono sovrapposte e gli ETF possono avere esposizioni comuni.

## 2. Che cosa imparare dai dati?

Per ogni componente libera registrare origine del dato, disponibilità effettiva, metodo di stima, alternative, periodo e ultimo esito già osservato. Segnali, orizzonti, finestre, frequenza di revisione, soglie, intensità di protezione, selezione, numero di ETF, pesi, esposizione, entrate, uscite e rientri devono essere stimati o giustificati da dati anteriori alla scelta tramite lo stesso procedimento. Anche la scelta del modello e delle sue impostazioni deve restare dentro la validazione temporale interna. Nessun numero ereditato da un buon risultato storico diventa automaticamente un parametro operativo.

Gli obiettivi e i limiti di rischio desiderati sono decisioni esplicite. Calendari, negoziabilità, capitale, commissioni e vincoli di esecuzione sono condizioni osservate o scenari dichiarati. Distinguere le ipotesi di stress dalle stime. Se i dati non distinguono due opzioni, segnalare l’incertezza e mantenere il riferimento secondo un criterio dichiarato prima della prova. Per causalità temporale si intende che il futuro non può influenzare la scelta alla data in esame. Una previsione utile, da sola, non dimostra causalità economica.

## 3. Che cosa cambia nella lettura di KR31–40?

Rilettura delle [tabelle già prodotte](https://github.com/AM1975MA/Test/blob/05962d10bcd179f4737b3d5e480c11fc4e5ee71e/research/perseo_20261124/et/kr31/out/scenariX.csv), senza nuove simulazioni. Variazione dei rendimenti composti dei mesi ordinari 2022–24 rispetto a Z, in punti percentuali, con una o due aperture di ritardo.

| Regola unica | TR | USA | EU |
|---|---:|---:|---:|
| Conferma, prima apertura | +0,42 | +5,18 | −0,78 |
| Conferma, seconda apertura | +1,16 | +3,36 | −2,15 |
| Divergenza, prima apertura | +2,11 | +3,12 | −0,72 |
| Divergenza, seconda apertura | +2,46 | −2,85 | +0,11 |

Il precedente confronto delle varianti migliori per area descrive opportunità locali. Nessuna delle undici regole ha soddisfatto i criteri congiunti sugli interi in entrambe le esecuzioni. Le finestre a 21 sedute, il taglio al 75% e gli altri valori prefissati in [KR31](https://github.com/AM1975MA/Test/blob/05962d10bcd179f4737b3d5e480c11fc4e5ee71e/research/perseo_20261124/et/kr31/PIANO.md) restano controlli storici. Anche Z resta un riferimento da battere. Non è stata validata una strategia interamente calibrata dai dati.

**Prossima verifica proposta.** Congelare prima della prova una sola procedura. A ogni data usare solo esiti interamente maturati, separare gli intervalli sovrapposti, rifare la calibrazione sui dati passati e verificare che togliere il futuro lasci immutate le decisioni precedenti. Valutare sui periodi successivi e, come prova di trasferimento, escludere a turno un universo dalla scelta del metodo e provarlo sul terzo evitando duplicati e strumenti equivalenti. Lo storico 2022–24 è già stato esplorato. Una conferma prospettica richiede nuove date. Nessuna modifica operativa.

Riferimenti di metodo — [validazione temporale progressiva](https://otexts.com/fpptr/tscv.html), [separazione fra scelta e valutazione dei parametri](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html), [costi e rendimenti delle strategie](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf).
