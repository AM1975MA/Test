# Perseo · Quanto costa sostituire l’ETF già in portafoglio?

**6 dicembre 2026.** Il limite più visibile è nella scelta dei sostituti. Sui 125 confronti con entrambi i rendimenti osservabili, la procedura settoriale propone un ETF che conclude nel miglior decile in **13 casi (10,4%)**. L’ETF che si voleva vendere ci finisce **29 volte (23,2%)**. Nei medesimi panieri una scelta uniforme fra le alternative avrebbe prodotto in media 12,93 presenze. L’analisi riguarda i giorni in cui il generatore ha proposto un cambio. U109 resta il riferimento.

## Come abbiamo contato i vincitori

A ogni piano si usa il paniere registrato nell'esperimento precedente, con un rappresentante per famiglia e un cluster distinto da quello della gamba mantenuta. Si classificano i rendimenti dalla prima apertura eseguibile all’apertura del piano successivo. Servono almeno dieci famiglie osservabili e le quotazioni sia del titolare sia del candidato. Si prende il decile superiore arrotondando il numero di posti verso l’alto e includendo i pari merito. I due ETF confrontati hanno superato le verifiche di ammissibilità. Gli altri componenti servono per definire la graduatoria e il riferimento casuale, prima dell’eventuale controllo della riserva su ciascuna coppia. La graduatoria riguarda la gamba prima di costi e stop.

| Paniere | Confronti | Sostituto nel miglior decile | Titolare nel miglior decile | Presenze attese da una scelta casuale |
|---|---:|---:|---:|---:|
| USA | 33 | 4 | 8 | 3,53 |
| Europa | 35 | 3 | 6 | 3,68 |
| TR | 57 | 6 | 15 | 5,72 |
| Tutti | 125 | **13** | **29** | **12,93** |

In quattro episodi entrambi finiscono nel decile migliore. In altri nove ci entra solo il candidato, in 25 solo il titolare. La differenza appaiata è **−12,8 punti percentuali**, con intervallo esplorativo al 95% da **−19,6 a −5,7 punti**. Abbiamo ricampionato 12.000 volte blocchi circolari di sei mesi comuni ai mercati e ricalcolato il rapporto sulle proposte estratte. Escludendo il 2025 la differenza vale −12,4 punti. Limitandosi a USA ed Europa, per ridurre la sovrapposizione con TR, vale −10,3 punti. Questo controllo descrittivo è stato formulato dopo i test economici.

## Il vantaggio economico di ogni sostituzione

Per ognuna delle 128 proposte settoriali ammesse abbiamo confrontato due percorsi che partono dalle stesse posizioni e dallo stesso capitale U109. Nel primo il piano ordinario prosegue. Nel secondo cambia solo la gamba più leggera. Al piano ordinario seguente ripristiniamo la coppia e valutiamo i due patrimoni alla successiva apertura locale. Rientrano nel confronto gli stop effettivi, i costi della scelta e quelli del ripristino. Il bersaglio è il logaritmo del rapporto fra i due patrimoni. **127 proposte hanno un esito maturo.** L’ultima europea è del 2 novembre 2026, data finale del conto.

La previsione impiega soltanto esiti conclusi prima del giorno dell’ordine. Le quattro caratteristiche sono il differenziale di segnale del gruppo, il differenziale di momentum dei due ETF, la variazione della volatilità negativa della coppia e la volatilità del differenziale fra i due strumenti. Il modello stima separatamente probabilità e dimensione di vincite e perdite e autorizza il cambio se il vantaggio netto atteso è positivo. Le prime previsioni cominciano il 1° luglio 2022, dopo almeno 36 episodi maturi e 24 mesi storici con proposte. I periodi successivi sono una verifica retrospettiva a origine mobile. [Tashman, 2000](https://doi.org/10.1016/S0169-2070%2800%2900065-0)

| Paniere | Proposte con previsione / con previsione ed esito | Utili respinte | Dannose respinte | Guadagni persi | Perdite evitate | Correlazione di rango previsione/esito |
|---|---:|---:|---:|---:|---:|---:|
| USA | 21 / 21 | 12 | 9 | 37,97 | 26,03 | −0,135 |
| Europa | 24 / 23 | 13 | 10 | 16,47 | 18,90 | −0,090 |
| TR | 40 / 40 | 22 | 18 | 19,38 | 27,63 | −0,100 |

Il filtro ha respinto tutte le 85 proposte valutabili. Fra le 84 già concluse **47 erano vantaggiose e 37 dannose**. Guadagni persi e perdite evitate sono somme di punti logaritmici sul patrimonio nei confronti isolati. Ogni episodio riparte da U109: per il rendimento composto si usa il distinto replay sequenziale. In USA la migliore opportunità scartata è stata XLK → UNG il 3 febbraio 2026, con 8,43 punti log sul patrimonio dell’episodio. In Europa il cambio favorevole più grande è stato XS8R.DE → XESP.DE il 1° aprile 2025, con 3,20 punti log.

La media storica semplice ha dato la stessa decisione in tutti i casi. Abbiamo poi registrato una prova aggiuntiva per verificare la trasferibilità tra mercati. Anche la sola media locale è rimasta sotto zero in tutte le date di valutazione. Nel modello gerarchico la dispersione stimabile fra le tre medie, al netto dell’incertezza del loro storico condiviso, viene troncata a zero a ogni data. La previsione gerarchica coincide quindi con quella condivisa. Tre mercati e poche decine di episodi utili per mercato limitano questa stima. Le correlazioni di rango del filtro sono negative in tutti i panieri: abbassare soltanto la soglia d’ingresso non ha un fondamento in questi risultati.

## Una prova diversa per il momento dell’ordine

Abbiamo fissato una seconda decisione eseguibile. Si mantiene il titolare per cinque sedute locali. Alla successiva apertura si confronta il rendimento del candidato e del titolare dall’apertura iniziale alla quinta chiusura. Si opera solo se il candidato è avanti, la coppia è ancora ammissibile e il piano è ancora attivo. Un controllo compra alla stessa data tutte le proposte ammissibili. Il confronto isola il valore della conferma dall’effetto dell’attesa. Il periodo di conferma è escluso dall’esito successivo della gamba.

| Strategia · CAGR netto | USA | Europa | TR |
|---|---:|---:|---:|
| U109 e filtri sul vantaggio previsto | **44,53%** | **19,85%** | **25,57%** |
| Cambio settoriale immediato per tutte le proposte | 44,22% | 19,57% | 20,98% |
| Cambio immediato solo da quando il filtro può prevedere | 47,14% | 19,46% | 23,61% |
| Dopo cinque sedute, tutte le proposte ancora valide | 42,29% | 18,26% | 17,74% |
| Dopo cinque sedute, solo con conferma positiva | 39,77% | 19,48% | 17,40% |

U109 ha drawdown massimo di −27,79%, −27,12% e −25,96% rispettivamente. La conferma a cinque giorni porta questi valori a −27,79%, −26,99% e **−38,48%**. I cambi confermati sono 16 USA, 18 Europa e 27 TR. Su TR, fra i 26 casi confermati con i due rendimenti successivi misurabili, il candidato prevale solo cinque volte e resta indietro mediamente del 5,01% sulla gamba. I 17 casi rifiutati con entrambi i prezzi registrano un differenziale medio di +0,15%. In Europa la conferma recupera 1,22 punti di CAGR rispetto ad accettare sempre dopo cinque sedute, e resta 0,36 punti sotto U109. Negli USA perde 2,51 punti rispetto alla sola attesa. Il confronto sul paniere TR non giustifica da solo un ordine opposto: quella sarebbe un’ulteriore ipotesi nata dopo la misura.

| Differenza di CAGR conferma a cinque sedute meno U109, punti | USA | Europa | TR |
|---|---:|---:|---:|
| Prima del 2024 | −5,15 | +0,21 | −9,38 |
| Dal 2024 | −4,02 | −1,26 | −4,88 |
| Esclusi gli intervalli iniziati nel 2025 | −5,33 | −0,43 | −8,46 |
| Con 30 punti base per lato | −4,92 | −0,72 | −8,27 |
| Con un’apertura di ritardo | −4,17 | +0,19 | −8,30 |

Sul TR la differenza media mensile in crescita logaritmica è di −56,0 punti base, con intervallo simultaneo esteso al 95% circa [−108,1; −4,0]. Gli intervalli per Europa e USA contro U109 includono zero. Il confronto statunitense con avvio posticipato nel luglio 2022 migliora il risultato, ma la scelta di partire più tardi modifica la parte di storico su cui interviene. La differenza non dimostra l’efficacia del filtro.

## Quanto margine c’era nel menu proposto?

Abbiamo eseguito una diagnosi che conosce il segno futuro del vantaggio economico isolato. Alle sole date in cui esiste una previsione, il conto sceglie ogni sostituzione col segno futuro positivo. Questa informazione sarebbe stata indisponibile alla data di acquisto. Il conto sequenziale raggiunge **52,83% USA, 22,81% Europa e 29,28% TR**. Il segno è misurato partendo da U109 e le scelte interagiscono nel tempo. Questi numeri non costituiscono un massimo matematico. Nel caso europeo perfino questo esercizio rimane a distanza dal 30%. Il dato concentra la ricerca sul modo in cui si genera l’alternativa a monte.

## Una rosa di tre alternative intercetta i futuri leader?

Abbiamo eseguito una nuova prova su tutti i piani U109 utilizzabili, anche quando il vecchio segnale settoriale non chiedeva un cambio. Le rose contengono tre famiglie alternative al titolare. La prima le ordina per forza relativa al benchmark regionale su 63, 126 e 252 sedute. La seconda usa il segnale settoriale originario. Il riferimento casuale è la probabilità esatta che almeno una fra tre estrazioni senza reinserimento entri nel decile superiore dello stesso insieme. La verifica considera la copertura del decile nel rendimento della gamba fino al piano successivo. Il CAGR richiede una decisione distinta.

| Paniere | Piani valutati | Rosa multiscala con almeno un ETF nel decile | Rosa settoriale | Tre casuali | Differenza multiscala meno casuale, intervallo simultaneo al 95% |
|---|---:|---:|---:|---:|---:|
| USA | 80 | 25 (31,25%) | 23 (28,75%) | 29,16% | +2,09 punti [−11,80; +15,97] |
| Europa | 76 | 17 (22,37%) | 21 (27,63%) | 27,92% | −5,55 punti [−19,00; +7,89] |
| TR | 90 | **37 (41,11%)** | 19 (21,11%) | 27,24% | **+13,87 punti [+0,19; +27,55]** |

Su TR la rosa multiscala trova un ETF nel decile in **21 piani in cui il titolare ne rimane fuori**, e in altri 16 in cui ci arriva anche il titolare. Escludendo il 2025, la differenza di copertura rispetto al caso rimane +11,99 punti. La singola prima scelta centra il decile in 19 dei 90 piani e la rosa contiene il vincitore assoluto soltanto tre volte. La copertura è misurata sui piani con esito di entrambi gli elenchi e del titolare. Su TR i 106 piani originari si riducono a 90 per titolare o universo senza punteggio (8), quotazioni finali o iniziali mancanti (4), storia breve (1), assenza del piano seguente (1), assenza della coppia (1) o della rosa genitore (1). In Europa 76 piani su 83 e negli USA 80 su 83 sono valutabili. Gli intervalli simultanei coprono qui i sei confronti di graduatoria, separatamente dalle verifiche sugli ordini.

### Traduzione della rosa in un ordine

Dopo la misura della copertura abbiamo fissato una sola regola per tutti i mercati. Quando il titolare ha forza relativa multiscala negativa, acquistare il primo dei tre candidati con forza positiva che superi i veti della coppia. Entrata alla normale apertura U109, quota della gamba invariata. Il conto include anche i piani esclusi dalle statistiche di graduatoria per mancanza di un esito futuro. La tabella riporta i cambi di piano accettati, i risultati netti e le differenze di CAGR rispetto a U109 in punti percentuali.

| Paniere | Cambi | CAGR | MaxDD | Differenza di CAGR | Con costi doppi | Con ritardo | Escluso 2025 |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 63 | 43,74% | −21,93% | −0,79 | −0,46 | −0,53 | −3,56 |
| EU | 46 | 15,38% | −24,22% | −4,47 | −4,53 | −5,14 | −5,77 |
| TR | 72 | 19,04% | −27,11% | −6,53 | −6,35 | −6,39 | −6,26 |

Su TR l’ordine cambia 72 piani. In 70 si osservano entrambi i rendimenti fra le aperture del piano e del suo successore. Il candidato effettivamente scelto supera il titolare in 31 casi su 70, con vantaggio medio del 4,77% quando vince e svantaggio medio del 6,56% quando perde. Il differenziale medio della gamba è −1,54% prima di stop e costi. Nella verifica delle rose, in 21 piani l’elenco conteneva un ETF nel decile mentre il titolare ne restava fuori. Il passaggio da tre nomi a un solo ordine è dunque economicamente determinante.

I due protocolli della rosa sono successivi ai risultati delle prove precedenti. Il segnale misurato su TR ha valore di ricerca; il margine inferiore dell’intervallo sulla copertura è vicino a zero e lo storico era già conosciuto. I conti e le graduatorie usano criteri diversi e ciascuno ha il proprio confronto.

## Dati, verifica e riproduzione

Conti in USD per gli USA e in EUR per Europa e TR. Capitale iniziale 10.000, 15 punti base per lato e 1 unità per ordine, prima delle imposte. Periodo dal 2 gennaio 2020 all’apertura del 2 novembre 2026 su 82 intervalli mensili. Prezzi e idoneità storica conservano le convenzioni del [lavoro precedente](../econofisica/README.md). Il controllo temporale tronca le fonti al 14 giugno 2024 e ricostruisce caratteristiche, etichette già concluse, previsioni, ordini e NAV eseguibili. Sui 127 confronti isolati l’errore patrimoniale massimo prima della scelta rispetto all’archivio è sotto 0,00000005 unità monetarie. Il controllo sequenziale replica U109 e la regola settoriale precedente.

La prima prova e le estensioni hanno protocolli separati, pubblicati prima dei rispettivi nuovi esiti. La diagnosi del decile e l’esercizio col segno futuro hanno valore descrittivo. Gli intervalli economici simultanei fino a 36 confronti usano gli stessi blocchi di sei mesi per tutti i mercati; la diagnostica sul decile ha intervalli esplorativi separati. L’esposizione condivisa di TR ed Europa riduce l’indipendenza tra panieri. Nessun aggiornamento operativo.

- [Sintesi in PDF](Perseo_costo_errori.pdf)
- [Protocollo iniziale](PROTOCOLLO.md) · [Controllo a calendario identico](CONTROLLO_FORMAZIONE.md) · [Specifiche sulla trasferibilità](PROTOCOLLO_TRASFERIMENTO.md) · [Conferma a cinque sedute](PROTOCOLLO_CONFERMA.md) · [Rose](PROTOCOLLO_ROSA.md) · [Ordine dalla rosa](PROTOCOLLO_ORDINE_ROSA.md)
- [Indicatori dei conti](sintesi.csv) · [Confronti nel miglior decile](confronto_decile.csv) · [Copertura delle rose](sintesi_rose.csv) · [Tutti gli episodi, le probabilità, gli ordini e le NAV](risultati.zip)

Usare i cinque archivi e l’ambiente Python, NumPy, pandas e SciPy descritti nel [genitore](../econofisica/README.md), con i [relativi hash](../econofisica/FONTI.sha256). Preparare i file full/prefix con U110 ed estrarre risultati.zip del genitore nella sua directory risultati. Impostare PERSEO_WORK alla directory delle barre e degli stati preparati e INPUT_PERSEO alla cartella degli archivi. PERSEO_PROJECT e PERSEO_ECON sono opzionali se i percorsi rispettano la struttura Git. Dalla directory di questa ricerca:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in USA EU TR; do
  for s in full prefix; do
    python episodi.py "$m" "$s" "$INPUT_PERSEO" risultati
  done
done
python previsioni.py risultati
for m in USA EU TR; do
  python conti.py "$m" "$INPUT_PERSEO" risultati ../econofisica/risultati
  python conferma.py "$m" "$INPUT_PERSEO" risultati
  python rosa.py "$m" risultati
  python ordine_rosa.py "$m" "$INPUT_PERSEO" risultati
done
python rosa.py sintesi risultati
python analisi.py risultati
python copertura.py ../econofisica/risultati risultati
```
