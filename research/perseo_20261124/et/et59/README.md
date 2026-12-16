# Perseo · Perché EU cambia così poco

**ET59–62B · 16 dicembre 2026 · Ricerca storica su F7**

**La calibrazione locale migliora il conto EU in un solo episodio.** A giugno 2023 evita una sostituzione sfavorevole. Nei 58 mesi esaminati il rendimento annuo composto passa dal 23,00% al 24,27% con il calendario esteso. Il riferimento storico resta al 23,79%. Il vantaggio rispetto a quest'ultimo è di 0,49 punti annui. Le previsioni locali non risultano più accurate. **UNICA resta invariata.**

## Il confronto sui tre panieri

CAGR del conto nativo F7, gennaio 2022 – ottobre 2026. Si usano gli stessi pesi per ruolo, le stesse protezioni, 15 punti base per lato e 1 unità per ordine. La lettera F indica il calendario storico, D quello che richiede soltanto i modelli giornalieri effettivamente usati. Il numero indica la dimensione del catalogo europeo. I 32 strumenti aggiunti sono quotati su Xetra e includono esposizioni globali e tecnologiche.

| Configurazione | USA | EU | TR |
|:--|--:|--:|--:|
| F159 · storico | 46,73% | 23,79% | 41,47% |
| F191 · ampliato | 39,85% | 23,79% | 35,89% |
| F191 · senza ripetizioni EU/TR in stima | 39,85% | 23,79% | 35,89% |
| D191 · calibrazione mista | 46,73% | 23,00% | 38,56% |
| D191 · calibrazione locale | 46,73% | **24,27%** | 37,42% |

TR indica Trade Republic. I valori sono simulati, al netto degli attriti indicati e prima delle imposte. I conti dal 2020 partono da 10.000 unità ciascuno e sono separati per mercato. Sul periodo completo il CAGR europeo è 19,85% con F159 o F191, 19,31% con D191 e 20,18% con D191 locale. Le ultime aperture del 2 novembre 2026 chiudono il ciclo di ottobre.

## ET59 · Che cosa ha sbloccato i due cambi europei

Il calendario esteso porta da 28 a 40 le date europee valutabili nel periodo principale. A parità di previsioni D191 e storia completa, consentire le date aggiuntive genera 10 proposte EU in più e **zero sostituzioni in più**. Lo stesso confronto genera 15 proposte in più negli USA e 13 in TR, sempre senza cambiare i piani finali.

I due cambi europei avvengono in date già ammesse. Sono i cinque casi maturati prima dell'avvio ordinario della stima a rendere possibile la correzione. Vanno da ottobre 2021 ad aprile 2022. F7 richiede almeno otto casi locali e dodici mesi complessivi, un margine corretto positivo e una probabilità di successo superiore al 50%.

| Data | Casi EU prima e dopo | Mesi complessivi | Decisione con la storia completa |
|:--|--:|--:|:--|
| 1 feb 2023 | 4 → 9 | 8 → 15 | XDWT al posto di EXV3 |
| 1 giu 2023 | 7 → 12 | 13 → 20 | EEPG al posto di IBCJ |

Il primo cambio, verso uno degli ETF aggiunti, ha avuto un esito relativo positivo. A giugno la probabilità mista era 51,04%, quella locale esattamente 50,00%. La regola stretta ha escluso la seconda sostituzione nella prova locale. Il rendimento relativo della coppia equiponderata, al netto del costo convenzionale, è stato rispettivamente +1,49 e −3,59 punti logaritmici. Il conto nativo applica pesi e protezioni propri.

## ET60 · La capacità predittiva

MIX usa per metà la correzione locale e per metà quella di tutti i mercati, che comprende anche quello locale. LOCAL usa solo la storia del mercato interessato. I test OUT e BAL usano rispettivamente i mercati esterni aggregati e la media a pesi uguali delle tre correzioni. A monte l'apprendimento resta condiviso.

| Proposte EU con esito noto | Successi | Brier misto | Brier locale |
|:--|--:|--:|--:|
| F191 | 5 su 15 | 0,2411 | 0,2453 |
| D191 | 8 su 26 | 0,2435 | 0,2445 |

Il Brier misura l'errore delle probabilità. Un valore più basso è migliore, 0,25 è il riferimento di una previsione sempre al 50%. Delle 27 proposte D191 calibrabili una manca dell'esito. Anche l'errore quadratico del margine aumenta passando alla sola storia locale. Il beneficio di conto deriva da una decisione sulla soglia.

In EU, rispetto a D191 misto, il vantaggio locale è +1,27 punti annui, +1,21 a costi maggiorati e +0,80 con una seduta di ritardo. Il calo massimo rimane 18,86%. Eliminando i tre contributi mensili migliori restano appena +0,008 punti logaritmici annualizzati. Negli USA il confronto è invariato e in TR perde 1,14 punti annui.

## ET61 · Quanto pesa lo stesso ETF in due panieri

139 dei 159 ISIN di partenza e tutti i 32 aggiunti compaiono anche in TR. Tra le 148.753 coincidenze per ISIN, origine e scadenza, 138.914 entrano almeno una volta nelle finestre di stima. Di queste, 88.590 hanno lo stesso rendimento a 21 sedute entro la tolleranza fissata. Nessuna ha tutte le caratteristiche uguali, perché il rango e il rischio sono misurati rispetto al paniere di appartenenza. Per i 76 ticker USA manca un ISIN nella mappa storica. L'analisi di identità riguarda EU e TR.

Abbiamo eliminato dalla stima dei ranghi solo la seconda osservazione TR, conservando i titoli valutabili. Cambiano quattro proposte EU e tre USA, ma nessuna decisione finale in quei due mercati. In TR cambia un solo piano, con −0,002 punti di CAGR. I tre controlli con rimozioni casuali di pari numero danno risultati variabili. La duplicazione non spiega il blocco europeo in questa prova.

## ET62 e 62B · Perché EU influenza gli altri mercati

Aggiungere il catalogo con i coefficienti precedenti lascia invariate le scelte USA e TR. Cambiando in sequenza le stime del ranking, della coppia e poi la storia della calibrazione, le variazioni di CAGR sono le seguenti, in punti annui.

| Passaggio | USA | EU | TR |
|:--|--:|--:|--:|
| Catalogo | 0,00 | 0,00 | 0,00 |
| Ranking condiviso | 0,00 | 0,00 | −2,60 |
| Modello di coppia | 0,00 | 0,00 | +1,49 |
| Storia della calibrazione | −6,88 | 0,00 | −4,48 |
| Totale F191 meno F159 | −6,88 | 0,00 | −5,59 |

I contributi dipendono dall'ordine di sostituzione. Per capire l'ultimo passaggio abbiamo provato tutte le otto combinazioni delle storie dei tre mercati, tenendo ferme le proposte F191. La nuova storia **statunitense** basta a riprodurre le tre variazioni USA e quella TR del 4 dicembre 2023. L'ampliamento europeo ha cambiato, tramite le stime condivise, anche quali proposte USA passate alimentano la correzione.

| Data USA | Cambio | Soglia decisiva prima e dopo |
|:--|:--|:--|
| 3 gen 2024 | FDN → XLE | Margine da −1,25 a +0,08 punti log |
| 4 nov 2024 | PALL → EDV | Probabilità dal 49,00% al 53,91% |
| 4 feb 2025 | UNG → XBI | Probabilità dal 47,13% al 51,58% |

La seconda variazione TR, il 2 luglio 2026, passa invece per ranking e stima di coppia. Nella verifica D191 i due cambi EU di febbraio e giugno dipendono dall'aggiunta della storia EU anticipata. Una sola combinazione intermedia, con la storia anticipata EU e TR, cambia anche marzo. L'effetto sparisce includendo gli USA.

## Conclusione e limiti

**Nessuna promozione.** Il limite europeo osservato è la scarsità di esiti utili alla calibrazione e la loro influenza sulle soglie. Il controllo dei duplicati ha effetti trascurabili sul conto EU. Prima di cambiare il modello conviene verificare su nuovi mesi le stesse proposte con calibrazione mista e locale affiancate, registrando la previsione prima dell'esito.

Le 35 configurazioni principali per mercato includono piani identici. Le 16 combinazioni per mercato di ET62B sono un approfondimento successivo. Tra i 33 confronti principali, 18 hanno differenze costanti. Per tutti gli altri gli intervalli simultanei al 95% includono lo zero, con 12.000 ricampionamenti mensili appaiati per ciascuna lunghezza di blocco di 3, 6 e 12 mesi. Per EU locale contro misto D191 la fascia a sei mesi va da −2,11 a +4,17 punti log annualizzati. Lo storico è già stato esplorato. Restano i limiti relativi a composizione passata dei panieri, revisioni e prezzi eseguibili. Nessun ordine reale.

## Verifiche e materiali

Una seconda esecuzione in una cartella separata ha riprodotto tutte le 104 tabelle con identica impronta SHA-256, compreso il controllo aritmetico aggiuntivo delle soglie. Anche l'archivio privato degli ordini coincide. Le 60 verifiche rispetto ai conti ET55 danno uno scarto massimo inferiore a 0,000000005 unità. Le dodici verifiche degli estremi ET62B coincidono su tutti e tre gli scenari. È un controllo di riproducibilità interno.

Per la replica partire dalla directory tecnica research/perseo_20261124/et con gli input privati indicati in et55/inputs.sha256. Ripristinare gli archivi con il comando di ET55 e completare prima la replica ET55. Usare lo stesso ambiente Python 3.12.16 con pandas 2.2.3, NumPy 2.3.5 e SciPy 1.17.0.

~~~bash
python et55/restore.py /percorso/archivi
bash et55/replica.sh
bash et59/replica.sh
~~~

Lo script verifica le impronte delle tabelle e del pacchetto privato. Concatenare i CSV gzip suddivisi per suffissi in ordine alfabetico, leggendo ogni intestazione una sola volta per parte. I file thresholds e threshold_terms riconciliano aritmeticamente margine e probabilità alle quattro date F sensibili alla calibrazione. La directory work contiene intermedi rigenerabili. Le otto date di calendario EU disallineate segnalate nel log restano escluse dalla generazione della previsione alle rispettive date.

[Protocollo iniziale](https://github.com/AM1975MA/Test/commit/12c2a85433f206b731a1a3a910f3c4d9f3074747) · [Estensione successiva ET62B](https://github.com/AM1975MA/Test/commit/2cc870a5053cb263540d6222ed9c8dfe14c327fd) · [Tabelle e codice su Test](https://github.com/AM1975MA/Test/tree/199ef3a77012908e66df4c1efa8ea24a4003e061/research/perseo_20261124/et/et59) · [Base ET55](https://github.com/AM1975MA/Test/tree/e00ae74848ec40ce6d7b12889f3a395113084b85/research/perseo_20261124/et/et55).

Nel materiale tecnico, availability distingue le date, proposals e plans ricostruiscono scelte e soglie, predictive confronta le previsioni comuni, use misura le osservazioni effettivamente impiegate. Le serie giornaliere e gli ordini senza prezzi di fonte sono in tables. La colonna account dei file aliases identifica i piani che condividono la stessa simulazione. I file source e shapley riguardano ET62B. In masks gli indici 1, 2 e 4 rappresentano USA, EU e TR. La sigla F7 nella sola tabella delle combinazioni indica la maschera completa.

Si riutilizzano gli archivi verificati di ET55, inclusi i prezzi storici già acquisiti. Nessun aggiornamento delle quotazioni in questo ciclo. [Provenienza e limiti dei dati](https://github.com/AM1975MA/Test/blob/e00ae74848ec40ce6d7b12889f3a395113084b85/research/perseo_20261124/et/et46/Fonti.md).

Data: Bigdata.com daily ETF prices, ex-date distributions and daily FX rates (retrieved Dec 15, 2026). **[Powered by Bigdata.com](https://bigdata.com)**

This output is for informational and research-assistance purposes only. It does **not** constitute investment, legal, tax, accounting, or other professional advice, and it is **not** a recommendation to buy, sell, or hold any security or instrument or to pursue any strategy. Information may be incomplete, estimated, delayed, or inaccurate. Past performance does not guarantee future results. Verify material facts independently and consult qualified advisors before making decisions.
