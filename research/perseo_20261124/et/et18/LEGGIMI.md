# Perseo · ET18 · Fase, ottanti e jerk

Aprire Perseo_ET18_Fase.html per la sintesi e le tabelle espandibili. L'archivio è privato e utilizza i prezzi di ricerca già disponibili. Nessuna esecuzione di ordini. Confermata UNICA come riferimento del progetto, senza variazioni. E14 resta sperimentale. V01 fermo. ET18 si ferma alla capacità predittiva. Nessun aggiornamento del documento unico è richiesto per ripetere queste prove.

## Replica della ricerca

Estrarre in una nuova directory. Dalla cartella et18 con Python 3.12.16 e i pacchetti di requirements.txt eseguire i comandi seguenti. La replica sostituisce le tabelle e il rapporto nella copia. Nel generatore del rapporto le frasi e le numerosità sono specifiche di questo campione. Non applicarle a prezzi diversi.

~~~sh
sha256sum -c SHA256SUMS
sh replica.sh
~~~

Il calcolo parte da dati/ e non richiede rete. Il file estrai.py documenta la creazione originale da Q ed ET15 e non serve per la replica. BLOCCO.txt identifica scheda e input. BLOCCO2.txt data l'aggiunta di placebo e controlli sul segno. Lo script modelli salva anche una copia temporanea dei risultati primari in prima.csv.gz. Le tabelle complete sono in previsioni.csv.gz. Differenze negli ultimi decimali possono dipendere dalla libreria numerica.

## Provenienza e limiti

Le rose Q contengono i dieci ORIG più gli eventuali titolari esterni, date e 39 segnali preregistrati di Q. Il file T00 fornisce la data successiva. Le barre archiviate F29 con rettifiche D2 coincidono sulle chiusure comuni con ET15–17. Sono inclusi solo gli strumenti comparsi in una rosa, dal 2019 o dalla prima data disponibile fino al 2 novembre 2026. La selezione delle colonne riduce lo spazio occupato. Ogni data usa esclusivamente la propria rosa storica. Le nuove grandezze sono calcolate per singolo titolo. I controlli a prefisso verificano le nuove trasformazioni con le rose archiviate fisse, senza riconvalidare i rispettivi fornitori. Le ultime quattro rose europee usano un recupero d'archivio in T00. Il campione Archivio esclude quelle date dai mesi comuni in Europa.

- 2.651 righe mensili complessive. Fit su sezioni valide dal 2020 con esito concluso prima del trimestre. 1.880 previsioni dal 2022 per orizzonte, comprese le origini senza esito. I casi incompleti non entrano nella metrica.
- Per M si usa l'apertura del piano T00 seguente solo se presente. Nessuna estensione artificiale del piano USA e TR di ottobre. H5, H10 e H21 seguono invece le rispettive sedute locali.
- Inference su 43 mesi comuni ordinati, con blocchi su origini consecutive disponibili. Le lacune della sequenza possono separare mesi di calendario. Le 33 origini separate sono selezionate in modo cronologico se le finestre precedenti si sono chiuse, anche alla stessa apertura. Il campione non è prospettico.
- Le soglie dei segnali sono convenzioni di test. Non c'è evidenza di una causa esterna identificata da R. Il segnale diretto VU e la variante dinamica Ampiezza distinguono la scala degli errori dalla loro asimmetria. Per U il riferimento è la finestra mobile di 63 osservazioni fino al giorno prima, con sovrapposizione rispetto alle ultime 10.
- Gli stati soppressi o mancanti non producono interpretazioni di ottante. Nelle matrici viene riportata anche la destinazione 0. Le transizioni confrontano il giorno precedente sullo stesso ticker, anche quando il titolo è appena entrato in rosa. La permanenza riguarda i tratti osservati nella rosa. Le probabilità giornaliere sono descrittive per ETF e giorno. La sovrapposizione impedisce di considerarle prove indipendenti.
- Il segnale di jerk è una differenza su 5 sedute di due accelerazioni a 5 sedute. Su dati discreti il rischio è l'amplificazione del rumore o la divisione per piccole scale. Il filtro robusto limita la correzione prima di aggiornare ogni asse. La simulazione di impulso e gradino verifica il filtro a parità di ingresso e non è una stima del ritardo di borsa.

## Come leggere risultati/

Valori in frazione, salvo conteggi. Un valore maggiore di zero in diff o delta dei confronti di Brier indica un beneficio della prima variante sul riferimento. Nei confronti di eventi il delta è probabilità nell'evento meno probabilità nel controllo. I segni hanno senso diverso a seconda del bersaglio.

| Gruppo | Contenuto |
|---|---|
| esiti, stime, mesi, stati_mensili, segnali | Estremi osservabili, validità congiunta, date di taglio, date comuni, assi e matrice numerica in ordine mercato/data/ticker. Il NPZ riporta Q e i blocchi aggiunti a Q. |
| previsioni, accuratezza, annuale, brier_mensile | Stima di rialzo per variante, rendimento previsto r_, quote di segni, errori, Brier per mese. Nelle tabelle Piano indica i due titolari. ORIG sono i primi dieci. TPR e TNR sono sensibilità al rialzo e al mancato rialzo. |
| intervalli, semi | Famiglie primary, others e steps sulle differenze, intervalli simultanei e stabilità del seme. trim esclude il migliore mese relativo. Gli intervalli delle diverse famiglie non sono simultanei fra famiglie. |
| giorni, ottanti, transizioni, permanenza | Stati e risposte per seduta. up indica rialzo, cont continuazione stretta, inv inversione stretta, slow crescita log giornaliera orientata sotto la velocità di partenza, acc sopra, dv riduzione della velocità orientata, flip cambio del segno di V. turn è la presenza di almeno una A opposta al moto iniziale, two ne richiede due consecutive. wait è il ritardo medio al primo segno opposto tra i casi in cui è comparso. |
| eventi, eventi_intervalli | Stato confronta 3 con 1 o 7 con 5. Passaggio richiede origine nell'ottante concorde alla vigilia. Tre usa l'origine a tre sedute. Stabile restringe Tre a variazione assoluta di V normalizzata inferiore a 0,25. Rotazione distingue il verso in situazioni di concordanza stabile. Jerk e Concordanza confrontano segni contrari o allineati. Per le bande si richiedono almeno 24 mesi con casi per entrambi i gruppi, separando le famiglie. |
| filtri, impulsi | N normale, K Kalman, H robusto, W limite degli errori, B scala singola, Z niente fascia. change include gli ingressi nella fascia, active_change li esclude. Nel test artificiale il segnale di ingresso è in unità normalizzate. |
| placebo, placebo_linee | Verifica giornaliera a finestre complete. Traiettorie casuali comuni riscalate alla volatilità individuale per confrontare la meccanica della pendenza, senza attribuire loro indipendenza. |
| aggiuntive, controlli_segno, controlli_bande | Logistica diretta con prefisso L e semi ulteriori di Rob2. Prove successive, non selezione primaria. |
| parita, prefissi, rifit | Verifiche di replica Q2, causalità con futuro alterato, nuove stime a campione troncato. |

D2v indica la versione bidimensionale e D3, D4 le estensioni. Gli indici finali nei nomi Kal, Rob, Zero e Scala1 sono il numero di assi. Livelli3 omette la rotazione. V usa soltanto la velocità aggiunta, VR usa i due livelli firmati e VU usa ampiezza relativa. Limitato usa residui limitati. I suffissi _11 e _37 indicano i semi alternativi. Gli archivi .gz sono CSV compressi con gzip.
