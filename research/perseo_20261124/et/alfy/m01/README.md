# Perseo · ALFY-01M | Arresto sul rumore e verifica delle fonti

30 dicembre 2026 · Chat ETF «Ok procedi» dopo [ALFY-01L](../l01/README.md) · [Piano prima delle stime](https://github.com/AM1975MA/Test/blob/d1f76860bc335b310924e72640c3b2a111a6cab4/research/perseo_20261124/et/alfy/m01/PIANO.md) · [Prova di conferma](https://github.com/AM1975MA/Test/blob/738bc244101b213522ac187a2a4d2a42f2ba4f3b/research/perseo_20261124/et/alfy/m01/CONTROLLO.md) · [Diagnosi successiva](https://github.com/AM1975MA/Test/blob/fd4be2d399fdb770e3c2830e3700a949be10ff74/research/perseo_20261124/et/alfy/m01/ATTRIBUZIONE.md) · [Cruscotto offline](results/Alfy_01M.html) · [Tabella](results/Alfy_01M.csv) · [Replica](REPLICA.md).

**Decisione. STOP.** Il controllo sul rumore ha fallito due volte su misure differenti. I controlli di causalità e di replica numerica superati non bastano a rimuovere l’arresto. Nessuna nuova stima di profitto, di costo su book, di rotazione o di IC sui mercati in questa prova. Nessuna modifica a L e al ramo F23. [Blocco esplicito](results/gate01M.json) su prezzi reali, 02 ufficiale e 03. Restano 0/12 certificazioni complete. Il censimento dei dati è separato dagli esiti economici.

## 1. Perché la prova si è fermata

Prima del nuovo esperimento ho verificato l’archivio L e riprodotto otto test, 14 tabelle, previsioni e decisione. Il primo esame M usa 20 strumenti simulati, 60 date di segnale, 38 decisioni fuori campione per cammino, movimenti lognormali indipendenti e rendimento semplice atteso nullo. Si scelgono il miglior candidato del modello sintetico di prezzo e quello del modello che include anche flussi casuali di gruppo e individuali. L’IC è la correlazione per ranghi con gli esiti lordi. Lo Sharpe è annualizzato sul rendimento del primo titolo meno la media dei venti. Nessun costo.

| Controllo di prezzo | Cammini per H | Media | t | p bilaterale | p Holm |
|---|---:|---:|---:|---:|---:|
| IC a 5, iniziale | 1.536 | −0,002541 | −2,76 | 0,00588 | **0,04704** |
| IC a 5, replica | 6.144 | +0,001038 | +2,19 | 0,02886 | 0,15656 |
| IC a 5, totale | 7.680 | +0,000323 | +0,76 | 0,44548 | 1,00000 |
| Sharpe a 21, iniziale | 1.536 | −0,011287 | −0,75 | 0,45396 | 1,00000 |
| Sharpe a 21, replica | 6.144 | −0,026871 | −3,62 | 0,00030 | **0,00240** |
| Sharpe a 21, totale | 7.680 | −0,023754 | −3,56 | 0,00037 | **0,00293** |

Correzione di Holm su otto test per campione. Il totale unisce i due campioni, quindi non è una terza replica. L’IC a cinque cambia segno e supera anche la soglia nominale di allarme nella replica, pur non superando Holm in quella prova. Il protocollo di conferma richiedeva anche p nominale ≥ 0,05 per la prima anomalia. Lo Sharpe a 21 sedute fa scattare indipendentemente il blocco della famiglia. Nessuna ripetizione con altri semi per cercare un test favorevole.

### Causalità e attribuzione

La verifica indipendente usa le innovazioni direttamente e una diversa implementazione di centratura e regressione. Lo scarto massimo fra le due implementazioni sugli esiti dei cammini originali è inferiore a 2×10⁻¹⁴. Nei 16 controlli sentinella le previsioni coincidono con scikit-learn entro 2×10⁻¹⁷. Cambiare osservazioni future ed esiti non ancora maturati non cambia le decisioni precedenti. Il segnale positivo costruito deliberatamente con gli esiti futuri è rilevato. Per la previsione i le caratteristiche di prezzo usano innovazioni fino a i+3, l’esito usa i+5, l’ultima etichetta ammessa appartiene a i−3. In questo simulatore la selezione precede l’innovazione valutata.

[Attribuzione sugli stessi cammini](results/attribution.csv), successiva al fallimento. Con venti innovazioni indipendenti e ugualmente distribuite, qualunque scelta decisa prima dell’innovazione ha rendimento attivo atteso nullo per simmetria. La varianza teorica è 0,95 × (exp(0,0001 H) − 1). Dividere ogni media per una deviazione standard stimata sugli stessi 38 periodi introduce un rapporto aleatorio. Con distribuzione asimmetrica la media di questi rapporti può discostarsi da zero.

| A 21 sedute, campione complessivo | Sharpe con volatilità teorica | Effetto della stima | Sharpe campionario |
|---|---:|---:|---:|
| Prezzo | −0,016357 | −0,007397 | −0,023754 |
| Prezzo e flusso simulato | −0,009591 | −0,005597 | −0,015188 |
| Primo strumento fisso | +0,009373 | −0,005096 | +0,004277 |

L’effetto del denominatore rappresenta circa il 31% dello scarto osservato per il controllo di prezzo. È una scomposizione aritmetica, non una prova causale completa. Il rendimento attivo medio è −2,11 pb per intervallo simulato, p nominale 0,0116 e p Holm 0,0929 nella famiglia diagnostica di 12 verifiche. Escludendo un blocco di 24 cammini per volta rimane fra −2,23 e −1,98 pb. La deviazione standard osservata degli IC medi a 21 è 0,03744 contro 0,03722 teorica. Nessun errore temporale identificato nelle funzioni verificate. Rimane uno scarto campionario irrisolto. Cambiare statistica a posteriori per promuovere M invaliderebbe il controllo.

## 2. Censimento delle fonti di flusso

- [SEC N-PORT](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets). Acquisiti i blocchi di deposito e informazioni di fondo di [28 archivi trimestrali](results/nport.csv) dal quarto trimestre 2019 al terzo 2026. Controllati lunghezza, CRC e impronte. 336.295 righe lorde. Emissioni e rimborsi sono importi distinti su tre mesi. Il saldo esclude i reinvestimenti ed è diviso per il patrimonio netto di fine periodo. Si tratta di domanda netta rendicontata, priva della granularità giornaliera dello studio S16 di Xu, Yin e Zhao.
- [SEC N-CEN](https://www.sec.gov/data-research/sec-markets-data/form-n-cen-data-sets). Verificati [31 archivi](results/ncen.csv) e identità datate. 181 simboli con più identificativi di serie nella storia. Un’identità futura non è usata per escludere una riga precedente. Controllati entrambi i versi ticker–serie, data di deposito, versione e indicatore di leva disponibile. Le esclusioni ereditate non certificano la composizione storica.
- Il limite di disponibilità adottato è la data più tarda fra il giorno successivo al deposito e il giorno successivo all’ultima modifica HTTP dell’archivio, in UTC. È una convenzione prudente per la versione scaricata. Non certifica la prima diffusione del dato. Per i file precedenti al 2024 risultano modifiche a luglio 2024. Le versioni tardive non sovrascrivono a ritroso i mesi già osservati. Riprendere direttamente il solo mese economico creerebbe informazione anticipata.
- [Inventario](results/inventory.json). Fra i rendiconti riconducibili a una serie ETF nell’intero registro, filtro solo descrittivo, 41.800 hanno età iniziale entro 210 giorni. Esclusi 1.892 per controlli su valori mancanti, segni, dati anagrafici e stato. Non correggere i rimborsi negativi con un valore assoluto automatico. Restano 39.908 righe potenziali, ritardo mediano iniziale 100 giorni. Dopo l’abbinamento sulle date effettive [895 serie distinte](results/mapping.csv) compaiono almeno una volta. Età mediana sulle righe abbinate 145 giorni, includendo ripetizioni fra filtri e orizzonti.
- Universo storico L, soltanto identificativi, date, ADV21 e gruppi. Mantenuta la soglia di un milione USD in USA ed EUR su TR ed EU. Nessun caricamento delle colonne di rendimento per l’abbinamento. [Copertura](results/coverage.csv) e [dettaglio delle date](results/coverage_by_date.csv).

| USA | Date su calendario | Con almeno 20 ETF | ETF mediani su tali date | Date teoriche di test dopo addestramento ed embargo |
|---|---:|---:|---:|---:|
| RESEARCH 21 | 69 | 26 | 337 | **4** |
| STRESS 21 | 69 | 26 | 266 | **4** |
| RESEARCH 5 | 292 | 113 | 335 | 91 |
| STRESS 5 | 292 | 113 | 262 | 91 |

Sono massimi teorici prima della verifica degli esiti. La stessa comunicazione può ricorrere su più settimane. Nemmeno superando la prova sul rumore avremmo oggi le 20 date mensili richieste con questo vincolo di versione. Il ramo settimanale rimane secondario.

**TR ed EU.** Non ho ottenuto un archivio accessibile di quote in circolazione per classe e ISIN con storia delle revisioni e data di diffusione. [ETFbook](https://etfbook.com/solutions/flow-analysis) descrive una copertura giornaliera anche europea. La descrizione del servizio da sola non fornisce i file storici necessari. L’[archivio pubblico alternativo](https://github.com/isaergun/etf-flows-data/tree/74da77808a0a223b3faa07b40e22c5690e4021c3) consultato non documenta questa copertura. Nessuna imputazione dai volumi o dalle serie USA. Le celle mancanti non indicano flusso nullo.

### Verifica della possibilità di recuperare le versioni passate

Con le [API EDGAR](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) ho confrontato i primi depositi ordinari disponibili di IVV per ogni anno 2020–2026 con gli XML originari. [Sette documenti con riferimenti e impronte](results/edgar_pilot.csv), nove campi per documento, tutte le 63 verifiche coincidenti. Controllati identificativo, fine periodo, patrimonio e sei importi mensili. Gli orari di accettazione sono disponibili. Non provano da soli l’istante di diffusione pubblica. Il controllo riguarda un unico fondo e non anticipa le date usate in M.

## 3. Decisione sui cinque punti

1. Separazione lordo e costi sospesa prima di usare i prezzi per nuove stime.
2. Nessuna nuova calibrazione delle quotazioni. Resta il campione ristretto di due sedute per sede di [K](../k01/README.md).
3. Acquisizione e censimento parziali negli USA. TR ed EU privi di serie validate.
4. Verificata soltanto la presenza di gruppi. Nessuna stima di rotazione.
5. Contributo predittivo incrementale indeterminato. Nessun portafoglio o metrica patrimoniale.

**Prossimo passo proposto.** Mantenere chiusa questa prova. Prima di un nuovo esperimento definire separatamente il test del rendimento attivo a media nulla e il riferimento finito dello Sharpe mediante un controllo di selezione indipendente sulla stessa distribuzione. Conservare IC e Sharpe fra i controlli, congelare l’intera famiglia e utilizzare un campione cieco una sola volta. Per le fonti ricostruire gli XML e la diffusione pubblica per serie, prima di estendere l’esempio IVV. Servono ancora dati giornalieri datati per studiare la domanda a breve.
