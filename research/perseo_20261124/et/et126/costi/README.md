# ET126 · Costi di trasferimento ed esecuzione

**Conservare il preventivo ET96 per l’apertura.** Anche se la strategia di rinforzo era stata respinta, il suo calcolo del costo aggiuntivo è il più preciso nei tre panieri. Il vantaggio sul preventivo zero è statisticamente stabile negli USA e in Europa, incerto in TR. Per il costo fino al prossimo piano F7 è stabile soltanto in Europa.

## Quanto costa spostare il 10% della quota congiunta?

Gennaio 2022 – ottobre 2026. Si riparte dallo stesso saldo UNICA per ciascun trasferimento ET96 e si simulano entrambi i versi. Ogni mese pesa una volta. Si misura la differenza di commissioni rispetto al mantenimento, sul capitale iniziale del piano. Si usano prima la sola apertura di ribilanciamento e poi l’intero intervallo fino al successivo piano F7 escluso. Il secondo esito comprende gli stop e i rientri generati lungo il percorso. Il riferimento è il libro simulato D2, con 15 pb per lato più un’unità monetaria per ordine. Nessun dato di esecuzione reale.

| Orizzonte e modello | USA | EU | TR |
|---|---:|---:|---:|
| Apertura · ET96 | 0,0172 | 0,0074 | 0,0082 |
| Apertura · zero | 0,7183 | 0,6820 | 0,7567 |
| Apertura · due gambe e due ticket | 3,2594 | 3,6239 | 4,0510 |
| Fino al rinnovo · ET96 | 2,3045 | 0,4254 | 1,2333 |
| Fino al rinnovo · zero | 2,5569 | 0,9518 | 1,9369 |
| Fino al rinnovo · due gambe e due ticket | 3,9915 | 3,7733 | 4,3727 |

Errore assoluto medio in punti base di capitale, più basso è meglio. Sono disponibili 54 / 57 / 56 mesi di apertura e 53 / 57 / 55 a rinnovo. Si confrontano rispettivamente **51 e 50 mesi comuni**, ossia 102 e 100 movimenti per paniere. Niente reintegro degli esiti mancanti. Una quotazione finale mancante per il rendimento dei singoli ETF non invalida automaticamente una commissione riconciliata con il libro degli ordini.

ET96 confronta due preventivi di ribilanciamento alle chiusure già note. Molti ordini sono comunque richiesti dal piano originale. In 68 / 71 / 76 casi su 102 il costo aggiuntivo d’apertura è praticamente zero. La regola meccanica applica sempre due volte il 15 per diecimila alla quota trasferita, più due ticket. Sovrastima così il costo. Il modello zero stima la differenza rispetto al mantenimento come nulla, anche se entrambi i conti pagano commissioni.

Intervalli simultanei al 95% per le nove differenze fra coppie e panieri di ciascun orizzonte. Massimo standardizzato, 12.000 blocchi circolari sincronizzati, seme 20261212, lunghezze 6, 3 e 12 sui mesi comuni eventualmente non consecutivi. I due versi dello stesso mese restano insieme. Dal 2024, su 28 mesi comuni a rinnovo negli USA, l’errore di ET96 sale a 2,786 pb contro 2,774 del preventivo zero. ET96 calcola le spese dell’ordine iniziale e non stima gli eventi futuri.

## Quanta parte del piano è stata realizzata alla scadenza?

La distanza è la metà della somma degli scarti assoluti fra pesi, inclusa la cassa residua, in punti base. Le quantità sono ricostruite dagli eseguiti e valorizzate all’apertura dopo le commissioni di ribilanciamento, prima degli eventuali stop della stessa seduta. Il confronto usa lo stesso bersaglio dopo i vincoli di rischio e la stessa apertura di scadenza. La prova in ritardo conserva il piano UNICA in quella seduta e posticipa di una sola apertura lo spostamento aggiuntivo. È un controllo tecnico della puntualità, senza alcuna indicazione sulla redditività del ritardo.

| Prima apertura, 51 mesi comuni | USA | EU | TR |
|---|---:|---:|---:|
| Scarto medio rispetto al piano grezzo, pb | 66,67 | 180,39 | 66,67 |
| Scarto medio dopo i vincoli, pb | 0 | 0 | 0 |
| Scarto medio con il trasferimento ancora sospeso, pb | 993,33 | 923,14 | 993,33 |
| Scarto medio il giorno dopo rispetto al bersaglio originale, pb | 375,82 | 32,68 | 357,14 |
| ETF destinatario presente il giorno dopo | 99/102 | 101/102 | 95/98 |

In tutti i 306 interventi appaiati il destinatario è presente all’apertura programmata. Lo scarto dopo i vincoli è inferiore a 10⁻⁸ pb. Se si attende una seduta, quattro casi TR non hanno una seconda apertura utilizzabile prima del termine. Sugli altri 302 casi lo scarto dalla richiesta originaria può restare ampio per effetto di blocchi o variazioni di rischio. Lo scarto dal bersaglio aggiornato alla seduta di esecuzione è di nuovo nullo entro la precisione numerica. Il motore attua quanto richiesto anche nei sette casi in cui il destinatario non risulta più detenuto. Non si può inferire da questi confronti quale modalità guadagni di più.

Per confronto separato, sui 58 piani UNICA per mercato prima di qualunque trasferimento supplementare, lo scarto dal piano grezzo è di 457,82 / 221,74 / 248,48 pb. Scende a 0,93 / 4,50 / 1,93 dopo i vincoli. Le residue differenze provengono dai giorni in cui il motore non richiede un nuovo ribilanciamento. Il ritardo di tutto il calendario UNICA ha uno stato cumulativo diverso, perciò resta un controllo accessorio.

## Replica e controlli

Dalla cartella et eseguire `bash et126/costi/replica.sh` con i pacchetti privati Q e M5 nelle posizioni di `inputs.sha256`. Il programma usa il motore D2 e le rettifiche del pacchetto Q. Confronta i saldi con ET118 e le commissioni di ciclo con ET96, riconcilia capitale, quantità ed eseguiti e verifica che gli stati prima del cambiamento coincidano. Il prezzo di ribilanciamento è l’apertura modellata. Spread di mercato effettivo, lotti interi, profondità e slippage da mercato reale restano non misurati.

- `costs.csv` espone MAE, RMSE, bias e casi con costo incrementale nullo. `intervals.csv` usa le sigle flat per il calcolo meccanico e zero per la differenza nulla. Valori negativi favoriscono il primo modello.
- `timing.csv` confronta la puntualità dei trasferimenti isolati. `execution.csv` riguarda i piani UNICA e il ritardo dell’intera sequenza.
- `compact.csv` contiene le tre misure principali. Gli scarti di esecuzione sono quote di portafoglio. I due errori di preventivo sono commissioni per capitale. Tutti usano punti base e nessuno è un rendimento.
