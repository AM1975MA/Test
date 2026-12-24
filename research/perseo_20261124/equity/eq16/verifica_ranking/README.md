# EQ16 · Quando su TR manca il secondo ETF

24 dicembre 2026 · Perseo / ETF · [Piano iniziale](https://github.com/AM1975MA/Test/blob/dd7b7e8769756d710423123762394de65fcb3a24/research/perseo_20261124/equity/eq16/verifica_ranking/PIANO.md) · [EQ16](https://github.com/AM1975MA/Test/blob/dd7b7e8769756d710423123762394de65fcb3a24/research/perseo_20261124/equity/eq16/README.md) · [EQ17](https://github.com/AM1975MA/Test/blob/dd7b7e8769756d710423123762394de65fcb3a24/research/perseo_20261124/equity/eq17/README.md) · [EQ19B](https://github.com/AM1975MA/Test/blob/dd7b7e8769756d710423123762394de65fcb3a24/research/perseo_20261124/equity/eq19b/README.md)

**La scelta di come completare la coppia conta.** Aggiungendo alla selezione autonoma gli equivalenti dei leader USA, il CAGR simulato del catalogo TR sale dal **2,10% al 12,30%**. Gran parte del miglioramento si ritrova nei mesi con un solo equivalente. A copertura completa per entrambe le graduatorie, quella USA più ampia perde il vantaggio. Manteniamo UNICA e F7 storico come riferimenti per la ricerca.

## 1 · Perché F7 ha cambiato decisione

Ho ricalcolato il margine e la frequenza dei successi mantenendo le previsioni originali. F7 richiede attivazione, margine positivo e frequenza corretta superiore al 50%. Ho incluso solo gli esiti chiusi prima del mese della decisione e verificato che il segnale fosse già noto. EQ16 aveva riscontrato lo stesso abbinamento per 33.304 coppie a sei mesi.

- **3 settembre 2025.** Nella serie storica H le chiusure mancanti del 5 dicembre 2023 eliminavano un mese di stima. Con 72 configurazioni su 96 H conservava G2X. La versione C accettava la previsione a sei mesi e passava a W1TB con soli 2,89 punti base di margine logaritmico previsto. Con i dati corretti, EQ17 recupera 96 configurazioni e il ramo ricalibrato G conserva G2X.
- **2 luglio 2026.** A parità di previsione, H cambiava da VVSM a CIB0 con frequenza 51,30% su una memoria di 75 proposte. C manteneva VVSM con 49,38% su 93 proposte. L’ultimo esito risaliva al 2 giugno. Omettendo solo la proposta TR del settembre 2025, C sale al 50,47% e cambia decisione. Ci sono 14 omissioni singole che ribaltano la scelta. Il ramo G conserva VVSM.

Rendimenti dell’intero conto rettificato EQ17, con la sola posizione controversa mantenuta, liquidata o sostituita. Il confronto usa le alternative originarie di EQ16.

| Intervallo | Mantieni | Liquidità | Sostituisci | Acquisto meno cassa |
| :--- | ---: | ---: | ---: | ---: |
| 03/09–02/10/2025 | 17,32% | 5,58% | 5,90% | 0,32 pp |
| 02/07–04/08/2026 | −6,09% | 0,04% | 0,11% | 0,07 pp |

A settembre ha contato conservare le miniere aurifere. A luglio ha contato uscire dai semiconduttori. Il limite di acquisto consentiva solo 22 quote di CIB0. I percorsi partono nel 2020 e a luglio hanno capitali diversi. I due episodi sono già noti e non bastano per scegliere una soglia.

## 2 · Stessi leader USA, tre modi di completare la coppia

Il confronto riguarda la **selezione mensile** con due pesi obiettivo del 50%, senza protezioni di portafoglio. Le performance delle strategie complete X e UNICA vanno valutate separatamente.

- **A** usa la coppia autonoma EQ12 senza vincolo di cluster. Già incorpora segnali USA su un universo ristretto, ripiego e F7. Il termine «locale» del piano va precisato. Solo **HL** prende direttamente i primi due ETF della graduatoria locale U76. **U109** è la coppia storica di riferimento.
- **RA, R149 e RC** cercano gli stessi due leader tra 149 ETF USA e conservano gli equivalenti distinti disponibili su TR. RA completa con A in ordine di preferenza, R149 con HL, RC lascia in cassa la quota scoperta. Nessuna riallocazione della quota inutilizzata.

| Coppia | CAGR | Stress | DD max | Sharpe | Sortino | Mediana 90 | Cassa |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 2,10% | −1,73% | −42,72% | 0,20 | 0,35 | 2,94% | 24,91% |
| RA | 12,30% | 8,20% | −39,25% | 0,66 | 1,22 | 14,01% | 35,33% |
| HL | 6,51% | 5,66% | −49,96% | 0,36 | 0,64 | 5,67% | 39,75% |
| R149 | 15,49% | 11,84% | −36,91% | 0,71 | 1,44 | 16,02% | 38,29% |
| RC | 15,55% | 11,72% | −37,28% | 0,95 | 1,89 | 14,70% | 57,08% |
| U109 | 15,39% | 13,28% | −30,85% | 0,70 | 1,40 | 10,74% | 34,78% |

Tutte le colonne riguardano il catalogo nello scenario ordinario, salvo il CAGR sotto stress congiunto e la mediana dei CAGR ordinari dei 90 panieri. DD indica il calo massimo giornaliero dal picco. Sharpe e Sortino sono annualizzati da rendimenti mensili con soglia zero. La cassa media comprende le quote non investite per i limiti di esecuzione.

**RA supera A in 90 panieri su 90 nei quattro scenari.** Sul catalogo il vantaggio è di 10,20 punti annui in condizioni ordinarie e 9,93 sotto stress. Anche usando HL come ripiego il contributo è positivo, con R149 sopra HL di 8,99 punti in 89 panieri su 90 in ordinario. La cassa RC supera R149 di appena 0,06 punti sul catalogo e vince solo in 23 panieri su 90.

**R149 contro U109.** Con 10.000 € il capitale finale ordinario è 26.758 € contro 26.590 €. R149 guadagna 0,11 punti annui in ordinario e 0,19 con il solo costo maggiorato, ma perde 1,86 con una seduta di ritardo e 1,43 nello stress congiunto. Il calo massimo peggiora di 6,06 punti in ordinario. Nessuna promozione.

## 3 · Il ruolo della copertura

In **10 mesi su 82** non si trova nessun equivalente distinto, in **29** se ne trova uno e in **43** si trovano entrambi. Queste simulazioni aggiuntive sono state definite dopo la prima lettura e servono a capire il meccanismo.

| Coppia | CAGR | Stress | DD max | Sharpe | Sortino | Mediana 90 | Cassa |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| solo1 | 11,34% | 6,47% | −26,38% | 0,65 | 1,24 | 10,62% | 27,98% |
| solo2 | 1,61% | −1,38% | −52,63% | 0,18 | 0,30 | 5,55% | 32,28% |
| RA76 | 3,60% | 0,78% | −28,55% | 0,28 | 0,44 | 4,57% | 28,89% |
| comune149 | 0,51% | −2,59% | −53,39% | 0,12 | 0,20 | 2,42% | 28,53% |
| comune76 | 4,49% | 1,48% | −40,28% | 0,31 | 0,55 | 5,53% | 28,74% |

- **solo1** applica RA soltanto quando trova un equivalente, lasciando A negli altri mesi. Il CAGR arriva all’11,34% con un calo massimo del 26,38%. **solo2** applica RA soltanto quando ne trova due e scende all’1,61%. I rendimenti dei due percorsi non si sommano. Nel secondo caso il catalogo è meno favorevole dei panieri, dove solo2 batte A in 79 casi su 90.
- **RA76** restringe la graduatoria ai 74 nomi comuni con i 76 di EQ12. Con lo stesso ripiego A rende il 3,60% contro il 12,30% di RA. Per eliminare la differenza di copertura, **comune149** e **comune76** usano le due graduatorie solo nei 27 mesi in cui entrambe trovano due equivalenti e A nel resto del periodo. Il CAGR sull’intero percorso diventa 0,51% contro 4,49%. La graduatoria ampia vince in 7 panieri su 90. Questa prova conferma con un ripiego diverso l’indicazione di EQ19B.

## 4 · Rendimenti del catalogo per anno

| Periodo | A | RA | HL | R149 | RC | U109 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2020 | 4,33% | 13,52% | 6,90% | 7,29% | 15,87% | 6,95% |
| 2021 | −10,12% | 12,76% | −11,61% | 3,86% | 7,30% | 6,69% |
| 2022 | −28,78% | −20,31% | −5,50% | −9,66% | 3,43% | −13,07% |
| 2023 | 18,63% | 18,23% | −10,86% | −1,18% | 17,73% | 2,61% |
| 2024 | 5,23% | 6,68% | −8,30% | 14,52% | 15,67% | −3,26% |
| 2025 | 5,37% | 22,15% | 21,78% | 29,43% | 15,98% | 57,30% |
| 2026 · 10 mesi | 31,22% | 40,58% | 73,06% | 81,46% | 32,24% | 71,67% |

Da apertura di inizio anno ad apertura di inizio anno successivo. Il 2026 si ferma all’apertura del 2 novembre. RA batte A in sei dei sette intervalli. Nel 2022 attenua la perdita di 8,47 punti. Nel 2023 resta indietro di 0,40 punti.

CAGR per sottoperiodo, con il secondo intervallo fino al 2 novembre 2026.

| Periodo | A | RA | HL | R149 | RC | U109 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2020–23 | −5,66% | 4,79% | −5,54% | −0,13% | 10,92% | 0,44% |
| 2024–26* | 14,15% | 23,82% | 26,18% | 41,78% | 22,42% | 40,34% |

## 5 · Attendibilità e replica

**Incertezza.** I panieri si sovrappongono e attraversano gli stessi mesi. Su 5.000 ricampionamenti sincronizzati a blocchi circolari di sei mesi, le bande simultanee al 95% includono lo zero. Gli otto confronti comprendono due coppie, due scenari e due misure, catalogo e mediana degli scarti. Per RA meno A sul catalogo in ordinario la banda va da −5,94 a +26,34 punti. Per R149 meno U109 va da −13,39 a +13,60. Sono diagnostiche sullo storico già usato. Non è stato svolto un nuovo addestramento o un test su dati inediti.

**Sequenza temporale.** Riutilizzate le stime progressive archiviate e le corrispondenze di EQ19B. Per gli equivalenti si usano fino a 253 sedute comuni precedenti, almeno 26 intervalli settimanali, correlazione minima 0,75 ed errore relativo massimo 0,75. Dati anteriori alla formazione e piani disponibili entro l’esecuzione comune. Controllate 7.462 combinazioni mese e paniere. Invertendo l’ordine dei leader non cambia la coppia. Riordinando A e HL non cambiano i rendimenti.

**Esecuzione simulata.** Conto P di EQ17, 1.848 ETF TR, 2 gennaio 2020 – 2 novembre 2026. Quote intere, 1 € più 15 punti base per ordine, acquisti entro l’1% del volume mediano delle 20 sedute precedenti, margine del 5%, altri 50 punti base sulle vendite oltre il 5% del volume mediano. Stress con 30 punti base e un’apertura di ritardo, anche separatamente. Prezzi Xetra, distribuzioni lorde, imposte escluse. Disponibilità storica su TR ed eseguiti reali non certificati. In R149 ordinario sul catalogo due ordini superano il volume riportato, di cui uno con volume nullo.

**Controlli.** 14 configurazioni × 91 universi × 4 scenari = 5.096 simulazioni, inclusi 1.456 controlli U109, HL, R149 e R76 riconciliati con EQ19B. In totale 1.438.984 ordini simulati. I file CSV riportano i tassi in frazioni. In anni.csv i periodi oltre dodici mesi sono annualizzati. In confronti.csv senza_1 e senza_3 azzerano per entrambi i rendimenti dei mesi di massimo vantaggio logaritmico mantenendo la durata. Il catalogo è j=90.

Per riprodurre i risultati, collocare eq16v nella cartella vuota work, impostare ARCHIVI alla cartella dei sei ZIP privati elencati in archivi.sha256 ed eseguire da work il comando `bash eq16v/replica.sh` con Python, NumPy, pandas, g++ e unzip. Il pacchetto privato include conti, coppie, saldi e rendimenti. Le quotazioni rimangono negli archivi privati.
