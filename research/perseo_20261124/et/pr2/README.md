# PR2 · Come migliorare i 47 mesi preservando i 13 rialzi

2 gennaio 2027 · Perseo ETF · Ricerca storica dopo PR1

**La regola R migliora entrambi i rendimenti composti su TR con uno e due giorni di ritardo. Non preserva tutti i singoli rialzi.** La tenuta del vantaggio è insufficiente quando si cambia il paniere o si restringe la liquidità. Conservare F13 Z come riferimento. R resta un risultato di ricerca.

## Risultati sui due ritardi di base

TR, 10.000 € simulati dal 2 gennaio 2020 all’apertura del 2 novembre 2026. Netto delle frizioni ipotizzate e prima delle imposte. Saldo a prezzi simulati, comprensivo delle quote ancora detenute. «Sotto Z» conta i mesi eccezionali con un rendimento inferiore, anche di poco.

| Piano | 47 mesi | 13 rialzi | Sotto Z | 22 mesi | Saldo | Calo massimo |
|---|---:|---:|---:|---:|---:|---:|
| Z · 1 seduta | +13,17% | +803,19% | — | −5,25% | 96.850 € | −23,80% |
| I150 | +28,79% | +788,37% | 4 | −4,65% | 109.090 € | −23,23% |
| G6B | +30,66% | +818,22% | 3 | −4,54% | 114.529 € | −23,19% |
| **R** | **+18,49%** | **+807,43%** | 6 | −5,78% | 101.309 € | −23,65% |
| L | +22,53% | +811,19% | 3 | −5,98% | 104.968 € | −23,54% |
| Z · 2 sedute | +10,55% | +595,15% | — | +0,04% | 76.884 € | −26,57% |
| I150 | +28,39% | +560,29% | 7 | +0,48% | 85.181 € | −26,60% |
| G6B | +31,91% | +591,53% | 6 | +1,09% | 92.211 € | −26,70% |
| **R** | **+13,56%** | **+595,87%** | 7 | −2,14% | 77.332 € | −26,52% |
| L | +23,81% | +584,27% | 7 | −1,88% | 83.127 € | −26,62% |

I 13 rialzi sono i mesi in cui H su TR a una seduta rende almeno il 10%. I 22 ordinari vanno da gennaio 2022 a novembre 2023 escluso luglio 2022. I 47 sono il complemento disgiunto. Sono finestre non consecutive definite a posteriori, mai usate come segnali. Il prodotto dei tre fattori di crescita restituisce il saldo su 82 mesi. I confronti sono sui valori non arrotondati.

## Che cosa cambia nelle due prove

Z propone una ripartizione tra gli ETF attivi e l’indice. I150 aumenta la quota indice della metà nei limiti del budget. G6B la azzera se Z prevede il 25% e negli altri casi segue I150. I nomi e le proporzioni interne degli attivi restano quelli di Z. Protezioni, quantità intere, cassa, disponibilità e ordini successivi seguono il motore originale.

Al cambio dei nomi attivi o del livello indice, poi ogni cinque sedute, si confrontano gli ETF con l’indice sui precedenti 5 e 21 intervalli di apertura conclusi entro la vigilia. Un leader supera l’indice in entrambe le finestre. Per dati incompleti resta Z.

- **R, prova principale.** Quando Z assegna il 25% all’indice, R lo riporta agli attivi se c’è un leader. Al 50% o al 75% aumenta la parte indice come G6B solo se tutti gli attivi sono sotto l’indice su entrambi gli orizzonti.
- **L, confronto.** Stessa regola al 25%. Sugli altri due livelli aumenta la quota indice quando manca un leader, anche in presenza di segnali discordanti.
- **P21, controllo.** Usa la logica di R con dati di rendimento più vecchi di 21 sedute, mantenendo i nomi correnti. Nel caso TR a una seduta i 47 rendono +13,02%. Il controllo non è un candidato.

Entrambe le regole sono state fissate prima del calcolo. Senza stime o tarature, il confronto isola due modi di utilizzare informazioni passate. I prefissi delle decisioni coincidono a sette tagli per mercato, tenendo fermi i piani originali. Questo non prova che i dati originari di H fossero disponibili allora.

## Dove si perdono i rialzi

In TR G6B migliora molto i 47 anche togliendo i tre mesi più favorevoli al differenziale. Restano +9,31 punti a una seduta e +11,96 a due. Sui 13 mesi, però, in novembre 2024 perde 1,54 e 2,16 punti rispetto a Z. R riduce lo scarto negativo massimo a 0,07 e 0,30 punti nei due casi base, pur registrando più mesi leggermente inferiori.

Con 656 confronti mensili appaiati si è ripartiti da posizioni, cassa, ordini e stato di Z prima della prima esecuzione di ogni mese TR. Si è cambiato soltanto il piano destinato alle aperture del mese. Ogni ramo si chiude all’apertura del mese successivo. I risultati locali non si concatenano.

- **11 dei 13 mesi.** R e Z danno le stesse istruzioni di allocazione. Restano sotto Z cinque rialzi su sei in c1 e sei su sette in c2 per effetto del percorso pregresso e delle interazioni. Importi precedenti, quote intere, ordini pendenti e stop possono produrre eseguiti diversi.
- **Settembre 2024.** A parità di stato iniziale R perde 0,057 punti in c1 e 0,284 in c2. **Novembre 2024** recupera rispettivamente 0,558 e 0,371 punti. Sono gli unici due mesi forti in cui cambiano i piani.
- **47 mesi.** Le istruzioni di R differiscono solo in undici. Nella verifica a una seduta e a stato iniziale comune, sette migliorano e quattro peggiorano. A due sedute migliorano otto e peggiorano tre.

## Sostituire o tenere

Sono state confrontate 575 decisioni mature con precedente piano attivo, 222 TR, 169 USA, 184 EU. Di queste, 98, 88 e 85 hanno un cambio dei titoli attivi. Esclusi dai confronti comuni otto casi non maturi e due senza precedente attivo. I rami alternativi durano cinque sedute, poi si riprende il piano Z. Restano attive le regole di rischio e le esecuzioni parziali. Mantenere il piano precedente può comunque generare ordini. I punti base sono differenze logaritmiche medie di patrimonio dalla medesima posizione iniziale.

| 98 cambi TR · differenza | 5 sedute, c1 | 21 sedute, c1 | 5 sedute, c2 | 21 sedute, c2 |
|---|---:|---:|---:|---:|
| Z meno mantenimento | −2,36 | +30,56 | +34,78 | +64,20 |
| Solo pesi meno mantenimento | −12,61 | −13,59 | −8,70 | −0,02 |
| Z meno solo pesi | +10,25 | +44,15 | +43,47 | +64,22 |

A 21 sedute il cambio di Z rispetto al solo ribilanciamento dei titoli precedenti conserva +20,98 e +24,60 pb togliendo i tre maggiori benefici. Il ribilanciamento segue la massa corrente sui vecchi nomi, conserva i titoli condivisi e tratta separatamente i cambi di numerosità. Il dato USA è positivo ai due ritardi, quello EU cambia segno. Le finestre si sovrappongono e l’esposizione realizzata può divergere. Un rinvio generalizzato delle sostituzioni non è sostenuto da questi risultati.

## Quanto regge il risultato

- **Casi base.** Su TR R aumenta il patrimonio finale del 4,60% con una seduta e dello 0,58% con due. A una seduta gli eseguiti passano da 1.082 a 1.173 e il conteggio di stallo da 319 a 382 sedute nel 2022–24. Lo stallo conta ogni seduta dalla 63ª sotto il massimo. Anche il blocco dei 22 peggiora ai due ritardi.
- **Concentrazione.** Togliendo a entrambi i conti i tre mesi più favorevoli a R nel differenziale log dei 47, il vantaggio su Z scende da 5,32 a 1,09 punti in c1 e da 3,01 a −0,69 in c2. La differenza sui 47 resta positiva in 17 casi su 18 prima delle esclusioni, in due dopo.
- **Aree e scenari.** Sui 18 incroci area, ritardo e condizioni, R supera Z nei 47 senza peggiorare il composto dei 13 in 9 casi. L in uno e il controllo ritardato in quattro. Raggiungono entrambi gli obiettivi aggregati nei due casi base di TR e USA solo i risultati di R fra le due regole nuove. In EU il composto dei 13 di R perde 0,75 e 0,05 punti. Nessuna delle due regole supera il criterio sui singoli rialzi in alcuno dei 18 casi.
- **Liquidità.** Al limite di volume dell’1%, mantenendo gli oneri di base, il saldo TR di R scende a 60.143 € contro 60.372 € per Z a una seduta e 45.485 € contro 46.277 € a due. Il piano R termina sotto Z anche nei due stress. Manca una conferma di esecuzione reale per le quantità ipotizzate.
- **Diffusione.** Sulle 30 metà per area, R migliora i 47 e conserva il composto dei 13 a entrambi i ritardi base in 4 metà TR, 4 USA e nessuna EU. L in 2, 2 e 1. Tolti i tre contributi migliori dei 47 nessuna di queste conferme congiunte resta in piedi. Le 90 metà si sovrappongono.
- **Incertezza.** Le 36 bande simultanee al 95% includono zero. Nei 47, R meno Z in TR vale in media +9,77 pb log al mese in c1, intervallo da −5,09 a +24,63. In c2 sono +5,71, da −9,29 a +20,71. Ricampionamento appaiato di blocchi circolari di sei mesi, 4.999 repliche. Le bande riguardano questa famiglia su storico già esaminato.

## Decisione di ricerca

Conservare il segnale di forza relativa come ipotesi e Z come riferimento. Evitare ulteriori soglie tarate sui 47 o sui 13. Prima di studiare un altro segnale, isolare quanto costa riallineare effettivamente i pezzi dopo il ritorno al piano Z. Per ogni episodio servono valore iniziale, quote desiderate e ottenute, cassa, ordini pendenti, stop e distanza temporale dal riallineamento. Un confronto a parità di rischio effettivo resta aperto. La separazione di questi contributi richiede una prova dedicata.

Resta in vigore RD-01. G6B è una regola di ripartizione, distinta da F26 B. Non si apre un nuovo monitoraggio, non si cambia la strategia e non si effettuano operazioni reali.

## Fonti e replica

- [Protocollo prima degli esiti](https://github.com/AM1975MA/Test/blob/899dbeb25b66e92103280050f9f2ed509777ee88/research/perseo_20261124/et/pr2/PIANO.md) e [controllo aggiuntivo della dipendenza dal passato](https://github.com/AM1975MA/Test/blob/631b35c17b897f0f1eb92cacf29d540cbeba29d9/research/perseo_20261124/et/pr2/DIAGNOSI.md). [PR1](https://github.com/AM1975MA/Test/blob/18ab3bf161cd8dc53b847611667d438e1ed8f02e/research/perseo_20261124/et/priorita_20270102/README.md) e [G7](https://github.com/AM1975MA/Test/blob/18ab3bf161cd8dc53b847611667d438e1ed8f02e/research/perseo_20261124/et/etf_rd_gruppi/g7/README.md).
- [Riferimenti](out/riferimenti.csv), [prove](out/prove.csv), [frequenza dei segnali](out/segnali.csv), [copertura](out/copertura.csv), [decisioni](out/locali.csv), [ripartenze](out/ripartenze_TR.csv), [sintesi mensile](out/ereditato.csv), [metà](out/meta.csv), [due ritardi](out/due_ritardi.csv), [bande](out/bande.csv) e [rischio](out/tc.csv). I due file completi dei risultati mensili sono nel pacchetto privato. [Impronte](risultati.sha256).
- Scenari c1/c2 con una o due sedute dal piano, tetto del 10% del minore fra la mediana dei 20 volumi precedenti e il volume finale del giorno. Il secondo dato vale solo come vincolo a consuntivo. Unità fissa 1 più 15 punti base per eseguito e scarto 10 pb per urgenze e stop. v1/v2 con volume 1%. s1/s2 con volume 1%, 30 pb e 50 pb rispettivamente. 1 pb = 0,01%. Le misure monetarie delle tre aree rimangono in valuta locale. I pesi effettivi nei registri sono valori post-operazioni ai prezzi di apertura sul patrimonio di inizio seduta, distinti dai pesi obiettivo. L’ETF indice è attribuito per identificativo, anche se compare tra i titoli attivi.
- 108 percorsi sui cataloghi completi, verificati con C++ e Python e riscontro contabile. 3.240 sui sottocataloghi, con verifica contabile. Confronti originari di Z su ordini e patrimonio. Lo scenario v ha il verificatore F23 con volume ridotto e costi base esplicitamente selezionati. Il primo caricamento del verificatore originario assegnava i costi dello stress a v. Corretto prima dei risultati. Le due implementazioni leggono gli stessi ingressi.
- 30 risposte TradingCalc portfolio_tearsheet sui cinque piani a entrambi i ritardi base, tre aree. Rendimenti netti semplici giornalieri anonimi, 252 sedute, soglie zero. Formato tradingcalc-mcp-v1, versione di calcolo non indicata. Confronto di calo massimo, crescita e volatilità annualizzate, Sharpe annualizzato semplice. Scarto massimo assoluto 2,67 × 10⁻¹⁵. Nessun dato su prezzi, titoli o ordini trasmesso.
- [Replica](replica.sh) da una cartella nuova. Copiare pr2 e solo private/tc dal fascicolo privato, senza le altre cartelle di lavoro. Fornire la directory dei [nove archivi](ingressi.sha256) conservati nel progetto. Eseguire `bash pr2/replica.sh /percorso/archivi`. Le risposte esterne sono già archiviate. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, g++, bash, unzip, sha256sum. Per i risultati già calcolati eseguire `sha256sum -c pr2/risultati.sha256`. Dati di origine e disponibilità storica delle versioni restano limiti. Nessuna validazione prospettica.

**Verifica finale.** Una riproduzione da cartella nuova con gli stessi nove archivi restituisce 13 tabelle su 13 identiche byte per byte. Coincidono anche i 273 file del fascicolo privato, incluse le risposte esterne riutilizzate. La replica genera inoltre tre registri di esecuzione. Identità dei file e correttezza prospettica sono verifiche distinte.
