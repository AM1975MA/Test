# Perseo · ET180 A–I · Quanto vale concentrare il peso?

20 dicembre 2026 · Ricerca ETF su dati riutilizzati · [Rapporto interattivo](Perseo_ET180.html) · [15 layer](layer.csv) · [Tutte le regole](griglia.csv) · [Piani dei finalisti](decisioni.csv) · [Scenari](sintesi.csv)

**Massimo storico comune E0414. Miglior CAGR entro il limite di perdita di UNICA E0013. Promozione respinta.** Nessun ordine reale. UNICA rimane il riferimento ed E14 la candidata già registrata. V01, phase1 e confronti casuali restano sospesi.

## 1. Quali prove entrano nella ricomposizione?

Mandato della chat ETF del 20 dicembre dopo ET179, ricomporre i risultati utili di tutti i layer mirando al CAGR. Riesame dei cicli storici tramite [registro precedente](https://github.com/AM1975MA/Test/blob/df228d9d9fadcaf6f020b7d385eaf78ad4fb6fd0/docs/perseo/REGISTRO.md), bilancio ET05–155, [indice ET fino a ET179](https://github.com/AM1975MA/Test/blob/df228d9d9fadcaf6f020b7d385eaf78ad4fb6fd0/research/perseo_20261124/et/README.md), [ET173](../et173/layers.csv), [prove della chat](../et178/CHAT_ETF.md) e [ET179](../et179/README.md). ET01–04 non reperiti. Le prove storiche escluse sono state valutate tramite sintesi e controlli pertinenti, senza rieseguirle tutte. La tabella dei 15 layer usa il separatore verticale.

Le alternative di rosa e sostituzione non hanno un beneficio stabile in tutte le aree. Il segnale L03 migliora una previsione, il passaggio ai pesi fallisce. In ET176–178 il vantaggio netto stimato, i tagli individuali e congiunti e la loro combinazione non superano i controlli comuni. Congelati ORIG, coppie F7, calendario, riserva, shock, rientro e contabilità D2. Si combinano invece le modifiche alla dimensione delle posizioni di [ET28](../et28/README.md) e [AD02](../ad02/README.md) con le difese di [ET14-E](../et12/Perseo_ET12_ET14.md). Il 50/50 con difese UNICA rende 41,72 / 21,08 / 39,15%. Il vantaggio di favorire il primo candidato resta visibile.

## 2. Quale regola ha reso di più?

58 mesi dal 3 gennaio 2022 all'apertura del 2 novembre 2026. CAGR / calo massimo alle aperture, in percentuale. USA in USD, EU e Trade Republic (TR) in EUR. Conti separati, EU e TR sovrapposti. Il punteggio massimizza la media di log(1+CAGR) con la stessa regola nei tre conti. Nessun portafoglio ottenuto mediando gli esiti.

| Combinazione | USA | EU | TR |
|---|---:|---:|---:|
| UNICA D2 | 50,30 / −24,84 | 24,36 / −18,83 | 43,69 / −26,31 |
| E14 | 56,87 / −20,98 | 25,16 / −17,33 | 54,44 / −26,25 |
| E14 con solo il favorito | 66,28 / −27,92 | 29,57 / −19,77 | 58,13 / −30,37 |
| **E0414** | **69,62 / −27,92** | **28,24 / −21,63** | **61,32 / −27,45** |
| **E0013** | **60,13 / −22,04** | **26,32 / −18,66** | **60,13 / −27,15** |

Valori arrotondati dopo i confronti. In EU il solo favorito batte E0414 di 1,33 punti. I massimi locali F0444 USA, E4444 EU ed E0403 TR non costituiscono una strategia unica. La concentrazione selettiva E0414 batte in media E0444 di appena 6,45 punti base log annui. Cambia la distribuzione dei risultati tra EU e TR. Un criterio diverso può cambiare il vincitore.

Il favorito è lo slot del confronto U109 a 63 sedute. Il rafforzamento a 75/25 richiede conferma a 21 e 126 sulla coppia F7, con dati completi. Calcolare la volatilità di ciascuno sui medesimi rendimenti log giornalieri validi delle ultime 63 sedute precedenti. Minimo osservato 63 / 51 / 50. Per le 194 decisioni, di cui 78 in TR, non interviene il ripiego sotto 42.

| Stato e numerosità | Peso del favorito in E14 | E0414 | E0013 |
|---|---:|---:|---:|
| Normale, volatilità uguale o minore · 49 | 2/3 | 2/3 | 2/3 |
| Normale, volatilità superiore · 32 | 2/3 | 100% | 2/3 |
| Confermato, volatilità uguale o minore · 58 | 75% | 81,25% | 81,25% |
| Confermato, volatilità superiore · 55 | 75% | 100% | 93,75% |

Il secondo riceve il complemento prima dei vincoli. E0414 modifica 145 piani, 144 con obiettivo diverso almeno un giorno, e ne riduce 87 a un solo ETF. E0013 modifica 113 piani e 111 obiettivi effettivi. Le sequenze di data, strumento, tipo e verso degli ordini differiscono da E14 in 111 e 3 finestre rispettivamente, senza considerare gli importi. Le differenze di importo riflettono anche il capitale già maturato. [Azioni](eventi.csv).

E14 ricontrolla alla revisione la violazione pendente di TRAIL_PROFIT, consente il recupero alla prima apertura utile dopo una chiusura sopra le dieci precedenti con rendimento positivo a cinque sedute e limita il superstite di una coppia al minore fra peso originario e 50%. La rimozione programmata del secondo cambia anche la sorveglianza del gruppo. Freno ET08 comprende lo stop ET07 a tre volte la volatilità limitata a 5,5–12%, con 5,5% in allerta o quando la probabilità di ulteriore ribasso condizionata alla caduta supera di almeno 10 punti quella di recupero. Restano riserva, tetti e blocchi di rischio e rientro SHOCK_DEPTH. Uno stop può essere eseguito oltre la soglia.

## 3. Quanto vale ciascun layer?

[ET180 I](ATTRIBUZIONE.md) attribuisce il differenziale di CAGR in punti percentuali con una media sui sei ordini d'introduzione (Shapley). Gli otto stati per finalista comprendono quattro controlli aggiuntivi U e T per attribuzione, fuori graduatoria. Nessun incremento di prove su periodi diversi è stato sommato. [Contributi e intervallo fra gli ordini](contributi.csv) · [Fattoriale](fattori.csv).

| Regola e conto | Pesi | Freno | Protezione dei profitti | Totale su UNICA |
|---|---:|---:|---:|---:|
| E0414 USA | +12,04 | +5,02 | +2,26 | +19,32 |
| E0414 EU | +3,10 | +0,15 | +0,63 | +3,88 |
| E0414 TR | +6,03 | +11,61 | 0,00 | +17,64 |
| E0013 USA | +2,85 | +4,02 | +2,95 | +9,82 |
| E0013 EU | +1,15 | +0,25 | +0,56 | +1,96 |
| E0013 TR | +4,28 | +12,16 | 0,00 | +16,44 |

Fra E14 ed E0414 l'incremento diretto dei pesi vale +12,75 / +3,09 / +6,88 punti. Per E0013 vale +3,26 / +1,16 / +5,68. Questo confronto inserisce il peso per ultimo. È distinto dall'attribuzione media e include l'interazione con le difese. La scomposizione descrive i percorsi selezionati, senza convalidare l'ipotesi predittiva.

## 4. Quanto regge il risultato?

- [Piano A–E](PIANO.md) depositato in [482ce4d](https://github.com/AM1975MA/Test/commit/482ce4dea6e025254e6a232550086baa3714f2d1) e [piani congelati](https://github.com/AM1975MA/Test/commit/32c4f00ce33cbcd8676e46972f5ebf02e10340d1). Massimi iniziali E0444 ed E0022 su 104 regole. Tre superano i soli filtri puntuali contro UNICA. Nessuna supera la banda principale. Le 258 omissioni iniziali sono in [omissioni.csv](omissioni.csv).
- [Estensione F–H](ESTENSIONE.md) registrata in [f5acaed](https://github.com/AM1975MA/Test/commit/f5acaed857afd500debade4231c16c768595c35b) dopo i risultati iniziali. Si aggiungono 1.204 varianti con Freno per un totale di 1.308 statiche. Tutte sono calcolate in base. Tre stress su 139 regole statiche, tre cronologiche e F7. Alle 104 iniziali si aggiungono il massimo e le varianti con calo ammissibile in base e punteggio almeno pari al già ammissibile E0022. L'esclusione non può cambiare i due massimi. Fra le 139 statiche con stress, 19 rispettano il limite di calo e 10 i filtri puntuali contro UNICA. Questi conteggi riguardano il sottoinsieme completo.
- Base con 15 pb per lato più 1 per ordine, prima delle imposte. Stress di 30 pb, ritardo di una seduta, congiunto con 30 pb, ritardo e altri 10 pb sugli stop. Nello scenario congiunto, CAGR UNICA 42,13 / 18,28 / 34,44%, E0414 63,84 / 22,43 / 44,30%, E0013 53,90 / 19,97 / 43,59%. Contro UNICA il peggior aumento del calo massimo è 3,99 punti per E0414 e 0,84 per E0013. Contro E14 il secondo peggiora fino a 1,76 punti in EU. [Esami](esami.csv).
- [Quattro sfasamenti, quote intere e stop indisponibile all'ingresso](verifiche.csv). Entrambe battono E14 per CAGR su tutti i conti anche in queste verifiche. La perdita massima di E0013 in Europa peggiora di 1,26 / 1,59 / 1,66 / 0,86 punti su UNICA spostando il controllo da una a quattro sedute. La conformità al limite dipende dal calendario.
- [258 omissioni finali](omissioni_finali.csv) di una decisione di peso per volta. Vantaggio minimo su E14 di E0414 +8,97 / +1,87 / +4,56 pp e di E0013 +1,07 / +0,64 / +3,92 pp. Togliendo dalla somma log i migliori tre mesi relativi, entrambe restano positive contro UNICA. Contro E14, E0013 scende a −1,61 punti log cumulati USA, +0,73 EU e +4,63 TR. Una sola modifica di peso non spiega il risultato. Non sono state isolate tutte le decisioni di stop perché la soglia simultanea necessaria era già fallita.
- [Scelte annuali](scelte.csv) e [selezione estesa](scelte_625.csv). Ogni gennaio dal 2024 si scelgono i pesi con i soli dati fino a novembre precedente e si prosegue sul proprio conto. Sui 34 mesi di sviluppo, CAGR per WF a 26 alternative 93,34 / 29,91 / 90,04%, per WF625 a 628 alternative 91,59 / 29,66 / 89,07%, E14 76,99 / 29,39 / 81,01%. Allargare la griglia in questo confronto cronologico peggiora il risultato in tutte le aree. La variante annuale con limite WFD scende a 75,21 / 28,35 / 80,03%. Le scelte cronologiche non usano le quotazioni successive in stima. Le regole sono state ideate sul passato.
- [Bande](simultanee.csv.gz). 12.000 campioni circolari di mesi sincronizzati tra conti, seme 20261212. Sui 58 mesi, zero limiti inferiori sopra zero su 7.858 differenziali non degeneri al 95% simultaneo con blocchi di sei mesi. Zero con tre e sette con dodici. Sui 34 mesi delle tre varianti annuali, uno su 18 è favorevole a sei mesi, WF USA contro E14, e decade con tre. Nessuna correzione integrale per la ricerca storica precedente. [Approfondimento sul rischio di selezione](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).

## 5. Integrità, replica e ripresa

La verifica indipendente ha confermato i due massimi, il criterio comune e il limite europeo. [Parità](parita.csv) su 60 percorsi dal 2020, 104.040 valorizzazioni, 29.636 ordini. Scarto NAV massimo 6,12 × 10⁻¹⁰ in valuta di conto. Il capitale iniziale di 10.000 si riferisce al 2020. Al 3 gennaio 2022 lo stato ereditato per i finalisti vale 18.978,63 USD / 12.737,22 EUR / 10.261,40 EUR. I grafici ribasati non simulano un nuovo deposito. Corretto l'arrotondamento a 12 cifre che nell'esportazione eccedeva la tolleranza per 77 importi USA. [Controllo degli esportati a 17 cifre](precisione.csv). Nessun cambiamento al calcolo del conto. Seconda esecuzione isolata su 56 file, con confronto di chiavi e cifre originarie per i 14 registri estesi poi esportati a 17 cifre. [Riscontro](verifica_doppia.csv).

La prova verifica lo stato di volatilità di tutti i 194 piani troncando le chiusure ed alterando quelle future. Usa gli input storici congelati di D2 a monte. Non ricertifica il processo completo di raccolta P01, le versioni originarie, le rettifiche, i cambi, le distribuzioni o la liquidità alle aperture. I prezzi originali restano nell'archivio privato autorizzato. Ordini simulati pubblici senza quotazioni. Attenzione alle diverse versioni TR.

Usare Python 3.12.16 con [dipendenze](requirements.txt) e il motore [ET28](../et28/core.py). Nel pacchetto completo eseguire dalla radice `python et180/replica.py --verifica` per le impronte oppure `python et180/replica.py` per una nuova esecuzione isolata. Dal repository indicare la cartella contenente Perseo_ET12_ET14_Ricerca.zip con `python et180/replica.py /cartella/archivio`, partendo dalla cartella et. [Impronte degli input](inputs.sha256) e [dei risultati](risultati.sha256). Le date negli eseguiti estesi sono AAAAMMGG. Tutti gli importi sono in valuta locale.

**Ripresa dopo ET180.** Mantenere il confronto principale già fissato UNICA / E14. Eventuale osservazione separata di E0013 con E0414 come confronto di concentrazione, senza riaprire la selezione sullo stesso periodo. Prima delle nuove date bloccare calendario, durata e soglie, verificare gli input P01 e depositare le decisioni prima dell'apertura. La proposta precedente su L03 resta separata e da confermare. Nessuna raccolta o attività reale avviata.
