# W27 · Quali ribassi si invertono?

28 dicembre 2026 · Chat ETF «Ok procedi con W27 per distinguere i rimbalzi dai ribassi che proseguono». [Piano prima del calcolo](https://github.com/AM1975MA/Test/blob/32123121f09e00370bc0f7e49f25985df874b558/research/perseo_20261124/et/w27/PIANO.md) · [Origine W26C](https://github.com/AM1975MA/Test/blob/b931c83109413389133eb14186c0f195d3b94153/research/perseo_20261124/et/w26/FASI.md) · [Controllo esplorativo W27B](https://github.com/AM1975MA/Test/blob/b337bf1437c6d2bf0eedbc07abcb05f50bce4d75/research/perseo_20261124/et/w27/FORZA.md).

**Esito.** Respinta la candidatura del modello completo. Inconclusivi i quattro contributi presi separatamente. La forza relativa mensile è l’unico blocco con contributo medio positivo nei panieri di tutte le aree. Su TR l’effetto scompare aggiungendola da sola. La stima che usa solo la frequenza passata di recupero ha un errore medio più basso della combinazione in tutte le aree dei panieri a entrambi gli orizzonti. Invariati Ridge 0,1 + UNICA e W21-N. Nessun aggiornamento del conto.

## 1. Quanto dura il recupero?

Tratto come calo un rendimento strettamente negativo sulle 21 sedute precedenti, alla chiusura del mese. Rimbalzo significa rendimento lordo successivo positivo, anche se la perdita pregressa non viene interamente riassorbita. Le due misure partono dalla seconda apertura locale del mese. Si osservano l’apertura cinque sedute dopo e quella di riferimento del mese successivo. Ottobre 2026 termina al saldo del 2 novembre. Nei pareggi il settore non ha recuperato.

| 30 panieri per area | Casi appaiati | Positivo a entrambi i termini | Solo a 5 sedute | Solo al mese | A nessuno dei due |
|---|---:|---:|---:|---:|---:|
| TR | 4.276 | 39,1% | 18,0% | 16,7% | 26,2% |
| USA | 3.393 | 38,0% | 19,2% | 16,7% | 26,1% |
| EU | 3.214 | 41,0% | 16,3% | 15,0% | 27,7% |

Le percentuali danno uguale peso ai mesi utili, dopo la media sui settori del paniere e fra panieri. I conteggi sono grezzi. Su TR il 31,6% di chi recupera a cinque sedute termina il mese senza guadagno, mentre il 39,0% di chi non ha ancora recuperato chiude positivo. In USA le quote sono 33,5% e 39,1%, in EU 28,4% e 35,1%. È una lettura a posteriori su esiti sovrapposti. La prima variazione è compresa nella seconda, quindi da qui non si deduce il rendimento di un acquisto dopo cinque sedute. [Transizioni e conteggi per anno](riepiloghi/transizioni.csv).

### Cosa resta del +1,90 di W26C?

Nei soli 21 mesi TR in cui si possono confrontare settori in calo scelti e non scelti nello stesso paniere, i primi recuperano nel 73,8% dei casi ponderati contro il 55,9% degli altri. Il differenziale lordo riprodotto è +1,90 punti percentuali, 14 mesi favorevoli. Sull’intero TR, 14 mesi confrontabili, si riduce a +0,47 punti, con il 57,1% contro il 55,1%. Nei panieri USA le quote sono 53,9% e 59,4% in 30 mesi, in EU 58,9% e 50,7% in 25 mesi. Il vantaggio storico dipende dalla selezione e ha un intervallo di rendimento W26C che include zero. [Confronti per fase](riepiloghi/storico.csv) · [Dettaglio mensile](riepiloghi/storico_mesi.csv).

W27 stima il segno su **tutti** i settori in calo. Il segnale storico H entra solo nei riepiloghi successivi. Limitando la misura alle 345 osservazioni mensili segnalate nei panieri TR, anche quando manca il gruppo di confronto (22 mesi), il modello completo peggiora il Brier di 0,04778 rispetto alla base. I due denominatori rispondono a domande diverse.

## 2. Cosa aggiungono le quattro componenti?

Per ogni gruppo si ricavano 16 modelli con lo stesso controllo di profondità a 21 sedute e volatilità giornaliera a 21. Si aggiungono tutti i sottoinsiemi dei quattro blocchi descritti nel [piano](PIANO.md). La memoria riassume i tre rendimenti a 21 sedute osservati alle precedenti tre chiusure mensili. Non replica il codice storico U76. La forza relativa confronta i rendimenti a 21 e 63 con gli altri settori. L’accelerazione confronta due finestre adiacenti di 5 e di 10 sedute. Il comportamento collettivo misura partecipazione rialzista, diffusione dell’accelerazione e dispersione fra famiglie dello stesso settore.

La tabella riporta il contributo medio alla **riduzione del Brier** su tutti i 24 ordini di inserimento (Shapley). Valori positivi indicano un beneficio. La somma prima degli arrotondamenti restituisce il confronto tra completo e base.

| Panieri | Memoria | Forza relativa | Accelerazione | Collettivo | Totale |
|---|---:|---:|---:|---:|---:|
| TR · mese | −0,00436 | +0,00286 | −0,00633 | −0,00360 | −0,01143 |
| USA · mese | −0,00207 | +0,00587 | −0,00344 | −0,00265 | −0,00229 |
| EU · mese | −0,00364 | +0,00581 | −0,00338 | −0,00232 | −0,00353 |
| TR · 5 sedute | −0,00423 | −0,00384 | −0,00582 | −0,00657 | −0,02046 |
| USA · 5 sedute | −0,00294 | −0,00120 | −0,00072 | −0,00176 | −0,00663 |
| EU · 5 sedute | −0,00243 | −0,00185 | +0,00514 | −0,00127 | −0,00042 |

**Forza relativa.** Su TR al mese, aggiunta da sola vale −0,00007. Reinserita nel modello con gli altri tre blocchi vale +0,00415. La media +0,00286 ha banda da −0,01273 a +0,01845. Fino a fine 2025 i contributi medi TR, USA ed EU valgono +0,00069, +0,00003 e −0,00025. Nello stesso periodo l’aggiunta isolata peggiora in tutte le aree. **Collettivo.** Nei soli casi con le tre misure disponibili, la componente al mese vale −0,00445, −0,00714 e −0,00527. Metà circa degli eventi nei panieri USA ed EU ha una sola famiglia. In quel caso non è possibile osservare dispersione trasversale. [Sintesi, aggiunte e rimozioni](riepiloghi/sintesi.csv) · [Sensibilità](riepiloghi/sensibilita.csv).

### W27B · Il vantaggio viene dal confronto fra settori?

Approfondimento esplorativo fissato dopo W27 e prima di questi calcoli. Si ripete tutto il ciclo annidato, verificando la corrispondenza delle due varianti comuni. Riduzione di Brier mensile dei panieri. La prima colonna aggiunge alla base il livello a 63 sedute. Le altre tre aggiungono, una per volta, informazioni sugli altri settori con il livello a 63 già presente.

| Area | Livello 63 | Scarti dagli altri | Medie degli altri | Rango percentile |
|---|---:|---:|---:|---:|
| TR | −0,00397 | −0,00033 | −0,01072 | −0,00553 |
| USA | −0,00435 | +0,00072 | −0,00291 | +0,00022 |
| EU | −0,00225 | +0,00807 | +0,00822 | +0,00071 |

Il contributo dello scarto dagli altri settori è negativo fino al 2025 in tutte le aree. Scarti e medie a parità di livelli rappresentano la stessa informazione in assenza di lacune, con effetti diversi della regolarizzazione. Al termine di cinque sedute i quattro confronti sono sfavorevoli nelle tre aree. Tutte le 24 bande di W27B comprendono zero. [Sintesi](riepiloghi/sintesi_B.csv) · [Bande](riepiloghi/intervalli_B.csv) · [Controprova W27B](revisione/forza.md).

## 3. Stime fuori campione

Brier medio, errore quadratico fra probabilità e indicatore di recupero. Più basso è migliore. La frequenza è quella dei soli casi ammessi allo stesso addestramento. L’ultima colonna è l’accuratezza bilanciata con soglia 0,50. Ogni mese utile riceve lo stesso peso sia per gli errori sia per costruire la matrice di classificazione, dalla quale si ricavano sensibilità e specificità.

| Panieri | Mesi | Casi valutabili | Frequenza | Base | Completo | Acc. bilanciata |
|---|---:|---:|---:|---:|---:|---:|
| TR · mese | 33 | 4.278 | 0,2546 | 0,2649 | 0,2763 | 45,3% |
| USA · mese | 34 | 3.387 | 0,2510 | 0,2559 | 0,2582 | 50,1% |
| EU · mese | 31 | 3.214 | 0,2496 | 0,2577 | 0,2612 | 50,1% |
| TR · 5 sedute | 33 | 4.276 | 0,2538 | 0,2655 | 0,2860 | 42,2% |
| USA · 5 sedute | 34 | 3.392 | 0,2479 | 0,2550 | 0,2616 | 50,1% |
| EU · 5 sedute | 31 | 3.214 | 0,2513 | 0,2626 | 0,2631 | 52,7% |

- **TR.** Il completo supera la frequenza in 1/30 panieri al mese e 0/30 a cinque sedute. Al mese l’errore aumenta dell’8,5% contro la frequenza, con riduzione del Brier di −0,02171 e banda simultanea da −0,03982 a −0,00360. Rispetto alla base, sui 4.278 casi si evitano 191 falsi rimbalzi ma si perdono 132 recuperi in più. Sulle 989 classificazioni discordanti il completo ne corregge 524 e ne sbaglia 465. I conteggi grezzi danno più peso ai mesi con molti cali. Il Brier tiene conto anche della distanza tra probabilità ed esito.
- **Ordinamento.** Nei panieri TR con entrambi gli esiti il completo ordina un settore in recupero davanti a uno che non recupera nel 51,0% dei confronti ponderati al mese, contro il 41,7% della base (27 mesi). A cinque sedute le quote sono 51,1% e 41,6% (22 mesi). Una AUC prossima a 0,50 lascia scarsa capacità di ordinamento.
- **Cataloghi interi separati.** Brier mensile del completo TR / USA / EU 0,2660 / 0,2512 / 0,2584, contro 0,2568 / 0,2517 / 0,2480 della frequenza. Sul catalogo USA lo scarto puntuale è lievemente favorevole. A cinque sedute gli interi peggiorano tutti. [Gruppi](riepiloghi/gruppi.csv) · [Conteggi di classificazione](riepiloghi/classi.csv) · [Mesi](riepiloghi/mesi.csv) · [Bande](riepiloghi/intervalli.csv).

## 4. Controlli e decisione

Tre cataloghi, 15 partizioni complementari per area, 34 origini esterne mensili fra gennaio 2024 e ottobre 2026. Su 3.162 combinazioni gruppo–mese, 2.799 contengono almeno un calo. Nei panieri 10.887 cali e negli interi 404. I 90 panieri condividono titoli e date. Esclusioni e regole di idoneità W26C congelate. Le serie dello stesso indice sono mediate per famiglia, poi per settore. Gli esiti usano le sole famiglie osservabili ai due estremi. Per 297 rendimenti mensili dei panieri TR manca almeno una famiglia. Sui 3.981 casi mensili stimati con tutte le famiglie il completo peggiora ancora di 0,00856 contro la base.

Ogni modello usa solo settori in calo diversi dal settore previsto, anche nella validazione e nel calcolo delle medie dei pari delle righe di stima. Il settore da prevedere è escluso da entrambe le fasi. Standardizzazione e imputazione interne. A ogni taglio gli esiti devono essere conclusi entro la prima apertura locale del mese precedente. Storia crescente dal 2022, almeno otto mesi e due classi per fit. Penalità Ridge su perdita media 1, 0,1 o 0,01 scelte per minimo Brier medio nelle sei ultime origini interne utilizzabili. Nessuna decisione sulle penali usa gli esiti esterni successivi. Le ultime origini interne precedono di almeno tre mesi il taglio esterno sul mensile e di due sul breve.

Nove esclusioni per storia di validazione insufficiente e quattro esiti TR brevi mancanti. Verifiche a prefisso troncato su 558 combinazioni gruppo, anno e orizzonte per ciascun esperimento. Controllo indipendente dei dati su 49.379 righe. Ricalcolo separato con decomposizione ai valori singolari su 361.168 probabilità W27 e 135.438 W27B, incluse due specifiche ripetute. Nessuna divergenza nei segni o nelle penali. [Dati](revisione/dati.md) · [Stime](revisione/stime.md) · [Copertura](riepiloghi/copertura.csv).

Incertezza indicativa al 95% con massimo scarto assoluto standardizzato su 10.000 repliche di blocchi circolari sincronizzati di sei mesi senza ristima. W27 copre 36 contrasti, W27B altri 24 separatamente. Nessun limite inferiore è positivo. L’unico intervallo W27 interamente negativo è TR mensile contro la frequenza. I panieri finora osservati non soddisfano i criteri del piano. Mancano disponibilità puntuale di cataloghi, orari e revisioni delle barre. Lo storico è già stato esplorato. Il test non misura costi, esecuzione o profitto netto.

**Riesame.** Congelare le specifiche e misurare su date nuove il vantaggio rispetto alla frequenza. Per capire se conviene attendere cinque sedute occorre ripartire dall’apertura successiva all’osservazione, isolando la resa residua e il costo dell’attesa. Questa prova non è stata eseguita.

## Replica e lettura

Replica in directory pulita riuscita dai [quattro archivi](input.sha256). Corrispondono tutte le impronte dei [14 riepiloghi](esiti.sha256) e dei [10 file di calcolo](privati.sha256). L’archivio privato include le probabilità per settore e le tarature. Restano fuori dal repository i dettagli privati e le barre originali.

Da una directory contenente la cartella W27 eseguire in Bash su Linux il comando seguente con la directory dei quattro ZIP di origine. Ambiente verificato Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, unzip e sha256sum. I tre comandi successivi ripetono i controlli separati. Il PDF richiede ReportLab 4.4.10 e i file Inter indicati nello script.

```bash
bash W27/replica.sh /percorso/archivi
python -B W27/revisione/dati.py
python -B W27/revisione/stime.py
python -B W27/revisione/forza.py
python -B W27/rapporto.py
```

Nei file CSV il separatore è la virgola e il decimale è il punto. FULL identifica il catalogo intero. I suffissi A e B indicano metà complementari. Per i modelli W27 sommare 1 per M, 2 per F, 4 per A e 8 per C. Lo zero indica la base e 15 il completo. In sintesi, b indica il Brier, add il beneficio dell’aggiunta alla base, drop il beneficio del reinserimento nel completo, sh il contributo Shapley. In W27B i numeri da 0 a 5 corrispondono nell’ordine a B, BF, L, LF, LP e LR. Vedere [piano W27B](FORZA.md). Le impronte [del rapporto](rapporto.sha256) si riferiscono al PDF generato e incluso nello ZIP.
