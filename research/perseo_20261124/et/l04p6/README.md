# L04P6 · Quali gruppi di ETF anticipano le inversioni?

Perseo ETF · 24 dicembre 2026 · [Piano](https://github.com/AM1975MA/Test/blob/4662227e204635d06dce2362c81d733c86b57f04/research/perseo_20261124/et/l04p6/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/798c357c4d36f53964737abd508ebcda6431a514) · [Esito primario](https://github.com/AM1975MA/Test/commit/939df9600738800dc1079bd2ce320dff45017cda)

**Decisione. Conservare il segnale settoriale S su A2.** Nessuno dei 27 gruppi supera tutti i criteri di anticipo. Con il filtro principale Prop si evitano solo due falsi cambi per area. Su TR si perdono 32 inversioni che S riconosceva. Il controllo aggiuntivo sulla maggioranza a cinque giorni merita verifica su dati nuovi, ma perde ancora un'inversione e il beneficio non si ripete negli altri mercati.

## 1 · Chi si muove per primo?

Ogni mese formiamo nove gruppi di ETF per somiglianza con altrettanti indici settoriali rappresentati da ETF. Un gruppo parte in anticipo se la sua maggioranza nelle ultime cinque sedute va contro quella a venti sedute degli ETF esterni, mentre questi ultimi mantengono ancora la direzione anche a cinque. Nei controlli entrambi mantengono la direzione. Escludiamo i membri del gruppo dal calcolo della risposta esterna. Ogni data conta una volta.

La tabella segue tre casi da approfondire. Le colonne a 5, 10 e 20 sedute contano quante volte il resto cambia maggioranza rispetto alla direzione iniziale su finestre cumulative dalla decisione. Un cambio a cinque può essere riassorbito a venti. Gli orizzonti non indicano il primo giorno di inversione.

| Area e gruppo | Date valide | A 5 | A 10 | A 20 | Controllo a 20 | Δ Brier esterno |
|---|---:|---:|---:|---:|---:|---:|
| TR · Industria EXH4 | 34 | 3/6 | 3/6 | 2/6 | 5/15 | +0,0073 |
| USA · Servizi di pubblica utilità XLU | 28 | 3/7 | 5/7 | 4/7 | 3/12 | −0,0031 |
| EU · Energia EXH1 | 21 | 4/6 | 4/6 | 3/6 | 2/9 | +0,0270 |

**XLU presenta l'indizio più interessante sulla maggioranza** tra i gruppi con almeno 24 verifiche e cinque partenze e controlli. Il vantaggio nel Brier, l'errore quadratico medio delle probabilità, è piccolo e sparisce togliendo il 2024. La banda simultanea al 95% con blocchi da sei mesi va da −0,0330 a +0,0381. A venti sedute si confermano tre partenze al rialzo su tre e solo una al ribasso su quattro. Nel 2026 nessuna delle tre è seguita. Per EXH1 in EU le tre conferme a venti sono tutte del 2025. Su TR nessuno dei nove gruppi riduce il Brier esterno. Il gruppo risorse di base EXV6 è seguito 6 volte su 9 a cinque sedute ma solo 4 su 9 a venti, contro 4 su 11 senza partenza.

[Confronto completo dei 27 gruppi](leaders.csv) · [Direzione e anno](strata.csv) · [Conferme a tutti gli orizzonti](persistence.csv)

### Il singolo ETF reagisce come la maggioranza?

Controllo esplorativo successivo al primo punteggio. Tra gli ETF A2 esterni al gruppo e alle famiglie dei suoi membri consideriamo quelli con estremo precedente già chiuso nella direzione della maggioranza esterna. Calcoliamo la percentuale di inversioni per famiglia e poi per data, a pesi uguali. Le frazioni contano invece le coppie grezze. I tre esempi sono selezionati a posteriori per mostrare perché il singolo strumento merita un test separato.

| Gruppo | Con partenza | Senza partenza | Mesi con / senza | Coppie invertite con / senza |
|---|---:|---:|---:|---:|
| TR · EXH4 | 84,7% | 32,4% | 6 / 14 | 99/120 · 37/197 |
| USA · XLU | 83,3% | 15,6% | 6 / 9 | 8/12 · 3/22 |
| EU · EXH1 | 43,3% | 10,0% | 5 / 5 | 9/19 · 1/9 |

Su TR l'associazione con EXH4 rimane anche includendo i movimenti successivi piccoli (83,9% contro 33,6%) e sul catalogo completo fra due estremi (80,4% contro 25,2%). Su A2 eliminando un mese alla volta il divario fra due estremi resta fra 49,3 e 59,3 punti. Ma cinque partenze su sei riguardano il ribasso, e 103 delle 120 coppie si concentrano in giugno e ottobre 2026. **84,7% non è l'accuratezza del modello.** Questi confronti condizionali coinvolgono pochi mesi, gruppi sovrapposti nel tempo e molte verifiche. La probabilità di cambio della maggioranza esterna su EXH4 rimane identica nei due casi, un terzo.

[Quote e denominatori](targets.csv) · [Direzione e omissioni](split.csv) · [Protocollo aggiuntivo](APPROFONDIMENTO.md)

## 2 · Il modello impara la propagazione?

Abbiamo usato machine learning supervisionato sia in L04P5 sia in L04P6. La regressione logistica ridge produce probabilità. Una regola deterministica decide se applicare il veto StopV3 di P4. F è la frequenza smussata, B parte da quota dei rialzi, distanza dal 50% e correlazione media. C aggiunge la quota dei rialzi nei due blocchi da cinque più recenti. L aggiunge a C i due scarti di ciascun gruppo rispetto agli altri, orientati contro il segno esterno a venti. Il Brier più basso indica l'errore minore.

| Area | F | B | C | L completo | Cambi colti da L | Allarmi falsi |
|---|---:|---:|---:|---:|---:|---:|
| TR | 0,2530 | 0,2840 | 0,2887 | 0,3576 | 5/15 | 13 |
| USA | 0,2621 | 0,2300 | 0,2293 | 0,2866 | 6/12 | 10 |
| EU | 0,2728 | 0,2688 | 0,2826 | 0,3118 | 6/15 | 10 |

Aggiungere le traiettorie settoriali peggiora la previsione rispetto a C nelle tre aree, anche omettendo a turno ciascun anno. Su TR il peggioramento è +0,0689 con banda da +0,0165 a +0,1376 a sei mesi. Usare soltanto l'ultimo scarto dei gruppi produce un errore inferiore a L ovunque. Con 34 rinnovi di verifica e 18 variabili aggiunte la stima del contributo dei gruppi resta incerta.

[Probabilità e allarmi](regimes.csv) · [Confronti e intervalli](contrasts.csv) · [Per anno](reg_annual.csv)

## 3 · Il filtro stabilizza il segno?

A2 è il decile di ampiezza prevista da L03. Consideriamo due selezioni mensili adiacenti dello stesso ETF, entrambe con movimento assoluto di almeno 3% dall'apertura alla ventesima chiusura e volumi positivi ogni seduta. Un falso cambio è una variazione della previsione a segno reale stabile. Può essere un danno, da giusta a sbagliata, o una correzione, da sbagliata a giusta. Un'inversione esatta richiede entrambi i segni corretti.

Quando L stima meno del 50% di probabilità di cambio della maggioranza globale, Prop consente il veto StopV3. Il veto conserva il verso precedente se il movimento si è concluso, S lo aveva colto, ora propone il contrario e il gruppo prima si oppone poi rientra. Negli altri casi resta S.

| Area | Stabili / inversioni | Falsi S → Prop | Danni S → Prop | Esatte S → Prop | Perse / nuove | Accuratezza bilanciata |
|---|---:|---:|---:|---:|---:|---:|
| TR | 852 / 584 | 325 → 323 | 148 → 120 | 146 → 127 | 32 / 13 | 59,89% → 60,10% |
| USA | 72 / 54 | 21 → 19 | 10 → 9 | 6 → 6 | 0 / 0 | 47,01% → 47,53% |
| EU | 74 / 60 | 29 → 27 | 18 → 16 | 16 → 13 | 3 / 0 | 56,25% → 55,51% |

Su TR si evitano 28 danni e si osservano 26 correzioni in più. Il saldo di due falsi evitati equivale a −0,23 punti, con banda da −4,88 a +5,55 punti. Le 32 perdite derivano dal secondo segno. Le 13 nuove esatte dipendono da una correzione del primo. Tenendo fissa la prima previsione di S si passa da 146 a 114. Il solo C produce 325 falsi e 129 esatte. Il filtro che media le previsioni sugli esterni dei gruppi diversi da quello dell'ETF ne produce 319 e 115. Negli USA il calo di due falsi deriva dagli interventi del solo 4 settembre 2024.

**Il 4 agosto 2026 su TR** si perdono 26 delle 32 inversioni. Sono tutte svolte al rialzo. Ventuno appartengono al gruppo simile a EXV3, quattro a EXV6 e una è fuori dal supporto. Gli ETF in rialzo erano il 36,4% nelle venti sedute precedenti ma già il 74,1% nelle ultime cinque. La quota successiva è stata 59,5%. L assegnava al cambio il 27,9%, C il 44,7%. Entrambi hanno permesso gli stessi 68 interventi su A2. Annullando solo quelli del giorno a posteriori rimarrebbero sei inversioni perse. Non è lecito omettere il mese dalla valutazione.

| Verifica | Falsi S → Prop | Esatte S → Prop |
|---|---:|---:|
| Catalogo TR | 1.624 → 1.610 | 436 → 408 |
| Catalogo USA | 102 → 88 | 47 → 39 |
| Catalogo EU | 151 → 142 | 90 → 86 |
| TR A2 · finestre disgiunte | 285 → 283 | 135 → 116 |
| TR A2 · regolarità in entrambi i mesi | 26 → 32 | 23 → 13 |
| TR A2 · esiti EQ17 a segnali fissi | 367 → 365 | 188 → 169 |

I criteri puntuali stretti, compresa la conservazione di ciascuna inversione già colta, sono soddisfatti in 0, 52 e 3 panieri su 90 rispettivamente su TR, USA ed EU. I panieri si sovrappongono. F7 offre appena cinque coppie TR.

[Confronto dei filtri](summary.csv) · [Bande e anni omessi](bands.csv) · [Panieri](baskets.csv) · [Primo e secondo segno](origins.csv) · [Date](concentration.csv) · [Destinazioni](destination.csv)

## 4 · Controllo esplorativo dopo il risultato

L'errore di agosto ha suggerito di far prevalere S se la maggioranza a cinque sedute è già contraria al segno che si vuole conservare. Questa variante PM mantiene Prop negli altri casi. PA protegge S se un gruppo esterno alla famiglia anticipa il cambio. PMA combina le due condizioni. Le stime rispettano la cronologia, ma l'ipotesi nasce dopo aver osservato il test principale. [Protocollo](DIRETTO.md) · [Decisioni congelate](https://github.com/AM1975MA/Test/commit/86be1aa8b37524f3181664e76fc395eb3851d313).

| TR A2 | Falsi | Danni | Esatte | Perse / nuove |
|---|---:|---:|---:|---:|
| S | 325 | 148 | 146 | 0 / 0 |
| Prop | 323 | 120 | 127 | 32 / 13 |
| PM · maggioranza recente | 308 | 131 | 155 | 1 / 10 |
| PA · gruppi esterni | 335 | 130 | 127 | 28 / 9 |
| PMA · entrambe | 320 | 141 | 151 | 1 / 6 |

PM interviene 29 volte su sei date. L'unica inversione persa è del 4 febbraio 2025. Le dieci aggiunte correggono il primo segno e risalgono a interventi su due date. Il secondo segno a precedente invariato scende da 146 a 145. Il calo dei falsi è di 2,00 punti, con banda a sei mesi corretta per le sei varianti da −6,39 a zero. Il guadagno nelle esatte è di 1,54 punti con banda da −0,53 a +5,43. Solo 34 dei 90 panieri TR rispettano anche il vincolo di zero perdite. Con scambi regolari in entrambe le finestre PM torna agli stessi 26 falsi e 23 esatte di S. Sul catalogo TR perde otto inversioni e ne aggiunge 18. Su A2 USA ed EU i conteggi di falsi ed esatte restano quelli di S.

**Prossimo controllo.** Tenere PM congelato per nuove date. Studiare separatamente le correzioni del primo segno e la protezione del secondo, con confronti contro la sola maggioranza recente. Evitare di scegliere ora un settore o una soglia in base ai mesi già osservati.

[Varianti](direct_summary.csv) · [Incertezza](direct_bands.csv) · [Date omesse](direct_omit.csv) · [Panieri](direct_baskets.csv) · [Controllo del primo segno](direct_common.csv)

## 5 · Protocollo, limiti e replica

Stesso codice, stime separate. 55 rinnovi P01 da aprile 2022, primi 21 di avvio e 34 verifiche da gennaio 2024 a ottobre 2026. A ogni apertura d sono utilizzabili solo dati fino a d−1 e bersagli terminati prima di d. Gruppi calcolati con la massima correlazione Pearson con un'ancora nelle 120 sedute fino a d−21, almeno 80 osservazioni comuni. Il supporto richiede 40 rendimenti scambiati su 40 recenti e almeno 18 su 20 in ciascuno dei cinque blocchi precedenti. Un segnale richiede almeno tre ETF e dieci esterni. La copertura scende sotto il 40% della rosa in otto rinnovi TR e cinque EU. Le classi sono dinamiche e locali. Una correlazione elevata con un indice settoriale non identifica necessariamente il settore economico del fondo.

Regressione logistica ridge con penalità 0,20, standardizzazione ricalcolata sul passato e taglio a tre deviazioni standard. Una previsione mensile per modello e bersaglio. Controllo esterno con quota a venti, distanza dal 50% e quote dei due blocchi da cinque. Confronto con gli scarti del singolo gruppo aggiunti. Si richiedono 24 verifiche, almeno cinque partenze e cinque controlli, vantaggio diretto a venti e minore Brier anche nelle bande e senza ciascun anno. Per il segno si richiedono meno falsi e danni, nessuna inversione esatta persa e accuratezza bilanciata in calo inferiore a due punti. Misura bilanciata sui singoli estremi con pesi per data e famiglia. Conteggi delle coppie non ponderati.

Bootstrap circolare appaiato sulle previsioni bloccate, 10.000 repliche, blocchi di tre e sei mesi. Bande simultanee al 95% entro area e lunghezza, correzione per nove gruppi, due confronti globali o quattro metriche del segno. Storico rivisto già esplorato. Il walk-forward tutela l'ordine temporale delle stime. Rimangono il rischio di selezione retrospettiva e l'incertezza su dati futuri. Nessuna prova di causalità economica, redditività o trasferibilità automatica.

[Verifica con secondo algoritmo](audit.txt) su 165 calendari e 1.856 stime. Nessuna decisione primaria discordante. Per riprodurre i risultati estrarre Perseo_L04P6.zip e dalla radice eseguire `bash p6/replica.sh` in una copia. Ambiente Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Bash e GNU sha256sum. I manifest identificano i dati e i risultati. Le ultime cifre possono dipendere dalla libreria numerica. Prezzi e decisioni individuali sono nell'archivio privato.

Per identificare le ancore usiamo gli assi S3 congelati. I nomi descrittivi si riferiscono agli strumenti locali. [EXV3](https://www.ishares.com/it/professionisti/it/prodotti/251961/ishares-stoxx-europe-600-technology-ucits-etf-de) · [EXV1](https://www.ishares.com/it/professionisti/it/prodotti/251934/ishares-stoxx-europe-600-banks-ucits-etf-de-fund) · [EXH1](https://www.ishares.com/it/professionisti/it/prodotti/251954/ishares-stoxx-europe-600-oil-gas-ucits-etf-de-fund) · [EXV4](https://www.ishares.com/it/professionisti/it/prodotti/251946/ishares-stoxx-europe-600-health-care-ucits-etf-de-fund) · [EXH4](https://www.ishares.com/it/professionisti/it/prodotti/251948/ishares-stoxx-europe-600-industrial-goods-services-ucits-etf-de-exh4) · [EXV5](https://www.ishares.com/it/professionisti/it/prodotti/251932/ishares-stoxx-europe-600-automobiles-parts-ucits-etf-de-fund) · [EXH3](https://www.justetf.com/it/etf-profile.html?isin=DE000A0H08H3) · [EXH9](https://www.ishares.com/it/professionisti/it/prodotti/251967/ishares-stoxx-europe-600-utilities-ucits-etf-de-exh9) · [EXV6](https://www.ishares.com/it/professionisti/it/prodotti/251936/ishares-stoxx-europe-600-basic-resources-ucits-etf-de-exv6) · [XLU](https://www.ssga.com/us/en/intermediary/etfs/state-street-utilities-select-sector-spdr-etf-xlu).
