# KR · Integrazione e replica

Al 1° gennaio 2027, modulo di ricerca di Perseo ETF. Non ci sono connessioni a broker, ordini o modifiche a Z e I150. La prova misura la qualità delle previsioni. Non simula il rendimento netto dei costi. Il [piano](PIANO.md) precede il confronto. L’archivio privato mantiene input selezionati, percorsi, rendimenti e punteggi per ogni coppia data–ETF. I soli metodi, le impronte e i riepiloghi aggregati sono in Test.

## Replica sui percorsi conservati

Nella cartella estratta da Perseo_Kronos.zip, Python 3.12 con NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, PyArrow 25.0.1 e Bash. Usare una copia di lavoro. Il comando riscrive le tabelle locali. Nessun accesso esterno è necessario.

```bash
bash run.sh replay
python3 report.py
```

Per verificare le tabelle confrontare i file in out con i corrispondenti nel pacchetto. Il report usa sintesi.txt con il commento alla prova originaria. Aggiornarlo se si cambiano dati o modelli. Il test di consultazione checkhtml.py è facoltativo e usa Playwright con Chromium.

## Riproduzione delle previsioni

Usare un ambiente virtuale su Linux x86-64. Il codice in Test non contiene serie riservate. Le impronte sono in fonti.sha256 e modelli.sha256. Sotto una radice privata ripristinare Perseo_F29/frozen/corrette/{TR,USA,EU}.npz da Perseo_F29_Ricerca.zip, conto_TR/assi.npz e conto_TR/barre.npz da Perseo_EQ17_dati.zip. Selezione, continuità, momentum e riscontro degli esiti a 5 e 21 sedute provengono da Perseo_X6.zip. I pesi si leggono dai rispettivi repository pubblici. Non vengono caricati dati di mercato. Le sole dipendenze esterne al calcolo di base servono alla generazione.

```bash
python3 -m pip install torch==2.8.0+cpu --index-url https://download.pytorch.org/whl/cpu
python3 -m pip install -r requirements.txt
export FONTE=/percorso/assoluto/della/radice
export X6=/percorso/assoluto/Perseo_X6.zip
bash run.sh
```

fetch.py controlla gli hash prima dell’import. Del pacchetto timesfm 1.3.0 viene usato solo il modulo PyTorch del decoder, estratto dalla wheel Python 3.11 e verificato su Python 3.12. I pesi FinText vengono letti in modalità rigorosa, con le dimensioni del config e l’embedding posizionale standard. L’inferenza FinText TimesFM è una ricostruzione locale del decoder compatibile, senza validazione di parità con un esempio dei suoi autori. L’output puntuale è il canale zero. I canali nominali q10 e q90 si incrociano nel 56,49% delle uscite e non sono usati come intervalli. I pacchetti di terzi e i pesi non sono redistribuiti.

Kronos-mini con il tokenizer 2k usa 64 barre OHLCV locali. Controvalore approssimato con volume per media OHLC, standardizzazione su ciascun passato, taglio a 5 deviazioni standard e calendario locale. Decodifica causale con cache a 22 passi, temperatura 1 e top-p 0,9. Otto traiettorie. Il rendimento di ciascuna è apertura prevista al passo H+1 divisa per quella al passo 1, meno uno. Chronos Tiny usa la configurazione FinText di campionamento con otto percorsi e top-k 50. Per FinText si compongono i rendimenti previsti ai passi da 2 a H+1, in modo da avvicinare il periodo tra le aperture. Sono rendimenti tra chiusure, senza sottrarre il tasso privo di rischio. Il confronto include pertanto sia il modello sia la diversa rappresentazione dei dati. Non viene attribuito al solo modello.

I semi sono fissi per lotto. Per Kronos il seme è 197501 più l'indice della prima riga del lotto di 32. Per Chronos è 197503 più l'indice del lotto di 48. Cambiare versione, processore, numero di thread, dimensione o ordine dei lotti può cambiare i campioni. Per riprodurre le tabelle esatte usare i percorsi salvati. L’ultima parte delle finestre non mature usa date replicate solo dopo la fine del calendario, mai incluse nei punteggi e mai visibili a passi precedenti.

## Confronti

Il campione parte dal 3 giugno 2024. [Kronos](https://github.com/shiyu-coder/Kronos/issues/117) dichiara training fino a febbraio e validazione fino a maggio 2024. [FinText Chronos](https://huggingface.co/FinText/Chronos_Tiny_2023_Global) e [FinText TimesFM](https://huggingface.co/FinText/TimesFM_8M_2023_Global) indicano il 2023 come ultimo anno di addestramento. Il sottoinsieme dal 14 novembre 2025 è successivo alla disponibilità dei tre pesi. Resta interno allo stesso storico esaminato. Date campionate ogni cinque sedute a partire dalla prima data locale utile. Le assenze di calendario, la continuità dei listini e le revisioni dei dati storici limitano l’interpretazione. TR e EU possono condividere esposizioni. I panieri non sono tre repliche indipendenti.

La selezione usa il catalogo X6 valido a cinque sedute con coppie non duplicate e liquidità ADV21 di almeno un milione di unità locali, continuità e momentum disponibili. Sceglie al massimo 20 titoli per ADV21, almeno 10. Gli ingressi non richiedono un’uscita futura osservabile. Si elimina dall’analisi per H l’intera data se manca una singola apertura di entrata o uscita. Etichette da apertura t+1 a t+1+H, aggiungendo i dividendi espliciti maturati in TR dopo l’ingresso e fino all’uscita. USA ed EU usano le serie F29 corrette secondo X6. La copertura non rappresenta tutti gli ETF e non controlla il bias di sopravvivenza dei cataloghi. ADV nel mercato di origine, senza simulare la negoziazione sul conto.

- **Segno.** Accuratezza bilanciata su tutte le coppie per area e orizzonte. Media tra sensibilità ai rialzi e ai ribassi, eliminando rendimenti nulli e dando mezzo punto alle previsioni esattamente nulle. Il riferimento è 50%. Nel file intervalli l’effetto è espresso come frazione oltre 0,50. L’accuratezza semplice e la frequenza dei rialzi sono diagnostiche.
- **Ranking.** Media sulle date della correlazione di rango di Spearman tra segnale e rendimento futuro. Segnale uguale alla media dei rendimenti simulati o alla previsione puntuale TimesFM. Rango medio nelle parità. Graduatorie costanti contano zero.
- **Aggiunta.** IC della media equiponderata dei ranghi di segnale e continuità X6 meno IC della sola continuità sugli stessi titoli. La continuità cattura la frequenza relativa dei rialzi e dei ribassi passati escludendo le ultime 21 sedute. Il momentum annuo è quello mensile X6. La seconda verifica usa il punteggio direzionale X6 a 5 e 21 sedute. Non si sta sostituendo l’allocatore Perseo.
- **Rischio.** IC tra ampiezza prevista e modulo del rendimento futuro, meno IC della volatilità storica a 21 sedute contro il medesimo obiettivo. Per i modelli stocastici si media il valore assoluto per percorso. Per TimesFM si usa il modulo della previsione puntuale, un controllo esplorativo debole. Non è una misura del segno della perdita. La correlazione temporale tra medie di area è separata dalla capacità di classificare i titoli nella stessa data.

La correzione congiunta è per area. Ogni replica ricampiona tutte le righe della data insieme, con le medesime sequenze di date per 48 combinazioni. Bootstrap circolare con 4.999 estrazioni e blocchi di 5 e 10 date, circa 25 e 50 sedute. Si ricostruisce anche l’accuratezza bilanciata, mantenendo i denominatori per classe. Si usa il quantile empirico al 95% del massimo scarto centrato in valore assoluto diviso per la deviazione standard bootstrap di ciascuna misura. La soglia di promozione richiede entrambi i limiti inferiori positivi in tutte le aree allo stesso orizzonte e modello, con effetto positivo anche dopo la pubblicazione. Le diagnosi non ricevono lo stesso status. Le date sono poche e sovrapposte a 21 sedute. Aver corretto questa famiglia di test non cancella la precedente ricerca sul medesimo storico.

## Ulteriori modelli

[FinCast](https://github.com/vincent05r/FinCast-fts) è un modello finanziario distinto. I [pesi v1](https://huggingface.co/Vincent05R/FinCast/tree/main) occupano 3.966.703.063 byte, oltre lo spazio temporaneo disponibile durante questa esecuzione. Non è stato misurato e non viene classificato. Le altre taglie di Kronos e FinText non sono incluse nel confronto. Per il caso di ripresa cambiano il carico di calcolo e il numero di prove da correggere.

## Diagnosi successive

KR11 e KR12 sono esplorative. Sullo stesso gruppo selezionato, per ogni data si confrontano il segno della media aritmetica delle previsioni con il segno della media dei rendimenti realizzati. Per la direzione relativa si sottrae a ciascun punteggio la propria media di data e a ciascun esito la corrispondente media osservata. Questa seconda trasformazione definisce l’obiettivo da misurare e non interviene nella previsione. I cinque calendari a 21 sedute separano le osservazioni secondo la posizione sulla griglia originaria a cinque sedute modulo cinque. Le date distano almeno 25 sedute nella singola fase. Le cinque fasi si sovrappongono fra loro. Il controllo di inversione usa il segno opposto alla media dei rendimenti composti dei 21 giorni passati nel paniere di oggi. Gli intervalli esplorativi del paniere usano 9.999 ricampionamenti e la correzione Bonferroni sui 18 confronti per ciascuna lunghezza di blocco. Non correggono la scelta a posteriori della domanda.

Nel pacchetto privato la selezione X6 già allineata per la replica è in private/x6_verso.parquet. La riga “valido” applicata nella verifica secondaria appartiene all’orizzonte confrontato. Il comando di replica rigenera anche le tabelle sui calendari e sul paniere. Per confrontare i file risultanti con gli originali usare `sha256sum -c tables.sha256`. I test e il rapporto usano la data italiana del 1° gennaio 2027.
