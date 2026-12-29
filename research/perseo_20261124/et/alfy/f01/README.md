# Alfy · ALFY-01F e ALFY-02 EXPERIMENTAL

30 dicembre 2026 · Perseo ETF · Replica tecnica F2 · [Piano antecedente alle stime](https://github.com/AM1975MA/Test/blob/2a907f69bc0fdf2cb7eddd6893dd8a56e7bd8398/research/perseo_20261124/et/alfy/f01/PIANO.md) · [Correzioni decise prima della replica](CORREZIONI.md) · [Procedura](REPLICA.md) · [Fonti](FONTI.md)

**Decisione.** ALFY-02 ufficiale resta sospeso su TR, USA ed EU. Mancano ancora i dodici riscontri completi di 01E. Nessuna osservazione soddisfa congiuntamente le condizioni di certificazione storica STRICT. Il ramo sperimentale suggerisce di verificare per primo il ranking USA a cinque sedute con target residuale. Nessun vantaggio sul momentum è confermato dopo la correzione per i confronti multipli. ALFY-03 rimane chiuso.

## Segnale fuori campione

[Tabella completa CSV](results/signal.csv) e [JSON](results/signal.json), 72 configurazioni più 12 benchmark senza target di addestramento. [Confronti appaiati](results/paired.csv). Qui si mostra lo stesso modello per tutti i mercati, la media in parti uguali dei ranghi di Ridge e LightGBM addestrati sul residuo PCA. Esempio scelto a fini di lettura dopo la prova, senza valore di conferma. In ogni cella RESEARCH / STRESS.

| Mercato | H | Date valutate | Rank IC | t IC | IC in più rispetto a momentum 63 | t della differenza |
|---|---:|---:|---:|---:|---:|---:|
| USA | 5 | 290 / 292 | 0,0418 / 0,0395 | 3,05 / 2,84 | 0,0467 / 0,0443 | 2,51 / 2,31 |
| USA | 21 | 67 / 69 | 0,0416 / 0,0388 | 1,68 / 1,71 | 0,0529 / 0,0430 | 1,32 / 1,19 |
| TR | 5 | 297 / 297 | 0,0243 / 0,0258 | 1,37 / 1,51 | 0,0243 / 0,0204 | 0,99 / 0,83 |
| TR | 21 | 70 / 70 | 0,0667 / 0,0684 | 2,68 / 2,42 | 0,0289 / 0,0454 | 0,82 / 1,27 |
| EU | 5 | 297 / 297 | 0,0250 / 0,0297 | 1,47 / 1,73 | 0,0245 / 0,0247 | 1,01 / 1,00 |
| EU | 21 | 70 / 70 | 0,0653 / 0,0769 | 2,43 / 2,69 | 0,0252 / 0,0537 | 0,62 / 1,36 |

Il Rank IC misura la correlazione fra ranghi. La soglia nominale richiede t > 2 e IC medio superiore al momentum. La superano 26 casi su 72. Raggruppando le due varianti, 11 configurazioni su 36 la superano in entrambe.

- USA a 5 sedute. Ridge, LightGBM e media dei ranghi sul residuo. Nessun passaggio comune a 21 sedute.
- TR ed EU, per ciascuno. LightGBM sul residuo a 5 sedute. A 21 sedute, LightGBM e media sul residuo oltre a Ridge sul target normalizzato per la volatilità.

Il test dell'IC contro zero e il test della differenza rispetto al momentum rispondono a domande diverse. Applicando Holm separatamente alle due famiglie di 72 test bilaterali, i minimi p corretti sono 0,1824 e 0,9081. Nessuno supera la soglia del 5%. Gli intervalli del grafico sono individuali. Il criterio nominale per il segnale non risolve il problema dell'integrità dei dati.

**USA a 5 sedute.** Il momentum ha IC −0,0050 / −0,0048. L'ensemble sul residuo ha ICIR 0,167 / 0,159 e IC positivo nel 56,6% / 55,1% delle date. Limitando il calcolo ai titoli comuni fra versioni, gli IC sono 0,0409 / 0,0397. Con soli esiti completi 0,0390 / 0,0453. In RESEARCH l'IC è 0,0398 fino al 2025 e 0,0545 nel 2026 parziale, positivo in ogni anno dal 2021. In STRESS nel 2024 scende a −0,0012. L'anno 2020 comprende una sola data per orizzonte. Su TR ed EU a 21 sedute, il segnale RESEARCH cambia segno nel 2023 e il vantaggio sul momentum ha t inferiore a uno. [Anni](results/years.csv) · [Periodi](results/periods.csv) · [Sensibilità](results/sensitivity.csv)

## ALFY-01F · controlli dei dati

1. **Tre versioni.** 84 impronte degli ingressi a monte verificate. STRICT richiede universo, data di effettiva disponibilità delle revisioni e copertura degli eventi dimostrabili nel passato. Nessun pannello certificabile. RESEARCH usa la ricostruzione storica. STRESS esclude anche finestre che toccano riparazioni senza doppio riscontro e discrepanze note, poi ricalcola i cloni. Ciò può cambiare il rappresentante del gruppo. Le due serie usano filtri in parte retrospettivi. [Controlli ereditati](results/previous.json) · [Stato](results/gate01F.json)
2. **Unità e volumi USA.** SMH, 2 maggio 2023. Tre copie storiche danno 3.358.843 quote contro 3.286.843 della revisione. Differenza di 72.000. Su sei sedute il massimo scarto di controvalore rispetto alla base di controllo passa dal 2,1423% allo 0,0037% usando la copia storica. Nessun cambio di ammissione nelle 21 sedute toccate. NUSI/QQQH, 21 febbraio 2025. Operazione documentata, volume d'esordio non verificato in cinque ricerche con controllo positivo su QQQ. Le 253 esposizioni SMH e 131 QQQH di 01E non raggiungono il paniere alle date campionate. Nessuna promozione automatica.
3. **Cessazioni.** Per le 899 segnalazioni USA sono state riesaminate 466.270 barre. 87 con storico disponibile, 18 esterne all'universo precedente, 15 candidate dopo i filtri di ricerca, 664 coppie strumento-seduta e 12 con riferimento finale. Possibili assenze su 63/292 date settimanali e 14/69 mensili, fino a quattro strumenti, sotto lo 0,59% del paniere prima dei cloni. Il dato vale per i casi osservabili e non limita l'errore economico. Tra 77 casi Xetra, tre ulteriori riscontri di prezzo e nessuna nuova uscita confermata con quantità e sede. Per LRUS il 3 marzo 2022 coincidono i quattro prezzi, chiusura 7,40 EUR e ADV21 ricostruito 1.083.244 EUR, con 76.217 quote nella serie di ricerca e volume visualizzato nullo nell'altra. Non si presume una vendita a quel prezzo. [Diagnosi](results/diagnostics.json)
4. **Archivi alternativi.** [Confronto delle fonti e proposta di verifica](FONTI.md). Prima di acquistare chiedere un estratto con transazioni, sede, orari di disponibilità e versioni, incluse le cessazioni. Non è stato attivato alcun abbonamento.
5. **Stabilità del paniere.** Mediane delle numerosità dopo i cloni e Jaccard medio fra RESEARCH e STRESS. La persistenza tra date successive è misurata a parte. [Numerosità](results/breadth.csv) · [Persistenza](results/stability.csv) · [Per anno](results/by_year.csv) · [TR contro EU](results/overlap.csv)

| Mercato | 5 sedute R / S | Jaccard | 21 sedute R / S | Jaccard |
|---|---:|---:|---:|---:|
| TR | 88 / 65 | 73,1% | 86 / 66 | 74,4% |
| USA | 384 / 271,5 | 79,9% | 377 / 267 | 80,5% |
| EU | 89 / 66 | 72,9% | 87 / 67 | 74,2% |

Nel 2026 il Jaccard medio a 5 sedute scende al 15,9% per TR e al 15,7% per EU. Per entrambi tutte le 42 date sono sotto il 50%. Gli USA sono al 90,7%. Confrontando invece TR ed EU nella stessa versione RESEARCH il Jaccard mediano è 96,8% circa su entrambi gli orizzonti. TR è una selezione storica di ricerca su Xetra anche prima del 2022. Nessuna ipotesi di negoziabilità sul broker nel passato. L'Europa offre una sola evidenza largamente condivisa.

## Correzione della prima prova

La prima esecuzione F1 è invalidata. Il disallineamento del 12 ottobre 2026 su MBS, CARY e AOHY anticipava cambi di unità con efficacia successiva alla fine del campione. In F2 le serie sono bloccate da quella data per i nuovi segnali. Per le uscite già previste sono impiegate le aperture nominali verificate su copie datate concordi. Nessun fattore futuro applicato al passato. Su IBDQ l'uscita a mercato e il pagamento terminale erano entrambi conteggiati. Sono stati separati dal flusso ordinario 43 importi corrispondenti a saldi ufficiali. Fra i rendimenti futuri USA sono cambiate 10 righe sulle due versioni complessive, relative a MBS, CARY e IBDQ. Lo scarto assoluto massimo sul Rank IC medio è 0,00271. Nessun passaggio nominale cambia. F2 usa le stesse scelte del modello. La replica dopo l'ispezione del primo risultato non rappresenta una validazione indipendente. [Impatto](results/summary.json)

## Metodo e limiti

- **Rumore prima dei dati reali.** 100 cammini puri da 64 strumenti e 1.008 sedute. Sette punteggi per due orizzonti, Spearman e Sharpe lordo diagnostico dei primi dieci. Su 28 test un p grezzo è 0,0395, per uno Sharpe negativo di LightGBM sul target di volatilità a 5 sedute. Minimo p dopo Holm 1,00. Superato il criterio familiare specificato nel piano. Il controllo positivo che conosce il futuro è separato. Il test non esclude distorsioni specifiche degli archivi. [Risultati](results/noise.csv) · [Impronte](results/noise_gate.json)
- **Universo.** Sedute XNYS e XETR dal 2019, decisioni dal 2020, dati fino al 2 novembre 2026. ADV21 su chiusura per volume ≥ 1.000.000 USD negli USA, EUR in TR e EU. Controllo di storia su 252 rendimenti, con discontinuità di almeno il 25% escluse dalle finestre storiche. Nessun riempimento di prezzi. Il filtro contro leva e inversi usa anche controlli nominali, soggetti a errori. In Europa il nome proviene dai file mensili con ritardo convenzionale di 32 giorni dalla fine del mese e anzianità massima di 100 giorni. Negli USA restano riferimenti retrospettivi sui mandati e sulle identità. Per componente connessa di correlazione a 63 sedute > 0,98 si tiene il massimo ADV21, poi l'ID a parità.
- **Previsione.** Momentum 5, 21, 63, 126 e 252, reversal da 1 a 5, volatilità 5, 21, 63, skewness 21, distanza dal massimo 252 e volume relativo 21. Ranghi e z-score per data. Classi storiche attendibili assenti. Target normalizzato con volatilità a 21 sedute per radice di H, oppure residuo dopo la proiezione sui tre autovettori stimati con 252 rendimenti disponibili alla chiusura t. In caso di esiti parziali si stimano le realizzazioni dei fattori sulle sole righe osservabili senza ricalcolare la base.
- **Esecuzione teorica.** Dall'apertura t+1 all'apertura t+1+H. Uscita anticipata all'ultima chiusura solo per cessazioni identificate e coerenti. Gli esiti non ricostruibili restano mancanti. Distribuzioni registrate durante il possesso, saldo di chiusura separato. Per gli USA si assume nessun ulteriore pagamento nei giorni senza voce nel registro. Resta il rischio di eventi mancanti. In Europa si escludono gli eventi ignoti dalle finestre interessate.
- **Verifica temporale.** Walk-forward espansivo, passo H, riaddestramento ogni 125 o 126 sedute. Almeno H sedute intere dopo la maturazione dell'ultimo target di training. Iperparametri fissi come da piano. Valutazione separata dalla selezione, su sezioni con almeno 10 esiti e copertura ≥80%. Solo negli USA RESEARCH due date per orizzonte non raggiungono il requisito. L'IC è la correlazione di Spearman con il rendimento comune osservato, ICIR media su deviazione standard senza annualizzazione, hit rate frequenza di IC positivo. Errori Newey–West a tre ritardi. [Blocchi](results/folds.csv) · [Copertura](results/coverage.csv)
- **Costi.** Abdi–Ranaldo su 21 coppie, stime negative troncate a zero dopo l'aggregazione. Mezzo spread più 5 punti base per lato, prove 1×, 2×, 3×. Mediana 1× fra i valori disponibili in RESEARCH pari a 6,42 pb TR, 11,47 USA e 6,34 EU. Mancano 6.771 stime su 60.824 righe TR, 104.970 su 268.957 USA e 6.969 su 61.717 EU. Nessuna sostituzione a zero dei dati mancanti. Queste stime di ingresso non sono costi realizzati. [Dettaglio](results/costs.csv)

**Passo raccomandato.** Verificare su un campione esterno le unità e i volumi USA e ricostruire la divergenza europea del 2026 per fonte e per data. Tenere congelato il confronto USA 5 sedute. Per la conferma serve un periodo mai esaminato. L'accesso ufficiale resta subordinato a versioni, uscite, distribuzioni e frazionamenti verificati in tutti e tre gli universi. Nessuna allocazione, performance netta o inferenza sul capitale investito.
