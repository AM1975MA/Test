# Alfy · ALFY-01I e ALFY-02D EXPERIMENTAL

30 dicembre 2026 · ETF · TR, USA ed EU · [Piano registrato](https://github.com/AM1975MA/Test/blob/aa67879abe767759c42c0b43f51c52b57e9fd3ba/research/perseo_20261124/et/alfy/i01/PIANO.md) · [Confronti](results/Alfy_01I.csv) · [Replica e dizionario](REPLICA.md) · [Gate](results/gate01I.json)

**Decisione.** Conservare ADV21 a 1.000.000 in valuta locale. Non promuovere la strategia. Il campione USA originario ammetteva esposizioni multiple. Inoltre, la disponibilità degli spread seleziona settimane molto diverse da quelle che esclude. Entrambi i problemi sono ora misurabili. La ricostruzione rimane sperimentale, con zero controlli documentali certificati su dodici. ALFY-02 ufficiale e ALFY-03 restano sospesi.

## Il risultato che cambia la lettura degli USA

Sulle 39 settimane del 2026 con esiti completi per entrambi i metodi, la Top 10 ricalcolata perde **12,95 pb lordi rispetto al momentum**. Nelle 23 settimane con copertura dei costi sufficiente per entrambi, perde **131,56 pb lordi**. Nelle altre 16 guadagna **157,55 pb lordi**. Il divario si vede già prima di applicare le spese. Nel campione che manca c'erano settimane particolarmente favorevoli ad Alfy. La selezione delle date amplifica il risultato negativo. Non prova che le distribuzioni causino il rendimento.

L'estimatore originario richiede 21 coppie consecutive valide e scarta quelle con distribuzione nella seconda seduta. Una sola distribuzione interrompe la finestra. Su 2.900 posizioni teoriche settimanali dopo le esclusioni, tutte le 522 stime di spread mancanti per Alfy e le 573 per momentum coincidono con questo vincolo. Il problema è distinto dalle cinque posizioni Alfy prive di rendimento osservabile. Le decisioni erano già state fissate prima di conoscere i rendimenti.

**Controllo aggiuntivo, deciso dopo l'osservazione.** Uso le 21 coppie valide più recenti entro le ultime 42 sedute, sempre entro la chiusura del segnale. La finestra effettiva non supera 27 sedute per la Top 10 statunitense a 5 giorni in RESEARCH. Le stime presenti coincidono con le precedenti, le nuove completano il confronto senza sostituire i vuoti con zero. Confronti in punti base per intervallo, dopo la quarantena di 17 ETF.

| USA, 5 sedute | Date iniziali | Netto su momentum, iniziale | Date estese | Netto su momentum, esteso | t esteso |
|---|---:|---:|---:|---:|---:|
| Fino al 2025 | 161 | +12,87 | 245 | +13,06 | 0,84 |
| 2026 parziale | 23 | −151,30 | 39 | −19,26 | −0,31 |
| Tutto il campione | 184 | −7,65 | 284 | +8,62 | 0,55 |
| STRESS, tutto il campione | 187 | +2,02 | 291 | +20,85 | 1,40 |

Nel 2026 il controllo esteso dà −143,31 pb sulle 23 date originarie e +159,07 sulle 16 recuperate. Nel filtro STRESS esteso del 2026 il confronto vale +12,16 pb su 40 date. Il segno è instabile. Nell'intero periodo il +8,62 ha intervallo nominale al 95% da −22,51 a +39,75 pb. I risultati estesi sono diagnosi di sensibilità e non sostituiscono le verifiche del piano. [Date escluse](results/us_windows.csv) · [Copertura](results/missing_cost.csv) · [Finestra estesa](results/flex.csv) · [Scomposizione](results/usa_bridge.csv)

## Due confronti da distinguere

La prima misura sottrae i costi della selezione alla sua differenza rispetto al rendimento medio **lordo** della sezione osservata. La seconda applica lo stesso schema di costi anche ai primi dieci del momentum a 63 sedute. Il primo confronto richiede di recuperare tutti i costi. Per il secondo contano le differenze di costo. Nessuno dei due è un rendimento composto di portafoglio.

| Universo RESEARCH | H | IC | t IC | Lordo Top 10 su media | Margine, finestra iniziale | Margine, estesa | Su momentum, estesa |
|---|---:|---:|---:|---:|---:|---:|---:|
| TR | 5 | 0,0243 | 1,37 | +14,69 | −30,54 | −29,62 | +22,37 |
| EU | 5 | 0,0250 | 1,47 | +16,67 | −28,38 | −27,70 | +22,71 |
| USA con esclusioni | 5 | 0,0399 | 2,95 | +24,65 | −34,24 | −39,63 | +8,62 |
| TR | 21 | 0,0667 | 2,68 | +49,06 | +5,12 | −0,19 | +14,72 |
| EU | 21 | 0,0653 | 2,43 | +38,41 | −0,91 | −9,29 | +5,27 |
| USA con esclusioni | 21 | 0,0378 | 1,48 | −56,23 | −103,84 | −126,19 | −21,23 |

Orizzonte H in sedute. Le ultime quattro colonne sono in pb, con 100 pb pari all'1%. Campione disponibile già esaminato in G2 e H1, da dicembre 2020 a ottobre 2026 per H5 e a settembre per H21. TR ed EU condividono prezzi Xetra e gran parte dell'universo. TR è una ricostruzione storica anche prima del 2022. Non prova la disponibilità degli strumenti presso il broker.

## Perché il segnale settimanale USA non basta

- **Il segnale è più convincente su tutta la classifica che sui dieci titoli migliori.** Il Rank IC medio del modello ricalcolato è 0,0399 in 290 sezioni, contro −0,0049 del momentum. ICIR 0,161 e IC positivo nel 55,9% delle date. Primo decile +15,25 pb sulla media e ultimo −17,63. La Top 10 completa ha +24,65 pb su 285 date, t di 1,37 e intervallo da −10,86 a +60,16. Tolte le tre date migliori il vantaggio scende a +14,17.
- **Costi e rotazione.** Nelle 209 settimane della misura iniziale, i titoli coperti guadagnano 44,48 pb lordi contro 15,37 del paniere. Dai 29,12 pb di vantaggio si sottraggono 43,36 di spread stimato e 20 di spese fisse. Restano −34,24 pb sulla media e −18,87 pb assoluti. Il margine ha un intervallo da −75,85 a +7,37. Con costi estesi su 285 date si ottengono +24,65 − 44,28 − 20 = −39,63 pb. Il costo variabile di pareggio sulla media scende a 4,65 pb se si conservano le spese fisse. Nessuna quotazione bid-ask effettiva è stata usata.
- **La stima di costo è fragile.** Il 55,3% degli spread utilizzati nella misura iniziale è troncato a zero, il 90° percentile è 132,41 pb. Anche senza commissioni il margine iniziale resta −14,24 pb. Con 5 pb per lato vale −24,24. In media cambiano 6,43 nomi su 10 fra due segnali consecutivi. L'ipotesi di fare ogni volta un'andata e ritorno completa può sovrastimare le spese. Pesi, slittamenti e riuso delle posizioni non sono stati simulati.
- **Esposizione al rischio.** ADV21 mediano dei primi dieci pari a 19,28 milioni USD, contro 7,96 nel paniere. Volatilità giornaliera media 2,31% contro 1,05%. Il rango medio della volatilità è all'88° percentile. Il Rank IC parziale scende a 0,0266 tenendo conto dei gruppi tematici, 0,0201 per la volatilità e 0,0186 entro cluster. Dei 0,0399 iniziali, 0,0349 sono il contributo fra cluster alla covarianza normalizzata dei ranghi. Le componenti si sovrappongono. Il vantaggio rispetto a ETF esterni alla Top 10 nello stesso decile di volatilità è +16,58 pb, t di 1,10.
- **Concentrazione e periodi.** La Top 10 iniziale resta sotto la media lorda dopo le spese in cinque dei sei anni con dati di costo, compreso il 2026 parziale. Nelle 23 settimane confrontabili del 2026 semiconduttori, metalli preziosi e tecnologia spiegano rispettivamente −52,80, −31,20 e −29,05 pb dello scarto su momentum. Sulle 39 settimane estese i contributi si riducono a −12,68, −22,73 e −12,82. Materie prime e blockchain compensano in parte, con +16,92 e +7,94 pb. Si tratta di contributi ponderati alle differenze, non di rendimenti settoriali. [Temi su 23 settimane](results/us_2026.csv) · [Temi su 39](results/flex_themes.csv) · [Anni](results/screen_periods.csv)

A 21 sedute il problema USA si presenta già prima dei costi. Il vantaggio lordo è −56,23 pb su 61 date complete. Il t dell'IC è 1,48. I risultati a 5 e 21 sedute richiedono diagnosi distinte.

## I cinque controlli del piano

Risultati USA settimanali dopo le esclusioni, con la finestra dei costi iniziale. Il margine usa le date disponibili di ciascuna variante. La differenza netta usa solo le date comuni con la Top 10. Questa distinzione evita di interpretare un cambio di composizione del campione come miglioramento della strategia.

| Prova | Lordo sulla media | Margine | Date con costi | Differenza netta appaiata |
|---|---:|---:|---:|---:|
| Top 10 | +24,65 | −34,24 | 209 | 0,00 |
| 1 · Punteggio neutrale per tema | +15,95 | −29,76 | 164 | +32,14 |
| 1 · Esclusione energia | +33,04 | −25,95 | 211 | +7,75 |
| 1 · Esclusione blockchain | +16,02 | −44,31 | 208 | −9,76 |
| 1 · Esclusione semiconduttori | +19,20 | −41,64 | 211 | −8,11 |
| 1 · Esclusione metalli preziosi | +26,10 | −32,23 | 207 | −5,39 |
| 2 · Rimossi 1 / 2 / 3 cluster | +25,61 / +33,58 / +24,86 | −41,82 / −20,33 / −28,19 | 205 / 195 / 198 | +2,74 / +17,65 / +6,54 |
| 3 · Top 5 / 20 / 30 | +12,49 / +25,35 / +19,63 | −72,22 / −33,22 / −37,01 | 233 / 194 / 175 | −10,01 / +5,63 / +7,46 |
| 4 · Neutrale per volatilità | −6,09 | −37,36 | 144 | +1,27 |
| 4 · Temi e volatilità | +12,39 | −25,28 | 146 | +12,08 |
| 5 · Entrambe le chiusure | +23,34 | −33,39 | 209 | +0,85 |

Sul piano originario **0 delle 180 alternative** migliora significativamente il lordo dopo Holm bilaterale al 5%. Neppure una delle 12 differenze nette rispetto al momentum supera la sua correzione. Alcuni margini settimanali originari di TR ed EU sono significativamente negativi. I risultati delle ulteriori esclusioni USA sono descrittivi. Nessun aggiornamento dei parametri sulla base del miglior risultato. [Test del piano](results/alternatives.csv) · [Riferimento H1](results/reference.csv) · [USA ricalcolati](results/screen_reference.csv)

**Orari.** Sulle stesse date complete, spostare entrata e uscita dall'apertura alla chiusura cambia il vantaggio lordo a 5 sedute di −4,93 pb TR, −5,47 EU e −1,31 USA ricalcolato. Il confronto esatto alle 15:30 di New York è limitato a 69 coppie su 2.900, cinque ETF e 56 date della Top 10 ricalcolata, con differenza media per data di −9,89 pb lordi assoluti. Non è rappresentativo. Su TR ed EU mancano barre verificate delle 15:30. I costi mensili iXLM nelle fasce Xetra 09:00 e 15:30 scendono in media da 20,93 a 18,40 pb per TR e da 20,69 a 18,31 per EU a 5 sedute. Riguardano un’andata e ritorno di 100.000 EUR su Xetra. Non misurano il prezzo alle 15:30 o gli eseguiti del broker. [Orari](results/timing.csv) · [USA dopo la quarantena](results/screen_timing.csv)

## Contaminazioni, interventi e limiti

1. **Universo USA.** Nessun allarme dal filtro storico basato su denominazioni e indicatore SEC di indice multiplo o inverso. La verifica dei mandati ha però identificato [BTGD](https://quantifyfunds.com/stackedbitcoingoldetf/btgd/) con esposizione complessiva del 200%, [NTSI e NTSX](https://www.wisdomtree.com/investments/-/media/us-media-files/documents/resource-library/investment-case/the-case-for-efficient-core-fund-family.pdf) con obiettivi 90% azioni e 60% nozionale Treasury. [TSYY](https://graniteshares.com/etfs/tsyy/) e [NVYY](https://graniteshares.com/etfs/nvyy/) impiegano opzioni su ETF a leva. Congelati anche dodici mandati complessi da verificare individualmente. Non si presume siano tutti a leva. [Elenco e frequenza](results/review.csv).
2. **Effetto della quarantena.** Le 17 esclusioni prudenziali sono applicate a tutta la storia prima di deduplicazione, PCA, trasformazioni, fit e previsione. È una prova retrospettiva. Restano in quarantena anche FRAK, BTF, WBND e FFR di G2. Sulle 203 settimane con costi comuni il margine passa da −37,80 a −38,64 pb, scarto −0,84. L'apparente miglioramento da −39,42 a −34,24 sui rispettivi campioni dipende dalle date considerate. Non si dichiara risolta la classificazione storica di tutti i prodotti. [Confronti appaiati](results/screen_paired.csv).
3. **Prezzi.** Per il 12 e 13 ottobre 2026 la ricostruzione precedente aveva allineato solo le aperture di CARY, MBS e AOHY. Le chiusure su scala diversa avrebbero prodotto salti apparenti del 66,6% e 85,7% per CARY e MBS. Ho verificato i rapporti 3, 7 e 5 e riallineato OHLC per il solo confronto degli esiti e degli scarti con le chiusure. Nessuna rettifica delle caratteristiche o dell'ADV. Nessun salto superiore al 50% nei periodi osservati senza uscita anticipata dopo il controllo. Restano segnalati i salti superiori al 18%. [Basi](results/units_exit.csv) · [Eventi](results/screen_gaps.csv).
4. **Identità e storia.** Le etichette sono dedotte dai nomi con ritardo, non dalle partecipazioni certificate. Dopo 550 giorni per SEC il gruppo diventa ignoto. I conflitti sono separati. Restano 29 casi incerti nei 2.900 posti USA settimanali ricalcolati. Nei dati iniziali il controllo di alcuni simboli e la verifica di unicità sull'intero archivio possono condizionare retrospettivamente l'universo. Mancano versioni giornaliere certificate, uscite complete, distribuzioni e basi degli split pienamente documentate. In USA 683 esiti mancanti su 116.163 righe settimanali ricalcolate, in TR 14 su 28.152 e in EU 16 su 28.533. Non sono stati colmati con rendimenti nulli.
5. **Dipendenza dalle fonti.** In USA, togliendo a posteriori le date con avvisi di fonte, eventi o gap sui dieci selezionati, il lordo scende da +24,65 a +1,43 pb su 173 date. Si eliminano interi periodi, quindi non è un campione neutrale. Nel filtro STRESS, applicato invece con informazioni fino al segnale, rimangono +30,93 pb lordi e −28,92 di margine iniziale. La divergenza richiede prudenza. [Sensibilità](results/screen_sensitivity.csv).

**Prossima priorità.** Congelare prima di un campione nuovo una verifica dei costi su quotazioni bid e ask osservate, con calendario fisso e trattamento esplicito degli stacchi. Conservare tutti i segnali e separare i casi privi di quotazioni. Riconciliare i mandati dei prodotti e le date di uscita prima di ogni promozione. Nessun ordine e nessun allocatore sono stati simulati in questo ciclo.
