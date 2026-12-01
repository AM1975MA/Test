# Perseo U75 · Ridurre il rischio delle coppie concentrate

**U44 resta il riferimento. La variante U75 con conferma locale è una candidata da verificare su dati nuovi.** Negli USA elimina il costo del precedente filtro U74, in Europa perde circa 0,20 punti di CAGR rispetto a U44 e sul paniere Trade Republic riduce la perdita recente dal 10,91% allo 0,62%. La protezione agisce sul capitale investito. Tutte le versioni partono dai ticker di U44.

[PDF di due pagine](Rapporto_U75_U44_tre_panieri.pdf) · [Confronti e stress](SINTESI.csv) · [Verifica sugli ordini ETF TR](TR_RISCONTRO.csv).

## Regola candidata

Alla rotazione mensile si controlla la coppia iniziale di U44. Con una correlazione dei rendimenti giornalieri inferiore a 0,80 nelle ultime 63 sedute si mantiene U44. Anche con correlazione elevata si mantiene U44 se le due esposizioni distinte sono entrambe rappresentate nei primi dieci del modello locale. Ticker, ISIN e famiglie verificate consentono di riconoscere i cloni. I cloni nella lista contano una volta sola. Si utilizzano le dieci righe originarie della graduatoria, anche quando rappresentano meno di dieci famiglie. Per gli ETF privi di classificazione vale l’identità dello strumento.

Se la coppia è molto correlata e manca almeno una delle due conferme, si lascia metà capitale su U44. La riserva compra l’ETF S&P 500 del rispettivo conto se la sua ultima chiusura mensile completata è sopra la media delle ultime dieci chiusure mensili. Altrimenti tiene liquidità a rendimento zero. Gli strumenti sono SPY in USD per gli USA e SXR8.DE, ISIN IE00B5BMR087, in EUR per Europa e TR. La riserva può quindi aggiungere un ETF ampio ai titoli di U44. Il 50% è fissato al cambio di stato e può variare con i prezzi fino al successivo intervento. [Piani a ogni rotazione](PIANI.csv) · [Ticker, segnali, graduatorie e maturità dei fit](SEGNALI.csv).

## Risultati sui tre panieri

Periodo massimo comune dal 2 gennaio 2020 al 13 novembre 2026. CAGR annuo e MaxDD calcolato alle aperture giornaliere su portafogli continui, al netto dei costi simulati e prima della fiscalità personale.

| Paniere | U44 CAGR | U74 CAGR | U75 CAGR | U44 MaxDD | U74 MaxDD | U75 MaxDD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| USA · 149 | 44,95% | 39,39% | 44,95% | −22,35% | −22,35% | −22,35% |
| Europa · 165 | 25,34% | 23,72% | 25,15% | −25,64% | −24,71% | −25,64% |
| Trade Republic · 1.846 | 24,85% | 28,52% | 28,53% | −26,95% | −21,55% | −21,55% |

Il confronto sugli **82 cicli chiusi al 2 novembre** dà CAGR U44/U75 del 45,16%/45,16% negli USA, 25,46%/25,26% in Europa e 24,90%/28,62% su TR. Prima della fase iniziata a luglio 2026, i CAGR TR erano già 28,71% per U44 e 30,56% per U75. Il criterio prefissato per l’applicazione comune richiedeva una riduzione del drawdown storico in ogni mercato. USA ed Europa conservano il drawdown di U44.

### Risultato di tutti i metodi

| Metodo | CAGR USA | CAGR Europa | CAGR TR | Rendimento TR dal 1º luglio al 13 novembre, su ordini ETF |
|---|---:|---:|---:|---:|
| U44 | 44,95% | 25,34% | 24,85% | −10,91% |
| U74, metà in liquidità con coppia molto correlata | 39,39% | 23,72% | 28,52% | −2,05% |
| ETF ampio o liquidità, ipotesi primaria | 41,76% | 25,79% | 28,20% | −0,62% |
| Forza relativa della coppia | 43,73% | 25,25% | 27,87% | −6,69% |
| Volatilità elevata | 44,67% | 24,63% | 24,85% | −10,91% |
| Correlazione al netto del mercato | 39,97% | 23,75% | 27,77% | −2,05% |
| Modello riaddestrato sugli altri due mercati | 45,37% | 25,12% | 24,85% | −10,91% |
| Conferma locale, sesto test esplorativo | 44,95% | 25,15% | 28,53% | −0,62% |

Il primo protocollo fissa cinque metodi prima dei nuovi risultati. Il test esplorativo con conferma locale è stato formulato dopo che la regola primaria aveva recuperato solo parte del CAGR USA. L’idea era distinguere le coppie sostenute dal ranking locale da quelle imposte dal trasferimento fra panieri o da altri filtri. La soglia di correlazione e il periodo di diagnosi provengono dal precedente studio U74. Anche le verifiche storiche più remote sono retrospettive. [Protocollo iniziale](PROTOCOLLO.md) · [Protocollo esplorativo separato](PROTOCOLLO_CONFERMA.md).

### Che cosa ha funzionato

Nel tratto recente di TR le due coppie di settembre e ottobre superavano la correlazione 0,80. Nessuno dei quattro ETF era confermato dai primi dieci locali e il benchmark era sopra la media a dieci mesi. La quota diversificata spiega quindi il guadagno rispetto a U74 in questi mesi. La conferma locale ha invece consentito di mantenere il rialzo di settembre 2025, +16,17% contro +8,00% di U74. Nel luglio 2020 ha avuto l’effetto opposto, lasciando −7,92% rispetto a −3,67% della riserva in ETF ampio.

Sulle 18 rotazioni USA con coppia molto correlata il ranking locale ha confermato entrambe le esposizioni in tutti i casi. U75 e U44 hanno così la stessa curva USA. Non vi sono casi USA in cui misurare il comportamento di U75 dopo un’esclusione locale. Le conferme doppie sono 7 su 14 in Europa e 2 su 16 su TR. Nel controllo esatto su TR, 19 delle 120 possibili collocazioni delle due esenzioni danno un CAGR almeno pari a quello osservato. È un confronto descrittivo a frequenza identica, con commissioni e attesa della prima apertura valida, che ignora eventuali differenze di regime fra i mesi. Con il solo ticker, anziché famiglie e ISIN, i CAGR restano identici negli USA e TR e diventano 25,06% in Europa. [Episodi per mercato](EPISODI_CONCENTRAZIONE.csv) · [Controllo combinatorio](PLACEBO_CONFERMA.csv).

Il modello statistico viene riaddestrato a ogni rotazione con i mesi già conclusi degli altri due mercati. Prevede il vantaggio di dimezzare l’esposizione, basandosi su forza relativa, volatilità e correlazione residua. Su TR ha una stima utilizzabile in 10 mesi concentrati e nessuna supera il vantaggio minimo richiesto. Il filtro di volatilità, preso da solo, ha lasciato interamente esposto TR nel calo recente. Queste misure di rendimento valutano la protezione del conto. La prova non cambia la classifica di U44 né misura un miglioramento predittivo nella scelta dei migliori ETF.

### Robustezza

Sui 82 mesi interi il differenziale di CAGR U75/U44 sul TR è +3,72 punti. L’intervallo marginale al 95% va da −0,14 a +8,01 punti. L’intervallo simultaneo va da −2,82 a +10,27 punti. Si usano 10.000 ricampionamenti appaiati a blocchi circolari di sei mesi, con gli stessi mesi per tutti i mercati e metodi. La correzione simultanea considera 18 confronti per ciascun riferimento, senza correggere per tutte le versioni esplorate nella storia del progetto. Entrambi gli intervalli includono zero. [Intervalli per U44 e U74](INTERVALLI.csv).

Con 30 pb per lato su TR, U75 ottiene 23,11% di CAGR e −22,97% di MaxDD contro 19,57% e −28,12% di U44. Ritardando di una seduta gli interventi del nuovo livello a 15 pb, U75 arriva a 29,67% e −21,55%. Il ritardo riguarda il nuovo livello, mentre U44 continua a seguire la propria esecuzione nominale. Nell’estensione luglio–novembre la ricostruzione delle singole operazioni dà −0,62% di rendimento e −12,91% di drawdown per U75 contro −10,91% e −21,92% per U44. U74 ottiene −2,05% e −14,16%. Il massimo e il minimo delle tre curve si trovano rispettivamente il 28 agosto e il 6 novembre. Il modello aggregato, usato sullo storico completo, dà −0,92% e −13,17% per U75 sulla stessa estensione. Il replay ETF a costi per ordine è quello citato per il tratto recente.

## Fonti consultate

- Faber descrive una verifica mensile del trend rispetto a una media a dieci mesi. In U75 questa scelta governa solo la riserva concentrata. [Spiegazione dell’autore](https://mebfaber.com/2017/12/13/episode-86-quantitative-approach-to-tactical-asset-allocation/).
- Moreira e Muir studiano il ridimensionamento per varianza realizzata. Bongaerts, Kang e van Dijk verificano interventi concentrati negli stati di volatilità estrema. U75 prova un indicatore breve/lungo prefissato, senza leva. [Moreira e Muir](https://www.nber.org/papers/w22208) · [Bongaerts, Kang e van Dijk](https://repub.eur.nl/pub/130215/Bongaerts-Kang-van-Dijk-Conditional-volatility-targeting-2020-FAJ.pdf).
- Blitz, Huij e Martens separano la componente spiegata dai fattori da quella residua. Il test U75 misura la correlazione dei due residui dopo aver sottratto un solo fattore locale. Cederburg et al. mostrano perché controllare i risultati fuori dal campione usato per stimare le regole di volatilità. [Blitz et al.](https://repub.eur.nl/pub/22252/) · [Cederburg et al.](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3357038).

## Dati e riproduzione

Si riutilizzano i panieri, i prezzi e le coppie [U74](../u74/README.md). Al costo base si addebitano i costi originali di U44 e, sui trasferimenti, 15 pb per lato più due unità fisse sulla gamba U44 e una per l’ETF ampio. Liquidità infruttifera. I cambi di stato sono eseguiti alle aperture, incorporando la precedente chiusura locale. Per il benchmark si aspetta una quotazione valida quando serve negoziare; i controlli nominali e di stress registrano zero rinvii per prezzi mancanti. Il conto dei singoli ETF TR include gli stessi due stop intraday di U44, quote frazionarie e un euro per ogni ordine effettivo. Gli ordini simultanei sul medesimo ETF sono compensati. U44 è riconciliata su tutte le 98 aperture e tutti i 37 ordini originali. Le tre curve U74 di lungo periodo sono riconciliate con i risultati pubblicati. Il riscontro ETF di U75 riguarda le 98 aperture TR; sul resto dello storico si usano i conti aggregati con costi incrementali stimati. Il confronto usa il periodo già disponibile e verificato di U44; novembre è parziale.

Il registro U60 fornisce i primi dieci locali fino a ottobre, a novembre si usano gli score originali OLC100/U55/U59. La stessa estrazione riproduce esattamente i primi dieci delle tre rotazioni precedenti in tutti i mercati. Le famiglie economiche U69/U64 sono classificazioni storiche ricostruite. L’eccezione di prezzo all’estensione OLC100 è l’apertura SPY del 13 novembre a 760,07 USD; l’ultima chiusura grezza del 12 novembre è riconciliata con l’archivio. [Morningstar, quotazione ARCX](https://www.morningstar.com/etfs/arcx/spy/historical-data) · [Storico FinanceCharts](https://www.financecharts.com/etfs/SPY/summary/price).

[Curve USA](NAV_USA.csv.gz) · [Curve Europa](NAV_EU.csv.gz) · [Curve TR](NAV_TR.csv.gz) · [Benchmark negoziabili](BENCHMARK.csv.gz) · [Rendimenti degli 82 cicli](MESI.csv) · [Ordini TR](TR_ORDINI.csv) · [Patrimonio TR da ordini](TR_PATRIMONIO.csv.gz).

Dalla cartella U75, con Python, NumPy, pandas e ReportLab, impostare INPUTS alla cartella degli archivi U74. Per generare il PDF servono anche i font DejaVu.

```bash
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python dati.py "$INPUTS"
python conti.py
python audit_etf.py "$INPUTS"
python attribuzione.py
python rapporto_pdf.py
sha256sum -c RISULTATI.sha256
```
