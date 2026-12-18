# Perseo · Da dove ripartire per migliorare il ranking

18 dicembre 2026 · Riesame dei risultati esistenti fino a [ET131B](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/docs/perseo/STATO.md) · [Mappa dei 15 layer](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/docs/perseo/LAYER.md) · [Verifica dei numeri](verifica.py)

**Partire da L07 e misurare la qualità delle prime posizioni.** La prima attività proposta è ricostruire la graduatoria che L07 aveva effettivamente scelto prima di ciascun piano e misurarne la testa con gli altri 14 layer invariati. Serve a capire se la graduatoria aggiunge informazione direzionale oltre alla volatilità. I risultati storici sui primi dieci e sui primi due rendono questa distinzione decisiva.

Questa è una revisione documentale con riconciliazione dei dati pubblicati. Nessun nuovo modello, esito di mercato o conto. Il prossimo esperimento resta da registrare. La priorità di conferma esterna di L03 rimane distinta dalla priorità di ricerca su L07. UNICA, E14 e V01 restano invariate.

## 1. La differenza fra trovare un rialzo e metterlo in testa

Nelle tabelle seguenti un forte rialzo è un rendimento fra due aperture mensili almeno 5 punti percentuali sopra la mediana dei rappresentanti P01 validi. Un forte ribasso è almeno 5 punti sotto. I conteggi riguardano **posti ETF-mese**. La coppia dei primi due è una lente sulla classifica. U109 può uscire dai primi dieci, F7 determina i titolari e UNICA resta il riferimento economico.

### Le posizioni già misurate dal 2024

Ogni cella indica **rialzi / ribassi**. Confronti storici [ET119–121](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et119/README.md) ricontrollati sulle [righe mensili](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et119/out/top_months.csv) e sulle [sintesi](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et119/out/top.csv). ORIG è l’ordine iniziale, VOL la volatilità relativa a 63 sedute, ET90 la probabilità di forte rialzo sui rappresentanti.

| Paniere | Posizioni | ORIG | VOL | ET90 | Posti osservati ORIG / VOL / ET90 |
|---|---|---:|---:|---:|---:|
| USA | 1–10 | 75 / 53 | 92 / 80 | 96 / 75 | 330 / 330 / 330 |
| USA | 1–2 | 21 / 10 | 20 / 23 | 17 / 20 | 66 / 66 / 66 |
| EU | 1–10 | 49 / 54 | 42 / 53 | 48 / 51 | 340 / 340 / 340 |
| EU | 1–2 | 14 / 8 | 10 / 17 | 10 / 14 | 68 / 68 / 68 |
| TR | 1–10 | 90 / 50 | 122 / 114 | 124 / 112 | 327 / 330 / 327 |
| TR | 1–2 | 21 / 9 | 27 / 29 | 30 / 29 | 66 / 66 / 66 |

- **USA.** ET90 porta 21 rialzi in più nei primi dieci rispetto a ORIG. Le posizioni da 3 a 10 ne guadagnano 25, le prime due ne perdono quattro e aggiungono dieci ribassi. Qui conviene verificare l’ordine interno.
- **Europa.** La differenza fra 49 e 48 rialzi nei primi dieci è piccola. Nelle prime due posizioni ORIG trova quattro rialzi in più e sei ribassi in meno di ET90. ORIG è un controllo indispensabile.
- **Trade Republic.** Nelle prime due posizioni ET90 guadagna nove rialzi e venti ribassi rispetto a ORIG. Rispetto a VOL guadagna tre rialzi a parità di ribassi. Fra i primi dieci, le osservazioni mancanti impongono cautela anche a parità di conteggio.

I piani valutabili da gennaio 2024 fino a settembre 2026 in USA e TR e a ottobre 2026 in EU sono 33 USA, 34 EU e 33 TR. Sono confronti descrittivi sui rispettivi posti osservabili. Le liste non hanno sempre la stessa copertura. I dati dei tre panieri non sono tre campioni indipendenti.

### Quanto informa la sola volatilità

La precisione media lungo la graduatoria (AP) riassume quanto presto si trovano i rialzi. Nei [dati di ET120](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et119/out/scores.csv) ogni mese con almeno un rialzo ha lo stesso peso. L’AP è diversa dalla quota di successi nei primi dieci.

| Paniere | Mesi AP | ORIG | VOL | ET90 | ET90 meno VOL |
|---|---:|---:|---:|---:|---:|
| USA | 32 | 0,3240 | 0,3548 | 0,3556 | +0,0007 |
| EU | 30 | 0,2916 | 0,2545 | 0,2565 | +0,0020 |
| TR | 33 | 0,2066 | 0,2893 | 0,2940 | +0,0047 |

Differenze calcolate prima dell’arrotondamento. La vicinanza a VOL indica quanto sia importante quel confronto. Non dimostra equivalenza statistica. Un modello che colloca in alto entrambi gli estremi può apparire efficace nel riconoscere i soli rialzi rispetto all’intero catalogo.

## 2. Cosa distingue L07 da L08

Nel [codice di ET130](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et130/modelli.py) ogni trimestre L07 sceglie fra dieci ordinamenti usando l’AUC sui mesi maturi. L08 sceglie separatamente fra gli stessi criteri in base alla quota di forti rialzi nei dieci posti. La [misurazione](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et130/misura.py) della rosa usa il criterio scelto da L08. Le due serie non sono una catena in cui la seconda è il semplice taglio della prima.

| Paniere | AUC ET90 → L07 | Mesi L07 | Rialzi nelle rose ET90 → L08 | Mesi L08 |
|---|---:|---:|---:|---:|
| USA | 0,7818 → 0,7623 | 32 | 96 → 94 su 330 | 33 |
| EU | 0,7933 → 0,8141 | 30 | 48 → 46 su 340 | 34 |
| TR | 0,8142 → 0,8142 | 33 | 103 → 105 su 280 | 28 |

In Europa, sui mesi valutati per ciascuna metrica, L07 ha scelto VOL otto volte e la media dei ranghi VOL e ORIG 22 volte. L08 ha scelto ET90 33 volte e la media ET90 e ORIG una sola volta. **I due rialzi in meno si concentrano in ottobre 2026**, quando L08 ha cambiato tre posti e ha intercettato due rialzi contro quattro. Il confronto non consente di attribuire la perdita a L07. La banda simultanea al 95% dell’incremento di AUC europeo rispetto a ET90, a blocchi di sei mesi, va da −0,0221 a +0,0637. In TR L07 ha scelto sempre ET90 nei 33 mesi, quindi non esiste variazione da attribuire alla selezione trimestrale rispetto a quel controllo.

[Scelte prima degli esiti](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et130/lock/scelte.csv) · [Criteri per trimestre e frequenze di selezione](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et130/out/varianti.csv) · [Metriche mensili](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et130/out/modelli.csv) · [Posti cambiati](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et130/out/diagnosi.csv) · [Intervalli](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et130/out/sintesi.csv)

## 3. Riesame dei quindici layer

| Layer | Evidenza utile per decidere da dove ripartire | Azione proposta |
|---|---|---|
| 01 · Disponibilità | ET87 resta il filtro. Prezzi osservati, quotazioni storiche e ammissione all’epoca sono proprietà diverse. | Verificare le date, i dati mancanti e le rettifiche prima di confrontare le liste. |
| 02 · Famiglie | La variante di ET130 riduce l’errore in EU e TR. Con due linee equidistanti il criterio USA non decide. | Congelare i rappresentanti e contare una sola linea per esposizione. |
| 03 · Estremo | ET90 supera la frequenza storica in ET126. In ET130 la ricalibrazione riduce l’errore nei tre panieri anche nelle omissioni. | Prima verifica predittiva su dati nuovi, con il segno fisso. |
| 04 · Segno | ET131 migliora l’ordine degli estremi opposti in TR, dal 51,34% al 57,63%. Sul singolo ETF comparabile l’accuratezza ordinaria varia di 0,02 punti. | Lasciare in pausa. Misurare se la testa confonde rialzi e ribassi. |
| 05 · Entità | ET130 migliora di poco in USA e peggiora in EU e TR sulla misura aggregata. | Conservare la stima di riferimento. Separare in futuro le code. |
| 06 · Incertezza | I quantili scalati di ET126 superano gli intervalli fissi sul catalogo. Restringerli riduce la copertura. | Mantenere la versione scalata. |
| **07 · Graduatoria** | **Manca nei prospetti di ET130 una misura della testa prodotta esattamente dalle scelte trimestrali di L07.** | **Prima diagnosi sullo storico.** |
| 08 · Rosa | La precisione sui dieci posti e il richiamo possono divergere. In TR ET130 guadagna due rialzi e perde dodici ribassi su 280 posti. | Misurare dopo L07 a ordinamento bloccato. |
| 09 · Sostituzione | L’errore medio scende ma il vantaggio si inverte togliendo i tre mesi più favorevoli. | Rimandare. La convenienza rispetto al titolare è una domanda diversa. |
| 10 · Costi | ET96 rimane il confronto più preciso di ET130. | Lasciare invariato. |
| 11 · Dipendenza | La variante di covarianza è sensibile ai mesi migliori. | Lasciare invariata. |
| 12 · Dimensionamento | Il budget teorico viene centrato al costo di più interventi. | Verificare separatamente il costo dell’adeguamento. |
| 13 · Uscita | In ET128 il vantaggio dello stop adattivo dipende da pochi mesi. | Nessuna modifica nel confronto dei ranghi. |
| 14 · Rientro | In ET130 la variante perde rispetto al riferimento in tutti i panieri. | Conservare il riferimento. |
| 15 · Esecuzione | I cinque scarti di peso vengono corretti con dieci ordini. | Trattare la precisione tecnica separatamente dal rendimento. |

Fonti di sintesi [ET126](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et126/README.md), [ET127](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et127/README.md), [ET128](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et128/README.md), [ET129](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et129/README.md), [ET130](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et130/README.md), [ET131 e B](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et131/README.md). Verifica storica per famiglie [ET118](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et118/RIESAME.md). I singoli verbali ET01–04 non sono identificati. La revisione usa i risultati archiviati, senza rieseguire tutti i conti.

## 4. Quali strade hanno già dato una risposta

- [F24 in Europa](https://github.com/AM1975MA/Test/blob/ffe57a20faa89dcfa1d29a2ae68cedb8c7d1f1bb/PERSEO_F24_F27_EU_20261212.md) su 71 date ha migliorato la correlazione di rango da 0,0261 a 0,0557. La quota dei dieci migliori futuri intercettati nei primi venti è scesa dal 42,11% al 18,31%. L’obiettivo era diverso dall’evento ET90. Il precedente mostra il limite della sola misura globale.
- [U103 e F9](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/docs/perseo/DECISIONI.md) mostrano rispettivamente più vincitori insieme a più perdenti e probabilità più accurate con decisioni invariate. [ET79–82](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et79/README.md) ha già provato il riordino per regressione. Solo 44 delle 92 inversioni interne sono favorevoli.
- [ET121B](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et121b/README.md) ed [ET124](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et122/README.md) hanno già separato la rosa dalla scelta dei due. In TR, a rosa ET90 identica, ORIG trova 48 rialzi e 29 ribassi, ET90 ne trova 41 e 41 su 100 posti. [ET127](https://github.com/AM1975MA/Test/blob/64c041f6247a6ceba102125ac7d9d11f9d7cc71b/research/perseo_20261124/et/et127/README.md) mostra che anche il risultato economico cambia con la regola a valle. Le varianti sulla stessa storia non sono repliche indipendenti.

## 5. Che cosa prendere dagli studi

| Studio | Implicazione per Perseo | Limite di trasferibilità |
|---|---|---|
| [D. Poh et al., 2021 · Building Cross-Sectional Systematic Strategies by Learning to Rank](https://scispace.com/papers/building-cross-sectional-systematic-strategies-by-learning-46lmy28g7i?utm_source=chatgpt&utm_medium=tool) | Misurare l’ordine vicino alla testa e poi valutare apprendimento per coppie o liste. | S04 esamina strategie long/short. La soglia a dieci posti è una proposta locale. |
| [Z. Gong e S. Müller, 2026 · On the predictability of ETF returns with technical predictors](https://scispace.com/papers/on-the-predictability-of-etf-returns-with-technical-6313gsn6gg07?utm_source=chatgpt&utm_medium=tool) | Confrontare sempre la previsione mensile con la sola volatilità e con i segnali di tendenza preesistenti. | S01 addestra su azioni internazionali e trasferisce il modello agli ETF azionari. Perseo ha un universo diverso. |
| [J. Kwiatkowski, 2025 · On Evaluating Loss Functions for Stock Ranking: An Empirical Analysis With Transformer Model](https://scispace.com/papers/on-evaluating-loss-functions-for-stock-ranking-an-empirical-y5dx5kzhcr2v?utm_source=chatgpt&utm_medium=tool) | Isolare l’effetto dell’obiettivo di addestramento sul ranking. | Studio su azioni S&P 500. Non identifica la funzione ottimale per questi panieri. |
| [E. V. P. Bastos et al., 2026 · Statistical Accuracy, Economic Value and Model Instability in ETF Return Forecasting: A Comparison Across Developed and Emerging Markets](https://scispace.com/papers/statistical-accuracy-economic-value-and-model-instability-in-rf7co2468o67?utm_source=chatgpt&utm_medium=tool) | Separare la qualità statistica dal successivo conto. | Previsione temporale su due ETF. Non è una validazione del ranking trasversale. |

Consultati i testi S01 e S04 del progetto e le schede e gli abstract indicizzati per gli altri due lavori. Questi riferimenti orientano il disegno. Le misure sui tre panieri provengono dai file di Perseo.

## 6. Prima attività proposta, da registrare prima del calcolo

**Domanda unica.** A parità di ETF disponibili, quale graduatoria porta più in alto i futuri forti rialzi relativi del mese?

1. **Verificare la parità.** Congelare il catalogo ET119, i rappresentanti idonei, le scadenze, il segno, le probabilità, gli spareggi e tutti gli altri layer. Replicare le AUC archiviate di ET130 prima di qualsiasi estensione. Su ciascuna data salvare l’intera classifica previsionale di ORIG, VOL, ET90 e della regola L07 già scelta nel trimestre. Nessun nuovo addestramento. Mai scegliere dopo gli esiti il migliore fra i dieci criteri storici.
2. **Misurare la testa sul medesimo ordine.** Propongo come metrica primaria NDCG@10 mensile, che assegna più valore a un rialzo al primo posto che al decimo. Rilevanza uno per un rialzo di almeno cinque punti sopra la mediana, zero per gli altri esiti osservati. Sommare i contributi divisi per log₂(posizione + 1) e dividere per il massimo realizzabile sui rappresentanti validi del mese. Tenere i dieci posti come unità sperimentale. La composizione della rosa, il numero di posizioni detenute e i pesi restano fuori dal confronto.
3. **Isolare il motivo del guadagno.** Confrontare gli stessi mesi per metodo, separatamente in ogni paniere, a mese equiponderato. Riportare AP, AUC, ribassi forti nelle stesse posizioni e movimenti fra posti 1–2, 3–10 e successivi. Separare i mesi senza rialzi e quelli con esiti mancanti nella testa di almeno un metodo. Non rimpiazzare i mancanti. Indicare il numero di mesi esclusi e la sensibilità alle esclusioni. A rischio simile confrontare anche l’ordine fra rialzo forte e ribasso forte, mantenendo le tolleranze di ET131. Mostrare esplicitamente le graduatorie identiche.

Prima di misurare, fissare nel protocollo i margini minimi rispetto a ET90, VOL e ORIG, il controllo dei ribassi e le bande simultanee a blocchi di 3, 6 e 12 mesi. Nessuna promozione sullo storico già letto. Se l’ordine di testa non aggiunge informazione oltre a VOL, provare una sola correzione di L07 allenata su confronti tra ETF di rischio simile. Se l’ordine è utile ma il taglio elimina opportunità, esaminare L08 a graduatoria fissa. Solo in seguito misurare il selettore e il conto.

**Riproducibilità.** Dalla radice del repository eseguire `python3 docs/perseo/riesame-20261218/verifica.py`. Lo script controlla le impronte di nove tabelle, riconcilia ET119 con i riepiloghi per il 2022 e il 2024 come anni di inizio, verifica le scelte di ET130 nei rispettivi mesi e localizza la differenza di ottobre 2026. Non richiede prezzi privati.
