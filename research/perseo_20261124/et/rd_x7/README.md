# Perseo ETF · Quando la continuità migliora la previsione

1 gennaio 2027 · Ripresa della chat «Pipeline quantitativa ETF» da X6B · Ricerca storica fino al 2 novembre 2026

**Decisione.** Tenere separati i due orizzonti. A cinque sedute negli USA non abbiamo identificato una condizione affidabile che avvisi del deterioramento. A 21 sedute verificare su nuove date se la partecipazione ai rialzi consente di alternare due segnali. Il confronto principale resta la continuità sempre attiva. F13 Z, I150 e X5 restano invariati. Nessun aggiornamento operativo.

## 1. Il calo settimanale USA

La continuità è la media dei segni dei 231 rendimenti giornalieri tra t−252 e t−21. Il momentum è il rendimento sulla stessa finestra. Per ogni data confrontiamo la graduatoria con i rendimenti fra l'apertura successiva e quella dopo 5 o 21 sedute. L'IC è la correlazione di rango di Spearman. L'IC parziale rimuove l'associazione lineare dei ranghi con momentum, volatilità e beta. Le medie attribuiscono lo stesso peso alle date. Non sono rendimenti.

Su 3.565 date USA a 5 sedute l'IC parziale medio della continuità è +0,0362. Da +0,0446 nel 2022–24 passa a +0,0930 nel 2025 e −0,0733 nel 2026 disponibile. I tre fattori osservabili alla chiusura sono maggioranza di ETF in rialzo nell'ultimo mese di borsa, volatilità mediana alta e persistenza delle graduatorie. Per i primi due si usa l'universo valido. Per il terzo il gruppo di ETF studiato. La definizione completa è nel [piano](PIANO.md).

- Su sette delle otto combinazioni presenti in entrambi gli anni, 250 date nel 2025 e 188 delle 190 nel 2026, l'IC passa da +0,0930 a −0,0682. A medie 2025 ferme, cambiare le frequenze delle condizioni spiega −0,0087 della variazione di −0,1613. I rimanenti −0,1525, pari al 94,6%, vengono da differenze interne alle stesse condizioni. Due date del 2026 non hanno confronto. Alcune celle sono piccole. Il risultato dipende dalla base 2025 e non identifica una causa economica.
- Togliendo a turno uno dei 24 ETF presenti nel 2026, l'IC resta tra −0,1153 e −0,0406 su 168–190 date ammesse. Nel 2025 il segno è sempre positivo. Si ricalcolano i ranghi nel gruppo rimanente, senza rimpiazzare il titolo tolto.
- Gli intervalli simultanei delle differenze di IC parziale tra gli stati includono tutti lo zero negli USA a 5 sedute. Nessun segnale affidabile di accensione o spegnimento.

[Date e periodi](out/periodi.csv) · [Esclusioni](out/esclusioni.csv) · [Scomposizione](out/scomposizione.csv) · [Conteggi](out/stati.csv) · [Condizioni](out/condizioni.csv)

## 2. Che cosa aggiunge a una previsione già disponibile?

A usa momentum, volatilità e beta. B aggiunge la continuità. C aggiunge a B le tre interazioni con le condizioni osservate. D sostituisce la continuità di B con valori permutati tra ETF della stessa data. Stima ridge crescente senza ricerca di parametri, primo fit dopo almeno 126 date valide, poi ogni 21 sedute locali. Ogni esito di stima termina almeno 21 sedute prima del fit. La tabella usa le date per cui si possono confrontare tutti i modelli.

| Area | Sedute | Date | IC di A | IC di B | IC di C | B meno A | Intervallo simultaneo 95% a 126 sedute |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 5 | 4.405 | 0,0325 | 0,0394 | 0,0400 | +0,0069 | −0,0074 a +0,0212 |
| USA | 21 | 4.306 | 0,0565 | 0,0613 | 0,0613 | +0,0048 | −0,0161 a +0,0258 |
| TR | 5 | 413 | 0,0155 | 0,0365 | 0,0248 | +0,0211 | −0,0507 a +0,0928 |
| TR | 21 | 318 | −0,0588 | 0,0283 | 0,0420 | +0,0871 | −0,0775 a +0,2517 |
| EU | 5 | 1.098 | −0,0254 | −0,0309 | −0,0292 | −0,0055 | −0,0746 a +0,0636 |
| EU | 21 | 1.080 | 0,0490 | 0,1027 | 0,1050 | +0,0537 | −0,0337 a +0,1411 |

In USA 5, B supera A e D in media in tutte le cinque fasi, ma fallisce il criterio sulle bande. C migliora di 0,00068 su B e solo due fasi hanno segno positivo. Nel 2026 il modello A è già negativo (−0,0457), B scende a −0,0576 e C arriva a −0,0413. Sulle sei combinazioni nessun incremento dei modelli è confermato con entrambe le lunghezze di blocco. Le date del confronto TR dei modelli iniziano nel 2025. Non coprono il 2022–24.

[Modelli](out/modelli.csv) · [Fasi](out/fasi.csv) · [Bande](out/bande.csv)

## 3. A 21 sedute la partecipazione distingue i due segnali

Il [controllo successivo X7E](ESTENSIONE.md) nasce dopo la lettura delle differenze di X7D. Negli USA su 3.084 date in cui oltre la metà degli ETF idonei sale nelle ultime 21 sedute, l'IC è 0,1016 per la continuità e 0,0459 per il momentum. Sulle altre 1.536 date è rispettivamente 0,0489 e 0,0997. Il divario fra le due condizioni cambia di 0,1064. Contribuiscono sia la continuità (+0,0527) sia il momentum (−0,0537). Presi singolarmente i due cambiamenti hanno intervalli che comprendono zero.

La regola usa la continuità nel primo caso e il momentum nel secondo. Il confronto è tra graduatorie semplici e richiede meno dati dei modelli. La media fissa combina i due ranghi standardizzati a pesi uguali.

| Area | Sedute | Date | Regola | Continuità | Momentum | Media fissa |
|---|---:|---:|---:|---:|---:|---:|
| USA | 5 | 4.697 | 0,0587 | 0,0518 | 0,0424 | 0,0485 |
| USA | 21 | 4.620 | 0,1010 | 0,0841 | 0,0638 | 0,0784 |
| TR | 5 | 705 | 0,0693 | 0,0658 | 0,0413 | 0,0594 |
| TR | 21 | 630 | 0,0547 | 0,0824 | −0,0086 | 0,0400 |
| EU | 5 | 1.234 | 0,0463 | 0,0324 | 0,0366 | 0,0366 |
| EU | 21 | 1.237 | 0,0609 | 0,0932 | 0,0137 | 0,0430 |

A 21 sedute USA il vantaggio è positivo in 21 fasi su 21 contro tutti e tre i riferimenti. Le fasi condividono la stessa storia. La differenza contro il momentum è +0,0372 e quella contro la media +0,0226. Entrambe superano lo zero con le due lunghezze di blocco, per il momentum il limite inferiore a 42 è solo +0,000049. Sulla sola continuità +0,0169, con intervalli da −0,0044 a +0,0382 e da −0,0031 a +0,0369. Sul periodo 2025–26 il vantaggio diventa −0,0025. A 21 sedute TR ed EU la sola continuità ha IC medio più alto della regola.

[Scelta](out/scelta.csv) · [Attribuzione](out/attribuzione.csv) · [Fasi](out/fasi_E.csv) · [Bande simultanee](out/bande_E.csv)

## 4. Il primo ETF racconta una storia diversa

A 5 sedute USA confrontiamo il primo di B con il primo di A. Sull'intero periodo cambiano 1.112 scelte su 4.405. Il differenziale lordo medio su tutte le date è −3,49 punti base. Togliendo il mese di previsione più influente, aprile 2026, resta +0,05. Nel solo 2026 disponibile −107,03 pb, ancora −28,26 senza aprile e negativo in tutte le fasi. Nel 2022–24 +8,28 pb, ma −12,08 senza giugno 2022. La migliore graduatoria non assicura il miglior primo nome. La sensibilità alle esclusioni è descrittiva e non cambia la misura principale. Gli esiti provengono dai pannelli X6, senza nuova verifica delle singole barre su fonte indipendente.

Nella sola fase zero, 878 date, il servizio TradingCalc 2.17.0 restituisce lo stesso differenziale medio di Python (+0,4924 pb). Si usa solo la media. Il confronto di significatività del servizio tratta separatamente le due serie, qui appaiate. I rendimenti sono sovrapposti tra fasi, lordi, senza ordini né attriti. Non sommarli e non interpretarli come performance di un conto.

[Concentrazione](out/primo.csv) · [Riscontro TradingCalc](out/tc.csv)

## 5. Controlli e replica

- Il pannello privato di X6 applica ADV21 almeno un milione di unità della valuta locale, rappresentante W17 e filtro correlazione 63 sedute sopra 0,98. Stesso quinto alto di X5. Si ricostruisce il gruppo senza maschere legate alla disponibilità futura. Se manca un esito nell'universo valido, si esclude dalla valutazione tutta la data. Previsioni conservate anche per esiti non ancora maturati al 2 novembre 2026. Cataloghi retrospettivi, cessazioni, dati rettificati e sovrapposizione TR/EU limitano la generalizzabilità. Nessun IC parziale EU per insufficienza di nomi.
- Verificati 128 percorsi sintetici, 256 tagli cronologici e 10 test, minimo p dopo Holm 0,6106. Riprodotti IC parziali e differenziali di X6B a tolleranza 10⁻⁹. Nei 18 prefissi storici 16 contengono previsioni, due tagli iniziali TR precedono il primo fit. Ricampionamenti circolari simultanei per area e famiglia, 4.999 estrazioni per lunghezza. In X7D/P TR a 126 sedute, 4.988 repliche individuano tutti i contrasti per il massimo studentizzato. Il controllo non copre la selezione fra studi precedenti.
- Da una cartella contenente x7 e private7, con Python 3.12.16 e [queste versioni](requirements.txt), eseguire `bash x7/run.sh /percorso/Perseo_X6.zip`. La cartella prev si crea automaticamente. L'impronta dell'input è nel [piano](PIANO.md). Il pacchetto privato X7 comprende la risposta TradingCalc già ottenuta, usata in replica senza nuovi invii. La versione GitHub dispone solo del riepilogo di quel controllo. Per ricostruire il rapporto eseguire `python x7/report.py Perseo_X7.html`, poi `node x7/check_report.js Perseo_X7.html` per provare le 12 combinazioni di controlli.
- In una cartella separata sono state rigenerate con impronte identiche le 19 tabelle. Coincidono anche i 27 file privati, inclusa la risposta originale conservata. Verifica tecnica con lo stesso codice e campione.

[Copertura](out/copertura.csv) · [Rumore](out/nulla.csv) · [Prefissi](out/prefissi.csv) · [Replica](replica.txt) · [Impronte](attesi.sha256)

## 6. Come proseguire

Il modulo [freeze.py](freeze.py) accetta lo snapshot dalla pipeline X6, senza scaricare dati o inviare ordini. La procedura registra punteggi per A–D, continuità, momentum, media e scelta per partecipazione. I [sei collaudi](out/simulazioni.csv) con le ultime date valutabili riproducono esattamente i punteggi per 70 righe. Le ore di collaudo sono fittizie. Il registro contiene zero previsioni realizzate in anticipo su date nuove.

Per dati nuovi eseguire `python x7/freeze.py cartella_snapshot cartella_registro`. Fornire la cronologia integra di X6, aggiornata e verificata alla chiusura, nei due file seguenti.

- panel.parquet contiene le colonne data, j, adv, alto, valido, anno, mom21, y, freq, mom, beta e vol, con le definizioni di [X6B](https://github.com/AM1975MA/Test/blob/e4e375d3fc65f31dc8eb87e86762f94ed3e6350a/research/perseo_20261124/et/rd_x6/durata.py). Lasciare assenti gli esiti che non sono maturati.
- meta.json contiene area, H, giorni in ordine sul calendario locale, simulazione impostato a false, fonte, sha256 del pannello, chiusura, disponibile, apertura e uscita con fuso orario in formato ISO 8601. Verificare a monte gli orari della sede, la completezza del calendario, l'identità storica e la data di acquisizione. Il programma respinge i dati oltre l'apertura o privi di una finestra valida, impedisce di riscrivere il file e calcola un'impronta. Un registro locale da solo non certifica l'orario. Conservare una prova datata prima dell'apertura e confrontare solo con esiti successivamente maturati.

[Smart Wiki ETF](https://chatgpt.com/space/page_6b1e61953e948191969383f7fd01e41d) · [Repertorio](https://chatgpt.com/space/page_15bf2392bf7c8191813f92d0c43c376f)
