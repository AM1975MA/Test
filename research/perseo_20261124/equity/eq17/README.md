# EQ17 · Prezzi, volumi e selezione F7

**Il 5 dicembre 2023 le chiusure TR utilizzabili salgono da 13 nella base storica a 1.287.** Il modello torna a calcolare 96 configurazioni su 96. La correzione cambia le decisioni, ma il vantaggio sul catalogo completo non si ripete nella maggioranza dei 90 panieri. Conservare UNICA e F7 storico come riferimenti. Nessun aggiornamento operativo.

23 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/265358f98f8447034a9c4c6c0e9974eaf7f092db/research/perseo_20261124/equity/eq17/PIANO.md) · Ricerca storica fino all’apertura del 2 novembre 2026. Chat ETF «Trova i dati mancanti ed errati dei vari tickers».

## 1. Quali prezzi si possono recuperare?

Il controllo copre 1.952 simboli distinti e 2.083 serie di mercato, di cui 1.848 TR, 159 EU e 76 USA. Tra le serie TR ed EU ci sono sovrapposizioni. Contando una sola volta ogni ISIN e data, rispetto alla base Q ho recuperato **7.012 chiusure mancanti**, sostituito **1.890 righe errate** e rimosso **99 righe** attribuite allo strumento sbagliato senza un corrispondente scambio verificabile. Le 9.001 variazioni riguardano 1.761 strumenti. Su USA nessuna modifica.

| Seduta TR | Chiusure in Q | Aggiunte | Finali | Vuoti interni residui |
|---|---:|---:|---:|---:|
| 4 dicembre 2023 | 45 | 1.273 | 1.318 | 225 |
| 5 dicembre 2023 | 37 | 1.250 | 1.287 | 256 |
| 6 dicembre 2023 | 47 | 1.279 | 1.326 | 219 |
| 24 ottobre 2025 | 49 | 1.625 | 1.674 | 171 |
| 6 marzo 2026 | 564 | 1.220 | 1.784 | 62 |

**Perché 13 e 37?** Il modello F29 leggeva 13 chiusure il 5 dicembre. La base Q, che comprende le correzioni D2 già documentate, ne aveva 37. Le correzioni erano entrate nei segnali ma non tutte nel conto nominale. Ho riallineato anche le 91 righe TR di D2 sul conto. In 88 casi confrontabili FT conferma apertura, chiusura e volume entro la precisione pubblicata. Sono compresi i quattro ordini IUSV, DAVV, SEC0 e BLCH del 4 dicembre. Queste 91 righe sono escluse dal totale delle nuove variazioni.

- **V50A, UET0 ed ETLS.** Prezzi fermi dal 4 gennaio 2021 all’11 luglio 2022 per 389 sedute. Sostituite 389, 389 e 234 barre con scambi. Mantenuto il volume originario se presente. Per V50A un volume differisce. Prezzi verificati con serie precedente e successiva sulla medesima scala.
- **EUIN e UINF.** Dal 13 novembre 2024 al termine del test le serie risultavano invertite. Delle 929 barre con volume positivo, 925 trovano corrispondenza di tutti i prezzi sotto il codice opposto. Per le altre quattro ho usato i prezzi FT. Per CEBW e CEBX il controllo dal 1° marzo al 14 giugno 2024 trova 52 barre con scambi, tutte incrociate. Attribuzione storica ricostruita, da riesaminare sui bollettini ufficiali. Per le sedute prive di riscontro positivo la copia di ricerca sospende la quotazione.
- **6AQQ.** Le 1.966 aperture e chiusure confrontate concordano sulla scala 1 a 60 del frazionamento del 23 novembre 2026, successivo al test. Mantenuta la scala nominale dell’epoca. OD7F e OD7L sono nel file ETC_separati.csv con le sole righe positive dalla data di quotazione del catalogo. Non entrano nei modelli per mancanza di verifica delle rettifiche.
- **Limiti.** Nei cinque giorni TR restano 933 vuoti tra prima e ultima chiusura, di cui 696 con volume assente o nullo, 164 senza seconda fonte utilizzabile, 18 senza barra e 55 scartati dai controlli. Altri 27 vuoti sulle quattro sedute presenti nel calendario EU. Sul periodo completo restano 1.411 divergenze di prezzo distinte nei confronti eseguiti, soprattutto su MD4X ed EMNE e il 21 agosto 2020. Serve un terzo riscontro. Le righe controverse non sostituite possono ancora influenzare i risultati. Un vuoto non prova un errore, soprattutto con titoli poco liquidi.

## 2. Quanto cambia F7?

Ho replicato 33.304 previsioni di coppia della base F29 con errore massimo inferiore a 0,000000000001 e i 76 cambi di selezione sui 91 percorsi TR, revisioni incluse. Al 2 dicembre 2024, prima del raggruppamento per famiglia, i candidati TR passano da 6 a 29 con Q e a 950 con i nuovi dati. In EU da 9 a 15 e a 122. La soglia è 10. **Le rettifiche D2 da sole bastano** a passare da 72 a 96 configurazioni a settembre 2025. Nella ristima finale i piani TR con tutte le configurazioni passano da 45 a 63 tra quelli con coppie M6.

| Piano | Alternativa ristimata | Frequenza e intervallo 95% | Vantaggio corretto in punti log | Decisione |
|---|---|---|---:|---|
| 3 settembre 2025 | AAKG | 49,76% [38,05%, 60,75%] | −0,249 | Conserva G2X |
| 2 luglio 2026 | ZPRV | 42,90% [32,38%, 53,06%] | +0,761 | Conserva VVSM |

La soglia è strettamente superiore al 50% con vantaggio positivo. Nei 5.000 ricampionamenti dei mesi di proposta, mantenendo insieme i mercati e solo esiti già maturi, entrambi i criteri passano nel 26,98% e nell’8,90% dei casi. Togliendo un mese per volta le due decisioni restano ferme. Gli intervalli sono descrittivi e condizionati alla previsione corrente. La vecchia alternativa W1TB a settembre e CIB0 a luglio serve per confrontare le decisioni di EQ16.

### Confronto sul conto prudente TR

| Selezione a parità di gestione C | CAGR catalogo | CAGR mediano 90 | Calo massimo catalogo | CAGR con ripartenza 2024 |
|---|---:|---:|---:|---:|
| C, selezione archiviata | 22,93% | 15,82% | 17,45% | 47,24% |
| H, selezione storica | 25,83% | 16,76% | 17,45% | 56,03% |
| G, F7 ristimato sui dati corretti | 24,60% | 15,78% | 17,45% | 52,23% |

Prima delle rettifiche del conto, C dava 22,05% e H 24,84%. Con lo stesso motore e i nuovi prezzi, G rispetto a C migliora 17 panieri, ne peggiora 24 e ne lascia 49 invariati. Rispetto a H ne migliora 4, peggiora 34 e pareggia 52. Sotto stress con ritardo di una seduta G scende al 18,17% e migliora 18 panieri contro C, ne peggiora 23 e pareggia 49. Il vantaggio rispetto a C sul catalogo non basta per adottare G.

**Controllo di liquidità.** Nel catalogo G non restano eseguiti a volume zero, ma due acquisti superano il volume di giornata confermato da FT. Il 17 febbraio 2020 XPQP conta 498 quote simulate su 304 e il 2 settembre 2020 XUEN ne conta 7 su 5. Nei 90 panieri G si contano 102 operazioni a volume zero su 60 percorsi. Richiedendo una barra valida e limitando ex post gli acquisti all’intero volume giornaliero il catalogo dà 24,63% e la mediana 15,92%. Nei panieri restano 57 vendite superiori al volume. Il volume finale della giornata è ignoto all’apertura. Questa sensibilità non dimostra l’eseguibilità su Trade Republic.

### Vendere e ricomprare sono due decisioni distinte

| Intervallo | Mantieni il titolare | Lascia la quota in cassa | Compra il sostituto ammesso |
|---|---:|---:|---:|
| 3 settembre – 2 ottobre 2025 | +17,32% | +5,58% | +5,90% con W1TB |
| 2 luglio – 4 agosto 2026 | −6,09% | +0,04% | +0,11% con CIB0 |

Simulazioni continue dal 2020, variando solo le due scelte già studiate, con capitale iniziale dei singoli intervalli diverso a luglio. La cassa non riassegna il peso all’altro ETF. A settembre conta mantenere le miniere aurifere. A luglio il guadagno relativo deriva soprattutto dalla vendita dei semiconduttori. Con 22 quote di robotica il controvalore è 348,17 €. La differenza fra cassa e acquisto è circa 0,07 punti percentuali sull’intero conto. Sulle quattro serie di interesse, 5.700 barre comuni positive coincidono entro 0,0052 € sui quattro prezzi. Restano 69 differenze di volume. Confermati i tetti di 82 quote W1TB e 22 CIB0.

## 3. Dove si presentano le opportunità?

Da gennaio 2025 a ottobre 2026 la coppia storica H centra il decile migliore 20 volte su 44. Il momentum a 21 sedute arriva a 23, a 63 sedute a 17, a 126 sedute a 19. Il vantaggio di M21 è 6,82 punti, con intervallo da −9,09 a +22,73 su 22 mesi. M21 centra più vincitori di H in 81 panieri su 90, ma il rendimento medio lordo mensile del catalogo è 5,09% contro 5,28% di H. Il rendimento medio del miglior decile passa dal 6,88% nel 2020–23 al 7,98% nei 22 mesi recenti. I panieri si sovrappongono e questo confronto è esplorativo.

## Metodo, fonti e replica

Il calendario è quello di EQ16. Stime progressive M4, M5 e M6, proposte e calibrazione F7 ricalcolate, titolari U109 e graduatorie di riserva esterni fermi, pesi e difese C congelati. B riproduce la base F29, Q incorpora D2, F aggiunge prezzi e serie ferme, G riallinea anche le coppie scambiate. Per H e C si usano le selezioni archiviate. C non richiede tutte le configurazioni storiche. Il confronto non equivale al riaddestramento di ogni componente di X. Sul conto da 10.000 € si applicano quote intere, commissione 1 €, 15 punti base per lato, 10 aggiuntivi sugli stop, limite di acquisto all’1% del volume mediano precedente su 20 sedute, margine 5% e 50 punti base aggiuntivi sulle vendite oltre soglia. Stress con una seduta di ritardo, 30 punti per lato e 20 sugli stop. Imposte escluse.

Per le opportunità si scelgono due titoli con le chiusure precedenti e almeno 100 rendimenti validi sulle ultime 126 sedute. Il confronto segue la distribuzione osservabile alle aperture EQ16, con ultima apertura disponibile in assenza di prezzo finale. La prima coppia storica è fissa fino al piano mensile seguente. Intervalli puntuali mediante 5.000 ricampionamenti in blocchi circolari di tre mesi. Nessuna prova prospettica.

Fonti private OLC108 e Q, [Yahoo Finance](https://finance.yahoo.com/quote/G2X.DE/history/) anche tramite yfinance, [Financial Times Markets](https://markets.ft.com/data/etfs/tearsheet/historical?s=G2X:GER:EUR) per prezzi a due decimali, [calendario Xetra](https://www.deutsche-boerse.com/resource/blob/3317506/952b7a1f0ccaac621e0bbfe1b713e3a5/data/Xetra-Handelskalender-2023.pdf), [frazionamento Amundi](https://www.amundietf.com/amundi/gbr/en/instit/LU1681038243), anagrafiche Deutsche Börse per [EUIN](https://live.deutsche-boerse.com/en/etf/amundi-euro-inflation-expectations-2-10y-ucits-etf-acc), [UINF](https://live.deutsche-boerse.com/en/etf/amundi-us-inflation-expectations-10y-ucits-etf-acc), [CEBW](https://live.deutsche-boerse.com/en/etf/ishares-us-mortgage-backed-securities-ucits-etf-eur-hedged-dist) e [CEBX](https://live.deutsche-boerse.com/en/etf/ishares-us-aggregate-bond-ucits-etf-eur-hedged-dist). I controlli di identità non costituiscono attestazione di ogni prezzo da parte della borsa. Le fonti possono condividere dati a monte.

La ricerca riguarda le sedute fino al 2 novembre 2026. Per i vuoti ordinari servono dati nominali in euro sulla stessa linea, volume positivo, prezzi coerenti, almeno 10 confronti e riscontri prima e dopo entro 10 sedute, fattore stabile entro una parte per milione e assenza di salti di scala. Le verifiche successive sono retrospettive. Non si interpolano valori. La base corretta conserva le precedenti regole di mascheratura fuori dalle variazioni documentate. I codici 8OUU e AHYF non hanno restituito nuove serie EUR utilizzabili. Una quotazione USD non è stata convertita in un eseguito EUR.

Per riprodurre la ricerca usare l’ambiente privato EQ16, Python 3.12, pandas 2.2, NumPy, SciPy, requests, bs4, markdown2 e g++. Estrarre le cache private nelle sottocartelle di tmp17 e lanciare bash eq17/run.sh nella radice di replica con la versione del codice depositata. I file dei fornitori possono cambiare. Conservare i pannelli congelati e le impronte. Le quotazioni e gli ordini individuali restano nell’archivio privato.
