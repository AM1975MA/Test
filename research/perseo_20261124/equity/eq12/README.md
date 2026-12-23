# EQ12 · Ripartenza dal 2019 su TR

23 dicembre 2026 · [Piano](https://github.com/AM1975MA/Test/blob/af4bb467b169d6863bef6ad29659eb429e28945d/research/perseo_20261124/equity/eq12/PIANO.md) · [Risultati](riepilogo.csv) · [Sensibilità](sensibilita.csv) · [Verifiche](verifica_monte.csv) · [EQ11](../eq11/README.md)

**X autonoma chiude a 13.222 euro sul conto prudente, dopo essere scesa a 9.104 euro al 2 gennaio 2026.** Il 4,17% annuo su 82 mesi nasconde un calo massimo del 35,49%. Conservando la selezione esterna e le sue date, X chiude a 39.034 euro con un CAGR del 22,05%. Nessuna promozione.

## 1. Cosa abbiamo riaddestrato?

- **A, autonoma.** Modelli inizializzati da zero. La selezione iniziale viene ricostruita con ranking locale, ricerca di equivalenti dei leader USA con la regola di tracking U76 e decisioni mensili. A non replica U109, che impiegava anche posizioni e acquisti inframensili esterni. Rispetto a EQ11 è una variante di ricerca. Tra i dati di ingresso figurano i pannelli storici U19 di caratteristiche per titolo e obiettivi datati. Gli indicatori a monte di questi pannelli non sono stati tutti rigenerati da OHLCV. Nessun modello o punteggio storico U19 importato.
- **C, condizionata.** Mantiene priorità U109, graduatorie esterne U76, calendario delle rotazioni e 105 piani TR non vuoti. Ricostruisce stime e regole successive, compresa F7. Conserva 80 coppie mensili su 82 di EQ11 sul catalogo. Il CAGR di X scende dal 23,73% di EQ11 al 22,05%. C è la versione più comparabile con EQ11. Cambiano anche la disponibilità e le regole iniziali prima della stima, quindi la variazione non misura esclusivamente l’anticipo dei fit.
- Sul catalogo, in 65 mesi A e C selezionano due ETF completamente diversi, in 17 ne condividono uno. Nessuna coppia interamente coincidente. Le date dei piani mensili coincidono 79 volte. Questi conteggi riguardano il piano standard prima delle protezioni. [Sovrapposizione](coppie.csv). Attribuire i 17,88 punti di differenza di X al solo addestramento sarebbe scorretto.

### Sequenza di stima

1. **U19 in A.** Campioni da febbraio 2019, aggiornamento annuale, soli esiti a 21, 42 e 63 sedute scaduti con margine di cinque giorni per l’intero gruppo. Tre semi per modello, ranking XGBoost e regressori Extra Trees e XGBoost. 18 stime area-anno dal 2021. Contesto con pesi iniziali fino alla disponibilità di 18 gruppi per area, prima ricalibrazione nel 2023. [Registro](origine.csv) · [Contesto](contesto.csv). I data set ausiliari esteri possono avere osservazioni anteriori per gli indicatori.
2. **Continuità del conto A.** Dal 2 gennaio 2020 al 2 novembre 2026, 82 mesi. Nei primi 13 piani manca una previsione locale utilizzabile, si ordina per rendimento a 63 sedute. Seguono 66 piani U19 da febbraio 2021 a luglio 2026. Il pannello U19 si ferma al 30 giugno 2026, quindi per agosto–ottobre si usa il modello M5 stimato alla data. Questi raccordi sono scelte di ricostruzione. [Piani e origine](A/fonti.csv).
3. **F7.** M4 e M5 giornalieri a 21 sedute, ricalcolo mensile su sei mesi completi comuni da aprile 2021. M6 addestrato sui differenziali di rendimento e perdita contro la coppia di partenza, da maggio 2022. Calibrazione F7 dopo almeno 12 mesi e 8 osservazioni locali per maschera. Famiglie, cluster e conferme storiche. Prima di F7 si mantiene la coppia ammissibile di base. [Stime](m45.csv) · [A](A/f7.csv) · [C](C/f7.csv).
4. **Protezioni e pesi.** Freno preapertura con tre classi, solo eventi conclusi e titoli già ammessi al mese della stima. Primo fit settembre 2020 in A e giugno in C. DIN, pesi delle due gambe, si stima da gennaio 2021 con 11 mesi maturi nelle tre aree, poi trimestralmente. Prima pesi neutrali per X. O_7 mensile da febbraio 2020, inizialmente con sole quattro date distinte. Fino alla prima stima resta spento. Controlli settimanali basati su chiusure precedenti. 345 letture settimanali e 82 chiusure di riesame per le varianti EQ. [DIN](A/din.csv) · [O_7](A/o7.csv) · [Freno](A/freno.csv).
5. Stime in espansione quando previsto. Le finestre mobili delle regole originali restano mobili. Le soglie, la selezione dei modelli, gli universi e i 300 panieri per area sono retrospettivi. 210 maschere per lo sviluppo e 90 per il confronto, più il catalogo. Le date sono condivise, le maschere si sovrappongono. La verifica riguarda la sequenza temporale dei calcoli, senza conferma indipendente su universi dell’epoca.

## 2. Risultati

10.000 euro, quote intere e distribuzioni lorde. Acquisti entro l’1% (P) o il 5% (L) del volume mediano precedente a 20 sedute. Un euro più 15 punti base per lato, altri 10 per gli stop. Su P altri 50 punti base per vendite oltre il 5%. Stesse ipotesi operative di EQ11. Aperture Xetra come approssimazione, imposte e liquidazione finale escluse. DD massimo alle aperture, espresso in valore assoluto. Sharpe e Sortino mensili annualizzati a soglia zero. La mediana è il CAGR dei 90 panieri. Le altre colonne riguardano il catalogo.

### Conto P 

|Strategia|CAGR A|DD A|Sharpe A|Sortino A|Mediana A|CAGR C|DD C|Sharpe C|Sortino C|Mediana C|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|UNICA|2,46%|39,31%|0,220|0,395|3,15%|19,02%|17,55%|0,899|2,081|12,90%|
|X|4,17%|35,49%|0,302|0,599|4,87%|22,05%|17,45%|1,017|2,395|15,63%|
|UO|2,55%|37,66%|0,225|0,404|3,37%|19,41%|19,04%|0,904|2,045|13,38%|
|D3|1,40%|37,01%|0,162|0,288|2,23%|8,77%|28,84%|0,531|1,030|5,53%|
|EQ08-A|3,35%|24,15%|0,279|0,621|3,84%|10,65%|17,78%|0,636|1,490|6,47%|
|EQ09-B|2,05%|39,92%|0,197|0,349|3,33%|12,44%|24,58%|0,653|1,316|8,77%|
|EQ09-E|2,03%|41,81%|0,196|0,345|3,67%|11,71%|26,06%|0,622|1,237|8,27%|
|UNICA+E|2,59%|38,55%|0,228|0,401|3,27%|18,97%|18,65%|0,896|2,030|12,96%|
|X+E|4,23%|35,07%|0,308|0,593|4,96%|21,95%|17,62%|1,008|2,346|15,66%|

### Conto L 

|Strategia|CAGR A|DD A|Sharpe A|Sortino A|Mediana A|CAGR C|DD C|Sharpe C|Sortino C|Mediana C|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|UNICA|6,93%|38,00%|0,382|0,835|6,29%|25,03%|24,37%|0,973|2,183|16,59%|
|X|9,94%|32,03%|0,465|1,163|9,28%|28,32%|26,59%|1,054|2,419|19,49%|
|UO|7,28%|36,44%|0,398|0,863|6,06%|24,38%|26,67%|0,951|2,116|16,07%|
|D3|2,46%|34,80%|0,217|0,392|4,40%|9,75%|28,49%|0,499|0,926|4,41%|
|EQ08-A|5,63%|23,45%|0,355|0,923|6,51%|9,79%|34,84%|0,502|0,941|5,66%|
|EQ09-B|5,67%|34,49%|0,343|0,704|6,65%|14,03%|38,74%|0,603|1,074|8,20%|
|EQ09-E|4,58%|39,54%|0,302|0,590|6,14%|13,36%|30,89%|0,599|1,119|7,77%|
|UNICA+E|7,10%|37,16%|0,390|0,837|6,47%|25,04%|24,37%|0,973|2,156|16,55%|
|X+E|10,08%|31,59%|0,473|1,157|9,38%|28,14%|27,01%|1,046|2,382|19,63%|


## 3. Cosa resta del vantaggio?

- **A, conto P.** X rende −2,64% annuo nei primi quattro anni contro −5,82% di UNICA. Dal 2024 rende 14,61% contro 15,39%. Sul periodo completo vince in 62 panieri su 90. X+E guadagna solo 0,06 punti rispetto a X. EQ08-A contiene il calo al 24,15%. [Periodi](A/fasi.csv) · [Risultati](A/sintesi.csv).
- Con una seduta di ritardo il CAGR di X autonoma scende a −0,14%. Con i costi maggiorati e il ritardo scende a −2,92%. In P il vantaggio su UNICA ha intervallo simultaneo al 95% da −4,83 a +8,26 punti. Togliendo i tre mesi più favorevoli a posizioni invariate il capitale relativo finale di X è −3,90%. [Confronti A](A/confronti.csv) · [Intervalli A](A/bande.csv).
- **C, conto P.** X batte UNICA in 78 panieri. L’intervallo simultaneo per il vantaggio va da −8,15 a +14,23 punti. Senza febbraio 2026 il vantaggio cumulato relativo diventa −3,20%. Bootstrap appaiato, 12.000 calendari a blocchi circolari di 6 mesi, sensibilità 3 e 12, 18 confronti simultanei per ramo. Nessun modello supera tutti i criteri su P. [Confronti C](C/confronti.csv) · [Intervalli C](C/bande.csv).
- **Controlli aggiuntivi successivi.** Nei 66 mesi di copertura U19, fra il 1° febbraio 2021 e il 3 agosto 2026, A con X e P rende il 4,58% in continuità, oppure il 4,65% con ripartenza da cassa contro il 2,77% di UNICA. I quattro eseguiti di X a volume nullo scompaiono sospendendo le tre aperture anomale del 4–6 dicembre 2023. Il CAGR di X passa al 4,30% in A e al 22,91% in C. In C restano due ordini sopra il volume giornaliero riportato. Nessuna conferma di esecuzione reale.

## 4. Controlli e replica

13.104 conti principali, 5.259.780 eseguiti, 576 replay troncati del motore. Quadratura separata su quantità, commissioni, saldi mensili e cali, errore massimo sotto 0,000001 euro. [A](A/quadratura.csv) · [C](C/quadratura.csv). Ristimando U19 con pannelli troncati al 30 giugno 2021, 7.851 previsioni coincidenti. Test al 14 giugno 2024 su M4–M6, selezione e F7. Tre date per O_7, DIN e freno. Questi controlli sono modulari e non certificano la provenienza di ogni singola caratteristica. [U19](verifica19.csv) · [Selezione](verifica_monte.csv) · [Pesi e protezioni](verifica_valle.csv).

Usare [replica.sh](replica.sh) in una nuova cartella con gli ingressi privati di [input.sha256](input.sha256). Python 3.12, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0, xgboost-cpu 3.5.0, g++ con C++17. Il pacchetto privato contiene il codice, i risultati ed estratti dei dati. Per l'addestramento da zero servono anche gli archivi originali privati U19 e OLC108. EQ11 viene usato come confronto separato e come codice del simulatore. I dati dei ticker e gli ordini non sono pubblicati in Test.
