# W16 · Che cosa aggiunge il ranking di W11 rispetto ai due migliori ETF del semestre?

27 dicembre 2026 · Chat «Riepilogo test ETF» · [Piano e integrazione](PIANO.md) · [Protocollo](PROTOCOLLO.md) · Simulazioni dal gennaio 2024 all’ottobre 2026.

**La scelta dei nomi ha aggiunto rendimento storico in tutte e tre le aree.** Su TR, con la stessa gestione, 10.000 € arrivano a 52.271 € con W11 graduale e a 23.515 € con i primi due ETF del semestre. A pesi uguali il vantaggio resta visibile. La maggiore stabilità temporale si osserva negli USA. In EU il risultato dipende dal 2026. **Il contributo della penalità sul drawdown resta incerto** in tutte e tre le aree.

## Tre conti gestiti

G indica W11 Esteso_graduale. M usa le stesse scelte mensili di gestione di G con il ranking a sei mesi. L è Esteso_libero, che sceglie ogni mese il saldo interno più alto fra le 13 strategie. G meno M misura l’effetto della sostituzione del ranking, comprese le revisioni dei nomi di W11. G meno L misura l’effetto del criterio di selezione. L meno M combina entrambi gli effetti.

| Area | CAGR G | CAGR M | CAGR L | G − M in punti | G − L in punti | L − M in punti |
|---|---:|---:|---:|---:|---:|---:|
| TR | 79,25% | 35,22% | 79,60% | 44,03 | -0,35 | 44,38 |
| USA | 87,74% | 1,80% | 100,77% | 85,93 | -13,03 | 98,96 |
| EU | 22,93% | 2,21% | 22,00% | 20,72 | 0,92 | 19,79 |

| Area e serie | Saldo locale | Sharpe | Calo massimo | Movimenti | Stop | Ticket e 15 pb | Extra stop |
|---|---:|---:|---:|---:|---:|---:|---:|
| TR · G | 52.270,68 | 2,16 | -26,12% | 160 | 12 | 3.053,33 | 177,83 |
| TR · M | 23.514,53 | 1,07 | -26,59% | 218 | 37 | 1.462,92 | 150,31 |
| TR · L | 52.558,68 | 2,14 | -27,70% | 148 | 9 | 3.099,59 | 174,33 |
| USA · G | 59.590,55 | 2,16 | -29,20% | 133 | 17 | 2.648,83 | 382,75 |
| USA · M | 10.519,73 | 0,21 | -40,31% | 137 | 22 | 1.074,50 | 135,79 |
| USA · L | 72.067,63 | 2,22 | -29,17% | 127 | 18 | 3.187,19 | 481,74 |
| EU · G | 17.948,52 | 1,17 | -20,59% | 111 | 4 | 1.162,43 | 16,70 |
| EU · M | 10.638,74 | 0,22 | -25,80% | 83 | 3 | 647,19 | 16,88 |
| EU · L | 17.568,53 | 1,10 | -24,17% | 104 | 4 | 1.128,45 | 23,56 |

I costi sono già inclusi. L’extra stop misura la perdita di prezzo aggiuntiva rispetto alla barriera o all’apertura in gap. Gli importi cumulati dipendono anche dal capitale raggiunto. Conti separati in valuta locale, prima delle imposte. Sharpe giornaliero a tasso zero annualizzato con √252. Calo fra aperture, senza stima delle escursioni intraday.

## Stabilità e incertezza

Ogni cella di confronto mostra la differenza in punti percentuali con intervallo al 95% fra parentesi. Sul totale si confrontano i CAGR, per anno i rendimenti effettivi. Il 2026 comprende dieci mesi. L’apertura del 2 novembre serve solo a valorizzare il saldo.

| Area e periodo | G | M | L | G − M | G − L | L − M |
|---|---:|---:|---:|---:|---:|---:|
| TR · tot | 79,25% | 35,22% | 79,60% | 44,03 (-0,23 a 111,15) | -0,35 (-6,85 a 5,82) | 44,38 (-2,46 a 111,61) | 
| TR · 2024 | 51,13% | -1,11% | 57,99% | 52,25 (18,70 a 108,85) | -6,85 (-16,60 a 0,27) | 59,10 (24,41 a 111,61) | 
| TR · 2025 | 59,62% | 11,47% | 53,54% | 48,15 (-13,51 a 154,08) | 6,09 (-0,02 a 9,72) | 42,06 (-19,00 a 150,91) | 
| TR · 2026 | 116,67% | 113,32% | 116,67% | 3,36 (-143,54 a 137,55) | -0,00 (-0,08 a 0,08) | 3,36 (-143,51 a 137,57) | 
| USA · tot | 87,74% | 1,80% | 100,77% | 85,93 (22,97 a 173,97) | -13,03 (-38,88 a 4,11) | 98,96 (35,05 a 183,90) | 
| USA · 2024 | 8,96% | -1,73% | 31,22% | 10,69 (-18,24 a 42,09) | -22,26 (-69,33 a 5,96) | 32,95 (-18,44 a 102,70) | 
| USA · 2025 | 194,96% | 9,60% | 195,53% | 185,36 (68,22 a 340,95) | -0,56 (-1,04 a -0,14) | 185,92 (68,75 a 341,45) | 
| USA · 2026 | 85,41% | -2,33% | 85,84% | 87,74 (-58,69 a 260,43) | -0,43 (-1,78 a 0,14) | 88,18 (-58,81 a 261,91) | 
| EU · tot | 22,93% | 2,21% | 22,00% | 20,72 (-8,24 a 55,51) | 0,92 (-8,08 a 9,88) | 19,79 (-9,75 a 55,91) | 
| EU · 2024 | 8,17% | -1,15% | -0,79% | 9,33 (-8,23 a 32,65) | 8,96 (-0,56 a 21,87) | 0,37 (-21,23 a 27,80) | 
| EU · 2025 | 14,51% | 23,77% | 22,19% | -9,26 (-23,33 a 7,72) | -7,68 (-15,93 a 0,08) | -1,58 (-14,69 a 13,80) | 
| EU · 2026 | 44,90% | -13,04% | 44,92% | 57,95 (23,26 a 92,11) | -0,02 (-0,07 a 0,04) | 57,97 (23,31 a 92,09) | 

* **TR** vince 19 mesi su 34, con vantaggio mediano di 1,67 punti e 19 finestre positive su 23 di dodici mesi. Nel 2026 entrambe le alternative G e M più che raddoppiano, separate da soli 3,36 punti. Il limite inferiore sul periodo completo sfiora lo zero. Con un milione di estrazioni è −0,20 punti e con blocchi di tre mesi scende a −16,84.
* **USA** vince 21 mesi e tutte le 23 finestre, con mediana di 1,65 punti. Il 2025 pesa molto. Nel 2026 bastano quattro mesi vincenti su dieci per produrre il vantaggio annuale.
* **EU** vince 21 mesi ma solo 9 finestre, con mediana di 0,59 punti. Nel 2025 prevale M di 9,26 punti. Da gennaio a ottobre 2026 prevale G di 57,95.
* Azzerando per entrambi i tre mesi di maggior vantaggio logaritmico di G e mantenendo la durata, il divario di CAGR scende a 12,17 punti su TR, 33,27 negli USA e 7,30 in EU. Diagnosi a posteriori che mantiene i rendimenti successivi. Le finestre sovrapposte non sono indipendenti.

Bootstrap circolare appaiato di 10.000 sequenze con blocchi di sei mesi, troncate alla durata osservata, separatamente per periodo. Intervalli percentili descrittivi condizionati ai percorsi, senza correzione per la ricerca passata. In un anno ci sono soltanto due blocchi. [Sensibilità a tre mesi e tutti i confronti](coppie.csv) · [Un milione di estrazioni G − M](precisione.csv).

## Selezione a pesi uguali

| Area | G 50/50 | M 50/50 | L 50/50 | G − M in punti | Intervallo 95% |
|---|---:|---:|---:|---:|---:|
| TR | 59,90% | 5,57% | 59,90% | 54,33 | 16,02 a 94,10 |
| USA | 48,15% | -0,87% | 49,66% | 49,02 | 5,69 a 93,65 |
| EU | 29,36% | 3,05% | 23,20% | 26,31 | -4,12 a 57,88 |

Restano calendario, interi, cassa, costi e ribilanciamento al cambio di obiettivo. Qui si disattivano stop, trailing, riserva, shock e sovrappesi. Su TR G e L scelgono le stesse coppie a pari peso, pur cambiando gestione in cinque mesi. Negli USA e in EU cambiano rispettivamente tre e quattro decisioni. Il vantaggio a pari peso suggerisce un contributo dei nomi. I divari fra conti gestiti e 50/50 includono interazioni con la gestione.

## Controlli e confini della prova

1. **Replica**. Una seconda esecuzione in cartella vuota dai dieci ZIP ha riprodotto le dieci impronte degli esiti. Le 25 impronte delle fonti W11 coincidono, incluse le griglie senza Q ricostruite con il freno storico. Ricalcolati 1.326 saldi e cali interni fino alla prima apertura del mese precedente, da aprile 2022. Confrontati esattamente patrimoni giornalieri e movimenti di 41 serie base W11. Le 13 strategie per area rigenerate coincidono con gli obiettivi W10. Per W13 le prime coppie mensili storiche e Ridge 0,1 coincidono con W10 in 204 confronti senza considerare l’ordine dei nomi. Resta il motore contabile di W11.
2. **Informazione disponibile**. La classifica M usa due chiusure rettificate osservate a sei mesi di distanza, con spareggio per identificativo. La composizione ammissibile è quella alla prima decisione del ramo, che può cadere nella seconda seduta del mese. ET119 storico con disponibilità ricalcolata senza Q, oppure filtro Ridge. Le esclusioni per estremi mancanti fra gli eleggibili del ramo scelto sono 2.830 su 47.393 su TR, zero su 2.584 negli USA e 116 su 5.023 in EU. Un’assenza alla data esatta esclude anche uno strumento anziano. Prima del nuovo piano resta attiva la coppia precedente del ramo selezionato. Nelle nove revisioni TR M mantiene i nomi del mese.
3. **Gestione**. Conferma sulle famiglie della graduatoria storica conservata come segnale di gestione, ricalcolata per le nuove identità. Favorito, correlazione, riserva, volatilità, trailing e rientri dipendono dai nuovi titoli. S11 rivaluta le nuove caratteristiche con regressioni trimestrali sui dati interni W11 già maturati. Nessuna riottimizzazione su M. Verifiche su prefissi per ranking e pesi, tagli delle etichette S11 e 594 repliche contabili parziali. Riconciliati 2.240 movimenti sui 18 conti, errore massimo inferiore a 3 × 10⁻¹¹.
4. **Limiti**. La prova condiziona selettore e segnali a monte agli archivi storici. Non ricostruisce da zero ogni fonte U109/F7, né elimina il riuso dei 34 mesi, la selezione del catalogo a posteriori o successive revisioni dei dati. Le chiusure rettificate approssimano il rendimento totale. TR usa prezzi nominali Xetra e dividendi separati, USA ed EU serie rettificate. Il dimensionamento usa la stessa apertura simulata per prezzo e quantità, con interi e margine del 5%. Eseguibilità sul broker, disponibilità storica, spread e profondità restano da verificare separatamente. Nessun ordine reale.

**Decisione di ricerca**. Mantenere distinti ranking e penalità. Conservare il confronto congelato per date nuove e famiglie escluse dallo sviluppo. Nessuna promozione automatica.

[Serie annuali, rischio e costi](serie.csv) · [Rendimenti mensili](mesi.csv) · [Copertura](copertura.csv) · [Verifiche contabili](audit.csv). Per replicare, estrarre il pacchetto privato Perseo_W16.zip in una cartella vuota e lanciare dalla radice `bash W16/replica.sh /percorso/ETF` con i dieci archivi indicati in [archivi.sha256](archivi.sha256), Python, NumPy, pandas, SciPy, scikit-learn, unzip e g++. I file privati con nomi e movimenti restano fuori da Test.
