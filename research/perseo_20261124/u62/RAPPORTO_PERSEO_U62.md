# Perseo · Review del modello sui tre panieri

**30 novembre 2026 · USA149, Europa165, Trade Republic1846**

**Mantengo U44 come riferimento operativo di ricerca.** Il ranking nativo ha selezionato una coppia storicamente superiore alla media dei candidati in tutti e tre i panieri. La precisione nell'ordinare A e B è molto più incerta. Gli stop con rientro hanno protetto tutti e tre i conti storici. La variante U62, provata con una sola regola comune, risparmia ordini ma peggiora sia le scelte sia il rendimento netto storico in ciascun paniere.

### Che cosa sanno prevedere i punteggi

Ogni mese acquisto virtualmente A e B con lo stesso capitale all'apertura, poi misuro il patrimonio all'apertura della rotazione successiva. La tabella riporta la differenza media mensile tra log-rendimenti lordi, in punti percentuali. Per la colonna A meno B confronto i due ETF individualmente. Le tre colonne rispondono a domande diverse.

| Decisioni da gennaio 2020 a giugno 2026 | Top 2 meno paniere osservabile | Top 2 meno posizioni 3–10 | A meno B |
|---|---:|---:|---:|
| USA149 | +2,49 (78 mesi) | +1,83 (78) | +1,46 (78) |
| Europa165 | +1,02 (76) | +0,98 (76) | +0,29 (76) |
| TR1846 | +1,01 (68) | +2,20 (46) | −1,62 (68) |

Il confronto con le posizioni 3–10 richiede le aperture di tutti e dieci gli ETF. Sui **46 mesi identici** disponibili nei tre mercati, il vantaggio del Top 2 è +2,22 punti negli USA, +0,83 in Europa e +2,20 su TR. Gli intervalli al 95% a blocchi sul campione di ciascun mercato sono [+0,52; +3,19], [+0,06; +1,93] e [−0,18; +4,93]. Per A meno B tutti e tre includono zero. Anche sull'intero ranking la correlazione media di Spearman fra punteggio nativo e rendimento futuro è modesta, rispettivamente +0,050, −0,005 e +0,026.

Il paniere di confronto equipondera gli ETF con storia sufficiente per il controllo U61 e prezzi osservati alle due aperture. La mediana storica degli ammissibili è 149, 149 e 831,5. In Europa il minimo è cinque. Su TR il confronto con il paniere intero diventa −0,26 punti al mese omettendo i tre mesi migliori. I risultati più convincenti riguardano la rosa USA. La copertura e la sensibilità agli episodi favorevoli abbassano la fiducia su TR. [Risultati mensili](results/MESI.csv) · [Intervalli e copertura](results/SINTESI_RANKING.csv) · [Stessi mesi](results/MESI_COMUNI.csv)

## Quanto aggiungono i livelli di portafoglio

Dal 2 gennaio 2020 al 1º luglio 2026. Ogni cella indica **CAGR / drawdown massimo**. I piani U44, inclusi pesi e rischio già incorporato, restano congelati. I passaggi successivi misurano l'effetto marginale di difesa macro, commissioni e infine stop con rientri, in quest'ordine. Il conto netto usa 15 pb per lato più un'unità monetaria per ordine.

| Portafoglio | USA149 | Europa165 | TR1846 |
|---|---:|---:|---:|
| Benchmark passivo locale | 15,34% / −32,05% | 14,81% / −33,69% | 14,81% / −33,69% |
| Target U44 e pesi, lordo | 49,11% / −52,33% | 32,25% / −33,85% | 32,95% / −46,89% |
| Con difesa macro, lordo | 51,99% / −31,88% | 29,40% / −27,91% | 33,35% / −40,06% |
| Con costi, prima degli stop | 46,64% / −32,49% | 25,10% / −28,16% | 28,25% / −40,38% |
| U44 completo | **47,16% / −22,35%** | **26,52% / −25,64%** | **28,71% / −26,95%** |

**Gli stop con rientro sono la protezione storica più coerente.** Riducono la profondità del drawdown di 10,14, 2,52 e 13,43 punti, con incrementi di CAGR di circa 0,52, 1,42 e 0,46 punti. La difesa macro riduce il drawdown in ciascun paniere, ma in Europa costa 2,85 punti di CAGR lordo. Il passaggio dai rendimenti lordi al netto prima degli stop costa da 4,30 a 5,35 punti annui.

**L'esecuzione conta soprattutto in Europa.** Con 30 pb, una seduta di ritardo, altri 100 pb sulle uscite in stop e una seduta aggiuntiva per confermare il rientro, il CAGR di U44 scende a 37,68%, 15,22% e 23,26%. Il drawdown arriva a −27,06%, −36,56% e −29,91%. Il confronto con SPY e con lo stesso S&P 500 quotato in EUR su EU e TR misura la crescita rispetto a un investimento passivo. Gli ETF tematici possiedono esposizioni diverse dal benchmark. I risultati annuali mostrano anche anni di sottoperformance, incluso il 2021 in tutti e tre.

**Che cosa aggiunge il veto U44 rispetto a U38.** Il conto storico guadagna 3,27 punti annui negli USA, 0,94 in Europa e 0,10 su TR. Il drawdown migliora di 4,14 punti negli USA e peggiora di 0,22 e 0,36 punti negli altri due. La scelta statunitense di EWZ nel marzo 2025 pesa molto sul vantaggio di drawdown. [Livelli e stress U44](results/LIVELLI_U44.csv) · [Confronto annuo con i benchmark](results/U44_E_BENCHMARK.csv) · [U45](../u45/RAPPORTO_PERSEO_U45.md) · [U46](../u46/RAPPORTO_PERSEO_U46.md)

## Quattro cicli successivi sullo stesso calendario

Dal **1º luglio al 2 novembre 2026**, alle aperture. La tabella usa rendimenti cumulati e drawdown. Il Top 2 locale è un conto ombra equiponderato con ribilanciamento mensile, 15 pb per lato e un'unità per ordine, senza difesa e stop. U44 riprende lo stato effettivo simulato il 1º luglio. La colonna finale comprende novembre parziale e specifica il termine diverso di ogni archivio.

| Paniere | U44 rendimento / MaxDD | Top 2 locale rendimento / MaxDD | Benchmark rendimento | U44 fino all'ultima apertura disponibile |
|---|---:|---:|---:|---:|
| USA149 | +3,85% / −20,76% | +3,00% / −18,46% | +2,19% | −12,41% al 25 novembre |
| Europa165 | +2,25% / −6,94% | +3,86% / −13,27% | +4,14% | −6,95% al 26 novembre |
| TR1846 | −11,29% / −18,93% | +7,54% / −24,52% | +4,14% | −10,91% al 13 novembre |

**Europa.** I titoli del piano U44 coincidono con i due locali in tutti e quattro i cicli. Congelando un 50/50 lordo sui medesimi ETF, il differenziale complessivo del conto U44 è −2,50 punti log. In settembre la gestione del portafoglio perde 6,46 punti log rispetto al target equiponderato e in ottobre ne recupera 6,50. Il minor drawdown sul periodo è misurabile. U53 e U44 chiudono identiche fino al 26 novembre in tutti gli stress, con due rientri e zero sostituzioni U53. L'evidenza europea sulla sostituzione resta interamente storica.

**Trade Republic.** Sostituendo il Top 2 locale con i componenti effettivi del piano U44 ed equiponderandoli, il differenziale cumulato è **−20,84 punti log**. Passare da questi target equiponderati al conto U44 effettivo aggiunge **+0,62 punti log**. In rendimenti cumulati ordinari, il Top 2 locale lordo dà +8,57%, il target U44 equiponderato −11,85% e il conto completo −11,29%. La composizione costa 9,30 punti in luglio, 12,69 in agosto e 5,73 in settembre, ma recupera 6,89 in ottobre. Agosto include tre strumenti a causa del ripiego parziale sul benchmark. Anche nei soli tre mesi con esattamente due, lo scarto di composizione è −8,14 punti log. La scomposizione dipende dal riferimento equiponderato. Comprende la conversione delle esposizioni e il ripiego sul benchmark. I prezzi TR sono proxy Xetra.

**USA.** Nei quattro cicli U44 supera di 0,85 punti il conto ombra e subisce un drawdown più profondo. Fino al 25 novembre il veto interviene due volte, conservando temporaneamente USO e ICLN. Nessuna nuova sostituzione con uno sfidante verifica la capacità di sceglierlo. Nei quattro cicli il Top 2 locale supera il paniere largo nei tre mercati, ma è inferiore alla media delle posizioni 3–10 negli USA e in Europa. Sono gli stessi mesi già esaminati dalle versioni precedenti. [Rendimenti per ciclo](results/CONFRONTO_LUGLIO.csv) · [Attribuzione EU e TR](results/ATTRIBUZIONE_REPLICA.csv) · [U44 USA](../u44/RAPPORTO_PERSEO_U44.md) · [U56 Europa](../u56/RAPPORTO_PERSEO_U56.md) · [U59 TR](../u59/RAPPORTO_PERSEO_U59.md)

## Prova U62 · Mantenere chi resta nei primi quattro

Ogni mese mantengo i precedenti titolari ancora nella Top 4 e completo i due posti seguendo la graduatoria corrente. Stesse soglie e stesso calendario in ciascun paniere. Le scelte usano soltanto punteggi disponibili prima dell'apertura e i target precedenti. Il protocollo è stato pubblicato prima di calcolare U62. L'ipotesi di una soglia diversa per comprare e mantenere ha un precedente nella letteratura sui costi di negoziazione. [Protocollo](PROTOCOLLO.md) · [Novy-Marx e Velikov](https://www.nber.org/papers/w20721)

| Storico, U62 meno Top 2 | USA149 | Europa165 | TR1846 |
|---|---:|---:|---:|
| Coppia, punti log al mese | −0,31 | −0,31 | −0,57 |
| A / B, punti log al mese¹ | +0,24 / −0,91 | +0,22 / −0,88 | −0,04 / −1,16 |
| Vittorie nei mesi con coppia diversa e prezzi completi | 11/28 | 7/22 | 3/13 |
| Coppia con una seduta di ritardo | −0,62 | −0,33 | −0,60 |
| Coppia omettendo i tre mesi migliori | −0,70 | −0,49 | −0,74 |
| Ordini, Top 2 → U62 a 15 pb | 275 → 246 | 259 → 239 | 299 → 286 |
| CAGR netto, Top 2 → U62 a 15 pb | 43,88% → 39,53% | 20,18% → 16,37% | 13,03% → 5,71% |

¹ A e B indicano l'ordine di score corrente dei due nomi selezionati. Lo spostamento tra slot influenza le colonne individuali. Il confronto della coppia è insensibile a tale rietichettatura.

L'intervallo storico a blocchi del differenziale della coppia include zero in tutti e tre i mercati. Il rendimento netto resta peggiore anche a 30 pb, con scarti di −3,34, −3,21 e −6,78 punti di CAGR. Da luglio a ottobre il vantaggio lordo nominale è +0,14 punti log al mese negli USA, +0,16 in Europa e zero su TR, dove le scelte coincidono sempre. Con una seduta di ritardo diventa −0,97, −0,06 e zero.

Il conto ombra rinvia un ribilanciamento fino a un'apertura comune realmente osservata. Su TR ci sono 12 rinvii storici, fino a 20 sedute, e 257 giorni del controllo con almeno un titolo posseduto valorizzato all'ultima apertura disponibile. Il confronto dei prezzi mensili esatti scarta invece i cicli non osservabili e conserva 68 mesi TR. Entrambi i metodi danno lo stesso segno. **U62 resta esclusa.** [Conti ombra](results/CONTI_OMBRA.csv) · [Graduatorie e confronti](results/SINTESI_RANKING.csv)

## Quali idee conservare e dove cercare il miglioramento

| Filone | Esito dei test | Conseguenza |
|---|---|---|
| Trasferimento USA verso il paniere locale, U20 e U38 | Ha dato valore nello sviluppo. Su TR le esposizioni effettive e il benchmark di ripiego hanno penalizzato tre degli ultimi quattro cicli. | Misurare sul titolo effettivamente comprabile il guadagno atteso rispetto all'alternativa locale. |
| Numero di titoli, U46–U47 | Quattro titoli aiutano il motore U46. Aggiungerne due a U44 riduce il CAGR su tutti e tre. | La diversificazione dipende dal ranking e dai pesi di partenza. |
| Ranking di A e B, U48–U52 | Più riaddestramenti, confronti fra coppie, consenso internazionale e sostituzioni apprese producono pochi cambi o instabilità all'avvio. | Misurare il contributo sui mesi in cui i due metodi scelgono davvero nomi diversi. |
| Stop e rientro, U53–U56 | Il rientro su un ETF simile aiuta solo l'Europa storica. I ritardi sul rimbalzo cedono sotto stress. | Conservare gli stop come controllo comune. Lasciare U53 in osservazione. |
| ETF Trader V2, U57–U59 | Stage19 perde il vantaggio USA con una seduta di ritardo. La debolezza diffusa manca il ribasso europeo. La revisione a calendario perde altri 6,61 punti su TR fino al 13 novembre. | Usare questi segnali come confronti per distinguere timing e selezione. |
| Continuità e momentum residuo, U60–U61 | Per A USA l'incremento di CAGR U60 emerge solo dopo stop e rientri. L'indizio positivo per B USA deriva da sette cambi. U61 batte il momentum semplice e perde contro il Top 2 nativo in tutti i panieri. | Il valore predittivo di una sostituzione richiede margine lordo su date appaiate. |

**La diagnosi suggerisce di confrontare due esposizioni concretamente acquistabili.** A ogni disaccordo fra piano e Top 2 locale, fissare prima della decisione il titolare, l'alternativa locale e l'orizzonte. Confrontarli a capitale uguale. Negli USA il concorrente è il titolare del piano contro il candidato locale, in EU/TR è la destinazione effettiva, incluso il ripiego quando previsto. Una stima unica può usare il divario dei punteggi locali e l'errore di replica già osservabile. Addestramento su altri panieri e soli esiti già maturati, test cronologico sul paniere escluso, registrazione delle decisioni future e controllo di concentrazione per data ed esposizione.

**Perché evitare una sostituzione generalizzata.** Nei mesi storici misurabili con una coppia U44 diversa dal Top 2 nativo, U44 supera il locale in media di +0,26 punti log negli USA (14 mesi), +0,49 in Europa (38) e +0,47 su TR (51). Omettendo i tre casi migliori di ciascun paniere i vantaggi diventano −2,51, −0,20 e −0,62. I panieri condividono esposizioni e gli stessi shock. Quattro mesi riutilizzati consentono una diagnosi del meccanismo e lasciano aperta la generalizzazione. La parola “causale” qui significa eseguibile sulle informazioni disponibili in quel momento. L'effetto economico strutturale del segnale richiederebbe un disegno ulteriore.

[Scelte storiche a confronto](results/TITOLARI_STORICI.csv) · [Matrice delle versioni precedenti](../riesame_20261129/MATRICE_VERSIONI.md) · [Attribuzione U60](../u60/RAPPORTO_PERSEO_U60.md) · [Verifica U61](../u61/RAPPORTO_PERSEO_U61.md) · [Dati, codice e riproduzione](README.md)

## Il disaccordo col ranking locale si riconosce in anticipo?

**Ho verificato anche una regola comune derivata dalla review.** Quando il piano U44 e il Top 2 differiscono, conto quanti dei due titolari del piano sono ancora nei primi dieci locali. Cerco soltanto mesi precedenti della stessa classe negli altri due panieri. La coppia locale subentra se ci sono almeno dodici mesi distinti e il suo vantaggio mediano storico supera 30 pb. Il modello usa esiti già maturati e ignora tutta la storia del mercato su cui decide. I due ETF titolari sono congelati per misurare il solo valore della scelta. Il protocollo precede il calcolo di questa regola, ma ne conoscevamo già il contesto e l'esito dei quattro cicli recenti. [Protocollo supplementare](PROTOCOLLO_SCELTA_LOCALE.md)

| Storico a esecuzione ordinaria | USA149 | Europa165 | TR1846 |
|---|---:|---:|---:|
| Mesi con due coppie misurabili | 71 | 44 | 52 |
| Cambi decisi / con prezzi completi | 1 / 1 | 0 / 0 | 11 / 8 |
| Successi nei cambi misurabili | 0/1 | — | 3/8 |
| Vantaggio lordo medio su tutti i mesi misurabili | −0,14 pp | 0,00 pp | −0,67 pp |
| Vantaggio lordo medio nei soli cambi misurabili | −9,92 pp | — | −4,36 pp |

Nell'estensione da luglio la regola non interviene in nessun paniere. Su TR i due titolari sono entrambi fuori dalla Top 10 in luglio, settembre e ottobre. Per questa situazione le altre due piazze insieme forniscono soltanto **sei mesi distinti** di precedenti maturi al 1º luglio. In agosto il piano TR include tre strumenti. Ridurre ora il minimo di dodici mesi significherebbe adattare la regola ai casi che l'hanno motivata.

C'è anche una sensibilità diretta all'apertura. Sui tre cicli TR con due titolari, scegliere sempre il locale avrebbe dato **+2,71 punti log al mese** rispetto a mantenere la coppia U44. Con acquisto e vendita una seduta dopo, lo stesso confronto dà **−1,01 punti**. Il forte scarto aggregato dei quattro cicli documenta dove U44 ha perso valore. La sola posizione nella graduatoria locale non fornisce un criterio trasferibile per anticipare quei casi.

**Decisione finale.** Mantengo U44, i due slot e gli stop come base di confronto. Escludo sia la permanenza nella Top 4 sia questo passaggio condizionale al Top 2 locale. Il candidato informativo ancora da verificare è l'errore di replica misurato *prima* della decisione, soprattutto quando il piano introduce un terzo strumento o ripiega sul benchmark. La verifica dovrebbe distinguere la bontà dell'esposizione USA dalla fedeltà dell'ETF acquistabile e dalla gestione di portafoglio successiva. [Decisioni e storico disponibile](results/SCELTA_LOCALE_MESI.csv) · [Sintesi della verifica](results/SINTESI_SCELTA_LOCALE.csv)
