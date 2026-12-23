# Sequenze predefinite, analoghi e controllo dei falsi cambi

Estensione del piano L04P2 depositata prima dei calcoli. Per i metodi di distanza usare i quattro canali collettivi G, C, L1 e L5. Archivio alle date di rinnovo, solo esempi storici ammissibili. Per calcolare distanze in tempi riproducibili usare fino a 16 traiettorie per mese, scegliendo in ordine degli idonei le posizioni floor((i+0,5)n/k) per i=0…k−1, k=min(16,n). Nessuna scelta secondo l’esito. Ogni data contribuisce con il vicino più simile. La proporzione di inversioni fra i vicini è regolarizzata verso la frequenza storica B con peso di cinque mesi. A parità di distanza arrotondata a 10 decimali scegliere il primo. Stessa zona di decisione del piano.

- MP. Profilo di distanza multivariato fra due serie (AB-join) calcolato sulle cinque finestre di quattro blocchi di ogni sequenza. Normalizzare ciascuna finestra per canale a media zero e deviazione unitaria, zeri se deviazione <10⁻⁸. Cercare per ogni finestra di domanda la più vicina fra le cinque storiche per distanza euclidea quadrata, poi fare la media dei cinque minimi per candidato. Ricerca esatta entro il sottoarchivio selezionato, senza collegare ticker o mesi adiacenti.
- DTW. Dynamic Time Warping sugli otto blocchi, costo locale euclideo quadratico sommato sui quattro canali, differenza degli indici al più un blocco, passi orizzontale, verticale o diagonale, estremi vincolati.
- SH. Shapelet multivariate, frammenti di tre blocchi dai quattro canali. A ogni rinnovo scegliere 24 frammenti del sottoarchivio storico in ordine data, linea e inizio con lo stesso campionamento per posizione. Per ogni esempio, minimo della distanza euclidea quadratica media sulle 12 coordinate tra lo shapelet e le sei posizioni. Su queste distanze stimare la logistica del piano con l’intero storico ammissibile. Dizionario non supervisionato, coefficienti supervisionati.

## Interpretazione

Otto eventi fissati per A2 e catalogo. Solo sequenze attive e coppie estreme, senza soglie trovate sugli esiti. Sia K la media dei quattro canali collettivi per blocco, a e b le sue medie sui primi e ultimi quattro blocchi. Siano L la media di L1 e L5, r e s le medie di L sui blocchi 5–6 e 7–8, c e d analoghe per C. Tutti i canali sono orientati secondo l’ultimo estremo noto. Zero assegnato alla parte positiva.

1. Persistenza collettiva, a≥0 e b≥0.
2. Svolta contraria, a≥0 e b<0.
3. Rientro concorde, a<0 e b≥0.
4. Opposizione continua, a<0 e b<0.
5. Anticipo dei leader e conferma, r<0, c≥0 e d<0.
6. Anticipo senza conferma, r<0, c≥0 e d≥0.
7. Rottura della correlazione, D<−0,15 e b<0.
8. Dissenso recente, s<0 e d≥0.

I primi quattro eventi partizionano gli esempi. Gli altri si sovrappongono. Il verso di riferimento può coincidere parzialmente con le ultime 40 sedute osservate. Le condizioni descrivono l’informazione disponibile alla data, senza identificare effetti causali. Per ciascun evento misurare osservazioni, date, inversioni e tasso. Confrontare con il complemento **nelle stesse date** con entrambi i gruppi, dando ugual peso alle date. Riportare differenza grezza e appaiata. Bande a blocchi come da piano con correzione su otto eventi, seed 23073, intervalli simultanei per area, perimetro e lunghezza. Richiedere almeno 10 date appaiate e 30 occorrenze, entrambe le bande sopra zero, meno di 1% valori indefiniti per parlare di indicazione positiva locale. Per trasferibilità servono conferme distinte. Riportare H, F ed E di S e X nell’evento e le numerosità relative. Non cambiare regole a posteriori.

Misurare anche le differenze di Brier della previsione X contro B, ORD, G8 e contro la stessa specifica con I e G senza matrici (IG, colonna aggiuntiva finale). Per ciascuna usare 10.000 campioni appaiati per blocchi di 3 e 6, seed 23074 e code 0,025/4. Le quattro differenze misurano il contributo incrementale dei canali sul medesimo campione. Una differenza negativa favorisce X. I confronti delle altre regole, delle singole sequenze sui danni e di sensibilità restano esplorativi.
