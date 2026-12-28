# W25 e W25B · Perché D e XB dipendono dal 2026

28 dicembre 2026 · Chat ETF «Ok procedi con W25 per capire perché D e XB dipendono così tanto dal 2026. Verifica la selezione degli ETF e la liquidità reale su TR. Rigorosamente in walk forward annidato su TR, USA, EU e sui 90 panieri. Aggiorna Smart Wiki.»

[Piano prima di W25](https://github.com/AM1975MA/Test/blob/b57063f2556a38376e0a9b22631c7970acf0346e/research/perseo_20261124/et/w25/PIANO.md) · [Sensibilità W25B dopo la prima attribuzione](https://github.com/AM1975MA/Test/blob/2cbd9e6333fc0adefa4787b56352b6717d6ceafd/research/perseo_20261124/et/w25/SENSIBILITA.md) · [Origine W24 e W24B](https://github.com/AM1975MA/Test/blob/e4ab02a0390ef7dc05dd8f6023a38f902e95a878/research/perseo_20261124/et/w24/README.md)

**Decisione.** Restano invariati Ridge 0,1 + UNICA e il protocollo W21-N. Sui 30 panieri TR il vantaggio dipende da pochi mesi e da proposte specifiche dei percorsi storici. Ricostruire la disponibilità e l'orario degli input di quelle proposte ha priorità su una nuova ottimizzazione. La verifica della liquidità effettiva del conto TR rimane aperta.

## 1. Quanto pesa il 2026?

Ogni cella indica lo scarto mediano appaiato di D / XB contro R in punti percentuali. CAGR per intervalli di più anni, cumulato per gennaio–ottobre 2026. Ogni differenza è calcolata prima sullo stesso paniere. Le 30 metà per area derivano da 15 partizioni per famiglia e condividono periodi ed esposizioni. I tre cataloghi interi sono separati.

| Area | CAGR 2024–25 | Gen–ott 2026 | CAGR 34 mesi | CAGR con ritardo di 1 seduta | CAGR catalogo intero, base |
|---|---:|---:|---:|---:|---:|
| TR | +1,40 / +0,65 | +30,91 / +20,71 | +11,02 / +10,73 | +5,23 / +0,89 | +26,19 / +20,90 |
| USA | +8,66 / +7,21 | +16,70 / +16,84 | +12,06 / +10,70 | +10,56 / +9,98 | +36,99 / +32,75 |
| EU | −6,00 / −5,28 | +1,42 / −1,18 | −3,11 / −4,97 | −3,82 / −4,79 | +5,36 / +3,52 |

Su TR, 24/30 panieri battono R per ciascun modello. Nel 2024 gli scarti annui sono −7,72 / −9,44 e nel 2025 +8,81 / +9,62. Confrontando i primi dieci mesi di ciascun anno si passa da −23,14 / −24,13 nel 2024 a +8,24 / +8,59 nel 2025. Col ritardo e fermandosi al 2025 si scende a −3,08 / −2,83 di CAGR. Negli USA il maggior contributo relativo 2026 per D è XSD (+9,04 punti logaritmici). In EU gli scarti positivi di EXX1 e LOGS vengono in parte annullati da LBRE ed EXXY.

| TR, 30 panieri | CAGR mediano | Calo massimo mediano | Sharpe giornaliero annualizzato | Saldo mediano | CAGR su catalogo intero |
|---|---:|---:|---:|---:|---:|
| R | 17,25% | −22,84% | 0,85 | 15.699 € | 28,33% |
| D | 32,34% | −21,28% | 1,25 | 22.125 € | 54,52% |
| XB | 29,98% | −19,60% | 1,28 | 21.023 € | 49,22% |

[Confronti](riepiloghi/confronti.csv) · [Rendimenti cumulati, cali e rischio](riepiloghi/conti.csv) · [Saldi](riepiloghi/andamento.csv) · [Mesi](riepiloghi/mensili.csv) · [Omissioni](riepiloghi/omissioni.csv) · [Intervalli](riepiloghi/intervalli.csv)

Per sommare mesi e strumenti si usa la media sui panieri di 100 volte la differenza dei logaritmi di crescita. Ogni variazione giornaliera del conto, incluse commissioni e stop, è ripartita per titolo con lo stesso fattore che la converte in logaritmo. Sono inclusi i contributi nulli. Il massimo errore giornaliero di riconciliazione monetaria è inferiore a 1,2 × 10⁻¹¹. Questi punti logaritmici non si sommano ai punti di CAGR delle tabelle.

- Il 2026 genera 22,16 dei 26,43 punti logaritmici complessivi di D (83,8%) e 17,34 di 21,83 per XB (79,4%). Per D la differenza fra guadagni positivi per strumento vale +16,35 e quella fra perdite +5,81. Per XB le due quote sono +7,37 e +9,96. La differenza sui costi è già inclusa.
- Aprile e maggio sommano +21,70 / +15,54. Il resto del 2026 somma +0,46 / +1,80. Omettendo quei due mesi e ricomponendo i rendimenti sui 32 residui, lo scarto di CAGR scende a +1,18 / +1,76. Con una seduta di ritardo scende a −6,50 / −6,26. Togliendo i tre mesi più favorevoli del solo 2026 (febbraio, aprile e maggio) lo scarto cumulato degli altri sette diventa −8,35 / −3,82. Omissioni a posteriori senza ristima.
- 10.000 ricampionamenti circolari a blocchi di sei mesi, con gli stessi mesi per ogni conto, senza ristima. Intervalli approssimati simultanei al 95% con massimo scarto assoluto standardizzato su 24 confronti (tre aree, cataloghi o metà, due candidati, due tempi). TR base da −23,31 a +45,36 per D e da −20,21 a +41,67 per XB. Tutti gli intervalli sui panieri includono zero. Solo D ritardato sull'intero USA lo esclude. Il controllo riguarda W25 e lascia fuori le scelte fatte in precedenti ricerche.

## 2. Quale parte della selezione ha funzionato?

D indica D_I di W24. Il voto è ripartito in parti uguali per coppia distinta prima dei filtri. Se più percorsi propongono la stessa coppia si dividono quel voto. I pesi effettivi dei 13 percorsi determinano i primi due nomi. XB usa gli stessi ETF attivi di D su tutte le sedute, budget standard del 50% per posto attivo ripartito in proporzione ai voti, limite di rischio e banda di 5 punti per i ribilanciamenti. R usa Ridge 0,1 con UNICA e stop fisso. Il controllo N di W25 limita la votazione ai nove percorsi Ridge mantenendo i segnali comuni.

- **Maggio.** IQQK, FLXK e DBX8 valgono +5,67, +3,15 e +2,42 punti logaritmici per D. Alla seconda seduta 28 posizioni coreane in 26 panieri ricevono peso solo dai percorsi storici. R e N ne selezionano zero. Rendimento medio successivo delle 28 posizioni +28,32%.
- **Agosto.** 26 scelte aurifere in 26 panieri, tutte sostenute solo dai quattro percorsi storici considerati insieme. R e N ne selezionano zero. Rendimento medio successivo +24,64%. I produttori d'oro avevano già contribuito +10,17 / +11,28 nel 2025. In febbraio 2026 il voto era distribuito fra entrambe le famiglie.
- **Aprile.** I contributi maggiori di D sono VVSM, HYCN e HDR0 (+7,94 insieme). Il vantaggio di aprile proviene da esposizioni che in altri mesi perdono terreno. Per questo la scomposizione per temi e quella per mesi sono due letture distinte.
- **Intero 2026.** Auriferi +11,85 / +10,48, Corea +10,16 / +8,14, resto +0,15 / −1,28. Con ritardo il resto vale −1,20 / −2,80. Sottraendo contabilmente i tre singoli strumenti migliori per ogni candidato restano +10,19 / +6,01. Le classificazioni sono quelle archiviate in W17, senza analisi dei singoli componenti degli ETF.

[Temi](riepiloghi/temi.csv) · [Temi per mese](riepiloghi/temi_mese.csv) · [Guadagni, perdite e costi](riepiloghi/fonti.csv) · [Esclusioni contabili](riepiloghi/esclusioni_contabili.csv) · [Scelte per tema](riepiloghi/frequenza.csv) · [Origine dei voti](riepiloghi/proposte.csv)

**Previsione.** Il controllo misura le scelte attive alla seconda seduta, fino alla seconda del mese seguente o al saldo finale. Un ritardo sposta le due aperture di una seduta salvo troncamento finale. Per ogni gruppo si richiedono chiusura precedente valida, almeno 100 rendimenti validi nei 126 precedenti e due aperture disponibili per misurare l'esito. Il percentile viene calcolato a posteriori fra i valutabili. Nel 2026 su TR, 282/300 confronti completi, 157 vittorie, 27 pareggi. A pesi uguali senza uscite, differenza media +2,326 punti mensili mentre il percentile medio varia di −0,106 su 100. Limitando i rendimenti al 90° percentile del gruppo resta +0,802. Nel 2024 −3,96 e nel 2025 +2,00 prima del limite. I 282 casi condividono dieci mesi.

**Gestione.** Al 50% per posto attivo, cambiare i nomi di R con quelli di D con le protezioni di R vale −10,15 di CAGR fino al 2025 e +11,06 cumulato nel 2026. Con protezioni D i due effetti sono −14,79 e +20,20. I nomi comprendono lo stato di attivazione. Nel 2026 D supera N di 25,11 punti in mediana (30/30), con pesi uniformi e gestione R lo scarto fra i due è +13,04. A parità degli altri componenti lo stop dinamico di D contro il fisso vale +10,20, la banda di XB contro XD101_I vale −0,02. Le sostituzioni interagiscono.

[Qualità](riepiloghi/qualita.csv) · [Copertura](riepiloghi/copertura.csv) · [Coppie complete](riepiloghi/coppie.csv) · [Prezzi alternativi](riepiloghi/alternative_prezzi.csv) · [Rotazioni](riepiloghi/rotazioni.csv) · [Confronti incrociati](riepiloghi/incrocio.csv)

## 3. W25B · Cosa scelgono i modelli se mancano quei temi?

Esclusioni definite dopo l'attribuzione. K elimina IQQK, FLXK, DBX8 e LKOR. O elimina G2XJ, IS0E, ETLX, CD91, G2X, ZSG0 e UBUD. Restano oro fisico e indici internazionali che escludono la Corea. Si rigenerano i piani TR e il riferimento R sullo stesso universo ridotto, le stime congiunte dei tre mercati, le scelte, la scala di rischio e i conti in tutte le aree. Restano fissi i segnali esterni a monte. I nomi rimossi sono esclusi da scelte e ordini per l'intera storia. Non è un filtro da adottare.

| Esclusi su TR | CAGR 34 mesi D / XB | Con ritardo | Gen–ott 2026 | Vittorie 34 mesi |
|---|---:|---:|---:|---:|
| Nessuno | +11,02 / +10,73 | +5,23 / +0,89 | +30,91 / +20,71 | 24 / 24 |
| Corea | +9,43 / +8,05 | −0,79 / −2,46 | +24,96 / +18,83 | 22 / 20 |
| Auriferi | +3,80 / +0,72 | −1,85 / −5,92 | +9,79 / +6,45 | 19 / 17 |
| Entrambi | −0,31 / −2,13 | −6,15 / −8,21 | +6,38 / +1,45 | 15 / 13 |

Sul catalogo completo TR, senza entrambi i gruppi, D conserva +9,09 e XB scende a −0,63 di CAGR contro R. È un limite importante alla generalizzazione della diagnosi sulle 30 metà. [Tutti i ricalcoli](riepiloghi/ricalcoli.csv)

## 4. Liquidità e verifica dei prezzi TR

Sui tre modelli in base risultano 23.846 ordini nei 31 conti TR per modello. Tutti i 290 ISIN sono collegati a una pagina del catalogo storico e nessun ordine è anteriore alla quotazione registrata. Il [catalogo italiano di Trade Republic](https://assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf#page=317) da 374 pagine restituisce 289 corrispondenze esatte. SC0R (IE00B5MJYC95), negoziato l'ultima volta il 4 agosto nella simulazione, è presente in una versione precedente. [Avviso di cancellazione da Xetra del 18 dicembre](https://www.cashmarket.deutsche-boerse.com/cash-en/Stay-Informed/newsroom/Xetra-Frankfurt-Newsboard/XETR-Deletion-of-Instruments-from-XETRA-18.12.2026-5843650). Gli elenchi non provano la disponibilità in app alla data di ogni decisione.

- **Quotazioni.** 529 rilevazioni pubbliche uniche di Tradegate BSX con data, ora, ISIN, prezzi e quantità su entrambi i lati, dal 19 settembre 2025 al 28 dicembre 2026. Non sono un campione casuale. Ultima rilevazione di dicembre 2026 fra le 09:00 incluse e le 17:30 escluse per ciascun ISIN, ora della sede. 189 ISIN coperti, tutti con almeno 9.500 € esposti su ciascun lato in quell'istante. Spread intero sul prezzo medio 21,39 pb in mediana, 89,33 al 90° percentile. Per 79 su 189 il semispread supera 15 pb, a cui si possono aggiungere altri costi. Per le 11 linee dei temi decisivi solo quattro hanno una rilevazione in questa fascia. Esempi [FLXK](https://www.tradegatebsx.com/orderbuch.php?isin=IE00BHZRR030) e [G2X](https://www.tradegatebsx.com/orderbuch.php?isin=IE00BQQP9F84).
- **Orario.** Un solo abbinamento per ISIN e data con gli ordini di base, relativo a due conti. [DE000A0H08L5](https://www.tradegatebsx.com/orderbuch.php?isin=DE000A0H08L5&lang=en) il 29 giugno 2026 alle 12:09:47 esponeva in vendita 1.000 quote a 32,13 € contro 273 e 226 quote simulate all'apertura nel paniere 05B. Nessuna corrispondenza anche per istante. [La modalità di esecuzione TR](https://support.traderepublic.com/it-it/925) incide sulla sede. Mancano book contemporanei e contabili TR con sede e orario. Le quotazioni osservate non entrano nei segnali né nella simulazione.
- **Quantità.** Sul TR intero D supera i volumi giornalieri positivi del riferimento Xetra 4 volte su 231 (2 acquisti, 2 vendite), XB 3 su 255 (2 acquisti, 1 vendita). Un'ulteriore vendita ciascuno, V0IH il 3 settembre 2024, ha volume nullo. [WDEE](https://www.tradegatebsx.com/orderbuch.php?isin=IE000AIFGRB9) il 2 settembre 2026, vendite di 2.055 e 1.684 quote contro 168 della giornata. Il 28 dicembre alle 09:45:48 Tradegate espone 3.900 quote a 8,017 € in acquisto. [CIB0](https://www.tradegatebsx.com/orderbuch.php?isin=IE0005TF96I9) il 2 luglio 2026, acquisti di 835 e 587 contro 360 della giornata. Nessuna delle due istantanee successive convalida i prezzi o le quantità storiche.
- **Temi decisivi.** Comprendendo intero e panieri nel 2026, 489 ordini di D e 511 di XB su Corea e società aurifere. Nessuna barra invalida o quantità superiore al volume giornaliero. Massimo 3,31% e 2,78% del volume di giornata. Il limite preventivo dell'1% sarebbe superato da 20 e 11 singoli ordini. I conteggi comprendono la ripetizione degli stessi strumenti in più conti alternativi.
- **Prezzi.** Su 14 linee (gli 11 ETF più VVSM, HYCN e HDR0), confrontando rendimenti apertura–apertura nominali con distribuzioni e rettificati sulle coppie di sedute valide, tutti i 28 scarti oltre 10 pb coincidono con una distribuzione nella seduta o in quella precedente. Controllo interno su serie correlate. Il confronto delle coppie TR nel 2026 restituisce +2,326 punti anche con aperture nominali e dividendi separati. La data di effettivo accredito sul conto rimane da verificare.
- **Stress.** Quantità intere calcolate all'ultima chiusura valida, acquisti riducibili per cassa. Limite per strumento all'1% della mediana mobile dei volumi delle 20 sedute precedenti, cumulando acquisti, vendite e stop nella giornata. Le uscite parziali per stop restano in attesa di capacità alla riapertura. Il volume realizzato nella giornata è solo un controllo successivo. Sui 30 panieri TR i CAGR mediani di R, D, XB scendono rispettivamente a 13,19%, 27,11% e 25,79%. Si registrano 453, 234 e 224 stop con rinvio totale o parziale, con 20, 7 e 6 posizioni in attesa alla fine. L'effetto relativo può migliorare se R è più penalizzato. L'1% rimane una prova di stress. Il saldo finale valuta le posizioni aperte, senza liquidazione forzata.

[Volumi per lato](riepiloghi/volumi.csv) · [Volumi per tema](riepiloghi/liquidita_temi.csv) · [Quantità esposte](riepiloghi/taglie.csv) · [Confronti indicativi sui singoli lati](riepiloghi/book.csv)

## 5. Metodo, limiti e replica

Gennaio 2024–ottobre 2026, saldo all'apertura del 2 novembre prima degli ordini. 10.000 EUR per TR ed EU e 10.000 USD per USA. Interi sul 95%, ticket 1 in valuta locale, 15 punti base per lato e 10 aggiuntivi sugli stop, al lordo delle imposte. Conto TR nominale con dividendi separati. Base con dimensionamento teorico all'apertura, controllo con quote predisposte alla chiusura precedente. I CAGR mediani TR del secondo caso sono 17,47% per R, 31,85% per D e 29,86% per XB. Scenario severo con una seduta di ritardo, 30 pb per lato, ulteriori 50 sugli stop e limite storico dell'1% agli acquisti.

1. Walk-forward annidato nei passaggi ricalcolati. 1.848 strumenti TR, 76 USA e 159 EU. Ogni mese esterno usa la storia disponibile. I conti interni iniziano ad aprile 2022 e si arrestano alla prima apertura del mese precedente, escludendo gli ordini di quel giorno. Sui 3.162 tagli esterni il distacco minimo è 18 sedute. Per XB il limite è il minimo fra uno e il rapporto delle volatilità di R e della versione standard sui dodici mesi interni. I modelli e la banda sono fissati da W24.
2. Ridge a 21 sedute con almeno cinque ulteriori di attesa. Proposte ricalcolate nei 93 universi, stime mensili ET12 sui soli titoli dei tre mercati del gruppo, 31 × 59 mesi, zero ripieghi. S11 trimestrale verificato oscurando gli esiti non ancora conclusi su 372 gruppi-trimestre. Ricostruiti 194 piani storici, verificate le date di 92.434 righe e ricostruiti 82.491 ranghi dai punteggi. Per le altre 9.943 righe restano ordine e date d'archivio. Tutti i 1.860 confronti comuni con W24B coincidono per saldi e ordini. [Controlli](riepiloghi/verifica.csv)
3. I modelli di origine M5, M6 e U40, le priorità U109/F7, parte dei segnali comuni, orari di disponibilità e composizione storica dei cataloghi restano condizionamenti. Le date non bastano a certificare la disponibilità infragiornaliera. Nessuna evidenza di esiti futuri nei passaggi ricalcolati. Mancano una ricostruzione integralmente indipendente a monte e un periodo nuovo. Le esclusioni W25B sono esplorative.
4. Per ripetere i calcoli estrarre l'archivio privato Perseo_W25.zip in una directory vuota. Spostare fuori da W25 le cartelle dei risultati già calcolati se si desidera una rigenerazione pulita, conservando in W25/privato i soli rilevazioni.csv e riscontri_pdf.csv. Eseguire dalla directory superiore a W25 il comando `bash W25/replica.sh /percorso/archivi` con i 16 ZIP elencati in [input.sha256](input.sha256). Servono Linux, Bash, unzip, g++, Python con NumPy, pandas, SciPy e le dipendenze dei programmi W21 e W24. Il comando verifica gli hash dei 24 riepiloghi. Per controllare solo i risultati privati già estratti, eseguire `python W25/verifica.py`. Il rapporto si genera con `python W25/rapporto.py`, ReportLab e Inter.
5. Le sigle RP, DP, RG e DG combinano i nomi di R o D con gestione di R (P) o D (G) al 50% per posto attivo. S è la versione standard, X è XD101_I, DF usa lo stop fisso, NP il voto Ridge con pesi uniformi e gestione R. I file privati conservano ordini, conti, scelte, attribuzioni, calendario, riscontri e URL delle rilevazioni. Nel repository sono pubblicati solo codice, protocollo, impronte e risultati aggregati.

