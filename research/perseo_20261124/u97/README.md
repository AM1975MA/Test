# Perseo U97 · Perché il conto USA manteneva SLV e cosa succede anticipando il cambio di fase

5 dicembre 2026. **Scartare U97 come regola di portafoglio.** Il modello distingue meglio alcune ripartenze, ma la loro frequenza dice poco sul rendimento successivo. Sulla selezione U96 la variante ML produce CAGR negativi in tutti i panieri. Sulle coppie mensili già pubblicate produce un CAGR inferiore al controllo senza filtro in tutte e tre le sedi. U94 resta la candidata europea conservata separatamente.

## Diagnosi di SLV

Il conto USA U96 acquista SLV il 12 luglio 2024. Dal 15 luglio alla fine del replay, in ciascuna delle 579 sedute la previsione del secondo modello sulla posizione detenuta è almeno pari a ogni alternativa generata che comporti oltre il 2% di variazione nella somma assoluta dei pesi. Lo stesso vale rispetto alla liquidazione. Sono presenti dati validi per SLV in ciascuna delle 579 sedute. Il 2 febbraio 2026 il punteggio di crescita logaritmica a dieci aperture è 0,02405 sul mantenimento, 0,01052 sulla migliore alternativa distinta al netto del cambio e −0,00160 sulla liquidazione. La ridge di portafoglio ha appreso da nuovi portafogli candidati; durante l'esecuzione valuta con gli stessi coefficienti anche le posizioni già detenute. Questa diagnosi ricostruisce la scelta; l'origine statistica della persistenza resta da isolare.

Il canale di prezzo e la variante ML vendono SLV il 6 febbraio 2026 a 67,72. Il canale aspetta fino al 20 aprile per il rientro. Il modello ML rientra il 24 febbraio a 78,23, poi rivende il 20 marzo a 64,68. La perdita del singolo periodo investito è 17,32% prima dei costi. Per le date e i prezzi vedere i file USA di diagnosi e ordini. [Diagnosi giornaliera](risultati/USA/diagnosi.csv.gz) · [Ordini USA](risultati/USA/ordini.csv.gz)

## Confronti economici

Stesse aperture dal 2 gennaio 2020 al 2 novembre 2026, 10.000 di capitale iniziale nella valuta del conto, 15 punti base per lato più 1 per ordine, liquidità a rendimento zero. Ogni cella indica CAGR / massimo drawdown alle aperture. Le cifre nelle tabelle sono arrotondate.

| Selezione e gestione | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| U96 personale | 1,66% / −32,12% | 3,79% / −58,92% | 1,32% / −69,22% |
| U96 con uscita e rientro al superamento del canale | −0,21% / −13,62% | −0,47% / −52,86% | 5,72% / −34,52% |
| U96 con canale e anticipazione ML | −0,62% / −19,60% | −6,88% / −65,54% | −1,89% / −65,23% |
| Riferimento del progetto, con gestione nativa | 14,33% / −25,76% | 20,39% / −36,33% | 18,43% / −36,92% |

Il canale confronta la chiusura appena nota con le 21 chiusure che la precedono. Il filtro ML può togliere o restituire la quota di un ETF anche prima della rottura. Il punteggio viene aggiornato ogni seduta. La regola include nel conto tutte le commissioni di riequilibrio. In Europa U96 passa da 145 ordini e 762 euro di costi a 1.235 ordini e 2.577 euro con il filtro ML.

| Coppie mensili 50/50 | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| Controllo eseguito nello stesso ledger | 12,17% / −44,10% | 18,55% / −54,79% | 13,82% / −47,55% |
| Canale | 4,69% / −25,95% | 12,38% / −32,28% | 10,62% / −31,22% |
| Canale e anticipazione ML | 5,40% / −26,25% | 9,76% / −39,50% | 13,36% / −37,56% |

La seconda prova usa le scelte mensili U94 ROSA_SECONDA per EU e U91 per USA/TR. Serve a verificare se lo stesso filtro funziona con una diversa selezione degli ETF. Le coppie vengono eseguite nel ledger U96, con il suo trattamento degli ordini mancanti, della cassa e dell'allocazione dei costi. Per isolare il filtro conta il controllo 50/50 della stessa tabella. La gestione di controllo U93 su selezione U91 resta il riferimento nativo per USA/TR.

Il sottoperiodo dal 2024, gli stress a 30 pb/lato e con un'apertura di ritardo, le commissioni ed esposizioni si trovano nei risultati. Il confronto mensile appaiato pesa ogni ciclo allo stesso modo e usa intervalli marginali ricampionati in blocchi da sei mesi. [Conti](risultati/conti.csv) · [Differenze mensili](risultati/delta_mensile.csv)

## Evento previsto e rendimento realizzato

Il classificatore per ticker si addestra soltanto su flessioni o compressioni già mature. Una ripartenza richiede due aperture consecutive sopra il massimo delle 21 chiusure note e un rendimento terminale di almeno +1% a dieci aperture. Un cedimento precedente alla conferma impedisce la classificazione come ripartenza. Si applicano i limiti minimi di 24 episodi generali e 12 della condizione per ticker. Il modello valuta anche il cedimento e il rendimento atteso, come specificato prima del replay. La frequenza storica del ticker in episodi simili è regolarizzata verso il paniere.

| Dal 2024, ripartenza | Casi | AUC ML | AUC storico del ticker | AUC sola distanza dal massimo | Frequenza eventi, quinto alto meno basso | Rendimento a 10 aperture, quinto alto meno basso |
|---|---:|---:|---:|---:|---:|---:|
| Europa | 4.799 | 0,687 | 0,595 | 0,647 | +26,2 pp | +0,18 pp |
| USA | 4.228 | 0,701 | 0,623 | 0,635 | +30,6 pp | −0,03 pp |
| TR | 26.829 | 0,670 | 0,613 | 0,615 | +25,8 pp | +0,23 pp |

I due divari a destra riguardano il modello personale. Si confrontano i quinti estremi alla stessa data, con almeno dieci candidati, e poi si fa la media sulle date. Gli esiti realizzati sono lordi. L'AUC aggrega i casi tra date e strumenti. L'esperimento sulla distanza dal massimo è un controllo diagnostico aggiunto dopo il confronto primario: è più facile superare un massimo vicino. Per il cedimento europeo l'AUC personale è 0,700 e lo storico del ticker arriva a 0,702. Separare le ripartenze in classifica è un risultato ripetibile su questo storico; la differenza di rendimento realizzato è di scala molto inferiore. Le ablazioni della sola cuspide modificano l'AUC di ripartenza di meno di 0,004 in ciascuna sede. [Esiti, ablazioni, precisione media e Brier](risultati/fasi.csv) · [Distanza dal massimo e rendimento dei quintili](risultati/distanza.csv)

## Riproduzione e limiti

Il [protocollo](PROTOCOLLO.md) precede il calcolo dei conti. Si usano le barre ricostruite da U92 e il catalogo U91; il fit locale e i cluster si aggiornano mensilmente e le previsioni usano dati fino alla chiusura precedente. I fit per il nuovo classificatore usano origini distanziate di dieci sedute con l'intero esito noto prima del fit. La censura di storie mancanti, la composizione retrospettiva dei cataloghi e il riuso dello storico 2024–2026 limitano l'interpretazione. Il conto usa un portafoglio U96 simulato in parallelo per ricostruire a ogni decisione le scelte originali. Se cambia la fase di una posizione, si ricalcolano i pesi eseguibili delle linee attive; questo può produrre anche piccoli ribilanciamenti. Gli stress eseguono le stesse intenzioni con prezzi o costi diversi. Le transizioni possono includere un segnale nel giorno terminale senza una successiva esecuzione.

Per tutte le 18 varianti in ogni mercato, le NAV sono state ricostruite da quantità, costi e prezzi e il massimo errore è inferiore a un milionesimo nella valuta del conto. Il controllo standard U96 riproduce esattamente ogni NAV archiviata. Un ricalcolo interrompendo le serie al 14 giugno 2024 riproduce NAV, ordini preterminali, segnali, diagnosi e previsioni già valutabili. [Verifiche](risultati/verifiche.csv)

Dalla radice del repository, con CACHE contenente i tre file ricostruiti da u92/bars.py:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
P=research/perseo_20261124/u97
for m in EU USA TR; do
  python "$P/replay.py" "$m" "$CACHE" "$WORK/completo"
  python "$P/replay.py" "$m" "$CACHE" "$WORK/prefisso" --end 2024-06-14
done
python "$P/verifica.py" "$CACHE" "$WORK/completo" "$WORK/prefisso" "$WORK/sintesi" EU USA TR
python "$P/distanza.py" "$CACHE" "$WORK/completo" "$WORK/sintesi"
```

Per ciascun paniere sono archiviati i conti, gli ordini e le transizioni giornaliere interessate dalle posizioni della strategia. Le previsioni del classificatore e delle tre ablazioni sono conservate per tutte le origini di valutazione con esito osservabile, suddivise per anno. La frequenza storica usata come confronto è contenuta negli stessi file.
