# Perseo · ALFY-01L | Conviene cambiare ETF?

30 dicembre 2026 · Chat ETF «Ok allora procedi» dopo [ALFY-01K-DIR](https://github.com/AM1975MA/Test/blob/b1939f1bfefba65c9b284c7fc47c4d51a148b68d/research/perseo_20261124/et/alfy/DIREZIONE_DOPO_01K.md). [Piano registrato](https://github.com/AM1975MA/Test/blob/f8986b281bdc7c7aa6a701541812830c2590d23e/research/perseo_20261124/et/alfy/l01/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/blob/764861991d0f40681a07db9232622da0b7aceeb3/research/perseo_20261124/et/alfy/l01/results/frozen.txt) · [Tabella completa](results/Alfy_01L.csv) · [Cruscotto offline](results/Alfy_01L.html) · [Replica](REPLICA.md).

**Decisione. Sospendere la ricerca di soglie su questi segnali.** Aggiungere gruppo e scarto specifico del fondo al controllo non dimostra un vantaggio economico affidabile. Nessuno dei sei confronti primari a 21 sedute supera il criterio. Lo stesso vale per i sei secondari a 5 sedute. In cinque configurazioni settimanali il Rank IC del modello completo supera due errori standard e il valore del momentum. Il test più semplice mostra perché l’IC sul beneficio netto da solo non basta. Ordinare i sostituti per costo previsto intercetta già parte di quel bersaglio.

Le certificazioni dei dati sono 0 su 12. ALFY-02 ufficiale e ALFY-03 restano bloccati. Gli esperimenti abbinati riguardano scelte volontarie locali sullo storico di ricerca già esplorato. Nessuna raccomandazione di acquisto o simulazione di un conto investibile.

## 1. Dati ed esecuzione

- Verificati 19 controlli e 22 tabelle della [prova K](../k01/README.md). Riesaminate le 376.696 righe di previsioni storiche. Ho controllato l’allineamento dei calendari e delle aperture, i vincoli di addestramento delle previsioni di partenza e la coerenza del paniere momentum con permanenza. Escluse le 21 identità USA già in quarantena. Si eredita il filtro sui prodotti a leva e inversi. La natura di ogni fondo alla data resta da certificare.
- ADV21 è la media del controvalore giornaliero delle ultime 21 sedute fino alla chiusura del segnale, minimo 1 milione USD per USA ed EUR per TR ed EU. Ricostruiti i grafi di correlazione a 63 sedute sopra 0,98 sui candidati iniziali archiviati. Coincidono tutti i rappresentanti a maggiore ADV. TR usa lo storico ricostruito su Xetra anche prima del 2022. Non prova la disponibilità sul broker ed è dipendente da EU. STRESS restringe l’universo secondo i filtri di qualità ereditati. Non identifica un regime ribassista.
- [Rumore](CONTROLLO.md). Quattro Sharpe lordi negativi con p nominale sotto 0,05 su 512 cammini per orizzonte. Minimo p Holm 0,0949. Sospesa la prova e mantenuto il primo esito. Su 4.096 nuovi cammini per orizzonte nessun allarme nominale di Sharpe, IC o rendimento medio. Test sul prodotto degli incrementi e sul futuro perturbato superati. Il controllo sintetico verifica la logica di selezione e temporizzazione su dati artificiali. Non certifica il fornitore né ogni trasformazione storica.
- [Fonti e rettifiche](FONTI.md). Estensione separata dopo il 2 novembre con scadenze entro il 29 dicembre 2026. Usate le rettifiche K per EPI e XESC. Altre cinque esclusioni USA limitate all’estensione, sopravvivenza e coorte chiusa ancora possibili. Nessuna delle 70 anomalie di distribuzione USA dell’archivio secondario cade fra ingresso escluso e uscita inclusa delle scelte L nell’estensione. Mancano ancora barre Xetra il 18 dicembre. Nessun riempimento a ritroso o sostituto scelto in base all’esito.
- [Controllo contabile](results/audit.json). 1.948 decisioni su tutte le combinazioni, 5 metodi per decisione, 9.740 righe anche ripetute fra metodi. 9.688 esiti a quota piena e a metà riconciliati indipendentemente da aperture, quantità e distribuzioni. 52 senza esito, esclusi dove necessari. I proventi storici non erano separati nel riepilogo K. Li ho ripresi sulle stesse chiavi da J e ho verificato i rendimenti lordi già usati senza cambiarli. 637 righe con proventi su almeno un lato. 541 righe storiche hanno almeno un avviso di fonte, identità o detenzione. Gli avvisi successivi al segnale entrano solo nelle diagnosi. Nessuna uscita anticipata fra le scelte, quindi la gestione delle liquidazioni non ha avuto una verifica empirica diretta in L.
- Restano da certificare per ognuno dei tre universi le versioni disponibili alla data, le uscite e l’appartenenza storica, i proventi e la base dei frazionamenti. Serve anche una misura verificata dei costi all’apertura. [Stato dei controlli](results/gate01L.json).

## 2. Che cosa aggiunge Alfy

Ogni confronto parte dallo stesso detenuto più debole per momentum a 63 sedute fra i titoli del paniere precedente ancora idonei. Sono esclusi gli ordini obbligati. Le alternative sono l’unione dei primi dieci esterni entro il ventesimo posto nelle graduatorie di momentum e Alfy K. Il modello non decide quale posizione di partenza vendere. La prova è condizionata alla lista comune e non misura il valore di generare la lista.

| Sigla | Regola |
|---|---|
| M e R | Massimo momentum a 63 sedute e massimo punteggio Alfy K sul residuo |
| B | Ridge con differenze di momentum, volatilità, beta a 63 sedute, log ADV e spread, più somma degli spread |
| G | B con differenza tra le medie dei punteggi dei gruppi alla data |
| A | G con scarto individuale rispetto al gruppo |
| C | Controllo diagnostico successivo. Minima spesa teorica a prezzi invariati |

Beta stimato contro la media equiponderata dei rendimenti passati degli idonei al segnale. La scomposizione è predittiva e dipende dall’ordine delle variabili. Il beta qui è un controllo. Il modello non ha un nuovo fattore di mercato isolato sperimentalmente. Ridge con intercetta, alpha 20, peso totale unitario per data e standardizzazione nel solo addestramento. Passo H, almeno 20 date valide e ultimo esito di training seguito da almeno H sedute intere prima della decisione. Replica indipendente di tutti i coefficienti in termini di previsioni, errore massimo inferiore a 0,000001 pb. Nessuna variazione delle previsioni precedenti dopo aver alterato il futuro e i bersagli ancora ignoti.

## 3. Valore per singola sostituzione

Una quota teorica di 1.000 su 10.000. Un pb del capitale equivale a una unità monetaria, ossia 10 pb della quota. Ordine in apertura t+1 con dati fino alla chiusura t. Valore alla stessa apertura t+1+H per entrambi i metodi, liquidazione inclusa. Una unità per ordine oltre al mezzo spread, anche sul valore finale. Prezzo d’acquisto finanziato dal ricavo netto della vendita, quote frazionarie. Spread Abdi–Ranaldo K, ultime 21 coppie valide in massimo 42 sedute. La sensibilità 2× e 3× riguarda lo spread, la commissione fissa rimane invariata. Il costo è una stima. Le aperture registrate non provano che fosse possibile eseguire a quel prezzo.

| Universo e filtro | Sedute | Date comuni | Scelte diverse | A meno B, pb | Intervallo 95% | t | A meno mantenimento, pb | A meno M, pb |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TR RESEARCH | 21 | 47 | 12 | −4,13 | −9,92 / +1,65 | −1,44 | −2,27 | +12,36 |
| USA RESEARCH | 21 | 44 | 13 | +6,33 | −7,65 / +20,31 | 0,91 | −12,95 | +2,41 |
| EU RESEARCH | 21 | 46 | 25 | +8,38 | −23,35 / +40,10 | 0,53 | +3,02 | +15,96 |
| TR STRESS | 21 | 47 | 15 | −1,93 | −10,60 / +6,75 | −0,45 | −15,53 | +3,06 |
| USA STRESS | 21 | 45 | 14 | +0,62 | −12,56 / +13,80 | 0,09 | −16,21 | −2,67 |
| EU STRESS | 21 | 46 | 21 | +2,27 | −5,95 / +10,50 | 0,56 | −12,86 | +0,18 |
| TR RESEARCH | 5 | 274 | 27 | −0,08 | −1,40 / +1,23 | −0,12 | −5,13 | +2,90 |
| USA RESEARCH | 5 | 265 | 92 | +2,54 | −1,82 / +6,91 | 1,15 | +2,28 | +10,04 |
| EU RESEARCH | 5 | 274 | 41 | +1,74 | −0,42 / +3,91 | 1,58 | −5,18 | +1,74 |
| TR STRESS | 5 | 274 | 32 | +0,20 | −1,13 / +1,53 | 0,29 | −2,57 | +3,86 |
| USA STRESS | 5 | 269 | 127 | −1,01 | −5,56 / +3,54 | −0,44 | +3,41 | +6,77 |
| EU STRESS | 5 | 274 | 33 | +0,92 | −0,50 / +2,33 | 1,27 | −4,13 | +1,59 |

I conteggi si riferiscono ad A contro B. Altri confronti possono avere denominatori diversi. Le scelte uguali contano zero. Si confrontano medie per data, mai rendimenti cumulati. Storico settimanale dei segnali da giugno 2021 a ottobre 2026 e mensile da novembre o dicembre 2022 a settembre 2026. L’estensione ha cinque confronti settimanali utilizzabili per configurazione e una sola data di avvio mensile, quindi zero sostituzioni a 21 sedute. In USA, a 5 sedute, vale +17,24 pb in RESEARCH e −2,91 in STRESS. Non costituisce una conferma indipendente.

**Persistenza.** Nelle stesse coppie mensili RESEARCH la differenza nei primi cinque giorni e nelle successive sedici sedute vale rispettivamente −3,02 e −1,11 pb in TR, +5,88 e +0,44 in USA, −5,23 e +13,61 in EU. Il secondo contributo è la differenza fra due valutazioni della medesima posizione. I costi non vengono duplicati. Al dimezzamento della quota A meno B vale −2,06, +3,16 e +4,18 pb rispettivamente. Le scelte da cassa sono separate nei [contrasti](results/contrasts.csv).

## 4. Robustezza, concentrazione e pari rotazione

**USA.** Nelle 92 settimane RESEARCH in cui le decisioni differiscono, i sostituti appartengono sempre a gruppi diversi. A vince 43 volte e perde 49. Il contributo medio settimanale dell’aggiunta del gruppo è +3,36 pb e quello della componente individuale −0,82. L’esito combinato è −0,31 su 226 date fino al 2025, +19,07 su 39 date nel 2026. Solo otto scelte differiscono nel 2026, sei favorevoli e due sfavorevoli. Il valore medio sull’intero periodo scende da +2,54 a +0,18 pb ritardando di una seduta e a +0,54 togliendo le tre date migliori. È −0,29 nel 2022–24 e +6,13 nel resto. Il filtro STRESS cambia il segno. Il campione non distingue un effetto ripetibile da poche rotazioni tra settori o temi.

Il controllo casuale usa la media esatta delle alternative e separatamente quella delle alternative diverse da A con beta entro 0,5, rapporto di volatilità entro 1,5, ADV entro fattore 3 e spread entro 25 pb. A supera il secondo controllo di +1,24 pb su appena 94 date USA settimanali RESEARCH, t 0,28. Su 21 sedute ci sono solo 11 confronti simili negli USA. Il beneficio di attendere finché la previsione supera un errore standard si misura contro una frequenza di cambio uguale nell’anno, nota a consuntivo. A cambia 165 volte su 265 e ottiene +1,28 pb per data di vantaggio su questa scelta casuale, t 0,78. Nessuna regola futura può usare la frequenza dell’anno in corso calcolata a fine anno.

**Europa.** La singola osservazione del 10 aprile 2025 porta +655,16 pb sul capitale teorico, più della somma aritmetica di tutti i 46 scarti. L’ETF scelto da A è [VanEck Crypto and Blockchain Innovators](https://www.justetf.com/en/etf-profile.html?isin=IE00BMDKNW35), quello scelto da B è [Amundi S&P 500 VIX Futures Enhanced Roll](https://www.borsaitaliana.it/borsa/etf/scheda/LU0832435464-ETFP.html?lang=it). Le fonti documentano l’identità, i rendimenti provengono dal pannello locale. La differenza fra queste esposizioni molto diverse richiede cautela. Togliendo quella data la media di EU RESEARCH passa da +8,38 a −6,00 pb. Togliendo simmetricamente massimo e minimo è −1,74. Le tre migliori osservazioni escluse danno −11,46 pb in EU, −0,52 in USA e −4,92 in TR mensili. Le omissioni sono diagnostiche successive e non cambiano la valutazione principale. [Influenza delle date](results/influence.csv) e [rimozione di un ETF per volta](results/attribution.csv). I codici dei gruppi sono locali alla data.

## 5. Perché la graduatoria netta appare prevedibile

Il dato noto di spread compare fra le variabili e nel calcolo del beneficio netto. La [diagnosi aggiuntiva](https://github.com/AM1975MA/Test/blob/d26b9a7707bd62909023e9e2e723fb1731570d98/research/perseo_20261124/et/alfy/l01/DIAGNOSI.md) è stata fissata dopo le stime primarie, prima del confronto con il solo costo. Nessun riaddestramento.

| USA, 5 sedute, STRESS | Rank IC lordo | Rank IC netto |
|---|---:|---:|
| Controllo B | +0,0336 | +0,1245 |
| Gruppo G | +0,0242 | +0,1089 |
| Alfy A | +0,0276 | +0,1097 |
| Solo costo C | +0,0260 | +0,1476 |

Sulle 168 [diagnosi](results/diagnostic.csv) corrette insieme con Holm, C ha un IC netto positivo significativo in tutte e sei le configurazioni settimanali. Nessun IC lordo è significativo dopo correzione. A contro B e B contro C non mostrano un distacco significativo di IC. La graduatoria C non implica una prima scelta redditizia. In USA STRESS il minimo spread stimato è zero in 266 sezioni su 269 e in 262 vi sono più minimi a pari merito. Uno zero dell’estimatore non implica che si possa scambiare gratuitamente. Quando il rango è costante, l’analisi iniziale attribuisce contributo informativo nullo. [Ricalcolando solo su ranghi definiti](results/ic_common.csv) restano 266 date, IC netto A +0,1105 contro C +0,1493 e lordo A +0,0275. Su USA RESEARCH l’IC di A nella diagnosi iniziale passa da +0,0489 netto a −0,0024 lordo. Questo è un effetto meccanico plausibile sul bersaglio, diverso dall’uso di prezzi futuri. Non esclude altre contaminazioni.

### Decisione e sviluppo

Il criterio registrato richiede almeno 20 date, +1 pb, t maggiore di 2, p bilaterale corretta Holm inferiore a 0,05 e vantaggio sul primo candidato per momentum. Errori Newey–West a 3 ritardi. Intervalli puntuali. A 21 sedute RESEARCH il vantaggio rilevabile con potenza approssimativa 80% e soglia prudente 0,05/6 è circa 10,0 pb in TR, 24,1 in USA e 54,8 in EU. La precisione è insufficiente per escludere un piccolo effetto. La proiezione delle date necessarie nel CSV assume varianza stabile e dipendenza invariata. Non è un calendario operativo.

Conservare il riferimento momentum con permanenza per la ricerca. Separare la previsione lorda dalla decisione di esecuzione. Misurare i costi all’orario effettivo con quotazioni datate e controllare il confronto con la sola spesa prevista. Esaminare per prima la disponibilità storica di creazioni e rimborsi di quote con ora di pubblicazione e revisioni, prima di ipotizzarne il valore predittivo. Qualunque nuova fonte richiede un protocollo autonomo e confronto incrementale rispetto a prezzo, volume e momentum. Non estendere i test finché non è definita una finestra di conferma realmente nuova.

I quattro conti incrociati di portafoglio non sono stati avviati. Concatenare sostituzioni isolate di un paniere esterno produrrebbe una curva fittizia. CAGR, Sharpe di strategia, drawdown, recuperi, DSR, CPCV e PBO restano riservati alla fase di portafoglio se i controlli lo consentiranno.
