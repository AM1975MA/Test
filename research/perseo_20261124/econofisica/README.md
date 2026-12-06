# Perseo · Quanto vale l’econofisica per la scelta di due ETF?

**6 dicembre 2026.** Fra le sei varianti provate, il segnale più interessante riguarda il peso relativo dei due ETF in Europa. Il trend a tre orizzonti porta il CAGR netto dal **19,85% al 21,73%** con drawdown quasi identico. Il vantaggio sopravvive nei sottoperiodi e con costi maggiori. L’intervallo simultaneo include zero. Negli USA la stessa regola perde rendimento. Su Trade Republic (TR) lo migliora, con un drawdown peggiore di 3,75 punti. U109 resta il riferimento.

## Risultati dei conti

Dal 2 gennaio 2020 all’apertura del 2 novembre 2026. 82 intervalli mensili per conto. Ogni cella indica **CAGR netto / massimo drawdown alle aperture**. Il costo simulato è 15 punti base per lato più un’unità monetaria per ordine. Capitale iniziale 10.000 in USD negli USA e in EUR negli altri due conti. Rendimenti prima delle imposte.

| Regola | USA | Europa | TR |
|---|---:|---:|---:|
| U109, controllo | 44,53% / −27,79% | 19,85% / −27,12% | 25,57% / −25,96% |
| Trend a 3, 6 e 12 mesi | 42,94% / −27,79% | 21,73% / −27,12% | 27,54% / −29,71% |
| Riduzione del rischio multiscala | 38,99% / −27,05% | 17,94% / −27,39% | 24,19% / −25,96% |
| Riduzione con varianza a 21 sedute | 41,60% / −23,30% | 17,58% / −24,78% | 23,73% / −25,96% |
| Trend con riduzione del rischio | 37,44% / −27,05% | 19,69% / −27,40% | 26,17% / −29,26% |
| Sostituzione da segnale degli altri ETF | 44,22% / −21,44% | 19,57% / −28,74% | 20,98% / −31,18% |
| Sostituzione da momentum proprio | 44,26% / −26,51% | 14,76% / −24,08% | 24,16% / −25,96% |

Il controllo replica gli stessi ordini a costo standard e le NAV U109 nei tre scenari. Lo scarto monetario massimo dalla NAV archiviata è inferiore a 0,00000005. Troncando le fonti e ricalcolando fino al 14 giugno 2024 si ritrovano segnali, ordini eseguibili e patrimonio sul tratto comune. Il maggior errore di riconciliazione del patrimonio a partire dagli ordini è inferiore a 0,000000001.

## 1. Quale dei due ETF merita i due terzi?

Per ogni piano calcoliamo gli incrementi della differenza dei log-prezzi A e B. Sommiamo gli incrementi a 63, 126 e 252 sedute e dividiamo ogni somma per la radice della somma degli scarti quadratici nel medesimo orizzonte. Facciamo la media delle tre tangenti iperboliche per limitare il peso di un singolo orizzonte molto forte. Il segno individua la gamba a cui assegnare i due terzi quando entrambe sono attive. Il peso ordinario copre i casi con storia insufficiente. L’ordine usa soltanto dati disponibili alla chiusura precedente.

| Differenza di CAGR del trend rispetto a U109, in punti | USA | Europa | TR |
|---|---:|---:|---:|
| Intero periodo | −1,59 | +1,88 | +1,98 |
| Prima del 2024 | −0,82 | +1,00 | +0,97 |
| Dal 2024 | −2,88 | +3,26 | +4,01 |
| Esclusi gli intervalli iniziati nel 2025 | −2,14 | +1,69 | +1,40 |
| Costi variabili a 30 punti base per lato | −1,48 | +1,91 | +1,87 |
| Una apertura di ritardo | −1,32 | +2,41 | +1,85 |

Il differenziale medio mensile di crescita logaritmica è −9,2 punti base negli USA, +13,0 in Europa e +13,0 su TR. Gli intervalli simultanei al 95% sono rispettivamente [−30,6; +12,2], [−11,3; +37,3] e [−16,4; +42,4] punti base. Togliendo a posteriori il singolo mese migliore, resta un vantaggio cumulato di 6,80 punti log in Europa e 6,20 su TR. Questa è una diagnosi di concentrazione.

Fra i piani con segnale e prezzi di apertura verificabili, il peso cambia in **8 su 82** negli USA, **16 su 76** in Europa e **14 su 92** su TR. In questi episodi la coppia teorica comprata e tenuta fino al piano successivo guadagna rispettivamente in 4, 10 e 9 casi rispetto alla coppia ai pesi originari. Le date dei piani possono cadere all’interno del mese. Questa misura della scelta dei pesi prescinde dagli stop e dalle commissioni, entrambi applicati nel conto principale.

**Quanto margine riguarda i soli pesi?** Abbiamo calcolato anche il limite retrospettivo di una coppia sempre investita sui singoli intervalli con entrambe le aperture valide. In ogni piano un osservatore che conosce il futuro sceglie la migliore ripartizione tra un terzo/due terzi, due terzi/un terzo e il peso ordinario. La somma dei vantaggi logaritmici sul peso ordinario, divisa per gli anni coperti, vale 17,03 punti log annui negli USA (82 intervalli), 8,46 in Europa (80) e 15,13 su TR (103). Questo limite descrive la sola coppia teorica, prima di protezioni, costi e giornate in liquidità. Non è un rendimento ottenibile né un limite numerico per il conto nativo.

## 2. Quanto vale prevedere la volatilità?

Sulla coppia ai pesi originari, una regressione ispirata al modello HAR combina le medie dei rendimenti quadratici a 1, 5 e 21 sedute e la quota delle oscillazioni negative a cinque sedute. Ogni stima usa fino a 156 finestre disgiunte già concluse e almeno 52 complete. La previsione riguarda il secondo momento medio delle cinque sedute successive. Il modello lavora sui rendimenti da chiusura a chiusura. I lavori accademici sulla volatilità realizzata impiegano anche dati intragiornalieri. Nel conto si moltiplica la quota rischiosa per il minimo fra uno e la radice del rapporto tra secondo momento passato a 126 sedute e secondo momento previsto. Il resto passa alla cassa. Quando manca un input obbligatorio il conto mantiene la quota ordinaria.

| Accuratezza rispetto alla media semplice a 21 sedute | USA | Europa | TR |
|---|---:|---:|---:|
| Finestre valutabili disgiunte | 296 | 263 | 253 |
| Differenza media di perdita QLIKE, più bassa è migliore | −0,0027 | −0,0239 | −0,1017 |
| Intervallo puntuale al 95%, blocchi di 6 osservazioni | [−0,0618; +0,0754] | [−0,0971; +0,0703] | [−0,2066; −0,0156] |
| Ordini U109 → regola multiscala | 618 → 911 | 446 → 650 | 623 → 852 |

Per previsione v e realizzazione y, la perdita usata è log(v)+y/v. La diagnosi include solo le origini con entrambe le previsioni, conserva cinque sedute future interamente osservate e ammette una sola origine per tratto sovrapposto. Gli intervalli della previsione sono puntuali e i tre panieri condividono esposizioni.

Su TR la previsione migliora questa misura e il CAGR del conto scende da 25,57% a 24,19%. La scomposizione esatta dei log-rendimenti giornalieri del conto attribuisce +28,33 punti log cumulati alle perdite attenuate e −35,86 ai guadagni ridotti. Per ogni conto si sommano separatamente le parti negative e positive di ogni rendimento netto giornaliero e si sottraggono le analoghe somme U109. Il saldo riconcilia il rapporto fra i patrimoni terminali e comprende anche gli effetti degli ordini. La volatilità prevista, da sola, non identifica i periodi in cui convenga vendere.

## 3. Gli altri ETF anticipano una rotazione?

La terza prova usa matrici casuali per distinguere il movimento comune del paniere dai modi di correlazione che rimangono al di sopra di una soglia di rumore. Ogni mese si prende un rappresentante negoziabile per famiglia. Per ogni piano U109 si stima la matrice sui 126 rendimenti precedenti alla finestra del segnale, con normalizzazione per ETF. Si scarta il primo autovettore, si conservano quelli sopra la soglia (1+√(N/126))². Per il titolo i si proietta il momentum normalizzato degli altri ETF nelle ultime 21 sedute su questi modi, escludendo dal punteggio il contributo diretto del titolo i. La soglia è un’approssimazione sotto indipendenza. Correlazioni, dati mancanti e volatilità variabile limitano la sua interpretazione. I modi empirici possono riflettere anche geografia e fattori di stile.

Sostituiamo la gamba più leggera solo se il suo segnale è negativo e il miglior candidato idoneo ha segnale positivo. Conserviamo il peso della posizione, l’altra gamba e i veti della strategia. Il controllo DIRETTO usa la stessa procedura con il solo momentum proprio. Lo storico degli ISIN cessati e dell’idoneità completa passata su TR conserva i limiti documentati nel progetto.

| Segnale collettivo | USA | Europa | TR |
|---|---:|---:|---:|
| Media delle correlazioni di rango per data | 0,032 | 0,056 | 0,023 |
| Proposte / cambi accettati | 37 / 33 | 39 / 37 | 62 / 58 |
| Cambi con due esiti osservabili | 33 | 35 | 57 |
| Sostituto migliore fra questi | 17 | 22 | 27 |
| Vantaggio medio della gamba quando vince | +7,53% | +3,44% | +3,20% |
| Svantaggio medio della gamba quando perde | −9,63% | −6,08% | −5,51% |
| Frequenza minima di successo a questi importi, prima dei costi | 56,1% | 63,8% | 63,3% |

**Il caso europeo spiega il problema.** Fra le aperture degli estremi del piano la scelta è corretta in 22 casi su 35 (62,9%). Con vincite medie G=3,44% e perdite medie L=6,08%, il pareggio aritmetico richiede p=L/(G+L)=63,8% già prima dei costi. Il differenziale medio osservato della gamba è −0,09%. Si confrontano i soli cambi con entrambe le quotazioni osservate. Sul conto nativo con stop ed effettive quantità il CAGR è 19,57%, contro 19,85%. Il controllo del solo momentum scende al 14,76%. Il vantaggio della componente collettiva rispetto al momentum diretto è reale nello storico europeo, ma il riferimento da battere è il 19,85% di U109.

Negli USA il segnale collettivo è interessante per un diverso obiettivo. Un CAGR del 44,22% si accompagna a un drawdown del −21,44%, contro il 44,53% e il −27,79% di U109. Il vantaggio di CAGR è negativo sul periodo intero e cambia segno fra i due sottoperiodi. Su TR la stessa sostituzione perde 4,59 punti di CAGR e peggiora il drawdown di 5,22 punti.

## Dove cercare il prossimo incremento

Per passare dal CAGR di U109 al 30% occorrono in media **67,8 punti base log al mese in Europa** e **28,9 su TR**, secondo log(1,30/(1+CAGR))/12. I pesi multiscala ne hanno recuperati circa 13 in entrambi i mercati. Il conto europeo richiede un progresso nella scelta delle esposizioni o nella gestione delle perdite più costose. Il vantaggio storico dei soli pesi è ancora incerto.

La prossima previsione da validare è l’**extra-crescita netta della sostituzione**, con la distribuzione separata delle vincite e delle perdite. Per ogni confronto candidato/titolare ripartire dallo stesso capitale, dagli stessi stop e dalle stesse altre posizioni. Il bersaglio è la differenza fra i logaritmi dei patrimoni dopo l’esecuzione, i costi e il successivo ripristino. Usare il segnale collettivo per proporre un confronto ed esplicitare la grandezza delle perdite potenziali prima di autorizzare il cambio. Per una semplificazione a costo c e payoff aritmetici G e L, serve p>(L+c)/(G+L). Tarare sul solo passato maturato, con pooling prudente fra famiglie e date. Congelare questa versione e registrare il confronto sulle rotazioni successive. Il 63,8% deriva dagli esiti europei già osservati e non può fungere da soglia prospettica stimata indipendentemente.

## Validazione, fonti e riproduzione

Il primo protocollo è stato fissato prima di calcolare gli esiti delle quattro varianti sui pesi e sul rischio. Il secondo è stato fissato dopo quei risultati e prima di calcolare i nuovi segnali sugli ETF affini. Le 12.000 repliche di bootstrap circolare estraggono gli stessi blocchi di sei mesi per tutti i mercati e le varianti. L’intervallo simultaneo usa il 95° percentile del massimo assoluto dei differenziali centrati e standardizzati. I risultati con 12 e con 18 confronti sono inclusi. Questa correzione riguarda le prove qui registrate. Lo storico del progetto è stato studiato ripetutamente. Servono osservazioni successive per verificare la tenuta su dati nuovi. Nessuna variante soddisfa i requisiti comuni dei tre conti.

- [Sintesi in PDF](Perseo_econofisica.pdf)
- [Rassegna ragionata e fonti primarie](LETTERATURA.md)
- [Protocollo su pesi e rischio](PROTOCOLLO.md) · [Protocollo sulla componente collettiva](PROTOCOLLO_SETTORI.md)
- [Tutti i risultati numerici, le NAV, gli ordini e le previsioni](risultati.zip) · [CAGR, drawdown e costi](sintesi.csv) · [Risultato per ogni cambio settoriale aggregato per mercato](diagnosi_settori.csv)
- [Preparazione dei dati U110](../u110/README.md) · [Hash SHA-256 degli archivi](FONTI.sha256)

Per riprodurre, preparare le barre e i file full/prefix con U110. Usare Python, NumPy, pandas e SciPy. Impostare PERSEO_WORK alla directory dei file preparati e INPUT_PERSEO alla cartella degli archivi. PERSEO_PROJECT è opzionale se si usa la struttura Git originale. Dalla directory di questa ricerca:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for mercato in USA EU TR; do
  python replay.py "$mercato" "$INPUT_PERSEO" risultati
  python settori.py "$mercato" "$INPUT_PERSEO" risultati
done
python analisi.py risultati
```
