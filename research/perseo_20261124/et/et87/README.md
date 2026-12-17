# ET87–89 · Si può prevedere quale ETF resterà molto indietro?

17 dicembre 2026 · Studio retrospettivo · [Perseo_ET87-89.pdf](Perseo_ET87-89.pdf) · [Protocollo](../../../../docs/perseo/esperimenti/2026-12-17_ET87-89_v1.md) · [Studio precedente](../et84/README.md)

**Decisione. Respingere il dimezzamento automatico.** Il filtro riconosce 7 dei 39 casi gravi e segnala anche 10 forti vincitori. Il modello completo non supera entrambi i confronti predittivi in alcun paniere. Negli USA il calo massimo migliora a spese del rendimento. Il vantaggio TR cambia segno togliendo una sola decisione. EU non genera allarmi. UNICA resta il riferimento, E14 candidata e V01 ferma. Nessuna modifica alle raccolte su date nuove, alle regole o ai conti reali.

## Tracciabilità

| Passaggio | Cosa era noto |
|---|---|
| [Protocollo ET87–89](https://github.com/AM1975MA/Test/commit/e9a62d54b844ce1c46a71712af711f32dec2da9e) | Archivio storico già esplorato. Specifica depositata prima dei calcoli di questo ciclo. |
| [Segnali e scheda ET87B](https://github.com/AM1975MA/Test/commit/5329805b31bcbb90aa5fd79ba59f3e32d80cd279) | Coefficienti, probabilità e allarmi salvati prima delle nuove misure. [ET87B](../../../../docs/perseo/esperimenti/2026-12-17_ET87B_v1.md) aggiunta vedendo il numero di allarmi e l'assenza di interventi EU. |
| [Misure ET87–89](https://github.com/AM1975MA/Test/commit/13423ff0c49763ab72c3c0597ed6f1778e44793c) | Confronti, eseguiti simulati, conti, omissioni e intervalli. |
| [Scheda ET89B](https://github.com/AM1975MA/Test/commit/4929f8f96c153046b70bc42d7f1a50cd272afe3b) | Verifica aggiunta **dopo** i risultati, motivata da UNG, dai mesi TR senza esito e dal piano di una seduta. |
| [Controlli e replica](https://github.com/AM1975MA/Test/commit/89e6b293f4b5b980a0fb5bc0d119d05961af0a38) | Ricostruzione delle probabilità, date, allarmi e ordini. Ricalcolo integrale con gli stessi 38 file di risultato. |

## Dati e previsione · ET87

La previsione riguarda i due titolari F7 al primo piano del mese. Ogni rendimento è misurato da apertura ad apertura fino al primo piano del mese seguente. Un caso è grave se perde almeno **5 punti percentuali rispetto alla mediana** dei rappresentanti validi del proprio paniere. Un forte vincitore supera la mediana di almeno 5 punti. La soglia è relativa, distinta dallo stop. Nessuno dei 39 casi gravi ha un rendimento assoluto positivo.

P01, un rappresentante per famiglia. Dati di prezzo D2 da Q e M5 secondo [ET79](../et79/README.md). Dal 2020 per l'addestramento, gennaio 2022 – ottobre 2026 per le 58 decisioni mensili per mercato. Fra 58.244 righe di fondi, 58.030 hanno una stima utilizzabile. Tutti i 348 titolari hanno una previsione. Per assegnare gli esiti servono prezzi e volumi positivi agli estremi, almeno 20 rappresentanti e copertura dell'80%. Restano 340 esiti in 170 coppie. Mancano il rinnovo successivo in ottobre 2026 per USA e TR e la copertura TR di novembre e dicembre 2023 (23/715 e 26/727). Tre date EU tra agosto e ottobre 2026 usano il recupero da archivio segnalato da P01. [Date](out/clock.csv) · [Copertura](../et79/out/coverage.csv) · [Controllo dei piani](out/reconciliation.csv)

[Modello](risk.py) logistico per paniere, ristimato ogni trimestre con finestra crescente e soli esiti maturi prima dell'inizio del trimestre. Pesi uguali per mese e poi per fondo. Penalizzazione L2 di 0,10 sulla perdita media, standardizzazione sui dati di stima. Le 64 chiusure precedenti forniscono gli scarti giornalieri rispetto alla mediana locale. Sei variabili descrivono volatilità a 63 sedute, rapporto 21/63, momentum normalizzato a 21 e 63, quota dei quadrati negativi e massimo ripiegamento cumulato. Controlli con frequenza storica locale e sola volatilità relativa a 63. [Coefficienti](out/model.csv) · [Segnali congelati](out/signals.csv) · [Esiti](out/results.csv)

| Titolari | Esiti | Gravi | Brier storico | Brier volatilità | Brier completo | AUC vol. / completa | Rischio medio stimato / osservato |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 114 | 17 | 0,12759 | 0,11864 | 0,11976 | 0,737 / 0,713 | 17,12% / 14,91% |
| EU | 116 | 6 | 0,04974 | 0,05058 | 0,05042 | 0,571 / 0,602 | 8,87% / 5,17% |
| TR | 110 | 16 | 0,12907 | 0,12222 | 0,12470 | 0,639 / 0,576 | 12,29% / 14,55% |

Il Brier misura l'errore quadratico medio delle probabilità, con uguale peso per mese. Più è basso, meglio è. L'AUC misura l'ordinamento dei casi gravi rispetto agli altri. Dal 2024 il Brier completo supera in errore quello a sola volatilità in tutti i panieri. Fra i primi dieci ORIG la specifica completa riduce l'errore contro la volatilità negli USA (0,14070 contro 0,14253) e in TR (0,14783 contro 0,14947), ma peggiora in EU (0,12343 contro 0,12216). Il risultato sui candidati non si trasferisce ai due titolari. [Misure per campione](out/skill.csv) · [Calibrazione](out/calibration.csv)

### Ordine interno della coppia · ET87B

Il modello deve assegnare più rischio al fondo che renderà meno. Lo scarto è il rendimento del fondo ritenuto più sicuro meno quello del più rischioso, in punti mensili. Il riferimento casuale è 50%. Un pareggio vale mezzo successo.

| Paniere | Corretto completo / vol. | Media / mediana completa | Media / mediana vol. | Se uno solo è grave, completo / vol. | In disaccordo, completo / vol. |
|---|---:|---:|---:|---:|---:|
| USA | 28/57 · 25/57 | −2,55 / −0,81 | −2,85 / −1,16 | 11/13 · 10/13 | 4/5 · 1/5 |
| EU | 30/58 · 27/58 | +0,04 / +0,34 | −0,06 / −0,51 | 4/6 · 3/6 | 11/19 · 8/19 |
| TR | 29/55 · 29/55 | −0,50 / +0,52 | −0,50 / +0,52 | 9/14 · 9/14 | nessuna discordanza |

Sulle date discordanti lo scarto medio e mediano completo vale +1,70 e +3,50 punti USA, +0,16 e +2,29 EU. La volatilità indica l'altro titolo e inverte i segni. Il sottoinsieme con esattamente un errore grave si conosce solo a posteriori. In TR le sei variabili non cambiano mai l'ordine della coppia rispetto alla volatilità. [Coppie](out/pairs.csv)

## Allarmi e costo delle rinunce · ET88

Intervenire su un solo titolare a probabilità almeno pari sia al 25% sia al 90° percentile locale. Ha priorità la stima più alta, poi il primo slot. Dimezzare il suo peso di riferimento UNICA e tenere libera la differenza fino al **prossimo piano nativo F7**, anche inframensile. Nessuna sostituzione. Difese ordinarie invariate.

| Paniere | Emessi | Valutabili | Gravi centrati | Forti vincitori | Intermedi | Gravi mancati | Ordini diversi |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 17 | 17 | 6 | 8 | 3 | 11 | 17 |
| EU | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| TR | 6 | 4 | 1 | 2 | 1 | 15 | 5 |
| Totale | 23 | 21 | 7 | 10 | 4 | 32 | 22 |

Precisione descrittiva 7/21 (33,3%), richiamo 7/39 (17,9%). L'assenza di allarmi EU dipende anche dalla massima probabilità sui titolari, 15,96%. Solo sei gravi EU, sotto il minimo di dieci. Senza cambiare gli allarmi, a 3 punti si intercettano 8 casi gravi su 64, a 8 punti 6 su 17. La regola con sola volatilità dà sei allarmi USA, due corretti e tre forti vincitori, nessuno negli altri conti. [Rilevazione](out/detection.csv) · [Pesi](out/weights.csv) · [Durate](out/alerts.csv)

Sul mese intero, senza stop o costi e a pesi fissi, dimezzare il peso avrebbe evitato perdite per 25,33 punti USA e 8,27 TR, rinunciando rispettivamente a 44,81 e 1,42 punti di rialzi. Sono somme di contributi su basi mensili, prive di capitalizzazione. Per allarme misurabile l'effetto medio assoluto / rispetto alla mediana è −1,15 / −1,40 punti USA e +1,71 / +1,48 TR. Nel conto il piano può finire prima e la riduzione può non cambiare gli ordini.

Come veto sui 111 cambi ET85 già accettati e misurabili, il segnale avrebbe bloccato sei cambi, tre profittevoli. Dei 22 cambi con danno netto di almeno 5 punti di capitale ne intercetta uno. Le somme dei margini a stato comune valgono 13,98 punti di perdite evitate e 13,84 di guadagni persi. Il confronto è con il titolare e comprende i costi della prova ET85. [Cambi](out/swaps.csv)

## Conto e difese · ET89

Dal 3 gennaio 2022 al 2 novembre 2026. CAGR e massima flessione alle aperture sul conto continuo in USD per USA e in EUR per EU e Trade Republic (TR). Ricostruzione D2 come ET81. Il confronto TR corretto qui è 43,69%, distinto dal 42,65% della simulazione originale. Scarti calcolati prima dell'arrotondamento.

| Paniere | F7 | UNICA | Volatilità | Completo | Δ vs UNICA | Calo UNICA → completo | Stop / rientri in entrambi |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 46,73% | 50,30% | 45,12% | 45,40% | −4,90 pp | −24,84% → −17,41% | 56 / 54 |
| EU | 23,79% | 24,36% | 24,36% | 24,36% | 0,00 pp | −18,83% → −18,83% | 10 / 11 |
| TR | 42,33% | 43,69% | 43,69% | 45,37% | +1,69 pp | −26,31% → −23,70% | 37 / 33 |

[Conti](out/accounts.csv) e [motore](account.py). Per ogni riga con omissione vuota, il campo key identifica la serie corrispondente nei file nav e orders della [cartella dei risultati](out/). Gli ordini riportano data, strumento, causale, controvalore e commissione. Da UNICA al filtro gli ordini dal 2022 passano da 418 a 414 in USA, restano 261 EU e 399 TR. Rotazione annua lorda da 29,51 a 26,13 volte USA, 20,83 EU e da 32,36 a 31,32 TR. Costi nominali cumulati da 11.753 a 9.199 USD, 3.257 EUR e da 5.953 a 5.687 EUR, su capitali che evolvono diversamente.

| Δ CAGR vs UNICA in punti | Costi variabili doppi | Ritardo | Congiunto | Senza i tre interventi migliori |
|---|---:|---:|---:|---:|
| USA | −3,97 | −5,70 | −4,65 | −8,39 |
| EU | 0,00 | 0,00 | 0,00 | nessun intervento |
| TR | +1,83 | +1,39 | +1,58 | −1,75 |

Base 15 punti base per lato più 1 per ordine. Prove a 30 punti base, ritardo di un'apertura e combinazione con ulteriori 10 punti base sugli stop. Ultima colonna in base, togliendo insieme le tre decisioni più favorevoli individuate una alla volta. Omettendo invece i tre **mesi** migliori, gli scarti logaritmici medi annualizzati sulle osservazioni residue valgono −6,11, 0 e −1,19 punti. [Mesi](out/months.csv) · [Sensibilità](out/sensitivity.csv)

### Come cambiano gli scarti con stop e rientri

Ogni colonna di livello confronta filtro e UNICA nello **stesso** regime. Valori pari a 100 volte la differenza dei rendimenti logaritmici cumulati, senza annualizzazione. Le variazioni fra colonne misurano come cambia il vantaggio relativo del filtro con le difese.

| Paniere | A senza nuovi stop | B stop con rientro rinviato | B − A | C rientro ordinario | C − B |
|---|---:|---:|---:|---:|---:|
| USA | −18,93 | −9,61 | +9,32 | −16,00 | −6,39 |
| EU | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| TR | +4,29 | +4,26 | −0,03 | +5,64 | +1,38 |

A sospende i nuovi stop dal 2022. Resta in ciascun conto un rientro ereditato. B differisce il riacquisto della stessa linea fino al piano F7 successivo, rispettando vincoli preesistenti più lunghi. C applica SHOCK_DEPTH ordinario. La simulazione ricostruisce le decisioni successive e i livelli di cassa, perciò l'attribuzione dipende dal percorso. Negli USA lo svantaggio esiste già in A. In TR il rientro ordinario contribuisce al margine. Nessuna raccomandazione di togliere le difese. [Effetti](out/effects.csv)

### Verifica degli episodi · ET89B

[Verifica aggiunta a posteriori](../../../../docs/perseo/esperimenti/2026-12-17_ET89B_v1.md) · [Episodi individuali](out/episodes.csv) · [Omissioni congiunte](out/exclusions.csv) · [Segno](out/direction.csv)

- **TR.** L'unico caso grave intercettato, 3 gennaio 2024, chiude il mese 22,89 punti sotto la mediana. Un nuovo piano arriva dopo una sola seduta. Gli eseguiti restano identici con e senza allarme. Il 2 ottobre 2026, invece, la riduzione cambia il conto ma manca il rinnovo mensile necessario al punteggio. Togliendo questa decisione il Δ CAGR passa da +1,69 a −0,71 punti. Togliendo anche quella del 2 novembre 2023, sfavorevole e non valutabile, resta +0,71 con calo massimo del 26,31%. La rimozione congiunta dei due interventi sullo strumento più segnalato, IE00BMDKNW35, porta lo scarto a +3,02.
- **USA.** UNG genera 11 allarmi su 17. Ignorarli tutti porta il Δ CAGR da −4,90 a +1,79. Togliere solo il 4 febbraio 2025, quando UNG supera la mediana di 40,46 punti, lo porta a −1,29. Queste omissioni diagnosticano la concentrazione. Applicarle come regola oggi selezionerebbe gli strumenti con il senno di poi.
- **Ampiezza e direzione.** Uno scarto assoluto di almeno 5 punti si presenta in 17/21 allarmi misurabili e in 120/319 casi senza allarme. Per singolo paniere sono 14/17 contro 38/97 USA, nessun allarme contro 33/116 EU, 3/4 contro 49/106 TR. Tra i 17 allarmi con ampio scarto ci sono più vincitori che perdenti. Campioni piccoli e ripetuti sugli stessi fondi, senza inferenza causale.

## Controlli e decisione

Gli [intervalli simultanei](out/bands.csv) al 95% coprono tutti lo zero dove stimabili. Due famiglie separate di sei confronti con massimo standardizzato, 12.000 repliche di blocchi circolari sincronizzati, seme 20261212. Blocchi da 6 mesi, controllo a 3 e 12. Per il Brier 55 mesi comuni mantenendo le lacune sulla griglia, per i conti 58. In EU lo scarto contro UNICA è identicamente nullo. Il miglioramento rispetto alla volatilità sui mesi comuni è −0,00081 USA, +0,00029 EU e −0,00248 TR. In USA la variante perde anche contro F7. Falliscono i requisiti predittivi e quelli economici, inclusi +0,50 punti di CAGR contro UNICA in ciascun conto e stabilità alle omissioni.

**Controlli interni di Codex.** Il codice prova l'invarianza delle stime rimuovendo i dati immaturi e alterando gli esiti correnti. [Riconciliazione](audit.py) su tutte le date, errore massimo delle probabilità ricostruite inferiore a 1e−15. [24 controlli](out/controls.csv) di UNICA e F7 in quattro scenari con saldi identici e ordini corrispondenti. Ricalcolati commissioni, saldi, CAGR, cali e identità degli effetti. I 23 confronti per omissione coincidono con le misure archiviate. Dati di prezzo, calendario, esiti di previsione e conto restano separati. La replica usa lo stesso codice e gli stessi archivi. Manca una revisione indipendente.

**Limiti.** Storico riutilizzato e osservazioni dipendenti. Rettifiche D2, distribuzioni, disponibilità storica, tempi di pubblicazione, valuta, leva, copertura e classificazioni sono incompleti. Il confronto riguarda rendimenti di prezzo e una simulazione con attriti ipotizzati. Non dimostra rendimenti totali realizzabili.

**Prossima ipotesi, ancora da registrare.** Su date nuove stimare separatamente probabilità di forte ritardo e di forte vantaggio. Verificare se, a parità di volatilità, si distingue il segno e se la perdita evitata supera i rialzi sacrificati e i costi. Registrare anche i casi senza intervento. Mantenere il confronto con la conservazione del titolare e le verifiche di sostituzione già programmate.

## Replica

Da una copia del ramo di ricerca, con Bash e GNU sha256sum. La verifica delle tabelle non richiede i dati privati.

```bash
cd research/perseo_20261124/et
bash et87/replica.sh
```

Per ricalcolare, usare una copia di lavoro separata. Ripristinare gli originali privati della cartella ETF in `inputs/ETF/` a partire da questa directory, rispettando [nomi e SHA-256](../et55/inputs.sha256) per `Perseo_Q_Ricerca_20261213.zip` e `Perseo_M5_Listwise_Top2_20261211.zip`. La procedura verifica i due archivi, estrae solo in una directory temporanea, ricalcola i file derivati in `et87/out/` e verifica i manifesti. Nessun prezzo grezzo è incluso.

```bash
bash et87/replica.sh full
python3 et87/report.py Perseo_ET87-89.pdf
```

Ambiente di replica Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Per il PDF ReportLab 4.4.10 e font Inter 400Regular e 700Bold nella directory indicata da `INTER_DIR`. Le impronte verificano i byte, sensibili a versioni, compressione e librerie numeriche. Verificati [input](inputs.sha256), [12 file di segnali](locked.sha256), [34 risultati primari inclusi i segnali](primary.sha256) e [38 risultati complessivi](outputs.sha256). [Calcolo delle misure](measure.py) · [Generatore PDF](report.py) · [Script di replica](replica.sh)
