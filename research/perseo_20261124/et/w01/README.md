# W01 · Quanto è riproducibile il 33% di U-A?

25 dicembre 2026 · Chat ETF «W01 utilizzando Wolfram su TR, USA ed EU» e «Cosa intendi per selezione autonoma». [Piano](https://github.com/AM1975MA/Test/blob/6650c1b18dc0db4fd56f8a0d1132bc9e8e96e530/research/perseo_20261124/et/w01/PIANO.md) · [ET207](../et207/README.md) · [ET206-L](../et206l/README.md) · [EQ12](../../equity/eq12/README.md)

**Decisione.** Il 33,00% si replica sui piani storici. Non emerge un CAGR positivo minimo trasferibile all'operatività. UNICA resta riferimento e U-A candidata. Dare priorità alla rigenerazione datata delle decisioni U109 e alla misurazione di prezzi eseguibili.

## 1. Quale parte si può attribuire allo stop?

2 gennaio 2020 – 2 novembre 2026, 82 rendimenti fino a ottobre. 10.000 in valuta locale. I valori sono CAGR percentuali. C conserva graduatorie e priorità storiche. A ricostruisce mensilmente la selezione con caratteristiche archiviate e gestione propria. Su TR A usa anche il tracking dei leader USA. C ricalcola F7. U-A modifica la distanza dello stop di UNICA dal 5,5% fisso al 5,5–12% progressivo. U-M usa il punto medio. UO aggiunge a UNICA l'avviso settimanale, X cambia anche gestione e pesi.

| Area e selezione | UNICA | U-A | U-M | X | UO | Calo U-A | U-A con stress congiunto |
|---|---:|---:|---:|---:|---:|---:|---:|
| TR C | 23,49 | 33,00 | 28,00 | 28,76 | 22,71 | 26,02 | 24,97 |
| TR A | 7,49 | 10,32 | 8,15 | 9,92 | 7,99 | 34,67 | 0,50 |
| USA C | 45,75 | 46,96 | 48,47 | 42,50 | 44,58 | 22,85 | 42,46 |
| USA A | −0,34 | −2,76 | −2,08 | 1,72 | 0,93 | 59,82 | −8,94 |
| EU C | 20,71 | 21,75 | 20,58 | 21,29 | 20,62 | 26,30 | 15,57 |
| EU A | 8,25 | 8,76 | 8,76 | 8,46 | 7,77 | 42,35 | 5,16 |

Su C il vantaggio annuo di U-A è +9,50 punti TR, +1,21 USA e +1,05 EU. Su A è +2,83, −2,43 e +0,51. Nei tre mercati si riutilizzano gli stessi mesi. USA in USD ed EU in EUR con quote frazionarie e prezzi rettificati. TR in EUR con quote intere e dividendi lordi separati. I confronti esteri misurano il trasferimento della regola con convenzioni ET206-R.

## 2. Quanto è forte la prova statistica?

Wolfram Language ha ricalcolato i 30 CAGR e i test di U-A sui rendimenti mensili prodotti dal motore Python/C++. 20.000 ricampionamenti per coppia area e selezione, codice 5.wl per la correzione locale TR C. Controprova Python con 50.000 campioni appaiati. I risultati Wolfram per TR C danno p 0,0196 contro crescita nulla e 0,0361 contro UNICA. Su cinque modelli, correggendo sui massimi standardizzati, p 0,0269 e 0,0734. Python dà 0,0266 e 0,0753. Al 5% la superiorità dello stop perde significatività. Il test contro zero non misura alpha rispetto al mercato.

Su TR C nei 21 modelli base, Python dà p 0,0333 e 0,1349. Per 126 percorsi e 120 confronti sui tre mercati e due selezioni dà p 0,1369 e 0,5600. Banda simultanea indicativa del differenziale di CAGR da −12,22 a +31,23 punti. La famiglia è più ampia di ET207, ma non comprende l'intera ricerca Perseo. Intervallo percentile singolo al 95% del CAGR 2,70–74,50% su C e −8,62–41,84% su A. Per A p 0,1883 contro zero. Gli intervalli descrivono l'incertezza storica sotto le ipotesi del ricampionamento. Non sono previsioni, soglie minime o quote di rendimento vere.

Blocchi circolari di 6 mesi, ultimi blocchi troncati, stessi indici sulle colonne. Sensibilità 3 e 12 mesi. Test unilaterali sul totale logaritmico centrato, p con correzione +1. Max-t con deviazioni standard bootstrap fisse, banda bilaterale sul massimo assoluto standardizzato degli scarti di CAGR. Gli intervalli percentili semplici sono bilaterali e non sono l'inversione dei test unilaterali centrati. I percorsi ereditano lo stato del conto e gli stop originali. Dipendenza oltre il blocco e cambi di regime limitano l'inferenza.

Reality Check e SPA in versione a blocchi circolari, 20 differenziali log contro UNICA per singola area e selezione. RC usa il massimo centrato, SPA il massimo standardizzato con ricentramento coerente di Hansen. TR C con blocchi di 3, 6 e 12 mesi, RC 0,055 / 0,061 / 0,047 e SPA 0,114 / 0,107 / 0,048. Esito sensibile alla lunghezza e riferito all'intera famiglia. CSCV su 10 segmenti di 8 mesi, 252 ripartizioni, prime e ultime 80 osservazioni. Quota di vincitori per Sharpe che scendono alla mediana o sotto nella metà complementare, TR C 42,9% e 56,7%. È una diagnosi di selezione, non una stima della probabilità di fallimento di U-A. DSR indicativo 0,995 su C e 0,888 su A con 21 tentativi ipotizzati, dispersione degli Sharpe fra strategie affini, asimmetria e curtosi campionarie. La dispersione molto bassa e la dipendenza rendono ottimistica questa lettura. Non sostituisce il test appaiato. Nessun nuovo addestramento o selezione sui dati di verifica.

## 3. Cosa conta per 10.000 €?

Su TR C 70.193,45 € finali contro 42.291,21 € di UNICA, stesso calo massimo fra aperture del 26,02%. Costi 6.296,96 € già dedotti oltre allo slittamento incluso nei prezzi, 482 ordini e 37 stop. Su A 19.562,87 €, 431 ordini, 29 stop. Fino a dicembre 2025 i CAGR sono 25,04% C e −0,86% A. Nel solo gennaio–ottobre 2026 rendimenti +83,63% e +106,01%. Ripartenze ET207 da 10.000 € a 36 mesi sovrapposte, mediana 28,56% su C e −1,84% su A con 0 e 31 perdite su 47. Sotto stress congiunto A perde in 40 partenze su 47.

C con 105 piani scende a 24,66% con 82 soli piani mensili a calendario comune (CM). AM autonomo sullo stesso calendario vale 10,28%, A 10,32%. I 14,38 punti CM−AM includono pesi, stime e gestione. Non sono imputabili ai soli nomi. TR, 65 mesi senza ETF comuni e 17 con uno. Tre mesi (febbraio 2026, dicembre 2023, gennaio 2022) spiegano l'80,48% del vantaggio logaritmico su UNICA. Annullando solo quei differenziali rimane +1,46% relativo annuo composto. Azzerando invece i tre mesi di maggior rendimento assoluto e mantenendo la durata, il CAGR di C è 18,23% e quello di A −2,83%, con mesi diversi. Sono diagnostiche ex post.

Caso base 1 € per ordine, 15 pb per lato, 10 pb ulteriori sugli stop, riserva temporanea 5% per acquisti, senza tetto di volume. Solo costo di 30 pb per lato, C 27,53% e A 6,36%. Solo ritardo di una seduta, 30,62% e 4,88%. Congiunto 30 pb, stop +20 e una seduta di ritardo, 24,97% e 0,50%. Calo congiunto 27,47% e 47,03%. L'1% rimane solo stress. Esclusi imposte, liquidazione finale e versamenti. L'apertura Xetra è usata sia per dimensionare sia per eseguire. Sette ordini C e cinque A superano il volume giornaliero osservato. Nessun prezzo TR eseguibile certificato.

## 4. Quali verifiche restano?

216 percorsi, 120 troncamenti a 12, 36, 48, 72 mesi sui cinque modelli, controlli delle date delle stime archiviate. Confrontati 128 percorsi esteri con ET206-R, 32 serie TR con ET207 e 20 conti C con curve e ordini LEAN archiviati. Scarto massimo sulle curve LEAN inferiore a 0,000001 €. Verifiche a segnali congelati. Manca una ricostruzione integrale della disponibilità storica e delle priorità U109 al momento della decisione. Conservare separati i risultati di eventuali ricostruzioni successive. Per cambiare decisione servono segnali datati prima degli esiti e controllo prospettico su date nuove, prezzi denaro/lettera e quantità reali.

Riferimenti metodologici · [Hansen, 2005](https://www.jstor.org/stable/27638834) · [Bailey et al., CSCV](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf) · [Esecuzione TR](https://support.traderepublic.com/it-it/925). Codice, log Wolfram e dati privati nel pacchetto Perseo_W01.zip.
