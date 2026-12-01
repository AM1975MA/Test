# Perseo U83 · Come pesare i due ETF di Trade Republic

**Scelta di ricerca.** Congelare U76 con la ponderazione TOTALE come candidata TR per la verifica prospettica. Aggiunge 5,27 punti di CAGR al riferimento U76 e migliora il massimo drawdown di 0,95 punti. Genera quasi lo stesso risultato se si congela il calendario delle operazioni del genitore. Mantenere U44 nel confronto perché su TR il suo drawdown storico è minore. L'Europa offre poco sostegno alla regola. Gli USA hanno un rendimento migliore con una perdita massima più profonda nel replay integrale.

## La regola

Ogni mese si parte dai due strumenti che Perseo propone effettivamente nel mercato, incluse le repliche dei leader USA. Si osservano le 63 sedute locali precedenti l'ordine. Per ciascun ETF si sommano il log-rendimento dalla chiusura precedente all'apertura e quello dall'apertura alla chiusura. Ciascuna componente giornaliera è limitata a ±0,10. Sono necessarie almeno 50 osservazioni comuni valide. L'ETF con somma superiore riceve 2/3 del capitale della coppia e l'altro 1/3. Coppie non distinte, dati insufficienti e parità mantengono il peso originario. Il conto completo ricalcola veto, protezioni, quantità, ordini e costi. Il capitale effettivamente investito nei due ETF può quindi discostarsi dal peso del piano.

## Conti comparabili

Dal 2 gennaio 2020 all'apertura del 13 novembre 2026. Capitale iniziale 10.000, 15 punti base per lato più 1 per ordine, prima delle imposte. Ciascuna cella indica CAGR / massimo drawdown alle aperture. I portafogli USA sono nella valuta del conto USA, quelli europei e TR in EUR. U44 è il riferimento storico già pubblicato con le sue convenzioni di esecuzione. U76/U78 sono i controlli appaiati per attribuire l'effetto alla nuova regola.

| Paniere | U44 storico | Genitore | U83 integrale | U83 con calendario del genitore |
|---|---:|---:|---:|---:|
| USA · U76 | 44,95% / −22,35% | 44,93% / −25,50% | 47,49% / −27,88% | 47,08% / −24,29% |
| Europa · U76 | 25,34% / −25,64% | 21,74% / −32,18% | 21,44% / −32,85% | 21,39% / −32,23% |
| TR · U76 | 24,85% / −26,95% | 22,38% / −32,26% | **27,65% / −31,31%** | **27,56% / −31,11%** |
| TR · U78 | 24,85% / −26,95% | 24,10% / −32,26% | 27,87% / −31,31% | 28,22% / −31,11% |

A 30 punti base per lato più 1 per ordine, U76 TR passa dal 16,97% al 22,06% di CAGR. U78 TR passa dal 18,61% al 22,24%. Nel breve intervallo dal 1º luglio al 13 novembre 2026 U76 TR passa da −6,35% a −7,03% di rendimento cumulato e U78 TR da −5,13% a −5,46%. Il drawdown nel medesimo intervallo migliora rispettivamente da −16,10% a −15,81% e da −15,01% a −14,39%. [Conti](results/CONTI.csv) · [Controllo con ordini del genitore](results/CALENDARIO_FISSO.csv) · [Confronti U44](../u75/SINTESI.csv)

## Quale decisione genera il vantaggio

Su U76 TR, fra le 71 coppie con due ETF distinti, passato sufficiente, segnale valido e due aperture finali osservate, il segnale favorisce il migliore a consuntivo 41 volte (57,75%). Lo scarto medio fra ETF favorito e sfavorito è +2,33 punti di log-rendimento mensile prima di pesi e costi. Su U78 TR sono 40 su 71 (+1,84 punti), su USA 49 su 82 (+2,24) e su Europa 37 su 71 (+0,53). La stima riguarda una scelta binaria all'interno di due ETF già selezionati. [Esiti per coppia](results/DIREZIONE.csv)

Su U76 TR la scala dei pesi dà CAGR del 22,38% a 50/50, 24,14% a 55/45, 25,62% a 60/40 e 27,65% a 66,7/33,3. Favorire sistematicamente il primo ETF dà il 22,55%, favorire il secondo il 24,82%, invertire il segnale il 19,13%. Su U78 TR la stessa progressione è 24,10%, 25,27%, 26,37% e 27,87%. I pesi intermedi su TOTALE e i controlli di posizione sono stati definiti dopo aver individuato il risultato.

Il conto indipendente a calendario bloccato usa le date di ribilanciamento e stop del genitore e prezzi di esecuzione osservati nel suo replay. Ridistribuisce solo i pesi di una coppia effettivamente detenuta, con capitale, quantità e commissioni propri. Su U76 TR dà 27,56% in direzione del segnale e 16,57% invertendolo. Ricostruendo l'originale senza ponderazione, l'errore massimo sui quattro conti e i due costi è inferiore a 0,000003 unità monetarie. Il test condiziona l'analisi alle decisioni storiche del genitore. [Protocollo di attribuzione](ATTRIBUZIONE_ORDINI.md)

## Dipendenza da anni, mesi e strumenti

Su U76 TR la strategia migliora in cinque dei sette periodi annuali, compreso il 2026 parziale. Fino a fine 2025 il CAGR passa dal 16,52% al 20,04%. I 56 mesi con differenziale netto positivo includono novembre 2026 parziale. Ci sono 26 mesi negativi e uno con differenza trascurabile. Neutralizzando i due mesi migliori, dicembre 2023 e aprile 2026, restano +3,38 punti di CAGR, oppure +1,88 punti sulla base U78. [Differenze mensili e intervalli](results/INTERVALLI.csv) · [Risultati annuali](results/ANNI.csv)

I due maggiori contributi incrementali U76 TR vengono da VanEck Gold Miners e VanEck Semiconductor. Neutralizzando entrambi restano +2,86 punti di CAGR. Ogni contributo deriva dal profitto giornaliero dello strumento, inclusi gli scambi al prezzo di stop, e viene concatenato in unità di log-rendimento. Le commissioni sono attribuite separatamente. La neutralizzazione misura la concentrazione del risultato a ordini osservati. [Attribuzione per ETF](results/ATTRIBUZIONE_ETF.csv)

Il bootstrap appaiato usa 30.000 estrazioni, blocchi circolari di sei mesi e gli 82 cicli completi. Per U76 TR l'intervallo individuale al 95% della differenza di CAGR è da +0,11 a +11,57 punti. Con correzione Bonferroni per i quattro confronti TOTALE va da −1,02 a +14,07 punti. Su U78 TR il singolo intervallo è da −0,64 a +8,53 punti. Entrambe le versioni TR osservano praticamente gli stessi mercati e mesi. Il ventaglio di modelli studiati su questi anni è più ampio della correzione a quattro confronti. Sul precedente 2019 sono valutabili sette coppie USA, sette EU e solo due TR. Il segnale complessivo sceglie il vincitore in 3, 5 e 0 casi rispettivamente. L'assenza di una serie completa delle ammissioni storiche al broker limita l'interpretazione operativa dell'universo TR. [Prova 2019](results/ESTENSIONE_2019.csv)

## Due ipotesi distinte

**Trasferire più in profondità il ranking USA.** Cercare una replica dei leader statunitensi dal terzo al decimo posto quando non si possono replicare i primi due peggiora i conti U76 EU e TR. I CAGR scendono rispettivamente dal 21,74% al 14,22% e dal 22,38% al 18,48%. Il controllo USA riproduce U76. [Sostituzioni e risultati](results/REPLICHE.csv)

**Ampiezza del mercato.** Nel 2020 su TR il segnale di tendenza a 63 sedute ha mediamente 740 strumenti con entrambe le chiusure, su 1.846 colonne. Nel codice storico i confronti senza dati rientrano nel denominatore e pesano come esiti falsi. Usare il denominatore osservabile per i quattro indicatori di ampiezza cambia lo stato della scala macro in 247 sedute TR su 1.751. Il CAGR U76 TR passa da 22,38% a 22,85% e il drawdown da −32,26% a −32,42%. Aggiungere 250 colonne sempre vuote cambia la scala originaria su 73 sedute TR. La misura corretta mantiene la stessa scala su tutte. Il controllo riguarda la costruzione del segnale macro. È stato valutato separatamente dal segnale sui pesi. [Dati e placebo](results/DENOMINATORI.csv)

## Fonti e riproduzione

L'ipotesi di separare giorno e notte prende spunto da Lou, Polk e Skouras (2019), che studiano rendimenti overnight e intraday su strategie azionarie. Il test sugli ETF e la regola di allocazione sono propri di Perseo. [Studio degli autori](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf)

Il ramo include 71 replay completi e 20 troncati al 15 giugno 2023, ciascuno a due livelli di costo. Il taglio controlla previsioni, ordini e patrimonio per SCALA, SEDUTA, TOTALE, ADATTIVA ed ENTRAMBE nei quattro conti. Questi controlli verificano l'ordine temporale degli input archiviati. La loro disponibilità presso il fornitore e il broker nel giorno storico resta documentata solo parzialmente. Il file di audit ricostruisce da prezzi e ordini i patrimoni dei replay completi. [Audit](results/AUDIT.csv) · [Confronti sui prefissi](results/PREFISSI.csv)

Per ripristinare i 1.957 file CSV dei replay, installare Python e zstandard ed eseguire il comando seguente dalla cartella U83. L'inventario verifica SHA-256 del CSV decompresso. I 21 volumi contigui di REPLAY vengono letti automaticamente. Le quantità degli ordini, i candidati, le motivazioni, i tempi di stima, gli ordini e i NAV si possono consultare separatamente. Le due serie di replay del conto a calendario bloccato sono in NAV_FISSO.csv.gz e ORDINI_FISSI.csv.gz.

```bash
python archivio.py restore results /percorso/risultati_u83
```

Per ricalcolare i replay usare la stessa radice dati di U81, con review_src, u45_panieri, u47_robustezza, gli input U76 e work78 per COMPACT125. Il programma riproduci.py guida i 71 replay, i 20 troncati e le elaborazioni di sintesi. La specifica iniziale e le estensioni successive alla prima lettura sono separate nei documenti di protocollo e nella storia del ramo. [Protocollo iniziale](PROTOCOLLO.md) · [Riproduzione U81](../u81/RIPRODUZIONE.md)
