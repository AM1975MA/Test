# Fonti di ET46–54

## Nuove serie

Dati Bigdata.com recuperati il 15 dicembre 2026. Simboli e identificativi della serie in USD

| Strumento | ID |
|---|---|
| SPY | 672082 |
| GLD | EE6C5C |
| IWD | 2C934A |
| IWF | D17A16 |
| EEM | EBVAVA |
| EPP | 2LSWMI |
| EWJ | WJMCMN |
| HYG | 2DO1KL |
| LQD | LB7CQ4 |
| TIP | 98D7TN |
| IEF | UGFT4O |
| DBB | V5ZPD8 |
| MTUM | QWX33A |
| SPLV | MI8WDG |
| AAXJ | HAY96B |

La cartella privata per il ricalcolo integrale contiene cinque estratti per i segnali e uno per la verifica di scala. Dati su 1 ottobre 2019 – 1 ottobre 2026. API Bigdata.com client.price.daily, price.dividends e price.fx_daily. Conservare file CSV UTF-8, separatore virgola, punto decimale, righe LF, date ISO crescenti, numeri a 10 cifre significative. L'impronta di riferimento riguarda questa stampa degli estratti. Le revisioni dei dati e le differenze di arrotondamento possono alterarla.

* closes.csv con data in colonna date, chiusure daily per 14 ticker in ordine alfabetico escluso AAXJ, una riga per seduta USA, 1.760 righe.
* fx.csv con date, EURUSD, USDJPY. Chiusure sulle stesse sedute senza riempimento.
* dividends.csv con date, ticker, adjDividend ordinato per data e ticker, inclusi gli speciali. 566 righe. GLD privo di flusso restituito.
* aaxj.csv con date, AAXJ. aaxjd.csv con date, symbol, adjDividend, frequency per le 15 distribuzioni.
* london.csv con date, VVSM.DE, USPY.DE, EURUSD su 29 dicembre 2021 – 2 novembre 2026 a nove cifre significative. Le due colonne con nomi Xetra sono chiusure LSE in dollari delle corrispondenti classi, ID 86FWD3 e I22HIS. Solo confronto, dopo conversione con il cambio dello stesso giorno. La serie negoziata è in euro nella base TR D2.

Il pacchetto privato di replica contiene gli indicatori mensili calcolati. Non occorre riscaricare le quotazioni per ripetere le stime. Nella replica senza estratti, i controlli sulla fonte sono quelli congelati.

## Riscontri di identità

Schede iShares dei fondi [AAXJ](https://www.ishares.com/us/products/239601/ishares-msci-all-country-asia-ex-japan-etf), [HYG](https://www.ishares.com/us/products/239565/ishares-iboxx-high-yield-corporate-bond-etf), [LQD](https://www.ishares.com/us/products/239566/ishares-iboxx-investment-grade-corporate-bond-etf), [TIP](https://www.ishares.com/us/products/239467/ishares-tips-bond-etf) e [IEF](https://www.ishares.com/us/products/239456/ishares-710-year-treasury-bond-etf). Consultate per l'esposizione, mai per calcolare i rendimenti.

Il catalogo U64 e le serie private D2 sono la base del trasferimento TR verso EU. Riscontri su Deutsche Börse per una selezione di prodotti al 15 dicembre 2026

- [IE00B3WJKG14](https://live.deutsche-boerse.com/en/etf/ishares-s-p-500-information-technology-sector-ucits-etf-usd-acc?mic=XETR)
- [IE00B53SZB19](https://live.deutsche-boerse.com/en/etf/ishares-nasdaq-100-ucits-etf-usd-acc?mic=XETR)
- [IE00BMC38736](https://live.deutsche-boerse.com/en/etf/vaneck-semiconductor-ucits-etf-usd-acc?mic=XETR)
- [IE00BKWQ0K51](https://live.deutsche-boerse.com/en/etf/state-street-spdr-msci-europe-technology-ucits-etf)
- [IE00BMW42413](https://live.deutsche-boerse.com/en/etf/ishares-msci-europe-information-technology-sector-ucits-etf-eur-acc?currency=EUR)
- [IE00B5MTWZ80](https://live.deutsche-boerse.com/en/etf/invesco-stoxx-europe-600-optimised-technology-ucits-etf-acc)
- [IE00BGV5VN51](https://live.deutsche-boerse.com/en/etf/xtrackers-artificial-intelligence-big-data-ucits-etf-1c?currency=EUR)
- [IE00BQN1K562](https://live.deutsche-boerse.com/en/etf/ishares-edge-msci-europe-quality-factor-ucits-etf-eur-acc)
- [IE00BQN1K786](https://live.deutsche-boerse.com/en/etf/ishares-edge-msci-europe-momentum-factor-ucits-etf-eur-acc?currency=EUR)
- [IE00BYPLS672](https://live.deutsche-boerse.com/en/etf/l-g-cyber-security-ucits-etf-usd-acc?currency=EUR)

I documenti attuali non attestano la negoziabilità in ciascun mese passato. Le classificazioni ricavate dal progetto possono riflettere modifiche d'indice.

## Sources

Data: Bigdata.com daily ETF prices, ex-date distributions and daily FX rates (retrieved Dec 15, 2026).

**Powered by Bigdata.com** - https://bigdata.com

## Disclaimer

This output is for informational and research-assistance purposes only. It does **not** constitute investment, legal, tax, accounting, or other professional advice, and it is **not** a recommendation to buy, sell, or hold any security or instrument or to pursue any strategy. Information may be incomplete, estimated, delayed, or inaccurate. Past performance does not guarantee future results. Verify material facts independently and consult qualified advisors before making decisions.
