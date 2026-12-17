# ET111–113 · Recupero degli sfidanti forti con ingressi parziali

17 dicembre 2026 · [Protocollo registrato](https://github.com/AM1975MA/Test/blob/7d5fcb9d7fffa43f9f2f2603845eff13f3fba805/docs/perseo/esperimenti/2026-12-17_ET111-113_v1.md) · [Previsioni e frazioni congelate](https://github.com/AM1975MA/Test/commit/5f38c23a24bc628702f7dc6eb6cc6864e4be02b4) · [Conti e verifiche](https://github.com/AM1975MA/Test/commit/6658bc94281405fa0dc95d4c879677c1e7cc2147) · [Perseo_ET111-113.pdf](Perseo_ET111-113.pdf) · [Perseo_ET111-113_decisioni.csv](Perseo_ET111-113_decisioni.csv)

**Esito della ricerca.** Mantenere UNICA. La quota variabile batte il cambio integrale nel conto di base sulle stesse date in tutti e tre i panieri. Solo negli USA supera UNICA. Il vantaggio USA si inverte togliendo i tre ingressi più utili. La stima del differenziale lascia fuori più vincitori della penalità di rischio. Nessuna promozione, nessun intervento su E14, V01, raccolte 2027–28 o conto reale. Confronti con portafogli casuali sospesi.

## Le 34 proposte forti

Il denominatore riguarda il filtro [ET105](../et105/README.md) sulle proposte già scelte da ET83. Non misura la copertura di tutti i vincitori dell’universo. Uno sfidante è forte quando supera di almeno 5 punti percentuali la mediana dei rendimenti validi dello stesso paniere nel mese. Dei 34 forti, 28 battono anche il titolare al netto dei costi della sostituzione. ET105 ne coglieva uno. Il nuovo metodo accoglie 11 forti, di cui nove utili, e lascia fuori il caso già colto da ET105. Il [dettaglio per nome e data](out/strong34.csv) distingue una rinuncia utile da un rialzo che avrebbe reso meno del titolare.

| Paniere | Esiti validi | Forti | Forti utili | Utili respinti da ET105 | Recuperati | Frazioni sommate | Margine recuperato |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 45 | 11 | 10 | 10 | 5 | 3,50 | 56,65% |
| EU | 55 | 14 | 11 | 11 | 3 | 1,25 | 9,88% |
| TR | 46 | 9 | 7 | 6 | 1 | 0,50 | 2,53% |
| Totale | 146 | 34 | 28 | 27 | 9 | 5,25 | 31,23% |

Sette ingressi parziali e due totali sui nove recuperi. La frazione si applica al peso del titolare. Sommarle misura l’equivalente in quote intere senza correggere per i diversi pesi iniziali. L’ultima colonna divide il margine mensile incrementale a quota scelta sui 27 per quello disponibile se si fossero eseguiti tutti e 27 i cambi a quota intera. Entrambi usano i nuovi preventivi e includono il peso del titolare. Questo indicatore descrittivo accosta occasioni note a posteriori. Non comprende gli altri cambi, gli stop, i rientri o la capitalizzazione. Il conto completo è sotto.

**Dove si perdono gli altri 18.** La [scomposizione descrittiva](out/bridge.csv), aggiunta dopo la misura, attribuisce prima gli scarti a un differenziale previsto non positivo, poi al costo se impedisce ogni margine positivo, infine alla penalità di rischio. Dei 18, il differenziale ne spiega 13, i soli costi zero e la penalità cinque. Su tutte le proposte valutabili, la penalità blocca 26 cambi, 12 dei quali sfavorevoli a peso pieno. Fra le 77 proposte con differenziale non positivo, 46 erano sfavorevoli. Le frazioni non possono correggere da sole gli errori di segno. A parità di numero di ingressi per mercato, ripartirli uniformemente sulle date valide darebbe in media 7,63 recuperi su 27, calcolo descrittivo dato da 18×10/45 + 11×11/55 + 11×6/46. Il confronto non costituisce un test indipendente.

**TR, 2 aprile 2026.** Il caso più importante in termini di differenziale ponderato fra i 27 è IE0002RPS3K2 rispetto a IE00BMC38736. Il modello prevede +0,11 punti di differenziale, con stima del 37,4% di probabilità di rialzo forte e del 22,8% di perdere almeno 5 punti sul titolare. La prima frazione possibile, il 25% di un peso del 75%, ha un punteggio di −0,16 punti. A consuntivo i prezzi dell’archivio salgono del 67,79% e del 34,60%. Il margine a peso intero sarebbe stato +24,89 punti prima del percorso degli stop. Il [controllo successivo delle 21 sedute](verifica_TR.md) conferma che il vantaggio si distribuisce su più sedute e compare anche sulle chiusure. Un singolo caso su dati TR ancora da certificare non giustifica di eliminare la penalità.

## ET111 · Capacità predittiva

[174 primi piani](out/calendar.csv) di gennaio 2022 – ottobre 2026. Nessun cambio sui 20 privi di proposta. [154 proposte ET83](out/decisions.csv) con un solo sfidante e un titolare da sostituire, identiche a [ET108](../et108/README.md). Prezzi alla prima apertura eseguibile di piano fino alla successiva apertura mensile di piano. Per la copertura ET79 occorrono almeno venti rappresentanti, 80% validi, primi dieci e titolari osservati e prezzi e volumi positivi agli estremi. Un esito USA e sette TR esclusi dalla valutazione mensile per estremo assente o pannello incompleto, senza imputare zeri. Il conto conserva tutte le decisioni. Prezzi in USD negli USA e EUR in EU e TR. Restano da certificare ammissibilità storica, in particolare TR, distribuzioni, rettifiche, leva, esposizioni, cambio e tempi esterni delle fonti. I rendimenti di prezzo possono differire dai rendimenti totali investibili.

[Stime](predict.py) su coppie in entrambi gli orientamenti dal 2020, scadute prima del trimestre, con pesi uniformi prima per mercato, poi mese, poi coppia. Ponderazione gaussiana per somiglianza sulle differenze e medie di mom21, MOM, mom126, distance e VOL. [Scale](out/scales.csv) per mercato e trimestre. [Controlli temporali](out/clock.csv) con prefissi, perturbazione dei dati immaturi e scambio dei due nomi. La perdita relativa L è la parte positiva del rendimento del titolare meno quello dello sfidante. Il costo di cedere un buon titolare è il minimo fra L e il rialzo positivo del titolare sulla mediana. È già incluso nella perdita.

Riduzione dell’errore quadratico medio in percentuale rispetto alla media storica del paniere sulle stesse coppie. Valori positivi sono migliori. L’ultima colonna conta le coppie di proposte ordinate correttamente per perdita relativa entro la stessa fascia di probabilità ET108, ampia 10 punti. Esclusi pareggi di perdita, metà credito per quelli previsivi.

| Paniere | Rialzo sulla mediana | Perdita relativa | Quota attribuita al titolare | Gravità se si sbaglia | Ordine corretto |
|---|---:|---:|---:|---:|---:|
| USA | −3,30% | −0,21% | +0,10% | +9,68% | 51,75% |
| EU | −16,79% | +6,05% | +6,48% | +1,61% | 49,69% |
| TR | +3,33% | +1,18% | −6,14% | −4,07% | 56,46% |

[Accuratezza](out/accuracy.csv). L’errore quadratico sul differenziale migliora rispetto sia a ET108 sia a zero solo negli USA. In EU batte ET108 di poco e perde contro zero. In TR perde contro entrambi. Nel sottocampione di 35 mesi comuni il miglioramento sul rialzo TR cambia segno. L’AUC sul rialzo forte è 0,521 / 0,451 / 0,718 e sul rischio di perdere almeno 5 punti è 0,596 / 0,408 / 0,500 in USA, EU, TR. Per le osservazioni più isolate il peso di stima equivale ad appena 2,2–4,0 date per paniere.

## ET112 · Previsioni, rischio ed esecuzione

Per ogni frazione f tra 0, 25, 50, 75 e 100% del peso w del titolare, il punteggio è la differenza attesa di rendimento per x = fw, meno il costo incrementale C(f) e meno x² E[L²] / (2 × 0,05). La scala di rischio di 5 punti è un’ipotesi fissata prima dei calcoli. Si sceglie la frazione più bassa a parità entro 10⁻¹². Il piano modifica solo la quota in questione, mantenendo il capitale obiettivo. Nessuna ricalibrazione sui tre panieri.

[Preventivi](inputs111.py) sullo stato comune UNICA con gli ultimi prezzi disponibili. Un costo incrementale negativo indica un risparmio rispetto al mantenimento. Possibile ticket aggiuntivo anche su un cambio parziale. Tutti i preventivi al 100% coincidono con il ricalcolo D2 senza la protezione mobile dei guadagni. In 13 casi il preventivo ET108 differisce oltre 10⁻¹⁰, fino a 8,26 punti base. La convenzione con protezione mobile riproduce le differenze USA ed EU. Per le dieci TR rimane uno scarto massimo di 0,025 punti base di origine non isolata. I 28 forti utili non cambiano. L’esecuzione usa i costi realmente simulati su ciascun percorso.

| Paniere | Ingressi valutabili | Favorevoli / sfavorevoli | Δ sul mantenimento | Δ sul 50% | Δ sul 100% | Δ sul mantenimento dal 2024 |
|---|---:|---:|---:|---:|---:|---:|
| USA | 18 | 7 / 11 | +0,656 | +0,278 | −0,097 | +0,798 |
| EU | 11 | 4 / 7 | −0,080 | +0,032 | +0,148 | −0,118 |
| TR | 11 | 4 / 7 | −0,466 | −0,134 | +0,195 | −0,072 |

[Margini mensili](out/policies.csv) in punti sul capitale, media su tutte le proposte valide, inclusi i mantenimenti. Per il 50% e il 100% si interviene sulle stesse date della nuova regola. Gli scarti sul mantenimento hanno lo stesso segno sui mesi comuni e senza ripieghi. Su 35 ingressi nuovi rispetto a ET105, 21 peggiorano il saldo. La regola B di ET108 aveva recuperato 17 casi con 38 cambi sfavorevoli su 60 nuovi. La riduzione nel numero di errori dipende anche dalla minore attività.

## ET113 · Percorsi e omissioni

[Conti](out/accounts.csv) dal 3 gennaio 2022 al 2 novembre 2026. [Motore D2](book.py) con obiettivi temporanei fino a tre ETF solo nella ricerca sulla diversificazione D01-K. Il recupero usa il rendimento a cinque sedute delle due parti ponderate per la frazione, più l’altro ETF. La divisione finisce al piano F7 successivo, anche inframensile. Stop, riserve, eseguibilità e rientri rimangono attivi. Per i metadati a due nomi prevale la frazione maggiore, con precedenza al titolare a parità. I controlli ammettono la terza posizione temporanea, con acquisti solo su obiettivi positivi. Verifiche degli estremi su tutti gli scenari, quantità, ordini e cassa.

Su 154 proposte, 112 mantenimenti, 17 ingressi al 25%, otto al 50%, otto al 75% e nove al 100%. Tutti i 42 ingressi si attivano in base. I 33 parziali espongono a entrambi i nomi per almeno una seduta. Sedute con tre posizioni 194 / 190 / 148. Ordini 517 / 295 / 452 contro 418 / 261 / 399 di UNICA. Rotazione lorda annua su acquisti e vendite 30,16 / 21,12 / 32,91 volte il capitale. In TR, omettendo entrambi i cambi senza esito mensile, il divario annuo resta −3,79 punti.

| Paniere | CAGR UNICA | 100% | 50% | Variabile | Δ su UNICA | Δ 30 pb | Δ ritardo | Δ combinato | Δ senza 3 cambi | Calo max variabile |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 50,30% | 56,62% | 54,01% | 58,40% | +8,10 | +7,59 | +6,78 | +6,22 | −2,44 | −18,18% |
| EU | 24,36% | 19,91% | 22,74% | 23,16% | −1,21 | −1,23 | −0,58 | −0,56 | −1,96 | −19,51% |
| TR | 43,69% | 36,08% | 39,31% | 39,31% | −4,37 | −4,31 | −2,96 | −3,02 | −5,38 | −27,25% |

Scarti in punti annui su UNICA nello stesso scenario prima degli arrotondamenti. Base 15 punti base per lato più 1 per ordine, stress con 30 punti base, un’apertura di ritardo, combinazione con ulteriori 10 punti base per stop. Il calo massimo peggiora in TR di 4,70 punti a costi maggiorati. In base il CAGR rispetto a F7 varia di +11,67 / −0,63 / −3,02 punti. A parità di date il 50% supera la frazione variabile in TR di 0,0016 punti. Sulle 69 date congelate di B, dimezzare il trasferimento riduce il divario da −2,21 / −12,49 / −5,33 a −1,20 / −6,20 / −2,18 punti rispetto a UNICA. La B riprezzata su ciascun conto replica ET108, con 67 decisioni.

**Concentrazione.** Tutti i nove recuperi migliorano il conto alla prova di omissione individuale. Complessivamente lo migliorano 16 dei 42 ingressi. In USA, togliendo una scelta alla volta, il vantaggio minimo su UNICA è circa +3,92 punti. Omettendo insieme UNG del 4 aprile e 2 agosto 2022 e DBO del 3 marzo 2026 si inverte. Gli effetti comprendono anche il percorso successivo e non sono additivi. Togliendo invece i tre mesi più favorevoli al differenziale logaritmico, quest’ultimo diventa negativo in tutti e tre i panieri.

**Incertezza.** [Intervalli](out/bands.csv) simultanei al 95% da massimo standardizzato per famiglie di 9, 9 e 12 contrasti. Blocchi circolari sincronizzati di 6 mesi, sensibilità 3 e 12, 12.000 repliche, seme 20261212. Griglia di 58 mesi con lacune preservate, 35 mesi comuni di previsione e 58 di conto. Tutti e 30 gli intervalli principali comprendono zero. Solo la sensibilità a 12 mesi per il margine rispetto al cambio intero TR è positiva con limite inferiore sopra zero. La correzione non copre le ricerche passate. Storico già utilizzato e controlli interni, nessuna conferma indipendente.

**Prossima priorità.** Prima di cambiare di nuovo le frazioni, verificare su dati nuovi se si può migliorare la previsione del differenziale tra sfidante e titolare, distinguendo la probabilità di un rialzo dall’ampiezza relativa dei guadagni e delle perdite. Confrontare lo stesso numero di ingressi e lo stesso capitale trasferito. Verificare separatamente il dato TR di aprile 2026 prima di usarlo per una decisione operativa.

## Replica e controlli

Dalla cartella `research/perseo_20261124/et` eseguire `bash et111/replica.sh` per controllare le impronte del deposito. Per ricalcolare, copiare dalla raccolta privata ETF i due archivi `Perseo_Q_Ricerca_20261213.zip` e `Perseo_M5_Listwise_Top2_20261211.zip` in `inputs/ETF/`, secondo [ET55](../et55/inputs.sha256). Eseguire `bash et111/replica.sh full` in una copia di lavoro. [Versioni Python e librerie](environment.txt). Per il PDF occorrono Inter Regular e Bold. Impostare INTER_DIR se necessario e lanciare `python3 et111/report.py et111/Perseo_ET111-113.pdf`.

- [Impronte delle dipendenze](inputs.sha256) · [Controlli di riferimento](out/controls.csv) · [Valutazione](score.py) · [Eventi](out/events.csv) · [Differenze mensili](out/excess.csv) · [Rendimenti logaritmici per anno](out/yearly_logs.csv). I file compressi nav, actions, orders e months in [out](out) si concatenano in ordine alfabetico entro prefisso. dynamic indica la nuova regola, half e full le stesse date al 50% e al 100%, Bhalf e Bfull le 69 scelte di ET108 e sym le sue scelte riprezzate.
- [Verifica](check.py) · [Riepilogo](out/audit.csv). Riconciliati 96 percorsi principali e 46 con omissioni. Su 48 controlli replicati ordini e patrimonio di UNICA, F7 ed estremi della variante. Ricostruite le quantità giornaliere dagli eseguiti. La replica pulita riproduce le [37 impronte](outputs.sha256), comprese le [quattro congelate](locked.sha256).
- Nei CSV tecnici rendimenti decimali salvo gli scarti di CAGR e MaxDD in punti. Nel CSV italiano separatore di campo punto e virgola, decimale a virgola. Le celle vuote indicano misure assenti o non applicabili. Il saldo se si cambia sempre è il confronto statico al 100% su tutte le proposte. I saldi intero e metà usano le sole date attive della regola variabile. Il peso medio effettivo è misurato fino al successivo piano F7. L’ultima colonna è la differenza di CAGR in punti tra il conto completo e quello che omette il solo ingresso considerato.
