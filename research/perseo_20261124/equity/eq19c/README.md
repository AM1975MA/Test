# EQ19C · Conviene lasciare liquida la quota senza equivalente?

**Conservare il ripiego locale come riferimento di ricerca. EQ20 resta sospeso.** A parità di graduatoria la cassa supera uno dei quattro criteri contro EQ19B e tre su quattro contro U109. Riduce gli ordini e migliora lo Sharpe, ma sul catalogo il vantaggio ordinario è di appena 98 € su quasi sette anni. Sotto stress perde 163 € rispetto al ripiego. UNICA e F7 storico restano invariati.

24 dicembre 2026 · Chat ETF «Ok procedi» dopo EQ19B · [Piano registrato](https://github.com/AM1975MA/Test/blob/75a3174e517edd7effb4ff2bba1fb568d7449d88/research/perseo_20261124/equity/eq19c/PIANO.md) · [Replica precedente](https://github.com/AM1975MA/Test/blob/a61d624d271e9d9364c5a253a84c46c83a240f37/research/perseo_20261124/equity/eq19b/README.md). Diagnosi sullo storico di sviluppo. Nessun ordine reale.

## 1. Che cosa cambia sui 49 posti scoperti

Il modello R149 seleziona ogni mese due ETF USA e cerca per ciascuno un equivalente fra gli strumenti del paniere TR. EQ19B conserva gli equivalenti distinti e completa la coppia con i primi titoli della graduatoria locale. EQ19C mantiene il 50% per ogni equivalente distinto e lascia il resto in liquidità a rendimento zero. Quando i due ETF rimandano allo stesso ISIN, quel titolo pesa al massimo il 50% nel piano. U109 è il confronto locale autonomo.

Nel catalogo ci sono 43 mesi con due equivalenti, 29 con uno e 10 senza. Il 78,5% misurato in EQ19B riguardava lo scarto rispetto ai leader USA dopo gli aggiustamenti. Anche un sostituto in guadagno può restare indietro rispetto al leader. Eliminandolo si rinuncia anche a quel guadagno.

| Equivalenti | Mesi | Ripiego locale | Cassa | Cassa meno ripiego |
|---|---:|---:|---:|---:|
| Nessuno | 10 | −0,07% | 0,00% | +0,07 pp |
| Uno | 29 | +3,24% | +2,88% | −0,36 pp |
| Due | 43 | +2,09% | +2,09% | 0,00 pp |

Rendimenti lordi medi mensili dell'intera coppia fra le aperture previste dai piani, con frazioni e dividendi. Senza costi, il rendimento composto annualizzato su 82 intervalli passa dal 23,70% al 24,00%. I 49 ripieghi sono positivi in 21 casi. Con un posto scoperto il sostituto rende in media +0,72% sul proprio capitale. Due sostituti servono nei dieci mesi senza equivalenti. Invertendo i leader USA i piani della cassa restano identici in 7.462 verifiche. Le coppie complete coincidono in tutti i 3.487 casi.

## 2. Il conto TR e il rischio

CAGR del catalogo. Le ultime due colonne confrontano la cassa con il ripiego su ciascuno dei 90 panieri. Gli scarti sono calcolati prima dell’arrotondamento.

| Scenario | Cassa | Ripiego | U109 | Mediana scarti | Vittorie |
|---|---:|---:|---:|---:|---:|
| Ordinario | 15,55% | 15,49% | 15,39% | −1,20 pp | 23/90 |
| Solo costo doppio | 14,15% | 13,36% | 13,17% | −0,49 pp | 35/90 |
| Solo ritardo | 12,94% | 13,79% | 15,65% | −2,09 pp | 13/90 |
| Stress congiunto | 11,72% | 11,84% | 13,28% | −1,31 pp | 21/90 |

**Il ritardo pesa più dei costi.** A costo doppio la cassa guadagna 0,78 punti sul ripiego nel catalogo. Con una seduta di ritardo ne perde 0,86. Rispetto a U109 in condizioni ordinarie vince 74 panieri e sotto stress 61. La mediana dei CAGR ordinari è 14,70% con la cassa, 16,02% con il ripiego e 10,74% per U109. La differenza fra mediane è distinta dalla mediana degli scarti appaiati.

| Catalogo ordinario | Cassa | Ripiego | U109 |
|---|---:|---:|---:|
| Capitale finale | 26.856 € | 26.758 € | 26.590 € |
| Costi cumulati | 1.535 € | 1.889 € | 1.942 € |
| Ordini | 209 | 296 | 303 |
| Liquidità media disponibile | 57,08% | 38,29% | 34,78% |
| Sharpe | 0,95 | 0,71 | 0,70 |
| Sortino | 1,89 | 1,44 | 1,40 |
| Calo massimo | 37,28% | 36,91% | 30,85% |
| Calo massimo sotto stress | 41,35% | 40,54% | 28,84% |

**Perché la cassa non protegge dal calo peggiore.** Dall’11 luglio 2024 al 7 aprile 2025, in 164 dei 187 intervalli giornalieri erano disponibili entrambi gli equivalenti. In quei tratti il conto con la regola della cassa perde complessivamente il 37,80%. Nei restanti 23 intervalli, tutti con un equivalente, guadagna lo 0,84%. Al minimo entrambi i portafogli detengono gli stessi due ISIN riconducibili a SMH e SOXX. La liquidità aggiuntiva scatta soprattutto in altri periodi. I due rendimenti si compongono moltiplicativamente. La scomposizione è descrittiva e successiva alla prova.

## 3. Quanto è stabile il risultato

Differenze di CAGR della cassa in punti annui. Le bande al 95% coprono simultaneamente gli otto confronti. La riga panieri indica la mediana delle 90 differenze.

| Confronto | Scenario | Perimetro | Scarto | Banda 95% | Senza il migliore | Senza i tre migliori |
|---|---|---|---:|---:|---:|---:|
| Ripiego | Ordinario | Catalogo | +0,06 | −14,18 / +14,31 | −2,24 | −5,58 |
| Ripiego | Ordinario | Panieri | −1,20 | −13,64 / +11,25 | −3,01 | −5,58 |
| Ripiego | Stress | Catalogo | −0,12 | −13,13 / +12,88 | −2,39 | −5,25 |
| Ripiego | Stress | Panieri | −1,31 | −12,40 / +9,78 | −3,11 | −5,18 |
| U109 | Ordinario | Catalogo | +0,17 | −16,64 / +16,98 | −2,39 | −6,77 |
| U109 | Ordinario | Panieri | +3,66 | −10,10 / +17,42 | +0,93 | −2,89 |
| U109 | Stress | Catalogo | −1,56 | −15,95 / +12,83 | −4,11 | −8,21 |
| U109 | Stress | Panieri | +1,78 | −10,11 / +13,66 | −0,93 | −4,18 |

**Basta togliere giugno 2022 per invertire il vantaggio ordinario sul catalogo.** Quel mese la cassa ha reso lo 0% contro −12,44% del ripiego. Ad agosto 2026, anch’esso senza equivalenti, il ripiego ha guadagnato il 26,52% contro lo 0,44% della cassa. Il conto misura le prime aperture mensili e comprende le posizioni precedenti fino all’esecuzione. Per questo anche un mese assegnato interamente alla cassa può avere un rendimento diverso da zero.

Le omissioni escludono gli intervalli più favorevoli alla cassa per differenza logaritmica e annualizzano il resto senza ricalcolare gli ordini. I 5.000 ricampionamenti usano blocchi circolari di sei mesi comuni a tutti i conti. Si usa il massimo scarto assoluto standardizzato sugli otto contrasti. Tutte le bande includono zero. Panieri sovrapposti e date condivise impediscono di considerare le vittorie prove indipendenti.

## Verifiche e limiti

Dal 2 gennaio 2020 all’apertura del 2 novembre 2026, 82 rinnovi. Conto prudente EQ17 da 10.000 €, aperture nominali Xetra, quote intere, dividendi lordi separati senza reinvestimento, imposte escluse. Acquisti entro l’1% del volume mediano precedente, margine del 5%, 1 € per ordine e 15 punti base per lato. Vendite oltre il 5% del volume mediano con 50 punti base aggiuntivi. Stress con 30 punti base per lato e un’apertura di ritardo. Il limite di volume e gli arrotondamenti lasciano già liquidità nel conto ordinario. La cassa media esclude i dividendi accantonati dal numeratore. Sharpe e Sortino sono annualizzati da rendimenti mensili con soglia zero.

Riprodotti 1.820 percorsi di controllo, comprese le varianti di volume e il riferimento EQ14. Verificati 569.044 ordini simulati su 2.184 percorsi EQ17 e di sensibilità, con errore massimo sui saldi inferiore a 0,0000001 €. Ricostruiti separatamente dai movimenti i dodici percorsi giornalieri del catalogo EQ17. Nel catalogo ordinario un acquisto con la cassa e due con il ripiego superano il volume riportato. Limitando gli acquisti al volume osservato a posteriori ed escludendo barre non valide, i CAGR sono 15,56%, 15,11% e 15,39% per cassa, ripiego e U109. È una sensibilità a dati disponibili dopo l’apertura. L’ammissibilità storica mensile presso il broker resta da documentare.

**Prossimo controllo.** Tenere separate le date successive al congelamento del 24 dicembre 2026. Per ciascun rinnovo archiviare graduatoria datata, strumenti ammessi, quotazioni eseguibili, abbinamenti e piani prima di osservare l’esito. Confrontare i due conti e U109 alla prima apertura del mese successivo. Non attribuire ai mesi già osservati valore di conferma indipendente. La cassa indiscriminata non supera i criteri. Prima di studiare altre varianti conviene verificare quanto rischio comune resti nelle coppie di equivalenti distinti.
