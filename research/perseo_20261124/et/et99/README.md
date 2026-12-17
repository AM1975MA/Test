# ET99–101 ed ET100B · Quanto vale conservare un titolare?

17 dicembre 2026 · [Perseo_ET99-101.pdf](Perseo_ET99-101.pdf) · [Scheda](../../../../docs/perseo/esperimenti/2026-12-17_ET99-101_v1.md) · [Controllo ET100B](../../../../docs/perseo/esperimenti/2026-12-17_ET100B_v1.md)

**Decisione. Respingere il filtro di sostituzione.** La probabilità dei forti rialzi sui titolari selezionati resta sottostimata, ma l'errore aggregato sulle due code diminuisce negli USA, in Europa e in TR. L’ordine dei titolari resta poco informativo. Nei cambi con esito il modello evita 31 delle 32 perdite e rinuncia a 19 delle 20 opportunità redditizie. Dopo i primi dodici mesi di previsioni mature non riconosce nessuno dei 48 cambi favorevoli su 106 valutabili fra tutti i candidati iniziali. Conservare UNICA. E14 resta candidata, V01 ferma. Nessuna modifica alle strategie o alle raccolte su date nuove.

## Cronologia, dati e limiti

1. [Scheda e registrazione](https://github.com/AM1975MA/Test/commit/3eb50606bfb265d021193ecccb4c22a8ccde3142). Si modifica solo la decisione di accettare o meno le sostituzioni già proposte da ET83. ET96–98 tratta separatamente i trasferimenti fra titolari.
2. [Previsioni e scelte congelate](https://github.com/AM1975MA/Test/commit/360ab75ac48005fb38fcb180023c7d0bad59fb16). I due soli cambi previsti hanno motivato il [controllo ET100B](https://github.com/AM1975MA/Test/commit/479f6d9ae9cf2b33a14ed66a06fe890896123ca8). [Estensione delle previsioni](https://github.com/AM1975MA/Test/commit/0c93c58b1e49c1c2a2b35f3967a98d802f9ad92e) sui 154 candidati originari, con le 55 decisioni primarie identiche. Questa estensione diagnostica è successiva al conteggio delle scelte e precedente alle nuove misure. Nessuna selezione di una soglia alternativa.
3. [Risultati e controlli](https://github.com/AM1975MA/Test/commit/f848156e293b938659804a53def94e35cdcd3b7e). Sviluppo retrospettivo sugli stessi dati utilizzati per ET83 e ET90. Le ipotesi sono nate dopo aver osservato questi dati. Le verifiche sono interne e non equivalgono a una validazione indipendente o prospettica.

P01 e D2 di ET79. Input Q e verifica M5, [impronte ET55](../et55/inputs.sha256). Un rappresentante per famiglia, USD USA, EUR EU e TR. I rendimenti di prezzo mensili sono da apertura ad apertura fra i primi piani di mesi successivi. Valori e volumi positivi agli estremi, almeno 20 rappresentanti, copertura minima 80%. Dal 2020 per le frequenze e per la dimensione degli scarti. Previsioni congelate [ET90](../et90/README.md) da gennaio 2022 a ottobre 2026, 58 decisioni mensili per mercato. Dei 348 ETF nei piani, 340 hanno esito. Manca l’apertura mensile successiva a ottobre 2026 in USA e TR. Copertura TR insufficiente a novembre e dicembre 2023. Su 1.521 alternative fra i primi dieci depurati dei titolari ne restano 1.479 con esito e stima. Il conto conserva anche le scelte senza esito mensile. Universo, leva, esposizioni, distribuzioni, disponibilità storica, tempi di pubblicazione e rettifiche non sono certificati integralmente. Queste simulazioni non sono rendimenti totali realizzabili.

## ET99 · Previsione e ranking

Forte rialzo se il fondo supera di almeno 5 punti la mediana dei rappresentanti validi del paniere, forte ribasso se perde almeno 5 punti rispetto alla mediana. Fascia centrale altrimenti. Le tre probabilità originarie vengono corrette per ciascun mercato e ruolo, titolare F7 o alternativa. Usiamo solo le scadenze anteriori all’inizio di ciascun trimestre. Il rapporto tra frequenza osservata e probabilità prevista per classe viene avvicinato a uno, con peso n/(n+12) sui dati di n mesi. In assenza di storia nessuna correzione. Si moltiplicano le probabilità per questi fattori e si rinormalizza. Nessun aggiornamento nello stesso trimestre.

| Titolari | N | Probabilità di forte rialzo ET90 → ET99 | Osservata | Brier ET90 → ET99 | Frequenze di ruolo | Riduzione vs ET90 |
|---|---:|---:|---:|---:|---:|---:|
| USA | 114 | 18,19% → 23,58% | 30,70% | 0,3383 → 0,3276 | 0,3450 | 3,16% |
| EU | 116 | 9,11% → 15,47% | 23,28% | 0,2473 → 0,2325 | 0,2330 | 6,01% |
| TR | 110 | 12,44% → 20,88% | 32,73% | 0,3679 → 0,3329 | 0,3559 | 9,53% |

Somma dei due errori di Brier, un voto per mese. Sui soli forti rialzi il punteggio migliora in tutti i panieri. Sui ribassi peggiora leggermente in USA e TR. Le medie previste di forte ribasso sono 15,45%, 5,76% e 14,63% contro 14,91%, 5,17% e 14,55%. Sulle alternative l’errore aggregato passa rispettivamente da 0,3122 a 0,3131, da 0,2514 a 0,2489 e da 0,3364 a 0,3192. [Stime](out/held.csv) · [Fattori](out/params.csv) · [Esiti](out/scored_held.csv) · [Punteggi](out/scores.csv)

**Robustezza.** Sui titolari dal 2024 riduzioni di 5,61%, 6,51% e 14,10%. Escludendo i ripieghi 3,16%, 6,44% e 9,52%. Da dodici mesi maturi 4,59%, 6,36% e 12,56%. Per EU la semplice frequenza di ruolo fa leggermente meglio in ciascuno di questi tre controlli. Intervalli simultanei al 95% sui sei confronti mediante massimo standardizzato, 12.000 blocchi circolari sincronizzati fra mercati sul calendario di 58 mesi con lacune preservate, seme 20261212. Sui 55 mesi comuni disponibili per la verifica di numerosità, mantenendo ciascun mese valido locale nelle medie, solo TR supera entrambi i riferimenti con blocchi di sei mesi. In TR la riduzione assoluta rispetto a ET90 è 0,03505 [0,00111, 0,06898]. Con blocchi di tre mesi resta positiva, con dodici l’intervallo include zero. [Bande](out/bands.csv) · [Differenze mensili](out/monthly.csv)

**Ordine dei due titolari.** Ordinando per probabilità di forte rialzo meno probabilità di forte ribasso, l'identificazione del migliore passa da 27 a 30 su 57, da 23 a 27 su 58 e da 30 a 29 su 55. Totale 86/170 dopo contro 80/170 prima. Differenza media mensile di rendimento del favorito sull'altro fondo −0,46, −0,71 e −1,55 punti. Lo stesso incremento di precisione nelle probabilità non si traduce in una preferenza economicamente utile. [Coppie](out/rank.csv) · [Riferimento sul punteggio di Brier, Murphy 1973](https://journals.ametsoc.org/configurable/content/journals%24002fapme%24002f12%24002f4%24002f1520-0450_1973_012_0595_anvpot_2_0_co_2.xml)

## ET100 · Guadagno sacrificato e valore del cambio

Ogni linea ha una stima separata del vantaggio e dello svantaggio rispetto alla mediana. Per ogni classe, mese e ruolo si usano le parti positive e negative dello scarto storico, con un voto per mese e una correzione di due unità di peso verso la media locale della classe fra i rappresentanti. Moltiplicando per le probabilità delle classi si stimano quattro termini. Il margine netto è il peso moltiplicato per il vantaggio acquisito sullo sfidante e la perdita evitata sul titolare, meno il vantaggio sacrificato sul titolare e la perdita assunta sullo sfidante, meno il preventivo incrementale sul capitale. Il preventivo conserva il segno e può essere negativo. La mediana si cancella nella differenza. Le probabilità non corrette e le frequenze usano le stesse stime di ampiezza.

| Paniere | Validi / proposti | Cambi in utile accettati | Cambi in perdita evitati | Guadagni persi, pp | Perdite evitate, pp | Saldo cambi effettuati, pp |
|---|---:|---:|---:|---:|---:|---:|
| USA | 25 / 26 | 1 / 10 | 15 / 15 | 29,04 | 64,61 | +8,86 |
| EU | 11 / 11 | 0 / 3 | 8 / 8 | 4,98 | 17,39 | 0 |
| TR | 16 / 18 | 0 / 7 | 8 / 9 | 7,13 | 37,76 | −6,54 |

Somme semplici di differenze in punti di capitale a peso iniziale costante, dopo il preventivo. I guadagni persi si riferiscono ai cambi in utile respinti. Sono distinti dai rialzi del titolare persi vendendolo. Il rimpianto, cioè la somma delle opportunità perse e delle perdite accettate, ammonta a 29,04, 4,98 e 13,67 punti contro 37,91, 4,98 e 7,13 mantenendo sempre. Solo TR cede un forte vincitore nella nuova regola. Accettando tutti i cambi di ET83 i saldi sono −26,70, −12,41 e −37,17 punti. Con il veto ET92 −12,14, −2,39 e −24,43.

| Paniere | Rialzi relativi forti sacrificati stimati / reali¹ | Perdite relative assunte stimate / reali¹ | Margine netto medio atteso / reale |
|---|---:|---:|---:|
| USA | 24,36 / 22,60 | 28,69 / 42,39 | −0,58 / −1,07 |
| EU | 6,52 / 9,11 | 9,10 / 10,16 | −0,46 / −1,13 |
| TR | 18,34 / 30,47 | 19,75 / 35,75 | −0,63 / −2,32 |

¹ Somme ipotizzando di effettuare tutti i cambi validi, in punti di capitale. I forti rialzi sono i contributi oltre la mediana nei casi da almeno 5 punti. Le perdite assunte si riferiscono a tutti gli scarti negativi degli entranti. In USA la previsione del vantaggio perso sui forti vincitori è vicina alla somma osservata, ma l'entità delle perdite relative degli entranti è sottostimata.

**Errore del margine.** MSE USA 0,002855 contro 0,002939 grezzo e 0,003208 a zero. EU 0,000557 contro 0,000621 e 0,000658. TR 0,001671 contro 0,001910 e 0,002099. Miglioramento descrittivo contro zero anche escludendo un caso alla volta. Quello USA contro il grezzo può cambiare segno. Un solo mese comune di confronto. Nessuna inferenza simultanea su questi margini. [Decisioni](out/decisions.csv) · [Valore e rimpianto](out/value.csv) · [Componenti](out/opportunity.csv) · [Errori](out/errors.csv) · [Omissioni](out/exclude.csv)

### ET100B · Perché il filtro si ferma

Fra 154 candidati ammissibili originari, 146 hanno esito. Con almeno 12 mesi maturi per entrambi i ruoli ne restano 106, comprendenti 38 della prova principale. Il margine previsto è negativo in tutti e 106 ancor prima dei costi. I candidati redditizi sono 12/32, 19/41 e 17/33. I margini netti medi previsti e reali in punti sono −0,87 / −0,84, −0,51 / −1,30 e −0,78 / +0,42. Ordinando i cambi redditizi rispetto a quelli in perdita l'area ROC su questo gruppo è 0,604, 0,502 e 0,529. Per confronto fra tutti i 146 esiti è 0,573, 0,417 e 0,468. I punteggi non sostengono una diversa soglia comune.

Le sole frequenze rifiutano tutte le 106 sostituzioni. Usando invece probabilità non calibrate con le stesse ampiezze per ruolo, sono positivi 0, 22 e 6 margini netti. Sui 22 casi EU il saldo sarebbe −39,95 punti a peso fisso, sui sei TR +2,81. Il vantaggio storico attribuito alla posizione già selezionata può oscurare le opportunità individuali. In USA perfino le stime senza correzione non danno vantaggi, quindi la sola calibrazione non spiega il fenomeno. [Tutti i candidati](out/proposals.csv) · [Diagnosi](out/diagnostics.csv) · [Probabilità sui nomi coinvolti](out/lines.csv)

## ET101 · Il conto

Una proposta ET83 viene eseguita solo con margine previsto oltre 1e-12 e dopo il controllo sul costo riprezzato. Nessuna seconda scelta. Stesso motore del conto D2, stop, rientri, vincoli e cassa, dal 3 gennaio 2022 al 2 novembre 2026. Non si aggiunge il preventivo ai costi già applicati dal motore.

| Paniere | UNICA | F7 | ET83 | Probabilità grezze | Calibrato | Δ CAGR in pp, base / 30 pb / ritardo / congiunto |
|---|---:|---:|---:|---:|---:|---:|
| USA | 50,30% | 46,73% | 47,56% | 51,37% | 53,53% | +3,23 / +3,00 / +2,19 / +1,97 |
| EU | 24,36% | 23,79% | 19,88% | 25,33% | 24,36% | 0 / 0 / 0 / 0 |
| TR | 43,69% | 42,33% | 35,22% | 39,63% | 41,60% | −2,08 / −2,01 / −2,08 / −2,01 |

15 o 30 pb per lato più 1 per ordine, un'apertura di ritardo, stress congiunto con 10 pb ulteriori sugli stop. Frequenze sempre uguali a UNICA sul conto. In USA l'unico cambio è da SLV a UNG il 2 agosto 2022 dopo cinque mesi di previsioni mature. In TR si cede LU0292109344 per IE00B3WJKG14 il 4 gennaio 2022, senza alcuna previsione precedente per la calibrazione. In quella prima data la scelta è identica al modello grezzo. Togliendo l’unica scelta in ogni conto si torna esattamente a UNICA. Nessuna sostituzione eseguita senza esito. I cali massimi base sono 24,84%, 18,83% e 26,31%. In TR a 30 pb il peggioramento supera il limite di un punto (1,26). Escludendo i tre mesi più favorevoli il saldo log relativo in punti diventa −2,17, 0 e −7,05. Le bande economiche annualizzate sui cinque confronti con varianza non nulla includono zero nella prova principale. Mancano numerosità, vantaggio simultaneo e stabilità. [Conti](out/accounts.csv) · [Stabilità](out/stability.csv) · [Mesi](out/log_changes.csv)

**Possibile prosecuzione.** Stimare direttamente lo scarto fra sfidante e titolare come correzione della media storica per ruolo, a confronto con la media da sola. Misurare il contributo specifico della coppia su nuove date, anche nelle astensioni, prima di fissare un intervento. ET83B ha già provato a prevedere il margine su candidati osservati. Serve evidenza incrementale su quel controllo. Nessuna nuova raccolta attivata.

## Replica e controlli

[Stima](estimate.py) · [Motore](book.py) · [Misura](score.py) · [Controlli](check.py) · [Script](replica.sh) · [Generatore PDF](report.py). Da una copia del ramo, verifica dei file senza archivi privati.

```bash
cd research/perseo_20261124/et
bash et99/replica.sh
```

Per ricalcolare in una copia separata ripristinare in inputs/ETF gli originali privati Perseo_Q_Ricerca_20261213.zip e Perseo_M5_Listwise_Top2_20261211.zip secondo le [impronte ET55](../et55/inputs.sha256). Il programma controlla entrambi, estrae Q in una directory temporanea e usa le probabilità già depositate di ET90. Non vengono distribuiti prezzi grezzi. Per rigenerare anche quelle probabilità vedere la [replica ET90](../et90/README.md).

```bash
bash et99/replica.sh full
python3 et99/report.py Perseo_ET99-101.pdf
```

Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, ReportLab 4.4.10. Inter Regular e Bold in INTER_DIR. [Input](inputs.sha256) · [Stime primarie](locked.sha256) · [Estensione](lockedB.sha256) · [35 file di esito](outputs.sha256). Ricalcolo integrale da directory pulita con identiche impronte SHA-256. [Calibrazione ricostruita](out/audit.csv) con scarto massimo inferiore a 6 × 10⁻¹⁶. [24 controlli](out/controls.csv) con 12.670 eseguiti di riferimento verificati, riprodotti 12 conti ET83, riconciliati 74 percorsi. Le impronte possono risentire delle versioni numeriche e della compressione. Ogni archivio gzip suddiviso si legge concatenando in ordine le tabelle dopo averne interpretato separatamente l'intestazione.
