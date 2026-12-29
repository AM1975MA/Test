# F15 · Ribassi, durata e rientro

29 dicembre 2026 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/356d0f70dda017fc3a8b64de1f1c6fbcc5bd521f/research/perseo_20261124/et/f15/PIANO.md) · [Piano della controprova](https://github.com/AM1975MA/Test/blob/089fe6eac36735332281b11bccd5c371d367cedf/research/perseo_20261124/et/f15/CONDIZIONALE.md) · [Replica e archivio](REPLICA.md) · [Esiti per scenario](sintesi/confronto.csv)

**Decisione. Conservare F13 Z come riferimento di ricerca.** La prova principale P replica Z sul catalogo TR. Fra le 25 varianti, soltanto h supera in TR c1 gli otto criteri fissati. La variante h, studiata dopo la prima diagnosi, porta il rendimento composto dei 22 ordinari da −5,25% a −4,02% e mantiene tutti i 13 rialzi oltre il 10%. Il miglioramento non sopravvive alla rimozione di settembre 2022 o a un giorno di ritardo in più. Nessuna variante riporta i 22 ordinari sopra zero sul catalogo TR. Nessun aggiornamento operativo.

## Il confronto per TR

10.000 € simulati nel catalogo completo. Gennaio 2020 – ottobre 2026, 82 mesi valutati fino all'apertura del 2 novembre. Nelle finestre ordinarie si moltiplicano i fattori mensili dei conti già eseguiti. La finestra dei 22 mesi va da gennaio 2022 a novembre 2023 ed esclude il solo luglio 2022. Quella dei 44 parte da gennaio 2020 ed esclude anche giugno e novembre 2020. Includendo luglio 2022, i 23 mesi effettivi passano da +4,99% per Z a +6,35% per h. Il CAGR e il calo massimo riguardano il periodo intero, con tutti i rialzi. Il calo è misurato sulle aperture.

| Variante in c1 | 22 ordinari | 44 ordinari | Fattore nei 13 forti rispetto a Z | Forti ≥10% | CAGR | Calo max | Saldo finale |
|---|---:|---:|---:|---:|---:|---:|---:|
| F12 F | −5,24% | +3,25% | 99,93% | 13 | 39,00% | −23,64% | 94.923 € |
| **F13 Z** | **−5,25%** | **+6,08%** | **100,00%** | **13** | **39,41%** | **−23,80%** | **96.850 €** |
| F14 B | −4,93% | +6,43% | 99,99% | 13 | 39,50% | −23,77% | 97.262 € |
| F14 U | −4,04% | +5,04% | 100,56% | 13 | 39,43% | −23,45% | 96.956 € |
| F15 P · selettore principale | −5,25% | +6,08% | 100,00% | 13 | 39,41% | −23,80% | 96.850 € |
| F15 D · soglia bilanciata | −0,31% | +3,91% | 76,32% | 11 | 33,46% | −20,95% | 71.885 € |
| F15 C · conferma dell'indice | −1,35% | +2,84% | 85,82% | 11 | 35,16% | −22,95% | 78.360 € |
| **F15 h · riduzione dell'indice** | **−4,02%** | **+7,45%** | **100,08%** | **13** | **39,73%** | **−23,72%** | **98.383 €** |
| F15 p · selettore condizionato | −7,39% | +3,68% | 99,96% | 13 | 38,98% | −23,69% | 94.841 € |

Il gruppo dei forti è fisso a posteriori per composizione e definito da EJ (H) c1 con rendimento almeno del 10%. Il rapporto dei fattori è il capitale relativo ottenuto moltiplicando solo questi 13 rendimenti. Per Z il guadagno composto nei forti è +803,19%, per h +803,89%. Tre mesi rendono leggermente meno con h, luglio 2022, novembre 2024 e agosto 2025. Lo scarto peggiore misura −0,0053 punti percentuali. Dicembre 2023 passa da +45,64% a +45,66%. Il piano di h non riduce la quota in nessuno dei 13 mesi forti. I piccoli scarti riflettono anche le differenze di capitale, quantità intere e posizioni accumulate in precedenza.

Il 2022 ordinario di Z perde il 14,86%, quello di h il 14,39%. Da gennaio a novembre 2023 recuperano rispettivamente l'11,29% e il 12,11%. I mesi ordinari positivi restano 11 su 22. La pausa massima passa da 497 a 495 giorni e le sedute in stallo prima del 2024 da 342 a 340. Servono ancora 592 giorni dal 21 aprile 2022 all'inizio di 21 sedute consecutive sopra il livello di quel giorno.

[Rendimenti mensili](sintesi/mensili.csv) · [Tutti i forti](audit/episodi_forti.csv) · [I 23 mesi](audit/stallo.csv) · [Anni](condizionato/anni.csv) · [Recuperi](condizionato/recuperi.csv)

## Risposte ai cinque punti

### 1. Previsione separata dei ribassi

Stimiamo due eventi distinti a 21 sedute, un ribasso di Z e uno dell'indice I oltre metà della rispettiva volatilità mensile nota alla decisione. Nelle 308 settimane TR valutabili ci sono 68 ribassi di Z. Nessuna stima supera il 50%. Il punteggio di Brier, inferiore se le probabilità sono più accurate, peggiora rispetto alla prevalenza cumulativa da 0,1772 a 0,1829. Negli USA passa da 0,1345 a 0,1363, in EU da 0,1482 a 0,1550.

Abbiamo verificato anche il contributo della partecipazione, cioè la quota di strumenti in rialzo a 5, 21 e 63 sedute tra quelli con prezzi e volumi osservati agli estremi. Per il ribasso di Z usando solo le altre variabili si ottiene 0,1816 su TR, 0,1357 negli USA e 0,1554 in EU. Il dato aggiuntivo non dà un vantaggio comune. Le scelte di memoria che lo usano sono 122.344 su 246.078, su tutti i nove obiettivi e le 93 composizioni. La frequenza di selezione non è prova di utilità.

[Errori per obiettivo](sintesi/errori.csv) · [Calibrazione](sintesi/calibrazione.csv)

### 2. Durata del regime

Si contano al massimo quattro rilevazioni consecutive di debolezza nelle successive 5, 10, 15 e 21 sedute, partendo dall'apertura eseguibile. Ogni rilevazione usa una finestra mobile di 21 variazioni dell'indice, con la fascia già fissata. Le prime tre finestre incorporano parte del passato. Il risultato stima la persistenza residua entro un mese, non l'intera durata di un mercato ribassista.

Nei 53 avvii deboli di TR il modello generale stima 0,51 rilevazioni contro 1,17 effettive e non raggiunge mai la soglia di una. Nel supplemento l'apprendimento su soli avvii deboli porta la stima a 0,88. Si avvicina alla media, ma l'errore assoluto medio cresce da 1,17 a 1,28. Su 28 episodi persistenti ne identifica 12, con 16 falsi segnali. Nei 32 avvii deboli dei mesi ordinari 2022–23 ne riconosce 9 su 17. La dicotomia persistenza o uscita resta fragile.

[Durata sulle stesse settimane](sintesi/durata.csv) · [Riscontro del supplemento](revisione_condizionata/README.md)

### 3. Squilibrio tra le classi

A usa la soglia del 50%. D dà uguale peso alle classi nella decisione, intervenendo quando la probabilità supera la prevalenza stimata sui soli esiti maturi. È una correzione della soglia. Le probabilità originali restano disponibili per misurare la calibrazione. Su TR D dà 185 allarmi, 38 veri e 147 falsi. Sensibilità 55,88%, precisione 20,54%, accuratezza bilanciata 47,32%. C richiede anche il consenso del modello dell'indice e ottiene 50,39% di accuratezza bilanciata.

Nelle 96 settimane avviate nei 22 mesi D coglie 22 ribassi su 33 con 31 falsi allarmi. La frequenza elevata di uscite aiuta in questo sottoperiodo e penalizza le ripartenze. D migliora la finestra breve in 79 metà su 90, ma in nessuna delle 90 conserva il fattore dei forti. A dicembre 2023 riduce il guadagno di 10,27 punti. I numeri delle settimane sono sovrapposti, non replicazioni indipendenti.

[Allarmi](sintesi/allarmi.csv) · [Conteggi per area](sintesi/conteggi.csv)

### 4. Quanto costano gli errori?

Per ogni settimana il modello apprende il lato negativo e il lato positivo del rendimento successivo a cinque sedute per Z e per I, pesando due volte il guadagno sacrificato se H cresce almeno del 10% nelle 21 sedute. L'intervento richiede una differenza superiore a 30 punti base per la quota protetta. Sul catalogo TR il costo di perdere i rialzi tiene E e W inattivi. Anche R e X, che ne dipendono, non operano. In una stima semplificata sui 308 avvii settimanali, D eviterebbe 11,61 punti base per avvio, ne sacrificherebbe 23,29 e ne spenderebbe 4,50 per i cambi. Nei 96 avvii dei mesi deboli il saldo stimato è appena +0,90 punti base per avvio. Il calcolo ipotizza una quota fissa del 25% con ritorno completo dopo cinque sedute. Non si può sommare alle performance del conto.

La controprova distingue la sola fase debole. La regola c non interviene in TR. Raddoppiando anche il costo di una perdita mancata, d interviene 15 volte e rende −7,05% sui 22. Con f, dedicata alla quota dell'indice, si arriva a −5,71%. Per l'effetto sul patrimonio valgono i saldi ricostruiti con quote, esecuzioni e attriti del simulatore.

[Costi teorici](sintesi/costi_settimanali.csv) · [Esiti contabili](condizionato/catalogo_TR.csv)

### 5. Rientro adattivo

Il veto al taglio richiede un recupero di Z nelle ultime cinque sedute con probabilità di seguito positivo a 5 e 10 giorni almeno pari alla frequenza storica, oppure H in ripresa con probabilità di rialzo eccezionale superiore alla base. Nel supplemento b annulla cinque dei 28 tagli previsti da a. Quattro vengono seguiti da ripresa persistente e tre da un forte rialzo di H. Il fattore dei forti passa dal 99,69% al 101,27% di Z. Tutti e cinque i veti sono fuori dai 22 ordinari e il loro rendimento resta −8,15%. e annulla tre tagli di d, g ne annulla quattro di f. Il segnale può non modificare l'ordine se manca la componente indice.

**La variante h** applica la logica di b soltanto alla quota indice del piano Z. Quando I è già debole, si stima almeno un'altra rilevazione debole e manca la conferma di ripresa, sposta 25 punti dalla componente indice alla liquidità se disponibili. Mantiene i titoli scelti e le protezioni di Z. Su TR il piano cambia per 43 sedute in sei mesi, tutte prima del 2024. Dal 2024 con ripartenza da 10.000 € Z e h coincidono. Gran parte della differenza finale è quindi capitale ereditato. Anche il semplice controllo k che rientra appena Z sale a cinque sedute resta negativo sui 22, −8,02% contro −8,27% di j.

Il selettore principale P resta su Z in tutti gli 82 mesi TR, compresi i 69 in cui è libero di scegliere. Il selettore p della controprova usa h per 45 mesi, ma nei 22 ordinari sceglie anche d per sei mesi e j per due. Questi otto mesi producono una perdita relativa di 3,32 punti logaritmici. Il risultato di h presa da sola è una scoperta esplorativa tra più varianti. Nessuno dei due selettori la ottiene stabilmente in anticipo.

[Veti e rientri](sintesi/rientri.csv) · [Interventi effettivi](audit/azioni.csv) · [Contributi delle scelte](sintesi/contributi.csv)

## Perché il vantaggio di h è fragile

La contabilità giornaliera separa le variazioni di valore dell'ETF indice, gli altri strumenti, lo scarto fra apertura ed esecuzione e le commissioni. Le componenti si sommano alla differenza di rendimento composto sostituendo un mese alla volta dal primo all'ultimo, con il passato di h e il futuro di Z. È un'attribuzione contabile dipendente da questo ordine. La variazione del titolo indice comprende anche la sua eventuale presenza nella parte attiva.

| Contributo al differenziale h meno Z sui 22 mesi | Una seduta | Due sedute |
|---|---:|---:|
| ETF indice | +0,222 | −0,651 |
| Altri ETF | +1,293 | −1,488 |
| Scarti di esecuzione | −0,009 | +0,041 |
| Commissioni | −0,276 | −0,338 |
| **Differenza in punti percentuali** | **+1,230** | **−2,436** |

Il cambio della quota indice modifica anche la liquidità, le quantità intere e i successivi ribilanciamenti. La componente degli altri strumenti spiega la parte maggiore del vantaggio e dell'inversione con un giorno in più. A giugno 2022 il differenziale passa da +0,34 a −1,29 punti, benché il piano di giugno sia uguale dopo le differenze di maggio. A ottobre 2023 passa da +0,41 a −1,00. A settembre 2022 h risparmia 1,26 punti, poi a ottobre ne perde 0,82. Escludendo settembre 2022 il vantaggio sui restanti mesi ordinari diventa −0,04 punti, quello sui 44 diventa −0,04. Il recupero non è diffuso.

[Attribuzione composta](audit/attribuzione_TR_composta.csv) · [Dettaglio mensile](audit/attribuzione_TR_mensile.csv) · [Rimozione di ogni mese](audit/rimozione.csv) · [Dipendenza dagli estremi](condizionato/dipendenza.csv)

## Robustezza

| Catalogo e scenario | Ordinari brevi Z | Ordinari brevi h | CAGR Z | CAGR h | Fattore forte h / Z |
|---|---:|---:|---:|---:|---:|
| TR c1 | −5,25% | −4,02% | 39,41% | 39,73% | 100,08% |
| TR c2 | +0,04% | −2,39% | 34,78% | 34,35% | 100,12% |
| TR s1 | −11,02% | −11,40% | 26,85% | 26,77% | 100,26% |
| TR s2 | −8,67% | −9,79% | 21,68% | 21,61% | 100,22% |
| USA c1 | +34,15% | +32,73% | 40,38% | 40,08% | 100,07% |
| EU c1 | −8,05% | −9,06% | 14,63% | 13,87% | 100,01% |

La finestra breve è la stessa per tutte le aree. Le maschere locali danno 22 ordinari TR, 23 USA e 20 EU. Nelle metà h migliora il periodo breve in 13 su 30 TR, 4 su 30 USA e nessuna EU. La mediana TR è −0,10 punti. Solo 8 su 90 migliorano entrambe le finestre salvando fattore e conteggio dei mesi forti. Tre su 90 soddisfano gli otto criteri, tutte TR. P sul catalogo USA replica Z. Su EU porta la finestra breve a −7,58%, ma conserva il 97,14% del fattore forte.

Le bande simultanee al 95% sul differenziale medio mensile logaritmico di h contro Z, in punti per i 22 mesi TR, sono [−0,118, +0,236] con blocchi di tre mesi, [−0,070, +0,187] con sei e [−0,016, +0,133] con dodici. Tutte includono zero. Si impiegano 10.000 ricampionamenti circolari sincronizzati, con il massimo standardizzato per scenario, finestra e famiglia. Le metà sono sovrapposte e la correzione non copre le esplorazioni precedenti.

[Vincoli sui cataloghi](sintesi/vincoli.csv) · [Robustezza delle metà](sintesi/robustezza.csv) · [Intervalli](condizionato/bande_c1_ord22.csv)

## Protocollo e limiti

- Walk-forward annidato, separato per area e gruppo. Dalla prima apertura settimanale h si usano variabili fino a h−1. Le etichette da h+1 a h+22 sono ammesse da h+27 anche per gli obiettivi brevi. Dopo 26 etichette mature si stimano nove obiettivi con quattro memorie di analogie, con o senza emivita di 26 settimane e partecipazione. Selezione per errore quadratico sulle ultime 52 stime mature, almeno 13, prima media dei modelli. Il supplemento richiede anche quattro avvii deboli maturi, selezione interna sugli ultimi 26 con almeno sei previsioni mature.
- A ogni inizio mese P e p confrontano i conti interni continui c1 con almeno 12 mesi e due forti conclusi da almeno cinque sedute, altrimenti scelgono Z. Metà peso uniforme e metà con emivita 12 mesi. Nei mesi ordinari penalità di metà della perdita e un punto logaritmico per stallo di almeno 63 sedute. Nei forti doppia penalità per il deficit rispetto al migliore di Z e H. Esclusione sotto il 99% del fattore forte storico di Z. G usa la crescita senza veto e N l'utilità ordinaria senza veto. Conti esterni continui, ricalcolo dei costi senza trasferire saldi. I dati dei mesi bersaglio servono solo alla valutazione e, una volta maturi, allo storico di apprendimento.
- In TR ed EU 10.000 € iniziali, negli USA 10.000 dollari. Quantità intere, obiettivo al 95% del capitale, cassa disponibile prima delle vendite, limite d'acquisto del 2% sopra la chiusura precedente. Volume vincolato a mediana passata e volume effettivo simulato. Una o due sedute di ritardo, fisso 1 e 15 punti base più 10 sugli stop in c1 e c2, tetto 10%. In s1 e s2 tetto 1%, 30 più 50 punti base. Anche ripartenza contabile dei cataloghi nel 2024. Prezzi TR nominali con distribuzioni accantonate, USA ed EU rettificati. Imposte escluse.
- Otto requisiti su TR c1, migliorare le due finestre ordinarie e mantenere almeno fattore dei forti, numero sopra soglia e CAGR di Z, senza peggiorare calo massimo, durata della pausa e numero di sedute di stallo prima del 2024. Ritorno sopra zero e dipendenza da un singolo mese sono controlli separati.
- Verificati 31.899 aggiornamenti settimanali principali, 29.016 previsioni emesse e 28.644 valutabili. Nel supplemento 5.270 previsioni emesse e 5.208 valutabili. Nessuna difformità nei controlli indipendenti delle stime e dei segnali. Verifiche dei prefissi a 36, 48, 72 mesi. Riconciliati 9.600 conti simulati, 16.341.500 saldi e 10.549.100 movimenti, errore massimo inferiore a un miliardesimo di unità monetaria. Il ricalcolo delle analisi dai saldi congelati restituisce le stesse tabelle.
- La simulazione conserva gli ingressi di F14 per confrontabilità. La partecipazione a 21 sedute nel catalogo EU dell'8 gennaio 2024 si basa su soli 10 strumenti contro una mediana di 137. Le [riparazioni retrospettive Alfy 01C](https://github.com/AM1975MA/Test/blob/f933fe2e5efb26f5ad4a9c65098e4e345749d75c/research/perseo_20261124/et/alfy/c01/README.md) non sono incluse. Mancano ancora versioni storiche datate, copertura completa dei cessati e disponibilità effettiva sul broker. Il walk-forward separa cronologicamente le stime su questi ingressi. Restano i rischi di selezione dei sopravvissuti, rettifiche successive e ricerca ripetuta sullo stesso periodo.

**Punto di ripresa.** Verificare su dati nuovi se il beneficio sopravvive mantenendo identica la componente attiva in quantità, isolando la liquidità della quota indice e simulando gli stessi giorni di ritardo. Prima di considerare un cambio occorre che il vantaggio resista anche senza il mese migliore.

[Revisione principale](revisione/README.md) · [Revisione condizionata](revisione_condizionata/README.md) · [Conto](verifica_conto/README.md) · [Riconciliazione supplementare](verifica_conto/condizionato/totali.csv) · [Impronte](privati.sha256)
