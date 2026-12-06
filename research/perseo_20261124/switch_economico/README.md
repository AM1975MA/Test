# Perseo · Quanto vale sostituire un ETF e quando tentarlo

Il test mantiene U109 come riferimento. Tra il 2 gennaio 2020 e il 2 novembre 2026 la nuova regola genera un solo cambio, su Trade Republic, e ne riduce il CAGR netto dal 25,57% al 24,97%. La diagnosi suggerisce di prevedere prima la perdita relativa di ciascuna posizione in portafoglio. Negli USA e in Europa questo spiega la parte maggiore del valore dei cambi favorevoli. Su TR conta di più anche l'identità di chi subentra. Lo studio è retrospettivo.

[Protocollo fissato prima del replay](PROTOCOLLO.md) · [Diagnosi di partenza](../diagnosi_coppia_20261206/README.md) · [Risultati completi, decisioni e NAV](risultati.zip)

## Il limite economico del precedente elenco U94

Per ciascuna proposta già registrata si confrontano la coppia di apertura immutata e il cambio della gamba di peso minore fino all'apertura della rotazione successiva. Nella variante semplificata si investono 10.000 unità, si vende tutta la quota uscente e si usa il ricavo netto per comprare la nuova. Con peso originale w, costo proporzionale f = 0,0015 per lato e ticket T = 1, il peso effettivo investito nel nuovo ETF è (w(1−f)−2T/10.000)/(1+f). Il capitale dell'altra gamba rimane investito. Si contano i costi di acquisto e vendita dovuti alla sostituzione. Questa attribuzione usa due posizioni acquistate e mantenute nell'intervallo. Stop, aggiornamenti intermedi e commissioni sulle successive decisioni vengono gestiti nel replay U109, che è un conto distinto.

Per un’opportunità, s = log(V_cambio / V_tieni). Si sommano separatamente i vantaggi positivi e i valori assoluti delle perdite, dividendo per la durata totale in anni. Se il filtro intercetta una quota a del **valore** dei vantaggi e una quota b del **valore** delle perdite, il contributo logaritmico annuo è aG − bL. L'identità tiene conto dell'entità di ogni episodio. La frequenza di pareggio riportata sotto presuppone che guadagno medio e perdita media per cambio restino ai valori osservati: p* = perdita media / (guadagno medio + perdita media).

| Paniere | Cambi netti favorevoli | Frequenza di pareggio | G, punti log annui | L, punti log annui | Punti log annui per portare U109 al 30% |
|---|---:|---:|---:|---:|---:|
| USA | 34/79 (43,0%) | 52,2% | 13,53 | 19,58 | Obiettivo già superato |
| Europa | 31/76 (40,8%) | 58,7% | 5,79 | 11,93 | 8,13 |
| TR | 20/57 (35,1%) | 65,7% | 3,84 | 13,63 | 3,47 |

Su TR due ulteriori proposte non hanno entrambi i prezzi necessari. Gli 88 confronti lordi positivi del lavoro precedente diventano 85 positivi dopo i costi modellati. In Europa il potenziale osservato di questa specifica lista a un terzo non copre il divario verso il 30%. Su TR richiederebbe il 90,3% di tutto il valore dei cambi favorevoli se il filtro evitasse il 100% del valore delle perdite. Il confronto con l'obiettivo è un confronto d'ordine di grandezza fra portafogli differenti. Il motore operativo U109 ha stop e operazioni intramensili.

## Una nuova lista: separare la scelta di chi esce da quella di chi entra

Per ogni coppia U109 si seleziona un candidato esterno ai due cluster usando forza relativa, forza recente e conferma delle altre famiglie del suo cluster. Il modello considera separatamente la sostituzione di A e quella di B. Entrambe conservano il peso della gamba uscente. Qui l'orizzonte termina alla prossima decisione U109, compresi gli aggiornamenti intramensili. Il confronto fra le due azioni usa solo rotazioni con entrambe ammesse, entrambi gli esiti osservabili e pesi ordinari diversi.

| Paniere | Rotazioni appaiate | Potenziale ex post, solo gamba leggera | Potenziale ex post, scelta di A o B | Quota del beneficio legata a chi esce (benchmark / famiglia mediana) |
|---|---:|---:|---:|---:|
| USA | 74 | 9,80 | 25,34 | 90% / 89% |
| Europa | 79 | 6,62 | 13,56 | 80% / 74% |
| TR | 75 | 10,71 | 25,99 | 59% / 55% |

I due potenziali sono punti logaritmici per anno calcolati scegliendo a posteriori solo le operazioni favorevoli. Esprimono il valore di informazioni perfette sulla lista osservata. Non sono CAGR della strategia. La colonna finale si riferisce ai soli episodi positivi selezionati a posteriori e al rendimento relativo, anche quando tutti i titoli coinvolti salgono.

La scomposizione è esatta nel conto a due gambe. Fra il valore finale della coppia tenuta e quello del cambio si interpone il valore ipotetico di una coppia che mantenga l'altra gamba e assegni il peso della gamba uscente al benchmark, senza costo intermedio. Il logaritmo del rapporto cambio/tenuta è la somma dei logaritmi benchmark/tenuta e cambio/benchmark. Per convenzione, tutti i costi del cambio sono nella seconda componente. I benchmark nativi sono SPY, EXSA.DE e IE00B5BMR087 rispettivamente per USA, Europa e TR. La verifica alternativa usa la mediana dei rendimenti delle famiglie con entrambe le aperture misurabili nella rosa della rotazione.

Scegliere ex post fra due uscenti favorisce meccanicamente il titolo che ha deluso di più. Limitandosi a priori alla gamba pesante, il contributo di uscita rispetto ai benchmark resta 81% USA, 74% Europa e 54% TR; con la mediana locale scende rispettivamente a 80%, 70% e 47%. Limitandosi alla gamba leggera i contributi rispetto agli indici sono 84%, 64% e 41%. In Europa e negli USA l'indicazione persiste. Per TR la conclusione dipende dalla gamba e dal confronto.

## Risultato causale sul conto completo

Dopo almeno 24 mesi storici una regressione comune ai tre panieri stima il vantaggio netto atteso. Ogni data utilizza solo etichette già concluse e ogni mese di formazione pesa uno. La regola opera se la migliore stima supera un errore standard raggruppato per mese. I dettagli di variabili e penalizzazione sono nel protocollo. Le etichette usano il confronto netto semplificato, il replay usa stop, aggiornamenti, dati osservabili e commissioni effettive. Il primo periodo di formazione resta incluso nel CAGR dal 2020.

| Paniere | Cambi | CAGR U109 → variante | Drawdown U109 → variante |
|---|---:|---:|---:|
| USA | 0 | 44,53% → 44,53% | −27,79% → −27,79% |
| Europa | 0 | 19,85% → 19,85% | −27,12% → −27,12% |
| TR | 1 | 25,57% → 24,97% | −25,96% → −25,96% |

Il cambio TR avviene il 4 agosto 2026. A costi variabili doppi il CAGR TR scende dal 19,74% al 19,17%, con un'apertura di ritardo dal 27,34% al 27,12% e togliendo il 2025 dal 20,98% al 20,31%. La correlazione di rango fra previsione e vantaggio realizzato della migliore alternativa prevista, nelle decisioni valutabili successive all'avvio del modello, è 0,03 USA, 0,05 Europa e −0,02 TR. Considerando soltanto le stime positive, prima del margine prudenziale, il vantaggio logaritmico medio del conto semplificato resta negativo in tutti e tre i panieri.

La NAV di controllo e gli ordini del caso base coincidono con gli archivi U109 entro le tolleranze numeriche. Ripetendo il calcolo fino al 14 giugno 2024 si riproducono le decisioni, gli ordini e la NAV del tratto comune. Il massimo errore assoluto di NAV rispetto ad archivio o prefisso è inferiore a 0,000001 unità. Le prove sono eseguite su un periodo già studiato e il catalogo storico conserva i limiti U109 sulla disponibilità passata degli strumenti.

Come verifica esplorativa successiva, si è osservata la forza relativa delle prime cinque sedute. Se positiva, si è scelto il cambio con il maggiore vantaggio iniziale ed è stato misurato solo il tratto dall'apertura della sesta seduta alla decisione ordinaria seguente. Il vantaggio logaritmico netto medio per segnale osservabile è −0,38% USA (39 casi), −0,77% Europa (41) e −0,62% TR (37). Questi valori sono del confronto semplificato, prima degli stop. Una conferma di prezzo di una settimana, su questa lista, non risolve il problema.

## Esperimento che merita priorità

Stimare per ogni ETF già detenuto quanto si guadagna o si perde lasciandolo in portafoglio rispetto a un riferimento acquistabile del suo cluster o alla liquidità. Le due alternative hanno funzioni distinte: il riferimento misura deterioramento relativo, la liquidità misura deterioramento assoluto. Nei replay confrontarle separatamente a mantenimento, dalla stessa chiusura, con stessi pesi, stop e costi. Per il primo modello bastano perdita di forza rispetto ai pari, variazione della pendenza relativa e diffusione del calo nel cluster. Usare le storie delle altre famiglie per addestrare, trattando i mesi come blocchi e verificando con i dati noti a ogni data. Misurare il valore delle perdite evitate e quello dei rialzi persi con le uscite anticipate, insieme al CAGR netto. Soltanto se il segnale di uscita crea valore, confrontare nuovamente le destinazioni della quota liberata.

## Riproduzione

Preparare gli input seguendo U110 ed estrarre i CSV dell'archivio della diagnosi precedente in una directory DIAGNOSI. Esportare PERSEO_WORK alla directory contenente le barre corrette e i file full/prefix U110. INPUT_PERSEO indica la directory degli archivi storici. Eseguire dalla directory del presente studio.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for mercato in USA EU TR; do
  python studio.py prepare --market "$mercato" --archive "$DIAGNOSI"
done
python studio.py fit
for mercato in USA EU TR; do
  python studio.py replay --market "$mercato" --inputs "$INPUT_PERSEO"
done
python sintesi.py
```
