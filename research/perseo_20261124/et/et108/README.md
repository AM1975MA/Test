# ET108–110 · Recuperare i vincitori senza cedere il titolare migliore

17 dicembre 2026 · [Protocollo registrato](https://github.com/AM1975MA/Test/blob/f33de0a8e38f62b189b150527262f163c1397daf/docs/perseo/esperimenti/2026-12-17_ET108-110_v1.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/417723d53f064c34d0e828629d0103d12b225ac1) · [Misure e verifiche](https://github.com/AM1975MA/Test/commit/261c40f7b506048761afb0bfea838ddfcd43456f) · [Perseo_ET108-110.pdf](Perseo_ET108-110.pdf) · [Perseo_ET108-110_decisioni.csv](Perseo_ET108-110_decisioni.csv)

**Esito.** Entrambe le varianti respinte. La simmetria recupera 17 dei 27 sfidanti forti e convenienti rifiutati da ET105. Introduce anche 38 cambi sfavorevoli nei 60 nuovi tentativi valutabili. A parità di numero di cambi il vantaggio si riduce a un caso. La correzione degli errori del solo selezionato recupera solo due dei 27. UNICA, E14 e V01 restano invariate. Nessuna nuova raccolta, operazione reale o simulazione di portafogli casuali.

## Il denominatore cambia l’interpretazione

L’affermazione «33 vincitori scartati su 34» riguarda il filtro sperimentale [ET105](../et105/README.md) su sfidanti che [ET83](../et83/README.md) aveva già portato al primo posto per la sostituzione. Non misura quanti ETF vincenti siano stati esclusi dal ranking di tutto l’universo e non è il tasso di errore di UNICA. Su 146 proposte valutabili ET105 cambiava 6 volte. Anche con informazione perfetta, a quel numero di cambi avrebbe potuto cogliere al massimo 6 dei 34. Un criterio privo di selettività alla stessa frequenza per paniere ne coglierebbe in media 1,22. È un valore analitico, senza simulazioni casuali.

Uno sfidante è forte quando supera di almeno 5 punti percentuali la mediana dei rendimenti validi dello stesso paniere nel mese. Dei 34 forti, 28 battono anche il titolare dopo la differenza di costo sulla quota del piano. In 6 casi il titolare conviene di più. Queste definizioni usano esiti futuri solo in valutazione o dopo la loro scadenza per stimare il modello.

## ET108 · Dati, previsione e selezione

Dai 174 primi piani mensili di gennaio 2022 – ottobre 2026, conservate le 154 proposte ET83 ammissibili. Le altre 20 date rimangono in [calendario](out/calendar.csv) senza modifiche. Un esito USA e sette TR non sono misurabili alle aperture mensili per estremo assente o pannello incompleto. Nessuno zero imputato. Copertura ET79, prezzi e volumi osservati agli estremi, almeno 20 rappresentanti, 80% validi, primi dieci e titolari osservati. [Impronte](inputs.sha256) e [orari](out/decisions.csv). I dati privati Q e M5 riproducono il precedente studio. Non sono disponibili ulteriori mesi chiusi in questa serie. Restano da certificare ammissibilità storica, in particolare TR, distribuzioni, rettifiche, leva, esposizioni, cambio e tempi esterni delle fonti. USD per USA, EUR per EU e TR. Rendimenti di prezzo, non necessariamente rendimenti totali investibili.

Differenziale lordo semplice sfidante meno titolare in punti al mese, poi media per paniere. Si confrontano la proposta ET83 e la media delle coppie ET79 dello stesso mese, senza ordini alternativi. L’ultima colonna confronta il nome scelto con gli altri sfidanti dello stesso titolare, escludendo il prescelto.

| Paniere | Esiti | Tutte le coppie | Selezionata | Vantaggio | A titolare fisso |
|---|---:|---:|---:|---:|---:|
| USA | 45 | −2,55 | +0,51 | +3,07 | +1,58 |
| EU | 55 | −1,94 | −2,16 | −0,22 | +0,22 |
| TR | 46 | −2,28 | −0,96 | +1,33 | +1,17 |

USA ha un differenziale migliore, di cui 1,00 punti dal nome entrante e 2,07 dal titolare individuato per la sostituzione. Gli [intervalli diagnostici](out/selection_bands.csv) comprendono zero in tutti e tre i panieri. In TR, anche dopo la selezione, il differenziale medio resta negativo.

- **A, correzione sul selezionato.** Ogni trimestre aggiungere alla previsione ET105 la somma degli errori passati dello stesso paniere divisa per i mesi valutabili precedenti più 12. Il modello si avvicina al comportamento delle proposte realmente arrivate al filtro. A peso fisso, 18 cambi misurabili e 2 convenienti, entrambi USA. Δ CAGR su UNICA −12,03 pp USA, 0,00 EU, −2,08 TR.
- **B, simmetria.** Usare i due orientamenti della stessa coppia dando a ciascuno metà peso. Stessa quota per mercato, data e coppia entro data. Intercetta locale, pendenze comuni, Ridge unitaria su differenze e medie di cinque caratteristiche P01. Nessun identificativo o posizione ORIG. Il differenziale cambia segno invertendo la coppia. Stimare anche la probabilità di superare di 5 punti la mediana e quella di riuscirci battendo l’altro ETF al lordo dei costi. B richiede sia vantaggio previsto ponderato superiore al costo di oltre 1e−12 sia probabilità del secondo evento maggiore per lo sfidante.
- **Controlli.** Ristima trimestrale dal 2020 con scadenza strettamente anteriore. Le previsioni rimangono identiche eliminando i mesi non maturi o alterandone gli esiti. Controllati simmetria, ordine temporale degli input, identità, costi e pesi. [Codice](forecast.py) · [Parametri](out/coefficients.csv) · [Verifiche temporali](out/clock.csv).

| Paniere | Brier storico | Brier B | Riduzione | AUC B | AUC sola VOL |
|---|---:|---:|---:|---:|---:|
| USA | 0,1969 | 0,1726 | 12,33% | 0,466 | 0,527 |
| EU | 0,1675 | 0,1624 | 3,09% | 0,545 | 0,707 |
| TR | 0,1336 | 0,1236 | 7,51% | 0,718 | 0,612 |

[Errori e ordinamento](out/forecast_metrics.csv). Riferimento dato dalla frequenza storica locale sulle proposte con un mese equivalente dalla formazione simmetrica. Migliora il Brier per il forte superiore lordo, ma nessun intervallo principale esclude zero. La sola differenza di VOL ordina meglio in due mercati. Solo USA riduce l’errore quadratico del differenziale contro ET105 e zero. Nessuna prova robusta di previsione superiore.

## ET109 · Che cosa si recupera e che cosa si cede

Le misure sono statiche sul capitale di ciascun piano. Il margine è il peso iniziale per il differenziale dei rendimenti meno il preventivo incrementale, anche negativo in caso di risparmio. Le somme di più decisioni non sono rendimenti cumulati.

| Paniere | Cambi B valutabili | Forti presi | Forti utili presi | Recuperi sui persi | Nuovi cambi dannosi | Margine medio su mantenere |
|---|---:|---:|---:|---:|---:|---:|
| USA | 22 | 7/11 | 6/10 | 6/10 | 13 | −0,36 pp |
| EU | 28 | 9/14 | 8/11 | 8/11 | 18 | −0,88 pp |
| TR | 16 | 5/9 | 4/7 | 3/6 | 7 | −0,39 pp |

- B mantiene le 6 scelte precedenti e apre 60 cambi aggiuntivi, 22 favorevoli e 38 dannosi. Fra i 22, 17 recuperano uno sfidante forte utile e 5 migliorano il margine senza essere forti. In totale 24 sostituzioni favorevoli e 42 sfavorevoli. Dal 2024 recupera 9 forti utili fra i 31 cambi con esito.
- **A pari attività** il ranking ET105 per margine netto avrebbe preso 8, 7 e 2 forti utili, contro i 6, 8 e 4 di B. Il totale sale solo da 17 a 18. ET105 a pari attività avrebbe fatto 30 cambi favorevoli, B ne fa 24. Si ordinano i mesi a posteriori con uguale numero di cambi per paniere. È una diagnosi e non un portafoglio realizzabile prima di osservare l'intero calendario.
- **Posizione scelta.** A peso fisso il titolare è già forte in 38 casi. Fra i cambi B si aggiungono 13 forti dove il titolare non lo era, se ne perdono 10 dove lo era e in 8 entrambe le alternative sono forti. La scelta finale sale a 41 su 146, con incremento USA +4, EU +1 e TR −2. Includendo il ricalcolo del costo, i casi con esposizione allo sfidante e rendimento osservato portano il conteggio teorico della scelta a 40. Né questo conteggio né il precedente misurano il guadagno effettivo dopo stop e rientri.
- **Code sul capitale.** B recupera 6 degli 11 cambi che avrebbero aggiunto almeno 5 punti al piano, ma accetta anche 11 dei 23 che ne avrebbero tolti almeno 5. Restano fuori due dei guadagni più grandi, DBO al posto di PALL nel marzo 2026 e IE0002RPS3K2 al posto di IE00BMC38736 nell’aprile 2026. Non si modifica la soglia per includerli.
- [Codice](score.py) · [Esiti](out/events.csv) · [Confronti inclusi ET83B e solo margine](out/policies.csv) · [Attribuzione](out/attribution.csv) · [Numero di cambi](out/capacity.csv) · [A pari attività](out/equal_activity.csv) · [Scelte a pari attività](out/equal_flags.csv) · [Titolari forti](out/bridge.csv).

## ET110 · Esecuzione e stabilità

Dal 3 gennaio 2022 al 2 novembre 2026, motore D2 con stop, rientri e cassa. B approva 69 sostituzioni incluse 3 senza esito mensile. Il preventivo ricalcolato blocca PALL nell’ottobre 2022 e GLD nel novembre 2025 negli USA. GLD sarebbe stato un forte utile. Confermata una quantità positiva per almeno una seduta in ciascuna delle 67 scelte rimaste. L’esposizione può iniziare dopo l’apertura. Su 146 esiti, i 64 cambi attivati includono 20 sfidanti forti, 17 forti utili e 16 recuperi sui 27 inizialmente persi.

**Omissioni individuali.** Su 16 recuperi attivati, 14 aumentano il CAGR del conto rispetto a omettere il singolo cambio. In TR due lo riducono. Fra tutte le 58 nuove sostituzioni attivate e misurabili, 21 aiutano il conto e 37 lo peggiorano. L’effetto di omettere una decisione comprende il percorso successivo e non è additivo. Ogni data è ricostruibile nel CSV italiano, con orizzonte mensile, F7 ed effetto individuale sul conto.

| Paniere | CAGR UNICA | CAGR B | Δ base | Δ 30 pb | Δ ritardo | Δ combinato | Δ senza migliori 3 cambi | Calo massimo B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 50,30% | 50,27% | −0,03 | −0,46 | +1,29 | +0,63 | −11,50 | −24,32% |
| EU | 24,36% | 11,88% | −12,49 | −12,17 | −11,84 | −11,54 | −15,76 | −25,80% |
| TR | 43,69% | 38,35% | −5,33 | −5,42 | −4,52 | −4,73 | −10,30 | −29,05% |

Scarti in punti annui su UNICA nello stesso scenario, calcolati prima dell’arrotondamento. Base 15 pb per lato più 1 per ordine, stress con 30 pb, un’apertura di ritardo, combinazione con ulteriori 10 pb per stop. Su F7 in base +3,54 / −11,91 / −3,98 pp. MaxDD rispetto a UNICA migliora di 0,52 punti negli USA in base ma peggiora di 1,47 nello stress congiunto. Peggiora di 6,97 punti EU e 2,73 TR già in base. Il quasi pareggio USA dipende dal 2 ottobre 2026, BNO. Omettendolo, lo scarto scende a −5,47 punti. TR senza entrambe le scelte prive di esito mensile resta a −1,95.

**Incertezza.** [Intervalli](out/bands.csv) in tre famiglie di 9, 9 e 6 contrasti, massimo standardizzato per famiglia, griglia 58 mesi con lacune preservate, blocchi circolari sincronizzati 6 mesi, sensibilità 3 e 12, seme 20261212, 12.000 repliche. 35 mesi comuni per decisioni e previsioni, 58 per il conto. Solo l’incremento di forti utili accolti in EU esclude zero sui blocchi principali (+14,55 punti sul totale delle 55 proposte, intervallo +5,11 a +23,98). Nessun limite inferiore economico positivo. La correzione non copre le molte ricerche passate. Controlli interni, nessuna conferma indipendente.

**Seguito.** Prima di un nuovo filtro, usare su mesi nuovi un obiettivo che penalizzi separatamente il costo effettivo delle sostituzioni sbagliate e misuri anche il titolare forte ceduto. Verificare in anticipo se il rischio di grave perdita relativa è prevedibile a parità di probabilità di rialzo. Conservare il confronto a pari attività. Nessun avvio automatico.

## Replica e controlli

Dalla cartella `research/perseo_20261124/et` eseguire `bash et108/replica.sh` per controllare le impronte del deposito. Per ricalcolare, copiare dalla raccolta privata ETF i due archivi `Perseo_Q_Ricerca_20261213.zip` e `Perseo_M5_Listwise_Top2_20261211.zip` in `inputs/ETF/`, secondo [ET55](../et55/inputs.sha256). Eseguire `bash et108/replica.sh full` in una copia di lavoro. [Versioni Python, NumPy, pandas, scikit-learn, SciPy e ReportLab](environment.txt). Per il PDF occorrono Inter Regular e Bold. Impostare INTER_DIR se necessario e lanciare `python3 et108/report.py et108/Perseo_ET108-110.pdf`.

- [book.py](book.py) · [Conti](out/accounts.csv) · [Controlli](out/controls.csv) · [Differenze mensili](out/excess.csv) · [Omissioni e ricalcolo del costo](out/effects.csv). File compressi nav, actions, orders e months in [out](out), concatenare le parti in ordine alfabetico entro prefisso. I codici pair, adj, sym, bare, b, keep e always indicano rispettivamente ET105, A, B, solo margine B, ET83B, mantenere e cambiare sempre.
- [check.py](check.py) · [Audit](out/audit.csv). Riconciliati 60 conti e 72 omissioni, compresi saldi, quantità, ordini, costi e controlli storici. Ricostruita l’esposizione per singolo ETF dagli eseguiti. La replica pulita riproduce le [40 impronte](outputs.sha256), comprese le [quattro congelate](locked.sha256). Nei CSV tecnici rendimenti decimali salvo colonne degli scarti di CAGR e MaxDD in punti. Nel CSV italiano separatore di campo punto e virgola, decimale a virgola. Le celle vuote indicano misure assenti o non applicabili.
