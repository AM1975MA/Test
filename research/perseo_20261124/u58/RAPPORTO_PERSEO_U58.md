# Perseo U58 · Ampiezza del mercato, composizione degli ETF e scelta di A

29 novembre 2026

**Decisione. Mantengo U44.** La protezione basata sulla debolezza di tutto il paniere perde rendimento e non scatta nel ribasso europeo che ha motivato il test. Il cambio di leadership settimanale rende meno del calendario fisso sugli stessi mesi. Il pilota sulle composizioni misura la fattibilità del segnale per A.

## Protezione da debolezza diffusa

Si conta la quota di cluster con rendimento mediano positivo nelle ultime 21 sedute. Con al massimo un terzo si taglia di un quarto l'esposizione primaria già ammessa da U44. A metà dei cluster positivi si ripristina l'esposizione. Il controllo statico riduce l'esposizione primaria della stessa quantità media di target nel periodo, in base alla quota primaria di U44. I conti includono stop, rientri e costo di €1 per ordine più lo slippage indicato, su un capitale iniziale di €10.000. Il taglio parte dal 1º luglio nei conti europei forward.

| Storico 2020–1º luglio 2026, 15 pb per lato | U44 CAGR / MaxDD | Taglio dinamico CAGR / MaxDD | Taglio costante CAGR / MaxDD |
|---|---:|---:|---:|
| USA149 | 47,16% / −22,35% | 42,19% / −22,10% | 43,75% / −20,99% |
| EU165 | 26,52% / −25,64% | 23,21% / −25,07% | 24,80% / −24,17% |
| TR1846 | 28,71% / −26,95% | 27,64% / −24,57% | 27,11% / −25,59% |

Su USA ed EU il taglio dinamico ha CAGR inferiore al taglio costante in tutti e quattro gli scenari. Su TR li supera il controllo in tutti gli scenari per CAGR sia per MaxDD, ma il vantaggio di CAGR scompare in ciascuno scenario escludendo i tre mesi migliori del differenziale. Gli intervalli simultanei al 95% su blocchi di sei mesi comprendono zero per il confronto TR. Lo scarto tra le esposizioni medie effettive dei due tagli è al massimo 0,11 punti percentuali nei 16 casi.

| EU165, 15 pb per lato | U44 | Taglio dinamico | Taglio costante |
|---|---:|---:|---:|
| Rendimento 1º luglio–26 novembre | −6,95% | −6,95% | −6,47% |
| MaxDD 1º luglio–26 novembre | −16,46% | −15,27% | −15,40% |
| Rendimento 12–26 novembre | −9,60% | −9,60% | −8,94% |

Dal 12 al 26 novembre la regola lascia intatta l'esposizione in tutti e quattro gli scenari. La frazione di cluster positivi scende da 39/45 a un minimo di 21/45, sopra la soglia di attivazione. Gli ETF del piano, EXV6.DE e IS3N.DE, perdono rispettivamente 12,60% e 6,50% tra le due aperture secondo le barre rettificate del raccordo U56. Un segnale di debolezza sull'universo può quindi tardare quando sono le posizioni scelte a deteriorarsi. La sequenza è già nota e resta diagnostica.

## Cambio di A durante il mese

Lo sfidante è il primo candidato nativo di un cluster diverso da A, fissato all'apertura mensile. Si sostituisce A se, in uno dei tre controlli settimanali, il cluster dello sfidante passa davanti di almeno 3 punti percentuali e il suo ETF è positivo a 21 sedute. Il controllo negli stessi mesi usa il medesimo sfidante alla seconda apertura settimanale. Un secondo controllo lo prova in tutti i mesi eleggibili.

| Storico, 15 pb per lato | Eventi eseguiti / previsti | Δ CAGR attivato vs U44 | Δ CAGR fisso, stessi mesi vs U44 | Δ CAGR fisso, tutti i mesi vs U44 |
|---|---:|---:|---:|---:|
| USA149 | 2 / 4 | −0,26 pp | −0,03 pp | −6,70 pp |
| EU165 | 2 / 2 | −0,18 pp | +0,27 pp | −3,90 pp |
| TR1846 | 3 / 4 | +0,23 pp | +1,42 pp | +5,28 pp |

Il segnale di leadership rende meno del calendario fisso negli stessi mesi in tutti e dodici gli scenari. TR è l'unico mercato dove la revisione a calendario in tutti i mesi eleggibili risulta migliore di U44 in tutti gli stress. Nello scenario nominale il CAGR passa da 28,71% a 33,99% e il MaxDD da −26,95% a −21,55%. Il guadagno di CAGR scende a +0,78 pp togliendo i tre mesi più favorevoli e diventa −0,57 pp a 30 pb. L'intervallo simultaneo sul differenziale annualizzato di log rendimento nominale è [−5,67; +13,70] pp. La storia è già stata usata nella ricerca, quindi questo risultato richiede dati nuovi prima di influire sull'operatività.

## Composizioni storiche per la scelta di A

Il pilota prende le 12 decisioni mensili USA149 da luglio 2025 a giugno 2026, la coppia U44 e al massimo uno sfidante compatibile dalla rosa nativa Top4. Per ciascun ETF usa l'ultima composizione SEC disponibile prima del giorno del segnale, con date di composizione, deposito e link EDGAR nel CSV. Si contano solo azioni USA denominate in USD con un CUSIP associato univocamente e prezzi rettificati nei due estremi della finestra. Sono richiesti il 70% del portafoglio coperto per entrambi gli ETF e un vantaggio dello sfidante di almeno 10 punti percentuali nella quota coperta in rialzo. [SEC N-PORT](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets) · [OpenFIGI](https://www.openfigi.com/api/documentation)

Tre delle dodici date hanno copertura in entrambe le gambe. La regola avrebbe cambiato A una sola volta. I rendimenti relativi lordi si riferiscono alle due aperture mensili successive, al netto del benchmark comune per costruzione.

| Decisione | A U44 | Sfidante | Peso in rialzo di A / sfidante, sul coperto | Scelta della regola | Rendimento dello sfidante rispetto ad A |
|---|---|---|---:|---|---:|
| 2 marzo | KRE | SOXX | 26,02% / 22,44% | KRE | −2,95% |
| 1º aprile | SOXX | IGV | 13,92% / 31,11% | IGV | −22,42% |
| 1º maggio | SMH | IGV | 99,81% / 60,01% | SMH | +2,17% |

Tutti i rami coperti usano partecipazioni al 31 dicembre 2025 depositate in febbraio. La copertura nelle sei gambe va dall'82,17% al 96,92% del patrimonio. Il pilota dimostra che il dato è ricostruibile e che l'unica sostituzione proposta dalla regola peggiora l'esito. Le nove date senza coppia idonea includono fondi su materie prime e portafogli azionari con insufficiente peso di titoli USA. La profondità del campione e l'età delle composizioni limitano l'inferenza sul segnale.

Per EU165 il semestrale BlackRock contiene la composizione di EXV6.DE al 31 agosto. La presa visione oggi e la data contabile non bastano a verificare quando la composizione fosse pubblica rispetto alla decisione di ottobre. La scheda VanEck consultata per VVSM.DE mostra i principali titoli al 31 ottobre. Servono serie europee con data di pubblicazione verificabile e copertura anche degli sfidanti. [Semestrale iShares](https://www.blackrock.com/de/professionelle-anleger/literature/interim-report/ishares-invag-de-interim-report-2026.pdf) · [Scheda VanEck](https://www.vaneck.com/at/en/library/fact-sheets/smh-fact-sheet.pdf)

## Verifica

Le 16 curve U44 per la protezione coincidono con U57 e U56, incluse le curve europee forward con le barre ricostruite senza LSEG. Altre 12 curve U44 coincidono nel test settimanale. I segnali di protezione sono invariati fino al cutoff in otto confronti con dati futuri troncati e la chiusura corrente perturbata. Ogni conto usa il motore di esecuzione U44 e riconcilia cassa e quantità. Il controllo a calendario sugli stessi mesi e il taglio costante calibrato sul periodo sono confronti retrospettivi. I risultati completi e il codice sono nella [cartella U58](README.md).
