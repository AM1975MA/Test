# Dalle coppie di azioni ai pesi giornalieri

## Cosa passa dal laboratorio ETF

Si riprendono da Test, commit `3bd394917360bd6e64750824e4bfe51abc5eb14f`, il motore dei pesi di ET182, DIN di ET185, O_7 di ET186 e la combinazione di ET201. Le coppie provengono dal nuovo ranking azionario. Anche le variabili sui singoli titoli, le correlazioni e i segnali sulle coppie sono calcolati sulle azioni. La calibrazione delle tre componenti apprese descritte sotto rimane quella di sviluppo ETF. Il trasferimento riguarda il comportamento delle regole in un universo diverso. La selezione delle regole ha già utilizzato anni comuni ai due campioni.

| Strategia | Coppia e peso iniziale | Protezione dei profitti | Stop | Riesame |
|---|---|---|---|---|
| UNICA | D con conferma | U0000 | 5,5% | Nessuno extra |
| UO | Identico a UNICA | U0000 | 5,5% | O_7 se le stesse due azioni compaiono anche in N |
| X | N senza vincolo di cluster nella scelta alternativa, peso DIN | E0000 | Freno | O_7 |
| E0414 | D con conferma e maggiorazione per stato | E0414 | Freno | Nessuno extra |

Le sigle D e N identificano due procedure per scegliere le coppie. Non si introduce un elenco dinamico di strumenti ammessi. Ciascun metodo conserva la riserva della propria coppia. Se la correlazione a 63 sedute è almeno 0,80 e manca la conferma di appartenenza di entrambi i titoli al gruppo di testa, si investe metà. I pesi effettivi possono diminuire ulteriormente con le protezioni.

- **E0414** usa lo stato `2 × conferma + indicatore di volatilità`. La conferma richiede peso favorito oltre il 70%. L'indicatore vale uno se la volatilità del favorito supera quella del secondo titolo o le osservazioni valide sono meno di 42 su 63. Al peso favorito oltre 50% si aggiungono rispettivamente 0, 4/4, 1/4 o 4/4 del margine fino al 100%, secondo lo stato da 0 a 3.
- **Protezione dei profitti** di ET182 usa una distanza pari a due volte la deviazione standard dei rendimenti logaritmici a 21 sedute moltiplicata per √5, con minimo 8% e massimo 18%. Il massimo successivo all'ingresso deve superare la soglia e il prezzo scendere oltre la stessa distanza dal massimo. La visibilità è verificata ogni cinque sedute o al cambio della coppia. La versione E corregge le sospensioni ormai rientrate e limita al 50% il peso dell'eventuale posizione rimasta, senza aumentarlo. Le regole di rientro e le eccezioni sono quelle di `et182/trail.cpp`.
- **Freno** si applica al minimo della seduta rispetto alla chiusura precedente. La distanza è 5,5%. In assenza di allarme SPY e con probabilità stimata di ribasso meno probabilità di rialzo sotto 0,10, viene portata a tre volatilità giornaliere stimate su 63 sedute, tra 5,5% e 12%. ET12 usa il modello pre con parametri per mese. Le colonne `last_target` e `last_admission` devono entrambe precedere il primo giorno del mese.
- **DIN** valuta andamento relativo a 21 e 63 sedute, differenze tra andamento intraday e notturno, regolarità, volatilità relativa e conferma. La stima combina il modello comune e quello USA. Calibra probabilità e vantaggio stimato. In assenza di concordanza e margine sufficiente rispetto all'incertezza assegna metà per titolo. Negli altri casi assegna 2/3 o 3/4 al favorito del modello. Per ogni trimestre `et185/metodi.py` usa solo esiti precedenti al trimestre e disponibili entro il limite comune dei mercati. Le nuove righe azionarie sono prive di etichette e restano fuori dalla stima.
- **O_7** usa i rendimenti logaritmici a 5, 21, 63 sedute, la volatilità e la distanza dal massimo a 21, per ciascuna azione, relativamente alla coppia e per SPY. L'obiettivo è un rendimento positivo da apertura ad apertura su cinque sedute che superi il compagno di oltre tre punti. Per ogni mese si utilizzano solo osservazioni concluse prima della prima seduta. La regressione con penalizzazione dà lo stesso peso a ciascuna data. Un avviso richiede un vincitore unico e una stima sopra il novantesimo percentile delle massime di coppia nello sviluppo. Si rispettano i flag `primario` ed `extra` di ET186, il mese del piano attivo e sette giorni di calendario ancora nello stesso mese. Il motore conserva le protezioni. Solo se possibile eleva il beneficiario a 2/3 della quota investita, per un massimo di cinque sedute, con almeno venti sedute tra due attivazioni.

## Controlli temporali e limiti

Il 2 gennaio 2024 il conto parte liquido. Per il primo piano del 3 gennaio, gli ultimi esiti ammessi sono quelli del 5 dicembre 2023 per DIN, del 19 dicembre per Freno e del 26 dicembre per O_7. Prezzi e rendimenti dei titoli per le decisioni all'apertura terminano alla chiusura precedente. I minimi della giornata servono a simulare gli stop. Il file `tmpstock/pesi_tempi.csv` espone le date mese per mese. Il limite comune DIN è riferito al trimestre e `ultimo_O7` rimane vuoto se manca una lettura idonea.

Il calendario e gli ingressi esterni di mercato di ET182 USA provengono da `tmp/prices_USA.npz`. Sono SPY di confronto, tetto `g`, ampiezze `ud1` e `uneg`, segnali `recovery` e `cooldown_rule`. Queste ultime serie restano quelle del mercato ETF originale. La loro provenienza è distinta dalle barre delle azioni. Il motore legge le ampiezze per lo shock con una seduta di ritardo. Non è stato svolto un nuovo censimento punto per punto della composizione storica di quelle serie. Il trasferimento a eventi idiosincratici come trimestrali, sospensioni e salti di prezzo resta un limite. SPY occupa una colonna aggiuntiva solo per il confronto e non può entrare negli ordini. I due simboli di cassa sono le ultime colonne. Si riporta l'ultima chiusura per la valorizzazione dove mancano prezzi. I flag di osservazione impediscono di usare il riporto come transazione o minimo.

## Riproduzione

Dalla radice del laboratorio, dopo la preparazione degli input storici e `stock/ranking.py`, eseguire

```bash
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
python -B stock/pesi.py --check
python -B stock/pesi.py --prefix
```

La prima verifica confronta, con uguaglianza elemento per elemento, `dist`, `width` e `recover` sul mercato ETF USA e, su tre panieri e catalogo di ET201 (indici 0, 1, 2, 90), i pesi DIN, le azioni candidate O_7, i codici degli strumenti, i pesi e le modalità di rischio di UNICA, UO e X. E0414 richiama direttamente la regola del motore ET182. Viene verificata anche la corrispondenza delle etichette O_7 con i rendimenti a cinque sedute. L'opzione `--prefix` ricostruisce i segnali fino al 2 luglio 2025 perturbando la barra di quel giorno, poi confronta i pesi, le scelte, gli avvisi, le modalità, i freni e le protezioni sino a quel giorno incluso. La prova tiene fissi i segnali macro ETF e le coppie in ingresso, verificate separatamente dal ranking.

Le matrici in `tmpstock/pesi.npz` sono nell'ordine indicato da `nomi`. Per ogni portafoglio si aggiorna la modalità del broker con `mode`, si usa il segnale di riesame `alert` e si applica il profilo di stop in tabella. `tmpstock/q.npz` contiene le variabili di mercato per D2. Le copie di `et12/results/D2_parametri.csv` e `D2_stima.csv` incorporate in `pesi_parametri.py` hanno SHA-256 rispettivamente `0fd793e401b1d35530687e511543229f513b2ed13c7a27c62f232669cdf5670c` e `6ba856664a1b9a4171ddbe91a96893a4d9000b82545b5daab9e04024490c1b83`.
