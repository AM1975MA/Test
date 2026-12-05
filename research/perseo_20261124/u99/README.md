# Perseo U99 · Volatilità e sfasamento delle traiettorie ETF

Il rapporto fra volatilità a 21 e a 63 sedute migliora la previsione della volatilità futura in tutti e tre i panieri. Per la previsione delle 21 chiusure, il solo miglioramento medio è in Europa e il suo intervallo al 95% comprende zero. Il test sugli anticipi degli ETF affini rileva un piccolo vantaggio europeo che non si ripete in modo uniforme negli altri panieri. U98 rimane il riferimento per i prezzi.

## Campione e criterio di confronto

Sviluppo con esiti conclusi dal 2020 al 2023, 204 date di origine per paniere. Conferma con 144 origini settimanali dal 2 gennaio 2024 al 28 settembre 2026. L'ultimo esito completo valutabile cade il 27 ottobre 2026 nell'archivio al 2 novembre. In conferma si contano 12.179 episodi famiglia–data in Europa, 10.388 negli USA e 73.583 su Trade Republic. Gli orizzonti di settimane successive si sovrappongono. I risultati assegnano pari peso alle famiglie di ogni data e poi pari peso alle date. I conteggi per le inversioni aggregano invece i singoli episodi.

Un valore positivo nelle tabelle indica di quanto scende l'errore assoluto medio rispetto al controllo. Il percorso usa tutte le 21 chiusure future espresse come rendimenti log cumulati, normalizzati per la volatilità storica a 63 sedute e per la radice dell'orizzonte. La volatilità futura è la radice della media dei quadrati dei 21 rendimenti log giornalieri successivi. La perdita per questo secondo bersaglio è la distanza assoluta fra logaritmi della volatilità prevista e realizzata. Il minimo giornaliero dello 0,2% si applica sia alle volatilità storiche sia a quella realizzata.

## Primo test · Volatilità

| Riduzione dell'errore in conferma | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| Percorso delle chiusure · rapporto 21/63 aggiunto a U98 | +0,366% | −0,058% | −0,023% |
| Volatilità futura · modello storico calibrato con rapporto 21/63 rispetto a ripetere la volatilità a 21 sedute | +4,50% | +4,66% | +2,24% |
| Volatilità futura · stesso modello rispetto alla calibrazione storica senza rapporto | +5,20% | +4,81% | +3,25% |
| Volatilità futura · media geometrica semplice di 21 e 63 sedute rispetto a ripetere la volatilità a 21 sedute | +6,80% | +5,22% | +7,46% |

Per il percorso, l'intervallo europeo è da −0,025% a +0,843%. Per la volatilità futura, gli intervalli del modello calibrato rispetto alla persistenza sono da +1,11% a +8,23% in Europa, da +0,30% a +8,25% negli USA e da +0,51% a +4,03% su TR. Il rapporto 21/63 era stato scelto sul percorso in sviluppo confrontandolo con 5/63.

La miscela geometrica assegna uguale peso alle due misure, scelto in sviluppo fra cinque pesi. Ha il minor errore medio fra le tre stime di volatilità mostrate in tabella in ciascun paniere. Negli USA il confronto con la persistenza ha intervallo da −2,21% a +10,63%. Nel confronto diretto fra miscela e modello calibrato, la superiorità della miscela è distinguibile da zero solo su TR. Per i test successivi di ampiezza ha senso mantenere entrambe come termini di confronto. L'esito riguarda la volatilità realizzata e richiederebbe una verifica distinta per la copertura di una fascia di prezzo. [Misure e intervalli](risultati/confronti.csv) · [Scelta dei pesi](risultati/sviluppo_miscela.csv)

## Secondo test · Chi anticipa chi

Per ciascun ticker ho stimato le componenti di seno e coseno degli ultimi due cicli dopo aver rimosso la tendenza lineare nella finestra passata. Il periodo candidato poteva valere 10, 21 o 42 sedute. Il modulo del vettore di fase di ogni serie è la radice della frazione di energia residua spiegata dal ciclo. Quando il ciclo è debole, anche il suo contributo al segnale diminuisce.

Il prodotto complesso tra la sorgente e il coniugato del segnale del ticker fornisce due componenti. Quella reale misura l'allineamento. Quella immaginaria distingue un anticipo da un ritardo e costituisce l'unica aggiunta nel confronto sullo sfasamento. Per gli affini la sorgente è la media dei vettori dei vicini disponibili. Questo test verifica un anticipo ciclico a una frequenza scelta, senza attribuire una relazione causale economica fra strumenti.

| Aggiunta isolata al controllo · riduzione errore sulle 21 chiusure | Periodo | Europa | USA | TR |
|---|---:|---:|---:|---:|
| Fase della volatilità propria rispetto al prezzo | 42 sedute | −0,030% | +0,008% | −0,064% |
| Fase dei prezzi affini rispetto al prezzo del ticker | 10 sedute | +0,008% | +0,003% | −0,001% |
| Fase delle volatilità affini rispetto alla volatilità del ticker | 42 sedute | +0,0004% | −0,0089% | −0,0002% |
| Aggiunta del ciclo orientato degli affini al ciclo orientato del ticker | 10 sedute | −0,037% | −0,023% | −0,007% |

L'ultima riga conserva la posizione e la direzione del ciclo proprio e aggiunge le due coordinate del ciclo dei vicini. Nella seconda riga l'intervallo europeo è da +0,003% a +0,014%. Tra i ticker con almeno 24 origini attive, l'aggiunta del termine di anticipo riduce l'errore per il 45,3% in Europa, il 36,1% negli USA e il 38,2% su TR. Gli intervalli si riferiscono a confronti singoli e la ricerca ha verificato più ipotesi. [Dettaglio per ticker e confronto](risultati/dispersione.csv) · [Confronti annuali](risultati/per_anno.csv)

I vicini vengono selezionati mensilmente tra famiglie distinte dello stesso paniere. Si usano al massimo cinque correlazioni positive su 126 rendimenti giornalieri completi. La finestra termina 85 sedute prima della prima origine del mese e precede qualunque finestra del segnale testato. La famiglia del ticker è sempre esclusa. Servono almeno tre vicini utilizzabili. Per la fase dei prezzi affini, il modello dispone del segnale e di almeno 24 esiti storici in 8.432 dei 12.179 episodi EU, 10.264 su 10.388 USA e 30.346 su 73.583 TR. Dove mancano i requisiti torna alla previsione con il solo rapporto di volatilità. La copertura più bassa limita l'interpretazione su TR.

## Inversioni e falsi allarmi

Ho misurato anche quando il modello prevede il segno corretto di entrambe le parti del percorso, dalla seduta 0 alla 10 e dalla 10 alla 21. Un'inversione effettiva richiede che entrambe superino, in valore assoluto, mezza volatilità storica scalata per la rispettiva durata. Una previsione genera un segnale quando le due parti hanno segni opposti, anche se piccole. Il criterio rende esplicito il costo dei falsi allarmi.

| Minimo seguito da ripresa | Europa | USA | TR |
|---|---:|---:|---:|
| Riprese effettive | 1.161 | 946 | 7.001 |
| Riprese individuate da U98 | 77 | 1 | 389 |
| Riprese individuate con ciclo proprio e affini | 148 | 36 | 550 |
| Segnali di ripresa emessi dal modello con affini | 1.496 | 487 | 6.594 |
| Quota dei segnali seguiti dalla ripresa richiesta | 9,89% | 7,39% | 8,34% |
| Frequenza della ripresa nell'intero campione | 9,53% | 9,11% | 9,51% |

In Europa U98 emetteva 698 segnali, con l'11,03% di successi. Il ciclo orientato dei soli ticker identifica 133 riprese su 1.386 segnalazioni. L'aggiunta degli affini porta a 148 su 1.496. Per un massimo seguito da flessione, il modello con affini coglie 32 casi su 545 avvisi in Europa, 36 su 363 negli USA e 257 su 3.066 su TR. Questi risultati lasciano aperto il riconoscimento delle cuspidi come problema distinto. [Conteggi, richiamo, precisione e falsi allarmi](risultati/svolte.csv)

## Verifica e riproduzione

Ogni regressione è specifica per ticker. Il modello si aggiorna solo dopo la maturazione di tutte le 21 chiusure di un'origine precedente. La penalità ridge è 24 e la soglia è 24 percorsi. Intercetta e target del prezzo replicano U98. Tutti i termini aggiunti di una stessa coppia sono stimati sulle stesse righe. Il controllo sottrae la correzione ridotta prima di aggiungere quella completa. Il riferimento economico è la stima storica per il prezzo e la persistenza a 21 sedute per la volatilità. Gli intervalli derivano da 5.000 ricampionamenti circolari in blocchi di 13 origini.

La ricostruzione delle 144 misure di base per paniere coincide con U98. Il test sintetico recupera segno e dimensione di uno sfasamento noto, con aggiunta di un trend. Con gli archivi dei prezzi fisicamente tagliati al 30 giugno 2025 si ritrovano le medesime impronte delle previsioni emesse fino a quel giorno, gli stessi errori e gli stessi conteggi per gli esiti già maturi. I dati provengono dal catalogo storico archiviato del progetto. La composizione dei panieri alle date originarie e tutte le possibili revisioni dei prezzi non sono certificate. Il progetto aveva già analizzato questi anni con altre versioni, quindi il test cronologico è retrospettivo.

[Protocollo](PROTOCOLLO.md) · [Controlli aggiuntivi](CONTROLLI.md) · [Parametri congelati](risultati/scelte.json) · [Verifiche](risultati/verifiche.csv) · [Grafico degli intervalli](risultati/confronti.png)

Dalla radice del repository, con le barre U92 ricostruite dai quattro archivi attestati in u92/bars.py, eseguire il comando seguente con Python, NumPy, pandas e Matplotlib. CACHE contiene EU.npz, USA.npz e TR.npz. WORK riceve la riproduzione integrale. Gli archivi dei tre panieri contengono le medie per data, le impronte delle previsioni, i conteggi delle svolte e le somme di errore per ticker.

```bash
bash research/perseo_20261124/u99/riproduci.sh "$CACHE" "$WORK"
```
