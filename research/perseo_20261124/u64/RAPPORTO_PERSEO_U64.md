# Perseo U64 · Il catalogo autonomo di Trade Republic

**30 novembre 2026** · Ogni famiglia di ETF dà un solo esempio mensile al modello e occupa al massimo uno dei due posti in portafoglio. Il modello impara dagli esiti dei prodotti del catalogo italiano, comprese le esposizioni americane acquistabili. La scelta nasce su Trade Republic.

### Dal catalogo all’addestramento

| Passaggio | Conteggio |
|---|---|
| ISIN nella sezione ETF del catalogo italiano | 3.005 |
| Strumenti ammessi, dopo le esclusioni | 2.849 |
| Famiglie distinte tra gli ammessi | 1.944 |
| Famiglie con almeno una quotazione archiviata | 1.944 |
| Famiglie con storia ed esito sufficienti in almeno un mese del fit al 13 novembre | 1.749 |
| Famiglie confrontabili al segnale di ottobre | 1.653 |

I 27 ISIN ammessi sull’S&P 500 classico senza copertura valutaria diventano un’unica candidatura. Lo stesso vale per i 14 che seguono il Nasdaq-100 classico senza copertura e per le due classi Amundi dell’indice MSCI ACWI Semiconductors & Semiconductor Equipment Filtered. Se una famiglia ha più classi utilizzabili, il modello adotta un solo ISIN prima di calcolare i punteggi. Per l’S&P 500 coperto in euro e per l’S&P 500 Equal Weight cambiano il rischio di cambio o i pesi dei titoli, quindi ciascuno forma una famiglia distinta.

Il registro conserva anche 148 strumenti a leva o inversi e 8 esclusioni pregresse per struttura o qualità della serie. Dei 1.846 ISIN del vecchio paniere, 1.844 compaiono nel catalogo osservato il 30 novembre. Su 87.868 candidature famiglia-mese il controllo ha verificato **zero famiglie ripetute**. Ha verificato anche zero sovrapposizioni fra A e B in entrambi i modelli.

[Registro per ISIN](results/CATALOGO_TR.csv) · [Registro per famiglia](results/FAMIGLIE.csv) · [Verifiche indipendenti](results/QA.json)

## Quanto sa ordinare gli ETF

Confronto fra due regressioni locali. Entrambe apprendono il rango del rendimento del mese successivo. La base usa andamento a 21, 63 e 126 sedute, volatilità e perdita dal massimo a 63 sedute. La variante aggiunge le accelerazioni 5/21 e 21/63. Ogni decisione utilizza caratteristiche disponibili prima dell’acquisto ed esiti di addestramento già maturati. Il fit resta congelato nei quattro cicli da luglio a ottobre.

| Periodo e mesi | Modello | Correlazione di rango | Percentile dei primi due | Coppia lorda |
| --- | --- | --- | --- | --- |
| Storico (57) | Base | +0,073 | 50,1 | +18,73% |
| Storico (57) | Con accelerazione | +0,087 | 51,2 | +75,84% |
| Luglio-ottobre 2026 (4) | Base | +0,013 | 48,2 | +0,87% |
| Luglio-ottobre 2026 (4) | Con accelerazione | +0,003 | 50,0 | -4,13% |

La correlazione confronta la graduatoria prevista con quella realizzata su tutte le famiglie osservabili del mese. Zero indica assenza di associazione monotona, +1 ordine perfetto. Il percentile descrive dove sono finiti i due ETF prescelti a fine mese, in media su scala 0–100. Il valore 50 corrisponde al centro del paniere. L’ultima colonna è il rendimento cumulato della coppia riequilibrata a pesi uguali, lordo di costi, con prezzi di chiusura EUR. Storico dal 1° ottobre 2021 a giugno 2026. Per luglio-ottobre la rosa passa da 1.612 a 1.653 famiglie.

### Quanto incide ampliare il catalogo

| Catalogo | Modello | Famiglie a ottobre | Correlazione, lug-ott | Coppia lorda, lug-ott |
| --- | --- | --- | --- | --- |
| TR1846 residuo | Base | 1.098 | -0,029 | -35,02% |
| TR1846 residuo | Con accelerazione | 1.098 | -0,012 | -23,42% |
| TR ampliato | Base | 1.653 | +0,013 | +0,87% |
| TR ampliato | Con accelerazione | 1.653 | +0,003 | -4,13% |

Il controllo TR1846 usa lo stesso algoritmo e la stessa deduplicazione, limitando i candidati agli ISIN del vecchio elenco rimasti disponibili e ammissibili. Il confronto include l’effetto dell’universo sui dati di addestramento, sui percentili e sulle scelte. U44 è una strategia diversa, con altri segnali, regole operative e possibili scelte importate dagli USA. I rendimenti di U62 appartengono a quella verifica precedente.

[Qualità predittiva mensile](results/QUALITA_RANKING.csv) · [Esiti appaiati per modello](results/ESITI_APPAIATI.csv) · [Confronto fra cataloghi](results/CONFRONTO_UNIVERSI.csv)

## Cosa ha scelto la variante con accelerazione

| Ciclo 2026 | Prima scelta A | Seconda scelta B | Coppia lorda |
| --- | --- | --- | --- |
| Luglio | WisdomTree FTSE MIB Banks EUR (Acc) | EURO STOXX Optimised Banks EUR (Acc) | +7,66% |
| Agosto | European Natural Gas EUR (Dist) | Heating Oil USD | +24,17% |
| Settembre | Gold Mining USD (Acc) | NYSE Arca Gold Bugs USD (Dist) | -7,13% |
| Ottobre | MSTR Option Income USD (Dist) | Blockchain USD (Acc) | -22,77% |

Spostando entrata e uscita di una seduta, nei quattro cicli la coppia base rende +8,60% e quella con accelerazione -0,22%. Le scelte A e B restano fissate alla data di segnale originaria.

### Interpretazione

**Adotto la deduplicazione per le ricerche TR. Tengo U64 in prova.** Nello storico l’accelerazione sposta il percentile medio dei due scelti dal 50,1 al 51,2. Il guadagno medio sulla correlazione di rango è +0,013, con intervallo descrittivo al 95% da −0,002 a +0,029, ricampionando mesi in blocchi di sei. Nei quattro mesi recenti, i due scelti dalla variante finiscono in media al 50° percentile. Il rendimento storico più elevato dipende da pochi mesi. Togliendo i tre differenziali migliori, il vantaggio medio di rendimento della variante cambia segno. [Differenze di qualità predittiva](results/DIFFERENZE_RANKING.csv)

La deduplicazione riguarda i cloni con lo stesso benchmark e regime di cambio. A settembre i due selezionati investivano entrambi in miniere d’oro, con indici diversi (STOXX Global Gold Miners e Solactive Developed Markets Pure Gold Miners). Questa concentrazione settoriale resta possibile. La denominazione del secondo prodotto nel catalogo broker conserva il vecchio riferimento al NYSE Arca. [Scheda Amundi di settembre](https://www.amundietf.ch/pdfDocuments/monthly-factsheet/LU2611731824/ENG/CHE/INSTITUTIONNEL/ETF)

### Limiti dei dati

La disponibilità ufficiale fotografa il 30 novembre 2026. La presenza in ciascun mese passato, gli strumenti nel frattempo ritirati, le vecchie denominazioni degli indici e le condizioni contemporanee di negoziazione su TR non sono ricostruibili integralmente da questa fotografia. I quattro mesi di verifica erano già stati esaminati nella ricerca precedente. Anche il controllo sul vecchio paniere è limitato ai prodotti ancora presenti nel catalogo di novembre.

Per gli ammessi il registro usa 1.886 serie Xetra verificate e 963 curve integrative in EUR. Tra le sei serie osservate con entrambe le fonti, la correlazione giornaliera varia da 0,57 a 0,69. Una serie può comprendere un precedente ISIN della medesima esposizione. Per esempio, il prodotto FTSE MIB Banks scelto a luglio ha cambiato ISIN l’11 maggio 2026 a seguito di uno split. [Avviso WisdomTree](https://www.wisdomtree.eu/-/media/eu-media-files/other-documents/operational/corp-action/boost/rns-corporate-actions/2026/wtma-ed-announcement-splits-11-may-2026.pdf)

Le curve possono riportare l’ultimo valore e gli orari delle valutazioni possono differire. I risultati simulano prezzi di chiusura e precedono spread, costi e protezioni. L’associazione storica resta una misura predittiva, senza identificazione causale statistica.

[Protocollo](PROTOCOLLO.md) · [Riproduzione e fonti](README.md) · [Date e coppie selezionate](results/SCELTE.csv) · [Ultimo fit al 13 novembre](results/MODELLO_ULTIMO_FIT.csv) · [Riscontro tra fonti](results/CONFRONTO_FONTI.csv)
