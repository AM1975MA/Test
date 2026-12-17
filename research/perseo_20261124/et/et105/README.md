# ET105–107 · Il confronto diretto fra sfidante e titolare

17 dicembre 2026 · [Protocollo registrato](https://github.com/AM1975MA/Test/blob/827db3660dec40fd4e247a84ce96da608c473af9/docs/perseo/esperimenti/2026-12-17_ET105-107_v1.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/6201a98853b3808f0bbca492872079266dede54e) · [Misure e verifiche](https://github.com/AM1975MA/Test/commit/f87a00487cd5782cef4ded14b1780c158d691072) · [Perseo_ET105-107.pdf](Perseo_ET105-107.pdf) · [Perseo_ET105-107_decisioni.csv](Perseo_ET105-107_decisioni.csv)

**Respinto.** Il modello lascia fuori 33 dei 34 sfidanti forti e rinuncia a 27 cambi che avrebbero battuto anche il titolare al netto dei costi. Delle 63 sostituzioni convenienti ne accetta due. Respinge 79 delle 83 svantaggiose. La selezione è quasi sempre conservativa e dal 2024 si blocca del tutto. UNICA resta il riferimento. E14 resta candidata. V01, raccolte successive, piani reali e confronti con portafogli casuali invariati.

## Dati e calendario

I 174 primi piani mensili di [ET83](../et83/README.md) da gennaio 2022 a ottobre 2026 comprendono 20 casi senza proposta ammissibile. Si mantengono le stesse 154 proposte, senza sostituire i candidati bloccati, con la stessa coppia e lo stesso peso. Le serie Q e i criteri P01 di [ET79](../et79/README.md) danno 146 esiti di prezzo utilizzabili. Mancano un estremo finale USA, un estremo finale TR e sei esiti TR per copertura o universo incompleti. Nessuna previsione di coppia mancante e nessuna delle sei sostituzioni fuori copertura. Nessun rendimento nullo imputato alle lacune. I conti conservano tutte le date.

La misura primaria va dall’apertura del primo piano mensile all’apertura del primo piano del mese successivo. Mediana sui rappresentanti con rendimento valido. Si richiedono almeno venti rappresentanti, copertura all’80%, primi dieci e titolari osservati, prezzi di apertura e volumi positivi agli estremi. Valori in USD per USA e in EUR per EU e Trade Republic (TR). Universo effettivo, esposizioni, leva, rettifiche, distribuzioni e orari di disponibilità esterni da certificare. I risultati riguardano il pannello congelato. I prezzi non garantiscono rendimenti totali investibili.

## ET105 · Previsione relativa

Ogni trimestre, partire dal 2020 e usare solo mesi conclusi prima del trimestre. L’insieme di formazione comprende tutte le coppie sostituibili ET79, fino a dieci posizioni di partenza e due titolari. Il primo trimestre utilizza 16 mesi USA, 19 EU e 20 TR. A ogni mercato lo stesso peso, poi a ogni mese e a ogni coppia valida all’interno del mese. La selezione ET83 identifica la singola proposta da valutare. La distribuzione di queste proposte può differire dalla media di tutte le coppie. La Ridge sulla differenza semplice dei rendimenti ha intercetta locale, pendenze comuni e penalità unitaria. I cinque predittori sono documentati nella scheda. L’intercetta è negativa in tutti i 60 casi mercato-trimestre.

| Paniere | Esiti | Stima media lorda | Differenza realizzata | RMSE diretto | RMSE ruolo | RMSE zero | AUC sul netto |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 45 | −1,70 | +0,51 | 13,25 | 13,34 | 13,03 | 0,589 |
| EU | 55 | −1,03 | −2,16 | 6,52 | 6,45 | 6,72 | 0,485 |
| TR | 46 | −0,80 | −0,96 | 9,01 | 8,93 | 8,91 | 0,527 |

Le prime cinque misure dopo gli esiti sono in punti di rendimento. RMSE è la radice dell’errore quadratico medio. L’AUC considera l’ordine dei margini netti previsti rispetto al segno del margine realizzato. La Ridge migliora sul ruolo soltanto negli USA, sullo zero soltanto in EU. Nessun miglioramento simultaneo, anche sui 35 mesi comuni. La [tabella previsioni](out/accuracy.csv) contiene errori, segno e calibrazione anche per ET99 esteso, Ridge ET81 e margine netto nullo.

## ET106 · Decisioni a peso fisso

Il margine previsto è il peso moltiplicato per il differenziale previsto meno il costo incrementale, che può essere negativo se il cambio fa risparmiare. Si cambia oltre 1e−12. Un margine realizzato positivo indica che il cambio batte il mantenimento. I guadagni e le perdite sotto sono somme dei margini in punti del capitale iniziale di ciascuna singola decisione. Mancano capitalizzazione, stop e impatto sui piani successivi.

| Paniere | Cambi utili / accolti | Utili persi | Perdite evitate | Somma guadagni persi | Somma perdite evitate | Margine medio diretto | Margine medio ET83B |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 0/1 | 19 | 25 | 80,06 | 88,53 | −0,05 | −0,59 |
| EU | 0/0 | 22 | 33 | 43,83 | 126,10 | 0,00 | −0,09 |
| TR | 2/5 | 20 | 21 | 70,39 | 61,61 | −0,36 | −0,52 |

Il vantaggio puntuale su ET83B sparisce togliendo i tre mesi più favorevoli al confronto in ciascun mercato. A decisioni ferme, azzerare gli attriti lascia il contributo negativo in USA e TR. Dopo 12 mesi di previsioni mature in entrambi i ruoli ET99 si accettano 4 cambi su 106 valutabili, uno solo utile. Dal 2024 si rifiutano tutte le 88 proposte. Dei successivi 83 esiti validi, 38 sono favorevoli, 11 negli USA, 13 in EU e 14 su TR.

**Sfidanti forti.** Almeno 5 punti sopra la mediana mensile del paniere. USA ne perde 11 di cui 10 convenienti, EU 14 di cui 11 convenienti, TR 8 di cui 6 convenienti. La sostituzione di luglio 2023 su TR coglie l’unico forte accolto. A gennaio 2022 TR cede invece un titolare forte. Il contributo sopra mediana lasciato fuori può essere diverso dal costo opportunità, perché anche l’altro ETF può salire. Su 27 forti persi e convenienti, la correzione rispetto al ruolo è positiva 19 volte, ma avviene anche in 55 dei 79 cambi sfavorevoli evitati. La correzione media nei primi vale +0,49 punti USA, +0,42 EU, +0,03 TR. Non basta a vincere il punto di partenza rispettivamente di −2,09, −1,39 e −1,08.

**Diagnosi aggiuntiva a posteriori.** [report.py](report.py) conta sulle righe valide i margini netti sul capitale di almeno +5 o al massimo −5 punti. Nessuna delle 11 grandi opportunità è accolta (6 USA, 2 EU, 3 TR). Dei 23 grandi danni se ne evitano 21 (6 su 6 USA, 11 su 11 EU, 4 su 6 TR). Questa soglia è illustrativa e non condiziona l’azione. Gli esempi nel PDF sono i tre maggiori margini rifiutati per paniere, uno per mercato. Nessuna selezione basata sugli esiti entra nel modello.

## ET107 · Simulazione dal 3 gennaio 2022 al 2 novembre 2026

Il motore D2 ricalcola il preventivo prima dell’azione già autorizzata. Se la convenienza manca si mantiene il titolare. ET83 ed ET83B usano solo il loro consenso originario. Il valore unitario nel motore è un segnale binario per riprodurre la scelta. Il piano ordinario prosegue anche senza sostituzioni. Nel confronto a peso fisso si usa il preventivo incrementale. Nel conto si addebitano soltanto i costi degli ordini eseguiti.

| Paniere | CAGR UNICA | CAGR diretto | Δ base | Δ 30 pb | Δ ritardo | Δ combinato | Δ su F7 base | Calo massimo diretto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 50,30% | 49,58% | −0,72 | −0,69 | −1,38 | −1,32 | +2,85 | −24,85% |
| EU | 24,36% | 24,36% | 0,00 | 0,00 | 0,00 | 0,00 | +0,58 | −18,83% |
| TR | 43,69% | 43,29% | −0,39 | −0,53 | −0,59 | −0,78 | +0,96 | −26,31% |

Differenze in punti annui su UNICA nello stesso scenario salvo la colonna F7. Base 15 pb per lato più 1 per ordine, stress a 30 pb, ritardo di un’apertura e combinazione con altri 10 pb per stop. Il calo massimo peggiora meno di un punto ovunque. Su TR togliere un cambio alla volta sposta lo scarto fra −2,75 e +1,71 punti, senza i tre migliori arriva a −3,50. Negli USA togliere l’unico cambio riporta a UNICA. In EU coincide già. Nessun paniere raggiunge dieci cambi né +0,50 pp annui rispetto a UNICA. Nessun saldo log positivo su UNICA togliendo i tre mesi migliori. Il vantaggio su F7 riflette anche le regole ordinarie del conto.

Il prossimo piano F7 può avvenire prima di fine mese. Su TR le cinque decisioni sommano −16,36 pp a peso fisso mensile e −3,00 pp fino a F7. I valori del secondo orizzonte sono diagnostici, con estremi di prezzo disponibili. La simulazione completa di stop e rientri rimane la misura del conto.

## Robustezza, limiti e seguito

Tre famiglie di sei contrasti, calendario di 58 mesi con lacune preservate, 12.000 ricampionamenti sincronizzati a blocchi circolari di 6 mesi, sensibilità 3 e 12, seme 20261212. Per ogni famiglia si usa il quantile al 95% del massimo assoluto delle differenze standardizzate. ET105 confronta l’errore quadratico contro ruolo e zero, ET106 i margini contro mantenimento ed ET83B, ET107 i log rendimenti annualizzati contro UNICA e F7. Le serie costanti hanno solo descrittive. Nessun limite inferiore simultaneo positivo. La correzione non copre le molte ricerche precedenti. Il campione è già noto e i mercati si sovrappongono. Controlli interni sequenziali, senza revisione indipendente.

**Seguito suggerito.** Fermare la ricerca di soglie su questi stessi mesi. Prima di aggiungere segnali, misurare su mesi nuovi se il primo sfidante ET83 è già diverso dalle altre coppie su cui si stima la media storica. Registrare separatamente il vantaggio rispetto al titolare, i grandi guadagni persi e le perdite evitate. Nessun avvio automatico.

## Replica e controlli

Dalla cartella `research/perseo_20261124/et` eseguire `bash et105/replica.sh` per controllare le impronte del deposito. Per ricalcolare, copiare dalla raccolta privata ETF i due archivi `Perseo_Q_Ricerca_20261213.zip` e `Perseo_M5_Listwise_Top2_20261211.zip` in `inputs/ETF/`, secondo [ET55](../et55/inputs.sha256). Eseguire `bash et105/replica.sh full` in una copia di lavoro. [Versioni Python, NumPy, pandas, scikit-learn e SciPy](environment.txt). Per il PDF occorrono anche ReportLab e Inter Regular e Bold. Impostare INTER_DIR se necessario e lanciare `python3 et105/report.py et105/Perseo_ET105-107.pdf`.

- [pair.py](pair.py), [calendario](out/calendar.csv), [parametri](out/coefficients.csv), [date](out/clock.csv), [previsioni](out/decisions.csv). I codici delle azioni possono saltare numeri. Il collegamento usa il codice originale e verifica entrambi gli ETF. Il primo tentativo si è fermato sul controllo di identità prima delle misure. Eliminare o alterare tutti gli esiti non ancora maturi lascia stime e coefficienti identici.
- [score.py](score.py), [esiti](out/events.csv), [azioni](out/actions.csv), [orizzonte F7](out/native.csv), [omissioni](out/omissions.csv), [intervalli](out/bands.csv). I modelli pair, role, gate, b, prior, cal e ridge identificano rispettivamente diretto, media di ruolo, ET83, ET83B, ET99 originario, ET99 esteso e Ridge ET81. I sottogruppi includono dal 2024, senza ripieghi, comuni, 55 accolti da ET83 prima dei controlli di copertura, rifiuti ET99 e almeno 12 mesi maturi.
- [book.py](book.py), [conti](out/accounts.csv), [controlli](out/controls.csv), [mesi](out/months.csv) e [differenze](out/excess.csv). File compressi nav, actions e orders per mercato in [out](out). Concatenare in ordine alfabetico le eventuali parti dello stesso prefisso. Controllati 84 percorsi e 8 omissioni. Riconciliati quantità, cassa, costi e saldi. F7 e UNICA riproducono gli ordini storici, ET83 ed ET99 i conti originali. ET83B riproduce le scelte e i margini già registrati.
- [check.py](check.py), [audit](out/audit.csv), [scomposizione](out/decomposition.csv) e [code](out/tails.csv). Il CSV italiano riporta punti e percentuali con separatore decimale a virgola. Nei file tecnici i rendimenti sono decimali salvo le differenze di CAGR e calo massimo in punti. Una replica pulita da archivi privati ha riprodotto le [31 impronte](outputs.sha256), comprese le [quattro congelate](locked.sha256).
