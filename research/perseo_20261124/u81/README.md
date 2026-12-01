# Perseo U81 · Taratura di Kalman e cambi di leader

**Esito.** La taratura storica riduce l'errore della previsione a 21 sedute rispetto ai parametri fissi su tutti e quattro i confronti. In ciascun caso il modello che assegna vantaggio relativo atteso zero ha un errore assoluto inferiore. Nel conto U78 Trade Republic il 26,46% di CAGR del filtro tarato è replicato da una semplice regola di mantenimento, fino al singolo ordine e al NAV giornaliero a entrambi i costi. Per la scelta degli ETF manterrei U76 come riferimento generale e U78 come candidata per TR. Il mantenimento condizionato merita un confronto su osservazioni nuove.

## Come è stata tarata la previsione

Quando il ranking del genitore propone un nuovo leader e il precedente è ancora nei dieci idonei, si stima il rendimento relativo atteso dei due ETF nelle 21 sedute successive. Le due serie di prezzi entrano insieme attraverso il rendimento della loro differenza logaritmica. Sono state congelate tre emivite (5, 21 e 63 sedute), tre rapporti fra varianza del trend e rumore (0,01, 1/21 e 0,25), e un modello con media relativa attesa zero e volatilità stimata. Per ogni coppia e per ogni decisione si stimano la scala del rumore e i pesi posteriori dei dieci modelli. La media pesata include l'incertezza sulla scelta del modello. Le emivite candidate, i prior e le soglie decisionali restano ipotesi fissate.

La taratura usa almeno 12 blocchi non sovrapposti della stessa coppia, ciascuno di 21 sedute e già concluso prima del segnale. La scelta dei pesi dipende dalla verosimiglianza predittiva a 21 sedute. Quotazioni del mese successivo e CAGR del conto non entrano nella taratura. La decisione di veto usa la distribuzione della **media attesa**, mentre la verifica di copertura usa la distribuzione più ampia del **rendimento futuro realizzato**. L'orizzonte predittivo chiusura-chiusura è distinto dal confronto economico fra aperture mensili. [Protocollo di taratura](TARATURA.md) · [Metodo del filtro di stato](https://www.statsmodels.org/stable/statespace.html)

### Forecast prima del conto

Errore assoluto medio in punti di log-rendimento relativo a 21 sedute. Ogni riga confronta gli stessi duelli originariamente proposti dal relativo modello genitore. Le osservazioni U76 TR e U78 TR possono riguardare gli stessi ETF nelle stesse date.

| Genitore e paniere | Duelli con esito | Fisso | Tarato | Vantaggio atteso zero | Copertura tarata, nominale 80% |
|---|---:|---:|---:|---:|---:|
| U76 USA | 78 | 10,40 | 9,83 | 9,58 | 75,6% |
| U76 Europa | 48 | 6,04 | 5,63 | 5,52 | 85,4% |
| U76 TR | 18 | 10,52 | 9,44 | 9,02 | 72,2% |
| U78 TR | 19 | 9,26 | 8,16 | 7,80 | 73,7% |

Su U78 TR la probabilità posteriore mediana attribuita alla presenza di un trend è 25,6%, a partire da un prior del 50%. Condizionando alla sola componente con trend, l'emivita media posteriore ha mediana 22,9 sedute. La mediana dei blocchi utilizzati è 28. Il controllo che aggiusta solo la scala delle varianze lascia la previsione media quasi identica, con errore assoluto di 9,26 punti. La taratura completa riduce anche l'RMSE da 16,90 a 14,76 punti. Il nullo raggiunge 13,65. La miscela tarata contiene 14 esiti su 19 nella banda nominale all'80%.

Il log score della densità a 21 sedute su U78 TR migliora di 0,176 rispetto al fisso (intervallo appaiato 95% da 0,042 a 0,373), ma è inferiore al nullo di 0,018 (da −0,074 a +0,031). Il Brier per il superamento del costo è 0,283 col fisso, 0,256 col tarato e 0,248 col nullo. Per tutti gli intervalli si ricampionano mesi in blocchi circolari di sei, mantenendo nello stesso mese i suoi duelli. Gli intervalli esplorativi non correggono la ricerca nelle versioni precedenti del progetto. [Qualità predittiva](results/QUALITA_TARATURA.csv) · [Previsioni ed esiti](results/PREVISIONI_TARATE.csv.gz) · [Parametri per duello](results/TARATURA_PER_DUELLO.csv.gz)

### Conti a parità di calendario ed esecuzione

CAGR storico dal 2 gennaio 2020 al 13 novembre 2026, 15 punti base per lato più 1 per ordine, prima delle imposte. Per i tre portafogli U76 il filtro agisce anche sui leader USA trasferiti ai mercati euro. Per U78 TR il controllo modifica esclusivamente il ranking locale e conserva esattamente i leader USA U78. Il veto tarato interviene quando la probabilità che la media relativa del candidato sia sotto il costo della sostituzione raggiunge l'80%. Il controllo di inerzia trattiene il precedente in tutti i duelli con dati sufficienti. Entrambi lasciano prevalere il genitore se il precedente esce dalla rosa o mancano i dati. Il leader precedente appartiene alla graduatoria mensile; il portafoglio effettivo è determinato anche da replica, veto, riserve e protezioni.

| Paniere | Genitore | Fisso a pari disponibilità | Tarato | Mantenimento semplice | MaxDD tarato |
|---|---:|---:|---:|---:|---:|
| U76 USA | 44,93% | 36,32% | 42,04% | 25,83% | −25,50% |
| U76 Europa | 21,74% | 24,66% | 25,54% | 25,14% | −23,26% |
| U76 TR | 22,38% | 20,06% | 24,56% | 23,29% | −33,46% |
| U78 TR | 24,10% | 24,10% | 26,46% | 26,46% | −32,26% |

Su U78 TR il veto tarato avrebbe respinto 17 dei 19 cambi di leader valutabili sul percorso originale: sei sfavorevoli evitati e undici favorevoli persi, classificati dal rendimento relativo successivo tra aperture al netto del costo proporzionale ipotizzato. Nella simulazione completa di U78 TR tarato e mantenimento producono esattamente le stesse transazioni e valutazioni, a 15 e 30 punti base. A costo base soltanto tre mesi hanno un differenziale assoluto superiore a 10 pb rispetto al genitore: positivi febbraio 2026 e novembre 2025, negativo gennaio 2026. Dal 1º luglio al 13 novembre 2026 i rendimenti cumulati sono −5,12% e −5,13%, rispettivamente tarato e genitore. La variante che richiede anche evidenza di un trend produce un CAGR del 24,89%.

In Europa il tarato supera di 0,40 punti il mantenimento (intervallo individuale da −4,96 a +7,32 punti). Il drawdown del genitore è −32,18%; il mantenimento raggiunge −23,08%. Negli USA il tarato recupera 16,21 punti sul mantenimento, ma resta sotto il 44,93% del genitore. [Risultati completi del filtro tarato](results/CONTI_TARATI.csv) · [Confronti con i controlli](results/CONTROLLI_ECONOMICI.csv) · [Identità di ordini e NAV](results/IDENTITA_INERZIA.csv) · [Esito dei cambi](results/CAMBI_TARATI.csv)

## Primo test a parametri fissi

Il primo veto prudente globale U76 ha prodotto CAGR del 36,32% USA, 24,66% Europa e 20,06% TR. In Europa il solo filtro sui leader USA raggiunge 24,88%, il solo filtro sui leader locali 21,52%. Sugli otto cambi USA che il filtro originale avrebbe respinto, due si sono rivelati sfavorevoli e sei favorevoli. Nella graduatoria locale U78 TR il filtro prudente originale ha bloccato un solo cambio sul percorso del genitore. Le regole di portafoglio hanno poi prodotto lo stesso conto di U78.

Il miglior CAGR esplorativo su TR con genitore U76, 28,68%, viene dal filtro fisso basato sulla stima **puntuale**, senza soglia di incertezza. Il suo intervallo appaiato del vantaggio sul genitore è ampio, da −5,64 a +20,74 punti. La medesima regola globale applicata a U78 TR produce 24,75%, mentre la regola sul semplice rendimento relativo degli ultimi 21 giorni produce 26,30% su U76 TR e 23,81% su U78 TR. La scelta di questi controlli aggiuntivi è successiva alla prima lettura del conto. [Protocollo iniziale](PROTOCOLLO.md) · [Conti](results/CONTI.csv) · [Cambi e loro esito individuale](results/CAMBI_INDIVIDUALI.csv.gz) · [Attribuzione del trasferimento](results/ATTRIBUZIONE_TRASFERIMENTI.csv)

## Causalità e limiti

I due tagli, 15 giugno 2023 e 15 ottobre 2026, ricostruiscono con dati troncati le previsioni, i duelli e la coppia scelta. Il replay del veto primario originario e di quello tarato verifica gli ordini anteriori al taglio e i NAV fino al taglio. Gli ordini si riconciliano con prezzi, criteri di selezione e disponibilità del capitale. La riproduzione è verificata sui quattro conti genitori con il veto disattivato. I risultati si basano sullo storico di ricerca già esplorato. Le serie TR storiche sono quelle in EUR già documentate e non certificano la disponibilità operativa di ogni strumento su ogni data. Non vengono introdotti ticker da acquistare per nome.

[Riproduzione](RIPRODUZIONE.md) · [Controlli originali](results/CONTROLLI.csv) · [Controlli della taratura](results/CONTROLLI_TARATURA.csv) · [Riconciliazione acquisti tarati](results/ACQUISTI_VERIFICATI_TARATURA.csv)
