# Controlli di ALFY-01J

30 dicembre 2026 · [Piano](PIANO.md) · [Esito](README.md) · [Protocollo di conferma](CONTROLLO.md)

## Verifica senza rete

Estrarre Alfy_01J.zip in una cartella vuota. Eseguire i comandi alla radice dell'estrazione con Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, PyArrow 25.0.1 e pytest 9.2.0. Mantenere attive le asserzioni.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c SHA256.txt
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q verify_j.py
python gate_j.py --verify
python gate_j.py --require-02
```

L'ultimo comando termina intenzionalmente con codice 2. Lo stesso vale per --require-03. Le verifiche coprono il protocollo sintetico, i tempi, la soglia ADV, le esclusioni, i costi, le quote compensate, le identità contabili, le 12 repliche di I, le decomposizioni e i controlli documentali. Per ricalcolare i principali risultati da pannelli già fissati lavorare in una copia, poiché i file vengono riscritti.

```bash
python rotation_j.py
python cluster_j.py
python stress_j.py
python -c "from quote_j import summarize; summarize()"
python dashboard_j.py
```

Per ripetere i 108 stati della pagina su ciascuno dei due schermi eseguire check_j.py con Playwright e la variabile CHROMIUM impostata al browser locale. Le tabelle principali CSV e JSON sono aggregate. Nella consegna privata matched.parquet conserva solo le misure derivate degli abbinamenti, senza prezzi denaro e lettera o volumi grezzi. I dati dei singoli titoli rimangono fuori da GitHub.

## Ricostruzione dalla linea precedente

Serve la [ricostruzione I](../i01/REPLICA.md) con gli intermedi, in particolare cache/rebuild/USA_daily.npz ed EU_daily.npz nella cartella di I, i pannelli screen_scores, TR_scores ed EU_scores e i manifesti originali. Servono inoltre ../h01/private/ixlm.parquet e ../h01/results/ixlm_source.csv. Il solo ZIP di J non ricostruisce le fonti originali o l'addestramento. L'analisi di J non riaddestra il modello.

```bash
mkdir -p cache results private
export ALFY_I="$(realpath ../i01)"
(cd "$ALFY_I" && PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q verify_i.py && python gate_i.py --verify) > results/replica.txt
python null_j.py && python confirm_j.py
python panel_j.py && python rotation_j.py && python cluster_j.py
python stress_j.py && python export_j.py
```

Eseguire il blocco con arresto della shell al primo errore. La prima fase con 100 cammini ha prodotto tre allarmi nominali, da tenere a vista. Il protocollo di conferma è stato fissato dopo la sospensione e prima del campione indipendente. Nessuna ricerca del seme migliore. Le decisioni sul rumore usano momentum a 21 sedute, il confronto a 63 e gruppi sintetici, senza riaddestrare i modelli di G2. Il generatore è inizializzato con seme 42 e indici disgiunti per replica e orizzonte.

## Quotazioni e riconciliazione

Origine, dimensioni e SHA-256 nei manifesti [Arca e master](results/us_sources.csv), [Texas](results/texas_sources.csv), [chiusure e volumi consolidati](results/daily_sources.csv), [Europa](results/eu_sources.csv). Conservare i manifesti originali prima di qualsiasi recupero. Dati di borsa soggetti alle rispettive condizioni. Le ultime due sedute differite europee hanno disponibilità temporanea. Usare le versioni archiviate delle fonti ove autorizzati. Se un file manca o ha impronta differente, la replica integrale da fonte non è verificata. Non sostituire i giorni.

```bash
g++ -O3 -std=c++17 -o cache/snap snap.cpp -lz
python ranges_j.py
for f in cache/EQY_US_TAQ_ARCA_BBO_*.gz
do
  cache/snap "$f" > "$f.csv"
done
python supplement_j.py
python daily_src_j.py
python fetch_eu_j.py
python euro_j.py
python basis_j.py
python quote_j.py
python dashboard_j.py
```

- [NYSE TAQ](https://ftp.nyse.com/Historical%20Data%20Samples/) del 1 e 2 luglio 2026. Due canali Arca e sei Texas per giorno. In [XDP](https://beta.nyse.com/publicdocs/nyse/data/TAQ_NYSE_NYSE_MKT_XDP_Client_Spec_v1.0b.pdf) il messaggio 140 riporta prima la lettera. Ultimo messaggio entro 09:31, 10:00, 12:00 e 15:30 di New York. Controllo della fine e del CRC gzip, ticker univoco fra canali, ETF non di test dal master, stato R, denaro positivo inferiore alla lettera, quantità positive, età fino a 300 secondi. Nessun recupero di un messaggio valido se l'ultimo è invalido. Copertura dei due lati per 1.000 USD indicata separatamente.
- Aggiunta esplorativa dopo aver constatato la copertura limitata di Arca, sulla stessa coppia di date. NYSE Texas e [Arca alla chiusura](https://www.nyse.com/publicdocs/nyse/data/TAQ_Closing_Prices_Client_Spec_v2.2.pdf) sono campioni separati. Alla chiusura si richiedono data corrente e identità CUSIP dal master. L'età del singolo aggiornamento è ignota. Gli zeri non sono denaro o lettera validi. I risultati di sede non vengono aggregati fra loro. La migliore quotazione nazionale non è stata ricostruita.
- [Volumi consolidati](https://www.nyse.com/publicdocs/nyse/data/Consolidated_Volume_Summary_Client_Spec_v1.5.pdf). Prezzo medio dai dollari scambiati divisi per le quote e confronto con la chiusura del pannello. Quoziente del controvalore stimato sul valore effettivo. Il prodotto della chiusura per le quote può differire dal valore effettivo anche in assenza di errori. Controllati [ITA](https://www.ishares.com/us/literature/tax-information/form-8937-ishares-us-aerospace-defense-etf-11-4-2026.pdf) e [QUAL](https://www.ishares.com/us/literature/tax-information/form-8937-ishares-msci-usa-quality-factor-etf-11-4-2026.pdf). Si corregge solo la scala del confronto fra punto medio e intervallo giornaliero. Si conservano gli scarti grezzi. L'eventuale scarto non esclude un nome dalle classifiche.
- [Deutsche Börse](https://www.mds.deutsche-boerse.com/mds-en/real-time-data/MiFID-II-Disaggregated-Information-Products-delayed--1520116) del 29 e 30 dicembre 2026. Sette minuti per ciascuno dei due flussi DETR e DGAT, orari CET sopra indicati tranne le 15:30 del 30. Prima pubblicazione valida nel minuto per ISIN, sede, libro e fase. EUR, prezzo monetario, quantità positive, acquisto massimo e vendita minima non incrociati. Gli aggiornamenti dei lati non devono essere posteriori alla pubblicazione. Scarto se il più vecchio supera 300 secondi, senza cercare una seconda osservazione. XETA CLOB e RETL in fase COTR, XGAT OTHR in fase SIAU tenuti distinti. La fase d'asta non equivale a un'esecuzione continua. I costi mensili iXLM di H1 restano descrittivi per 100.000 EUR, con ritardo convenzionale di 32 giorni da fine mese.
- Abbinamento all'ultima sezione dell'intero universo strettamente precedente al giorno della rilevazione, senza scegliere per ogni titolo l'ultima data utile. Per ogni ETF spread pieno in pb pari a 20.000 volte lettera meno denaro diviso per la loro somma. Mediana delle rilevazioni per ETF e poi mediana fra gli ETF abbinati. bias è la mediana delle differenze stima meno osservazione. mae è la media dei valori assoluti delle differenze. rho è la correlazione di rango. Le statistiche aggregate sono descrittive. I dati Europei posteriori all'ultimo segnale non entrano nella contabilità. [Controlli](results/quote_audit.csv)

## Variabili e limiti

- In ciascun gruppo market, view e H, sid è il numero di seduta. La graduatoria si forma alla chiusura t. H vale 5 o 21. Si conservano anche i segnali con esiti mancanti. Il periodo è attribuito alla data di segnale. La condizione used è ereditata da I per misurare gli esiti e non modifica il ranking. Il confronto richiede 10 risultati osservabili per metodo. Nessun riempimento o sostituzione del titolo. I conteggi per mercato, filtro e orizzonte non sono osservazioni indipendenti.
- Lo spread di Abdi–Ranaldo usa il prodotto di quattro volte lo scarto tra log chiusura precedente e punto medio logaritmico precedente per lo scarto fra la stessa chiusura e il punto medio corrente. Si scartano le coppie non valide o con stacco nel secondo giorno. Si limita la media a zero dal basso prima della radice e si moltiplica per 10.000. Finestra estesa di 21 coppie valide, al massimo 42 coppie, mai oltre t. La finestra originale di 21 consecutive resta in spread_bps. floor indica valore grezzo negativo. Confronti per troncamento da uno storico limitato a t ogni 137 righe per blocco. Le distribuzioni dell'archivio non sono certificabili come note nel giorno indicato.
- I gruppi di I sono calcolati su 63 sedute mediante legame medio a correlazione 0,80, dopo deduplicazione a 0,98. Per i ranghi centrati si proiettano entrambe le variabili sulle medie di gruppo. Il prodotto scalare delle proiezioni e quello dei residui sono divisi per lo stesso prodotto delle norme dei ranghi totali. Le due parti sommano all'IC. Il controfattuale della Top 10 confronta ogni titolo con la media degli altri ETF osservati e non selezionati nel suo gruppo. In assenza di pari non si imputa un vantaggio. In clusters.csv peer e selection sono calcolati sulla stessa frazione coperta. base e internal usano invece la media inclusiva del gruppo per l'intera Top 10.
- Nozionale di riferimento 10.000, dieci componenti da 1.000. Nessuna capitalizzazione e nessun vincolo di cassa simulato. Il confronto full usa due interventi interi. replace conta le sole sostituzioni sul nozionale iniziale e ignora le differenze di prezzo. resize regola anche il capitale delle posizioni ripetute sulla base del prezzo di confine osservato. Le distribuzioni restano liquidità. Alla scadenza si muove la differenza tra valore delle quote in scadenza e nuovo nozionale. Acquisti imputati all'intervallo in entrata, vendite a quello in uscita, mezzo spread stimato al rispettivo segnale per ciascun lato. Ogni intervento non nullo costa un'unità monetaria nello scenario base, anche su un riallineamento minimo. Prima e ultima gamba incluse. Identità e prezzo devono coincidere al confine. In caso di uscita anticipata o valore ignoto si interrompe la compensazione. broken conta le ripetizioni interrotte. La spesa è un'attribuzione a posteriori senza impatto, vincoli di lotti o eseguiti. La quantità esatta da regolare all'apertura non è nota al segnale.
- In rotation.csv replacement e replacement_m riguardano il cambio dei nomi sulle date adiacenti programmate. edge, cost e net sono calcolati sul solo modello nelle date complete, rispetto alla media lorda dei rendimenti osservati dell'universo. I campi delta e paired usano invece date comuni alle due Top 10. Nella tabella principale increment_var e increment_fee esprimono costi Alfy meno costi momentum. proxy_break_even è solo una radice algebrica del differenziale medio, economicamente interpretabile se positiva. Gli andamenti mensili e settimanali hanno diversa durata. I livelli non sono annualizzati.
- Statistiche su sequenze di date valutabili, errori Newey–West con tre ritardi e pesi Bartlett, intervalli bilaterali al 95% con distribuzione t. I vuoti vengono saltati nel calcolo delle autocovarianze, senza rendimenti fittizi. Holm separato sulle 12 celle per componente interna, differenza tra componenti e confronto netto principale. Le altre famiglie corrette e le suddivisioni sono esplorative. Nessuna scelta di modello o soglia dai risultati. L'ordine cronologico e i test sintetici non eliminano survivorship, ricostruzioni retrospettive, dipendenza TR–EU o rischi di selezione fra cicli.
