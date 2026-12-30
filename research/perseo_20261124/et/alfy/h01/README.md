# Alfy · ALFY-01H e ALFY-02C EXPERIMENTAL · H1

30 dicembre 2026 · [Piano prima dei calcoli](https://github.com/AM1975MA/Test/blob/d8bf0e9519e83703c750f8f7e63428889fa90c0c/research/perseo_20261124/et/alfy/h01/PIANO.md) · [Punteggi G2](https://github.com/AM1975MA/Test/blob/9c5bb2fff19d2c7fc963764118efbe0f075a8c25/research/perseo_20261124/et/alfy/g01/README.md) · [Diagnosi aggiuntiva](FOCUS.md) · [Tabella per importo](results/Alfy_Ordini.csv) · [Verifiche principali](results/primary.csv)

**Conservare il riferimento di un milione di ADV21.** L'estensione a 500.000 aggiunge candidati, ma nessuna delle 12 differenze principali dopo i costi è significativa. Il caso TR a 21 sedute dipende da pochi episodi e da ETF legati alla blockchain. La direzione positiva degli USA a 5 sedute resta da verificare su un periodo nuovo. Le 12 condizioni documentali di G2 sono ancora aperte. ALFY-02 ufficiale e ALFY-03 rimangono sospesi.

## Il confronto fra le due soglie

Misuriamo per ogni data la differenza tra i rendimenti medi dei primi dieci previsti con 500.000 e quelli previsti con un milione. Ciascun gruppo sostiene il costo di un'operazione completa per strumento. Un punto base (pb) corrisponde allo 0,01%. Le cifre sono medie per segnale, senza capitalizzazione. L'ordine di riferimento è 1.000 in valuta locale per ETF. Si impiegano gli stessi giorni per le due soglie. Il confronto non usa i rendimenti medi di due universi diversi come termini di sottrazione.

| Mercato | Sedute | Ricerca, pb | Date | Intervallo al 95% in pb | Restrittivo, pb | Date |
|---|---:|---:|---:|---:|---:|---:|
| TR | 5 | +1,63 | 261 | −14,13 a +17,39 | +1,96 | 269 |
| TR | 21 | +39,34 | 61 | −32,13 a +110,82 | +9,54 | 64 |
| USA | 5 | +11,35 | 198 | −6,36 a +29,05 | +12,03 | 197 |
| USA | 21 | −6,98 | 42 | −59,05 a +45,09 | −28,30 | 47 |
| EU | 5 | −7,95 | 257 | −23,78 a +7,87 | +3,14 | 268 |
| EU | 21 | +19,62 | 59 | −26,94 a +66,17 | +1,40 | 59 |

Gli intervalli riguardano il campione di ricerca. Il filtro restrittivo esclude ulteriori finestre esposte a prezzi corretti ed eventi incerti. Per ciascun confronto principale servono tutte e dieci le osservazioni future e almeno otto stime dello spread per gruppo. Si fa la media degli strumenti coperti. Nessun recupero di costi mancanti con valori futuri o pari a zero.

### Il caso TR a 21 sedute

- La nuova soglia porta in media 3,94 ETF su dieci sotto il milione. Nelle 67 date complete il vantaggio lordo è +51,42 pb. A parità di classifica stimata a 500.000, sostituire i titoli più liquidi con i nuovi entranti contribuisce per +42,89 pb. Il resto deriva dal diverso ordinamento e universo dei titoli più liquidi.
- Nelle 61 date con copertura dei costi almeno otto su dieci, lo scarto lordo è +48,34 pb considerando tutti i nomi. Diventa +37,41 pb limitandosi ai titoli con stime. La differenza stimata dei costi è −1,93 pb. Il saldo è +39,34 pb con t di 1,10 e p grezzo di 0,275. La mediana è +8,62 pb. La soglia inferiore prevale in 31 casi su 61.
- Richiedere dieci spread disponibili in entrambe le selezioni restringe il campione a 26 date e produce +107,87 pb. Il sottocampione è diverso e l'analisi è descrittiva. Il filtro restrittivo a otto spread dà +9,54 pb. La stima cambia molto in funzione delle osservazioni incluse.
- I tre scarti positivi maggiori sono quelli delle decisioni dell'11 febbraio 2025, 13 aprile 2026 e 9 ottobre 2024. Omettendo queste tre date rimangono +0,14 pb su 58 date. In STRESS la rimozione delle tre date migliori della rispettiva serie lascia −8,09 pb. [Robustezza](results/robustness.csv) e [confronto per anno](results/annual.csv).
- Due strumenti hanno contribuito al differenziale sia attraverso i rialzi catturati sia attraverso i ribassi evitati. I contributi contabili di IE00BMDKNW35 e IE00BGBN6P67 sono rispettivamente +30,61 e +10,22 pb. Tolti entrambi dalle due classifiche e inseriti i successivi classificati, il differenziale sulle 60 date confrontabili passa da +35,68 a +2,09 pb. La mediana diventa −32,67 pb. Sul campione più restrittivo passa da +9,54 a +4,49 pb su 64 date. La diagnosi è successiva alla lettura dei risultati. I punteggi non sono riaddestrati. La cancellazione delle date migliori e quella dei due nomi si sovrappongono, quindi gli effetti non sono sommabili. [Risultati della sostituzione](results/focus.csv).

## Quanto incide l'importo

Questa seconda misura pone una domanda diversa. Il vantaggio lordo dei primi dieci rispetto alla media lorda della propria sezione copre una compravendita completa? Facciamo pagare i costi ai soli titoli scelti. La media del mercato rappresenta un riferimento statistico. È prudenziale lasciarla senza costi. Per TR a 21 sedute, soglia 500.000, le 65 date di ricerca coperte danno +95,91 pb prima dei costi, contro +34,42 pb nelle 65 date coperte del campione più restrittivo. Le due serie possono differire per date e titoli. Non confrontare due colonne di questa tabella per dedurre l'effetto del cambio di soglia.

| EUR per ETF | Spese fisse, pb | Margine, pb | Margine restrittivo, pb | Restrittivo con impatto elevato, pb |
|---:|---:|---:|---:|---:|
| 250 | 80 | −13,79 | −73,20 | −74,94 |
| 500 | 40 | +26,21 | −33,20 | −35,66 |
| 1.000 | 20 | +46,21 | −13,20 | −16,67 |
| 2.000 | 10 | +56,21 | −3,20 | −8,11 |
| 5.000 | 4 | +62,21 | +2,80 | −4,97 |
| 10.000 | 2 | +64,21 | +4,80 | −6,18 |

- Scenario di una spesa per lato pari a 1 EUR in TR, 1 EUR convenzionale in EU e 1 USD convenzionale in USA. Per TR consideriamo anche 2 EUR per lato. [Trade Republic Italia](https://traderepublic.com/it-it?openModal=pricing-scheme) distingue le due condizioni. Sono scenari costanti applicati alla storia. Non è stato osservato il costo addebitato al singolo cliente. Nessuna ipotesi di piano di accumulo o di vantaggi fiscali.
- Stimiamo uno spread intero Abdi–Ranaldo dalle 21 coppie precedenti la decisione, inclusa t, per coprire entrata e uscita. Aggiungiamo 20.000 volte il costo fisso per lato diviso per l'importo. La spesa fissa sostituisce i 5 pb convenzionali precedenti. Si annulla fra due soglie a importo uguale. Impatto aggiuntivo per lato pari a 0,10 o 0,50 volte la volatilità giornaliera storica a 21 sedute per la radice della quota di ADV. Si tratta di sensibilità non calibrate. Scenari separati di 15 e 30 pb per lato su tutte le date complete.
- Su TR a 500.000 e 21 sedute il 93,1% dei 700 segnali individuali ha uno spread stimato. Il 56,6% delle stime disponibili è troncato a zero. Il margine di +46,21 pb ha t di 0,77 e diventa −20,34 pb togliendo i tre risultati migliori di questa specifica serie. Nei due filtri, l'importo teorico di pareggio senza impatto varia da circa 302 a 2.942 EUR. È troppo instabile per fissare la dimensione dell'ordine.
- Per quantità indivisibili si prende la parte intera di (budget meno una commissione) diviso la chiusura di t. Con 1.000 EUR il controvalore pianificato occupa in media il 97,4% del budget, prima delle spese. Tra gli ordini non nulli con apertura nota, circa il 19% supera il budget all'apertura successiva con la stessa quantità. È una verifica separata, non modifica a posteriori le quantità o il campione.
- [Differenze per importo](results/sized_pair.csv) · [Confronti con media e momentum](results/contrasts.csv) · [Tutti gli scenari](results/sizes.csv).

## Liquidità oraria e disponibilità dei dati

Dai registri di Deutsche Börse si ricavano 163.822 coppie mensili ISIN-fasce valide. Sono disponibili 80 tabelle iXLM su 83. Settembre, ottobre e novembre 2021 restano vuoti. Usiamo l'ultimo mese concluso da almeno 32 giorni, con età massima di 100 giorni. La convenzione non dimostra l'orario reale di pubblicazione. Euro esplicito quando presente, altrimenti solo ISIN univoci e controllo sulle sole osservazioni in euro esplicito.

Nel campione TR mensile a 500.000 il confronto fra le 09:00–09:30 e le 15:30–16:00 riguarda 670 coppie su 700. Le medie per data passano da 28,11 a 24,89 pb. Nel 74,6% delle coppie il costo del mattino è superiore. Per i soli nuovi titoli sotto il milione lo scarto medio è +3,99 pb. [Deutsche Börse](https://cashmarket.deutsche-boerse.com/cash-en/trading/etfs-etps/xetra-liquidity-measure-etfs) misura un'operazione di andata e ritorno su 100.000 EUR. Le fasce orarie sono medie mensili di Xetra. Non stimano la singola asta, l'esecuzione di Trade Republic o un ordine da 1.000 EUR. Le due misure non sono sommate. Non è stato spostato il segnale al pomeriggio. Nessun equivalente intraday USA nei dati disponibili. Per estendere il controllo servirebbero quotazioni storiche come [NYSE Daily TAQ](https://www.nyse.com/data-products/catalog/daily-taq) e dati della specifica sede operativa.

## Limiti e condizioni per riaprire la decisione

Punteggi G2 bloccati, media dei ranghi Ridge e LightGBM sul residuo PCA. Decisione alla chiusura e rendimento fra aperture t+1 e t+1+H con flussi registrati. Storico fuori campione originario da dicembre 2020 a ottobre 2026, già esaminato in G2. Classifiche formate prima di accedere agli esiti. Cloni, quarantena retrospettiva di FRAK, WBND, FFR e BTF, calendario, purging ed embargo sono quelli di G2. TR è una selezione storica Xetra ampiamente sovrapposta a EU. Dati di revisione, cessazioni, dividendi e frazionamenti restano incompleti.

Controllo iniziale di G2 con 24 prove di replica superate e controllo aggiuntivo su cammini casuali con 100 repliche per orizzonte e otto verifiche senza esiti significativi. I 16 test autonomi di H1 verificano coerenza interna. Le tre famiglie di 12 confronti usano t Newey–West a tre ritardi e Holm bilaterale al 5%. Minimi p corretti di 1,000 per le soglie dopo costi, 0,568 per i costi uniformi e 0,794 per le sostituzioni. Le altre statistiche sono descrittive. USA settimanale a 500.000 mostra +11,35 pb contro il milione e +12,03 pb in STRESS, ma i margini rispetto alla media lorda della propria sezione sono negativi a 1.000 per ordine. Non è un vantaggio economico confermato.

Prossimo controllo utile su dati nuovi, dopo aver riconciliato gli eventi. Conservare separatamente i due ETF blockchain come diagnosi, registrare bid, ask, profondità e sede per lo stesso importo e confrontare le esecuzioni alle stesse scadenze. Nessuna modifica operativa sulla base di questo campione. [Replica e dizionario](REPLICA.md).
