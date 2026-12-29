# Alfy · ALFY-01D | Qualità degli storici TR, USA ed EU

29 dicembre 2026 · [Piano depositato](https://github.com/AM1975MA/Test/blob/7f4e7605d9aefc3206be5c6f725b086493fe813e/research/perseo_20261124/et/alfy/d01/PIANO.md) · [Replica e campi](REPLICA.md) · [Controlli](results/gate01D.json)

**ALFY-02 sospeso per tutti e tre i panieri.** I 36 test tecnici passano. Le quattro verifiche sui dati restano aperte almeno in parte. Nessun addestramento, selezione di modelli o backtest di performance. Le nuove colonne servono alla ricostruzione storica. Tutti i 7.856.778 record dei due pannelli hanno `approved_for_model = false`.

Studio dal 2 gennaio 2020 al 2 novembre 2026, storico di avvio dal 2019. ADV21 ≥ 1 milione di EUR su Xetra per EU e per il sottoinsieme TR, ≥ 1 milione di USD negli USA. TR usa lo storico del sottostante anche per il periodo antecedente al 2022. La composizione storica del catalogo del broker non è certificata. I conteggi TR ed EU si sovrappongono.

| Controllo | TR ed EU | USA |
|---|---|---|
| Disponibilità alla decisione | Mancano ora di disponibilità e identificativo di revisione | 23 osservazioni su 50 differiscono tra le copie. Metadati incompleti |
| Cessazioni | 6 date su 77, zero prezzi terminali verificati sulla sede | 99 casi con data e prezzo su 899 segnalazioni. Altri 800 da qualificare |
| Distribuzioni | 21.697 righe TR e 22.974 EU con almeno un campo evento mancante | 83 divergenze su 83 riconciliate ex post. Resta da attestare quando gli importi erano conoscibili |
| Frazionamenti | Due eventi documentati assenti dal campo originale. Copertura parziale | Classificati tutti i 128 sospesi. Unità di prezzo da verificare su 79 dei 152 eventi documentati nell'audit esteso |

## 1. Versioni disponibili alla decisione

Il [registro del fornitore](https://www.dolthub.com/repositories/post-no-preference/stocks) restituisce aggiornamenti per 924 delle 1.718 sedute USA. In 911 casi il giorno riportato per il salvataggio è successivo alla seduta. L'orario del salvataggio non certifica la prima diffusione del dato. Per dieci simboli su cinque sedute ho confrontato la versione storica individuata dal codice di revisione e quella estratta oggi. Cambiano 2 aperture, 11 massimi, 14 minimi, 4 volumi e nessuna chiusura. I conteggi per campo si sovrappongono. Scarto massimo di volume pari all'1,668%. Sulle 40 finestre ADV21 ricostruibili, variando il solo ultimo giorno e tenendo fissi i precedenti venti, nessun cambio di soglia. Il campione mirato non misura la frequenza delle revisioni nell'intero pannello.

La selezione delle revisioni in [asof_d.py](asof_d.py) usa solo osservazioni note entro il momento della decisione e respinge i conflitti simultanei. I pannelli privi di questi campi e i filtri storici su ticker, appartenenza e leva restano retrospettivi. [Dettaglio](results/temporal.json).

## 2. Cessazioni, fusioni e ultime quotazioni

Negli USA il campo [B.6 N-CEN](https://www.sec.gov/files/ncen_readme.pdf) identifica un mese amministrativo. Delle 899 serie con segnalazione di cessazione, 793 hanno un collegamento univoco al simbolo e 792 almeno una barra candidata. Di queste, 462 non figuravano nel catalogo precedente. Le 466.270 barre sono in un archivio separato. Per 17 serie, tra cui IEI, SGOV e TLT, esiste un rendiconto sulla medesima serie relativo a un periodo concluso oltre un anno dopo il mese segnalato. Quattro serie hanno mesi contrastanti. Nessuna uscita automatica su queste segnalazioni.

Dalle [chiusure iShares](https://www.ishares.com/us/products/closed-funds/updates) risultano 85 prezzi e distinti rimborsi. Per 81 è possibile il confronto con l'archivio. In 72 casi la differenza assoluta è inferiore a 15 punti base, in 9 occorre verificare. Nei 99 casi con identità univoca, mese coerente, data documentata e prezzo, 64 hanno il prezzo dell'emittente e 35 una quotazione sulla data indicata, incluse quattro fusioni [Cabana](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2024-8). Conservati separatamente i rapporti di concambio. Per CYA il [prospetto](https://www.simplify.us/sites/default/files/etfs/prospectus/2024-02/Simplify-Prospectus-Combined-Funds-02-2024-CYA.pdf) e [l'archivio giornaliero](https://chartexchange.com/symbol/nyse-cya/historical/) consentono il riscontro del 7 marzo 2024, chiusura 0,5093 USD e volume 182.782. Una liquidazione successiva e una chiusura di borsa sono flussi diversi. Le date stimate o ricavate per differenza restano fuori dai 99 casi.

**Impatto sulla selezione.** Contando solo sedute antecedenti al mese segnalato, 70 delle 462 serie assenti superano almeno una volta ADV21 e 18 hanno contemporaneamente 253 sedute consecutive con scambi. Per 9 di queste 18 manca la coppia data e prezzo secondo il criterio rigoroso. Sono EV, RRH, RESI, KEUA, LQIG, WBIE, TPHE, FVL e MOHR. Queste verifiche precedono i filtri definitivi di identità, leva e cloni. I casi prioritari complessivi sono 36 dopo aver separato le segnalazioni contraddette dai rendiconti. [Esposizione](results/exposure.json) · [Fonti aggiuntive](priority.csv).

Su Xetra, 50 dei 77 ISIN censiti in ESMA hanno scambi nell'archivio disponibile del 2022. Sono state controllate tutte le 77 posizioni. Le pagine riferite ad altre sedi sono state scartate. Per cinque Amundi l'ultimo giorno documentato è il 30 novembre 2023 contro l'11 dicembre amministrativo. Per Rize IE00BLRPRQ96 è il 24 marzo contro l'11 aprile 2025. Nessun ultimo prezzo verificato sulla sede. In 17 casi la prima segnalazione reperita è successiva alla cessazione. Nessuno dei 77 compare nel campione TR, dato compatibile con selezione per sopravvivenza. [Fonti e date](exits.csv) · [Conteggi](results/exits.json).

## 3. Distribuzioni

Rilettura degli importi degli emittenti con una seconda estrazione dei documenti. Risolti i precedenti 52 casi iShares e 31 State Street. In 63 casi il dato alternativo era vicino al doppio. Ulteriore riscontro su 34 importi dalle pagine prodotto. Su 3.474 simboli ricercati si aggiungono 7.798 pagamenti e una nuova divergenza su ITB risolta con l'emittente. Il registro conserva 68.099 importi di ricerca. Per MTUM, 27 pagamenti antecedenti alla fine del campione sono oggi espressi in unità influenzate dal frazionamento del 5 novembre 2026. Tale evento successivo serve solo alla verifica della scala. [Importi](results/cash.json) · [Riferimenti](scale.csv).

Su TR ed EU le righe con uno dei campi distribuzione o frazionamento assente sono rispettivamente 21.697 e 22.974. Tra queste, 4.676 e 5.235 si riferiscono a classi potenzialmente distributive, 1.500 e 1.540 superano il filtro di liquidità e zero superano nello stesso giorno il controllo di prontezza. Le righe prive di informazioni non equivalgono a cedole perse. Una stessa divergenza oltre 75 punti base per IE00B5L01S80, 30 aprile 2025, ricade sotto soglia con ADV21 di circa 156.432 EUR. Nessuna cedola stimata.

## 4. Frazionamenti e unità

Dei 128 casi USA iniziali, 101 hanno data e rapporto corretti, 18 una data errata, 6 si riferiscono a ETN e 3 ad altri strumenti. Venti casi erano assenti dalla tabella dei prezzi e presenti nel registro eventi. Recuperati altri 51 casi, di cui 41 confermati. In tutto, su 523 segnalazioni, 152 eventi ETF sono documentati con 62 fonti, 330 hanno solo un riscontro di prezzo e i restanti 41 sono date errate o strumenti diversi. Su 79 dei 152 occorre ancora chiarire la scala dei prezzi, inclusi 75 con basi diverse e 4 senza esito risolutivo. Evitata la doppia rettifica. [Riepilogo](results/splits.json) · [Documenti](notices.csv).

Su TR ed EU emergono SPYI, 25 nuove quote per una dal 23 febbraio 2026, e 540J, 40 dal 28 settembre 2022. Tra i riscontri intraday del 2022, 152 coppie di dati hanno unità diverse e controvalore concordante entro lo 0,5%. Il controllo sui rapporti inversi di prezzo e volume preserva il controvalore e quindi ADV21. [Fonti degli emittenti](scale.csv).

## Conseguenze per la strategia

Escludendo in via diagnostica finestre di 253 sedute esposte a eventi o anomalie, TR ed EU perdono ciascuno 184 osservazioni strumento-seduta prima dei cloni. Restano mediane di 149 e 156 strumenti pronti. Negli USA la mediana dei soli liquidi scende da 855 a 844 con la finestra sui frazionamenti. I criteri delle due misure sono diversi. La stabilità delle mediane non risolve il rischio sui singoli strumenti.

Per riaprire ALFY-02 servono versioni datate con identità storica, ultima seduta e prezzo sulla sede o trattamento documentato della fusione, calendari degli eventi completi e coerenza delle unità. Occorre ripetere i controlli su tutti e tre i panieri. La soglia ADV21 resta invariata.
