# ET176 A–E · 20 dicembre 2026 · Vantaggio relativo e debolezza congiunta

Mandato accettato nella chat ETF dopo ET175. 1. Prevedere il vantaggio netto fra i due titolari. 2. Ridurre l'esposizione quando peggiorano entrambi. 3. Valutare il CAGR prima per ciascuna azione, poi insieme. Base 6cea646362dc94825d029586416dbd98ef46ab01. ET114–117 prevedevano vincitore e rinforzo, ET174 M2 sottraeva due previsioni marginali, ET175 studiava le inversioni e Q2 un allarme sul gruppo. Questa prova impara direttamente lo scarto e limita l'allarme ai due ETF. Storico di sviluppo già studiato. Nessuna modifica operativa né riapertura di phase1, V01 o selezioni casuali.

## A · Stima mensile dello scarto e margine dopo gli attriti

Stessa regola separata per USA, EU e TR. Input et176/inputs.sha256. Sui 34 piani P01 di ciascun paniere da gennaio 2024 a ottobre 2026 stimare il rendimento semplice del compagno meno quello del favorito UNICA, fra le due aperture P01. Formazione espansiva per trimestre dal 2022, soltanto esiti completi validi con apertura finale anteriore al trimestre. Ciascun mese ha lo stesso peso. Usare le coppie tra famiglie diverse dei primi venti rappresentanti per posizione e dei due F7, pesate uguali nel mese. Requisiti di disponibilità ET175. Le previsioni correnti prescindono dalla validità degli esiti futuri.

Regressione ridge antisimmetrica, senza intercetta, penalità 0,25 per la somma dei quadrati dei coefficienti aggiunta all'errore quadratico medio. Dividere per media quadratica delle colonne del solo passato. Per ogni ETF usare z5, z20, z50, log σ40 e log rapporto di volatilità ET175, differenza tra velocità log a 5 e 15 sedute precedenti divisa per σ40, probabilità di coda totale p + down e segno condizionato ET119, intensità approssimata da probabilità totale × σ40 × √21 e sua componente orientata moltiplicata per 2 × segno − 1. Regressori dati da differenze e dalle stesse differenze moltiplicate per la correlazione dei 40 ultimi rendimenti log (zero se indefinita).

Trasferire dieci punti della massa della coppia nella direzione prevista solo se il vantaggio supera 4 × 0,0015 + 4 / (0,10 × patrimonio UNICA all'ultima apertura già nota). La soglia stima vendita, acquisto e ritorno su un decimo di patrimonio, senza anticipare massa effettiva, stop o compensazione ordini. Nel conto si addebitano soltanto costi effettivi simulati. Entrambi gli slot devono essere attivi. Scadenza al piano nativo successivo, ritorno ai pesi UNICA sui piani extra TR. Se dati assenti nessun trasferimento. Confronti di errore quadratico contro zero e M2 ET174. Misurare decisioni, direzione giusta e superamento del costo stimato.

## B · Debolezza simultanea

Dal primo piano P01 valutare ogni cinque sedute locali, ricominciando al cambio della coppia o del piano nativo, inclusi i piani extra. Per ciascun ETF la media log giornaliera delle ultime cinque sedute deve essere negativa e minore di quella delle quindici precedenti. Servono 21 chiusure finite positive, ultima con volume positivo e almeno 18 con volume positivo. Usare solo le chiusure disponibili alla data nota del piano e poi sino alla seduta D2 precedente. In assenza di dati nessuna azione.

Quando entrambi peggiorano, dimezzare l'esposizione residua per le successive cinque sedute al massimo, fino al prossimo controllo o piano. Il resto va in liquidità. Allarmi consecutivi prolungano il taglio senza moltiplicarlo. Usare l'intervento sul moltiplicatore del motore Q, senza cambiare selezione, stop o rientri. Descrivere perdite di UNICA e dei due ETF nelle finestre con e senza allarme.

## C · Prova fattoriale dei conti

Congelare previsioni, soglie, finestre e impronte prima di valutare. Simulare prima UNICA, F7, A e B, poi AB con le stesse scelte. Q D2 dal 2020 con riserve di ET175, ordini e cassa ricalcolati. 2 gennaio 2024–2 novembre 2026, 34 mesi, CAGR effettivo su 365,2425 giorni netto degli attriti prima delle imposte, massimo calo alle aperture. Base 15 pb per lato più 1 per ordine, stress costo 30 pb, ritardo una seduta, congiunto entrambi più 10 pb sugli stop. Segnali fissi negli stress, anche in AB. Riconciliare con Q e ET175, tolleranze 1e−7 su conto e ordini e 1e−10 su pesi.

## D · Interazione e robustezza

Misurare ΔCAGR in punti su UNICA, AB meno ciascuna variante e interazione AB − A − B + UNICA. Riportare calo, costi, ordini, esposizione, anni e primi 24 mesi. In base ricalcolare ogni variante omettendo una singola azione A o finestra B alla volta. Controllare anche il risultato senza i tre migliori mesi relativi.

Famiglie separate per errori quadratici di A rispetto ai due controlli, vantaggi dei tre conti rispetto a UNICA, due effetti marginali e interazione. Rendimenti log mensili annualizzati, mesi comuni, blocchi circolari sincronizzati, 12.000 repliche con seme 20261212, massimo standardizzato assoluto al 95% con blocchi di sei mesi e sensibilità a 3 e 12. Sotto 24 osservazioni o a varianza nulla solo descrizione.

## E · Decisione

Per candidare una modifica occorrono azioni effettive e ΔCAGR almeno +0,50 punti su UNICA in ogni paniere, nessuna regressione su F7 in base o su UNICA negli stress, peggioramento del calo massimo entro un punto in ogni caso. Vantaggio positivo dopo ogni omissione e senza i tre mesi migliori, almeno un limite inferiore simultaneo positivo contro UNICA e nessun danno significativo. AB deve anche battere A e B in ciascun paniere. Per sostenere il contenuto predittivo di A occorre ridurre l'errore rispetto a entrambi i riferimenti in tutti i panieri. Nessuna scelta di parametri dopo i risultati. Nessuna promozione da questo storico. L03 rimane su piani nuovi.
