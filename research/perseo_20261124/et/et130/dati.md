# ET130 · Disponibilità e famiglie

## L01 · Su quali linee sarà osservabile il rendimento?

Per ogni data di piano, il catalogo ET119 comprende tutte le linee presenti nell’archivio. Una linea ha un esito utilizzabile se prezzo di apertura e volume sono finiti e positivi sia all’ingresso sia alla scadenza ET119. I mesi senza una finestra di verifica completa restano esclusi. La disponibilità degli strumenti presso l’intermediario, la data effettiva di consegna delle serie e l’eseguibilità di un ordine rimangono da certificare.

| Colonna | Regola decisa prima dell’apertura |
|---|---|
| ref | ET87 richiede 42 differenze utilizzabili nelle ultime 63 sedute, di cui almeno 14 nelle ultime 21. |
| simple | ET87 richiede anche la chiusura dell’ultima seduta. |
| new | Alla regola precedente si aggiungono le linee con la stessa chiusura disponibile e almeno 100 differenze nelle ultime 126 sedute. |

L’errore mensile è la percentuale del catalogo ammessa senza esito oppure esclusa pur avendo un esito. Ciascuna linea sbagliata pesa una volta. Si misura anche la copertura degli esiti e si contano le ammissioni prive dell’ultima chiusura. Le eventuali linee recuperate senza previsione ET87 restano distinguibili. Per calcolare l’errore, la presenza dell’ultima chiusura è un input della decisione e non compare nella definizione dell’esito.

## L02 · Quale linea segue più da vicino la famiglia?

Il campione di ET126 resta fisso per tutte le varianti di L01. Si considerano le famiglie rappresentate da P01, limitando le linee a quelle con 100 differenze e chiusura recente. Per ogni famiglia si cerca la linea con la minore distanza media assoluta dai rendimenti giornalieri semplici delle altre linee nelle ultime 63 sedute. Si usano solo le sedute con rendimenti osservabili per tutti i membri. Sotto 42 osservazioni comuni si mantiene P01. In caso di parità entro 10⁻¹⁴ prevale P01 quando appartiene al gruppo alla pari, poi l’ordine alfabetico.

L’errore è lo scarto assoluto in punti base fra il rendimento della linea scelta e la mediana dei rendimenti della famiglia sull’intervallo fra le due aperture ET119. Si usano famiglie di almeno tre linee con esito completo, dando un voto a ciascuna famiglia nel mese. Con due sole linee le distanze dalla mediana coincidono per costruzione. Questi casi hanno una verifica separata. Il riferimento è P01 e il controllo semplice è alfabetico. La mediana dei fondi è una proxy interna, che non misura lo scarto dal sottostante ufficiale.

## Replica e controlli

Dalla cartella di ricerca con gli archivi di ET126 disponibili, eseguire `python3 et130/dati.py --lock` e poi `python3 et130/dati.py --score`. Il primo passaggio usa soltanto le scelte ET119 già archiviate e le chiusure anteriori a ogni piano per ricostruire i filtri. Il secondo ripete la costruzione, controlla le [impronte](lock/dati.txt) e ricostruisce tutte le validità ET119 dai prezzi e dai volumi. Gli aggregati sono in [misure mensili](out/dati.csv), [catalogo](out/dati_catalogo.csv) e [famiglie](out/dati_famiglie.csv).

## Risultati per mese osservabile

| L01 · Errore sul catalogo | Mesi | Linee-mese | ET87 | ET87 con ultima chiusura | Con recupero |
|---|---:|---:|---:|---:|---:|
| USA | 57 | 4.332 | 0% | 0% | 0% |
| EU | 58 | 9.222 | 4,294% | 4,934% | 4,674% |
| TR | 55 | 101.640 | 10,265% | 10,421% | 10,180% |

**L01 dà un esito misto.** Rispetto a ET87 la variante recupera 73 osservazioni nette e riduce di 13 le ammissioni errate in TR. In EU evita tre ammissioni errate ma perde 38 osservazioni nette. In USA la decisione rimane identica. Richiedere la chiusura più recente evita 65 ammissioni con osservazione vecchia in EU e 313 in TR. Il recupero aggiunge 24 linee-mese EU e 373 TR senza previsione ET87. Per servirsi di queste linee occorre prima stabilire come produrne le stime. Conservare il controllo della freschezza come informazione separata e lasciare invariato il filtro comune.

| L02 · Errore della linea in pb | Mesi | Famiglie-mese complete | P01 | Alfabetico | Linea più vicina | Scelte diverse da P01 |
|---|---:|---:|---:|---:|---:|---:|
| USA | 0 | 0 | — | — | — | — |
| EU | 58 | 315 su 316 | 8,505 | 6,918 | 6,660 | 264 |
| TR | 55 | 2.262 su 2.388 | 9,952 | 10,731 | 8,443 | 1.705 |

**L02 merita una verifica in TR.** Togliendo i tre mesi più favorevoli alla variante, il vantaggio su P01 passa da 1,509 a 1,119 pb in TR e da 1,844 a −0,087 pb in EU. Negli USA le 171 famiglie-mese comparabili hanno solo due linee e un pareggio strutturale. Il ripiego per storia insufficiente interviene in una famiglia-mese EU e 38 TR fra quelle complete con almeno tre linee. Verificare su mesi nuovi e rispetto a un indice di riferimento prima di decidere sull’uso della variante. Impatto sul conto non misurato.

Le nove medie di controllo, copertura ET87 e MAE di P01 e criterio alfabetico sulle famiglie da due linee in su, riproducono le righe locali di [ET126](https://github.com/AM1975MA/Test/blob/fe4694fdec0743919ed5c46cbe12be3fd1c71e22/research/perseo_20261124/et/et126/out/table.csv) entro 10⁻⁸ nelle rispettive unità.
