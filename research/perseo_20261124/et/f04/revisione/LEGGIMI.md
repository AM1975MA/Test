# F04 · Riesame indipendente

**Il vantaggio di H su TR dipende dal ritardo e dallo scenario.** A due sedute, nello stress, H perde sia contro BP sia contro il fondo ampio. Nei dati centrali il catalogo resta favorevole a H, mentre la mediana delle 30 metà diventa negativa. Gli intervalli comprendono zero. Il test non giustifica un cambio di strategia.

| TR, doppio limite | H | BP | ETF ampio | H meno BP, punti | Mediana sulle metà | Vittorie | Banda al 95% in punti log annui |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centrale, 1 seduta | 20,60% | 16,91% | 13,43% | +3,69 | +1,79 | 17/30 | −13,92 a +20,14 |
| Centrale, 2 sedute | 24,24% | 22,08% | 13,43% | +2,16 | −0,28 | 14/30 | −11,29 a +14,79 |
| Stress, 1 seduta | 13,90% | 7,97% | 13,42% | +5,93 | +2,83 | 22/30 | −16,09 a +26,78 |
| Stress, 2 sedute | 9,79% | 11,12% | 13,42% | −1,33 | +0,51 | 16/30 | −19,29 a +16,88 |

CAGR prima delle imposte su 82 mesi. Scarti calcolati prima dell’arrotondamento. Le metà si sovrappongono. Ricalcolate direttamente dai saldi giornalieri 1.080 bande con 10.000 estrazioni, scarto massimo inferiore a 0,00000005. La correzione simultanea riguarda 60 confronti alla volta, separatamente per periodo, lunghezza del blocco e ritardo. In tabella si usano blocchi di sei mesi. [Altre aree e sensibilità](sensibilita.csv) · [Bande a una seduta](bande_1.csv) · [Bande a due sedute](bande_2.csv)

## Conti ed esecuzione

I 1.872 registri di ordini e saldi a una seduta coincidono elemento per elemento con F03. Verificati 50 valori delle tabelle TR e dei confronti semplici di F03. Un solo errore di arrotondamento per M126 USA in stress, −4,045424601% si legge −4,05%. [Riscontri](cifre_F03.csv)

Dalle barre nominali TR, rettificate USA ed EU e dai movimenti ho ricostruito la cassa, le posizioni, le commissioni, le soglie degli stop eseguiti, i dividendi separati TR e i saldi alle aperture. Lo scarto massimo fra i 6.492.096 saldi ricostruiti e quelli registrati è inferiore a 7,28 × 10⁻¹² unità locali. Verificati i limiti cumulati per titolo e seduta, il primo acquisto passivo e le metriche dei periodi interi. Per le prenotazioni controllo margini minimi registrati e copertura degli acquisti eseguiti prima di usare i ricavi delle vendite. Le richieste non eseguite sono disponibili solo in aggregato.

| Ritardo | Percorsi | Richieste di acquisto | Acquisti eseguiti | Movimenti complessivi | Oltre il volume, sola mediana |
|---|---:|---:|---:|---:|---:|
| 1 seduta | 1.872 | 465.739 | 421.727 | 899.824 | 6.228 |
| 2 sedute | 1.872 | 479.200 | 432.446 | 918.436 | 5.970 |

L’ultima colonna conta combinazioni di percorso, strumento e seduta. Con il doppio limite gli sforamenti sono zero, per costruzione. Su TR la sola mediana comporta anche 1.649 e 1.661 movimenti su barre che non superano i controlli W10. Nessun eseguito del broker è attestato.

[Minimi mancanti EU](estremi_EU.csv). Anche con entrambi i limiti, su barre EU con volume e apertura ma prive di minimo si osservano 11 movimenti a una seduta e 9 a due, solo per BP e R delle metà. Nessuno è uno stop. Dopo gli ordini di apertura si contano sulle stesse tipologie di barre 204 e 174 esposizioni per percorso, titolo e seduta, comprese eventuali uscite in attesa. Nessuna sul catalogo intero. I dati non consentono di stabilire se durante la seduta sia stata oltrepassata una soglia.

Il ritardo sposta il segnale e cambia i riferimenti per difese e rientri. Il dimensionamento usa ancora l’ultima chiusura disponibile e le venti sedute precedenti l’invio. Gli ordini possono quindi cambiare. Il volume finale interviene dopo la prenotazione, ma condiziona gli abbinamenti simulati all’apertura e il percorso successivo. Non misura la liquidità d’asta. La verifica dei conti resta condizionata alle serie, alle soglie e agli universi ricevuti.

## W21-N

Confermate le 12 impronte degli esiti, 837 percorsi, 187.750 movimenti e 3.162 finestre storiche. Il modello di 279 decisioni coincide con quello ricostruito dalle maschere W17. Tutte le righe sono vuote nei campi di prova. **Zero mesi prospettici completi.** L’intervallo 4 gennaio–1° febbraio 2027 resta candidato, subordinato a sedute effettive e prove tempestive anche per le decisioni successive.

Il filtro originale accetta un’ora diversa nella stessa data e una ricevuta solo dichiarata. Il controllo aggiuntivo in [ricevute.py](ricevute.py) richiede dopo il filtro originale un calendario indipendente, una prova di deposito autenticata per decisione e i byte del fascicolo. Confronta istanti UTC precisi, chiavi, impronte, dichiarazioni di origine e stop. Un eventuale limite massimo al deposito è separato dall’ora di apertura prescritta. Due casi positivi e sedici anomalie sintetiche in memoria sono stati verificati. L’autenticazione delle fonti resta esterna. Il programma da solo non certifica le decisioni e non attiva alcun mese.

## Replica locale

Usare Python 3.12 con NumPy e pandas senza ottimizzazione. Passare alla [procedura](replica.sh), nell’ordine, la cartella degli esiti privati F03, le due radici di calcolo F04 con gli input e le rispettive cartelle esiti, il README originale di F03, la directory contenente W21N e W17 e una cartella di uscita separata. Il solo collaudo aggiuntivo in memoria funziona anche senza archivi con `python -B ricevute.py`.
