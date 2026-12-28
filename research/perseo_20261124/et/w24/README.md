# W24 e W24B · Pesi, stop e costi dopo W22

28 dicembre 2026 · Chat ETF «prova dunque a migliorare tutto». [Piano W24](https://github.com/AM1975MA/Test/blob/55e46d6ae21e82596e7641f9c88143d7463bb0c5/research/perseo_20261124/et/w24/PIANO.md) · [Piano aggiuntivo W24B](https://github.com/AM1975MA/Test/blob/3f918612d11ad71abdb50ad9159e10c0348e54d3/research/perseo_20261124/et/w24/ESECUZIONE.md) · [Controlli e risultati](https://github.com/AM1975MA/Test/blob/b344cea008b031da6ee2366831e3bde84fd36942/research/perseo_20261124/et/w24/verifica.txt). Riferimento invariato Ridge 0,1 + UNICA. I test riutilizzano 34 mesi di sviluppo. Nessun aggiornamento operativo o alla raccolta W21-N.

**Decisione.** Evitare l'ottimizzazione separata dei sette parametri su TR. Il recupero maggiore fra i due passaggi di semplificazione viene dal ripristino di pesi e stop di D. La nuova combinazione P manca il criterio registrato. La banda sui piccoli ribilanciamenti di XD101 merita un controllo separato su nuove date. Per TR la riduzione dei costi è più convincente dell'aumento del rendimento.

## 1. Isolamento e provenienza

Ricalcolo da gennaio 2022 della stima mensile ET12 con soli ETF del rispettivo gruppo, mercati congiunti e date di prima ammissione archiviate. 31 gruppi × 59 mesi, compreso il mese del saldo finale senza nuovi ordini. Almeno 76 giornate valide e tutte le classi presenti, zero ripieghi. Ricalcolate le etichette S11, le proposte dei 13 percorsi, gli ordini del conto aggregato e la volatilità sui nuovi conti interni. I 108 riepiloghi comuni su otto campi concordano con [W23](https://github.com/AM1975MA/Test/blob/6e3b0badeb2b291921cf23618885cca00a6ef353/research/perseo_20261124/et/w23/risultati.csv) entro l'arrotondamento. Non si aggiunge una conferma indipendente. I modelli con suffisso _I usano la correzione I di W23. V, B, Q, P, J, N, DB e XB la ereditano. D e XD101 senza suffisso sono i vecchi controlli. R e R010 usano lo stop fisso.

- Contro lo stop condiviso, D_I e XD101_I perdono rispettivamente 0,99 e 0,82 punti di CAGR sui panieri TR. I cataloghi completi restano uguali. Su TR, nel periodo di valutazione, cambiano i nomi attivi in 21 delle 21.600 osservazioni paniere-seduta di D. [Azioni](azioni.csv) · [Propagazione](stima.csv)
- [Verifica delle origini](ORIGINI.md). Ricostruiti 194 piani dal 2022, comprese le quattro sostituzioni F7. Controllate le date di 92.434 righe U76, 82.491 ranghi ricostruiti dai punteggi. Per 9.943 righe restano verificati ordine archiviato e date. Su TR, togliendo tutte le priorità U109/F7 anche interne, cambiano 703 coppie storiche con filtro di cluster su 1.290 formazioni. Il controllo riguarda la selezione a monte, senza attribuzione di rendimento. Non è stato riscontrato uso di esiti futuri nei passaggi ricalcolati. Origine di M5, M6 e U40, ammissioni, segnali comuni, orari di ricezione e universo retrospettivo impediscono di certificare l'indipendenza completa.

## 2. Ripristino e composizione

CAGR netto degli attriti percentuale. Calo massimo negativo misurato sulla curva giornaliera alle aperture. Mediane di 30 panieri per area. Il catalogo TR è un conto separato. [Tutti i risultati](risultati.csv) · [Confronti appaiati](confronti.csv) · [XB](risultatiB.csv)

| Modello | CAGR TR | Calo TR | CAGR USA | CAGR EU | CAGR TR completo |
|---|---:|---:|---:|---:|---:|
| R · Ridge 0,1 + UNICA | 17,25 | −22,84 | 8,66 | 15,99 | 28,33 |
| R010 · Ridge a pesi uguali | 19,21 | −23,16 | 10,71 | 15,91 | 24,32 |
| T_I · taratura di sette parametri | 27,04 | −23,77 | 20,46 | 12,37 | 41,09 |
| M1213_I · T con pesi e stop di D | 30,54 | −21,37 | 19,96 | 13,62 | 48,82 |
| D_I · voto per coppia | 32,34 | −21,28 | 22,02 | 14,03 | 54,52 |
| XD101_I · budget standard e limite di volatilità | 29,82 | −19,60 | 19,03 | 12,44 | 49,16 |
| P · composizione proposta | 29,42 | −21,37 | 28,02 | 12,19 | 58,04 |
| XB · XD101_I con banda | 29,98 | −19,60 | 19,41 | 12,41 | 49,22 |

Ripristinare in T_I pesi e stop di D_I recupera 4,29 punti annui sui panieri TR, migliora il calo di 1,39, evita 45 ordini e riduce i costi contabilizzati di 353,01 € in mediana. CAGR migliore in 22 panieri, calo migliore in 21, entrambi in 18. Con una seduta di ritardo il recupero è 3,46 punti, in severo 4,45, senza il 2026 3,44. Escludendo i tre mesi più favorevoli diventa −1,95. Le altre cinque tarature insieme costano 0,82 punti sul caso base TR. Gli effetti sono calcolati prima per paniere, poi in mediana, e non sono additivi. Il risultato del ripristino è diverso in USA (−1,27) ed EU (−0,13).

## 3. Voto, capitale e rischi

Il punto 3 del piano introduce per errore tre cambiamenti, poi ne specifica quattro. Eseguiti tutti e quattro, nell'ordine. P conserva la ripartizione proporzionale al voto. Poiché i voti cambiano, le percentuali delle posizioni possono cambiare.

| Passaggio | Differenza di CAGR TR in punti | Riscontro |
|---|---:|---|
| V meno D_I | −3,32 | Dividere i voti a metà fra nove modelli Ridge e quattro storici, deduplicando per coppia in ciascun blocco, cambia i nomi in 4.902 giornate su 21.600. |
| B meno V | 0,00 | Incremento di capitale con doppio sostegno attivo solo in 21 sedute di un paniere. Esito inconclusivo. |
| Q meno B | −0,35 | Riduzione con il rapporto fra rischi di ribasso di D_I e B. Migliora il calo di 0,30 punti ma aggiunge 31 ordini. |
| P meno Q | +0,14 | La banda evita 19 ordini e migliora la crescita in 27 panieri. |
| P meno D_I | −2,33 | 13 vittorie. −1,96 con ritardo, −0,47 in severo e −4,23 senza il 2026. |

P rispetto a D_I guadagna 4,45 punti in USA e perde 0,08 in EU. Il catalogo TR completo premia P di 3,53 punti, ma il calo massimo peggiora di 2,36. P meno R sui panieri TR passa da +9,19 a −4,75 senza il 2026. J, solo incremento di capitale su D_I, cambia un paniere su 30. N, solo voto dei nove Ridge e regime comune dei tredici, perde 9,64 punti contro D_I. [Revisione e soglie](REVISIONE.md) · [Periodi](periodi.csv)

## 4. W24B · Trasferimento ed esecuzione

Estensione predisposta dopo aver visto il contributo locale di P meno Q. Coefficienti di rischio invariati. A nomi identici, se il capitale previsto non diminuisce e ogni scarto assoluto dall'ultimo peso obiettivo è inferiore a 5 punti di portafoglio, mantenere gli obiettivi precedenti. Nessuna deroga a stop, rientri o riduzioni di esposizione. La banda su D_I (DB) fa risparmiare due ordini in mediana ma il guadagno mediano di CAGR è nullo. Su XD101_I (XB) supera il criterio locale TR.

| XB meno XD101_I | CAGR appaiato in punti | Migliori | Ordini | Costi in valuta locale | Intervallo simultaneo 95% |
|---|---:|---:|---:|---:|---:|
| TR | +0,195 | 25/30 | −32 | −41,88 | da −0,139 a +0,530 |
| USA | +0,241 | 27/30 | −28,5 | −39,07 | da +0,068 a +0,414 |
| EU | +0,046 | 22/30 | −10 | −11,95 | da −0,019 a +0,111 |

Su TR, XB riduce ordini e costi in 30/30 e aumenta il saldo mediano appaiato di 80,19 € sui 34 mesi. Scarto annuo +0,15 in ritardo, +0,10 in severo, +0,27 senza 2026 e +0,08 senza i tre contributi migliori. Sul catalogo TR +0,07 in base e −1,08 in severo. [Confronti](confrontiB.csv) · [Sensibilità](periodiB.csv) · [Senza 2026 e ritardo](senza2026B.csv)

- [Controllo delle quantità](dimensionamento.csv). Prima dell'apertura, capitale e quote intere calcolati all'ultima chiusura valida. Le vendite finanziano gli acquisti, che possono solo ridursi se la cassa non basta. 22 riduzioni per cassa su tutti i conti con ordini predisposti, nessun rinvio per chiusura mancante. Per D_I −0,21 punti appaiati sui panieri TR. Con l'ulteriore vincolo di volume si perdono altri 4,55 punti. Il dimensionamento cambia solo nel conto esterno.
- [Liquidità](liquiditaB.csv). Sul catalogo TR due acquisti di D_I su 123 e due di XB su 128 superano il volume giornaliero Xetra in base. Con ordini predisposti e limite all'1% della mediana delle 20 sedute precedenti rimane un caso per ciascuno. Il limite è solo uno stress. Prezzo di apertura, esecuzione degli stop, regolamento dei dividendi e liquidità sul broker restano da verificare.
- [Incroci descrittivi successivi](incroci.csv). In base XB perde 2,77 punti di crescita ma riduce il calo di 2,02 contro D_I, con calo migliore in 27/30 TR. Rispetto a R, XB e D_I guadagnano 10,73 e 11,02 punti sui 34 mesi ma perdono 2,83 e 3,08 nel 2024–25 con una seduta di ritardo. Questi incroci non appartengono alle famiglie di inferenza.

## 5. Precisione, limiti e replica

Gennaio 2024–ottobre 2026, saldo finale all'apertura del 2 novembre. 15 partizioni in due metà per area e tre cataloghi separati. Walk-forward annidato sui passaggi ricalcolati, piani di ingresso W19 congelati. Simulazioni interne da aprile 2022 fino alla prima apertura del mese precedente, ordini al taglio esclusi, almeno 18 sedute di distacco. Rendimento a 21 sedute di Ridge con minimo 5 ulteriori di attesa, stima trimestrale S11 su esiti conclusi, 12 mesi interni per la scala. Il capitale iniziale è 10.000 EUR per TR ed EU e 10.000 USD per USA. Interi sul 95%, ticket 1, 15 pb per lato, altri 10 pb sugli stop, TR nominale con dividendi separati, ante imposte. Caso costi a 30 pb, ritardo di una seduta, severo con ritardo, 30 pb, ulteriori 50 sugli stop e limite storico dell'1% agli acquisti. La colonna costi comprende ticket e commissione proporzionale, lo slittamento è nei prezzi.

- 10.000 ricampionamenti circolari di sei mesi sincronizzati fra aree e panieri, massimo standardizzato per famiglia. Tutti i 72 intervalli stimabili sui 90 [principali](intervalli.csv) comprendono zero, 18 degeneri omessi. Uno su 24 [aggiuntivi](intervalliB.csv) lo esclude, per XB sui panieri USA. L'analisi non corregge la ricerca storica precedente. Le omissioni non ristimano i modelli, sottraggono durata e rendimento dei mesi rimossi. I tre mesi migliori sono quelli con la maggior mediana dello scarto logaritmico mensile per singolo confronto. Mesi e titoli sovrapposti impediscono di contare le metà come repliche indipendenti.
- [Contabilità](statistica.txt) · [Tagli temporali](prefissi.txt) · [Verifiche sulle scelte](verifica.txt) · [Ricalcolo tecnico separato](revisione.txt) · [Esecuzione](esecuzione.txt). 5.208 simulazioni W24 più 3.348 W24B, incluse 1.488 traiettorie di controllo ripetute con saldi e ordini identici. Errore massimo sul patrimonio inferiore a 4,4 × 10⁻¹¹. Il ricalcolo separato conferma i pesi di P entro 1,4 × 10⁻¹⁵. La replica da una radice vuota con i 15 ZIP di ingresso ha riprodotto i 30 risultati e i 285 file privati byte per byte.
- **Replica.** Dalla radice del pacchetto privato eseguire `sha256sum -c W24/esiti.sha256` e `sha256sum -c W24/privati.sha256`. Per ricalcolare i riepiloghi eseguire in ordine `python W24/statistica.py`, `python W24/valuta.py`, `python W24/verifica.py`. Per il PDF usare `python W24/rapporto.py` con ReportLab e Inter. Per rigenerare tutto usare una radice nuova con solo W24 senza la sottocartella privato e i 15 ZIP privati elencati in [input.sha256](input.sha256) in una cartella separata. Eseguire `bash W24/replica.sh /cartella/archivi`. Linux, Bash, unzip, g++ con C++17, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0. Il codice impiega il ramo senza innesti di W16, W19 e W21. [Controllo W23 congelato](controllo23.csv). Le matrici di stima, gli obiettivi individuali, le curve e gli ordini sono nell'archivio privato. Il repository contiene il codice, le impronte e i riepiloghi.
- Per riprendere, verificare la generazione delle priorità M5 e delle previsioni M6 per gruppo e le condizioni reali di esecuzione. Valutare XB solo come estensione separata con segnali registrati prima dell'apertura su date nuove. Nessuna modifica alla prova W21-N o alla strategia di riferimento.
