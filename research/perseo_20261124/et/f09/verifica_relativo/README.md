# Riscontro dei filtri T e W di F09B

Usare Python 3.12 con NumPy e le asserzioni attive. Il verificatore è autonomo e riprende la contabilità per eventi di F09.

```sh
python3 -B f09/verifica_relativo/verifica_b.py orig sim8 sim9b tmpver9b sim3 sim9 TR USA EU
```

Gli argomenti indicano la replica di F06, le serie archiviate F08, i risultati F09B, la destinazione dei prospetti aggregati, i conti F07 e i piani F09. Adattare i percorsi alla posizione dei fascicoli. Si può indicare una sola area per un controllo parziale.

## Verifica dei piani

Per ogni area e composizione si ricostruiscono alla vigilia di inizio mese le distanze in sedute dagli ultimi massimi di H e di H/I nelle serie F07. La serie centrale H deve coincidere con quella di EJ in F06. Il rendimento del riferimento si ricalcola su 63 intervalli fra aperture, incluse le distribuzioni successive alla prima apertura e fino all'ultima.

Il controllo confronta le decisioni mensili archiviate e gli obiettivi trasmessi su tutte le sedute del mese. A partire da 63 sedute di stallo relativo T deve usare gli obiettivi quotidiani di Z, altrimenti quelli di H. Anche W segue T, salvo il caso di doppio stallo e mercato positivo in cui deve usare metà H e metà indice. I prospetti per area distinguono i mesi in cui scatta il filtro dai mesi in cui cambia almeno un obiettivo giornaliero. Si assumono i piani Z già verificati in F09. Il programma non ripete la selezione di Z.

## Verifica dell'esecuzione

Il programma controlla entrambi i conti nelle quattro ipotesi di esecuzione, inclusa la ripartenza di gennaio 2024 nei cataloghi. Riconcilia saldi ed eseguiti dai movimenti, ricostruendo quote, cassa e distribuzioni accantonate per ogni apertura. Impone quote intere, quantità e cassa non negative, copertura degli acquisti eseguiti al prezzo limite maggiorato dei costi prima delle vendite, rispetto dei tetti per nome alla vigilia, dei limiti di volume e delle commissioni. Verifica gli stop, la protezione del riferimento esclusivamente passivo e le vendite urgenti con quantità residue. La tolleranza contabile è inferiore a 0,0000001 unità monetarie.

Le colonne di prezzo già presenti nel pannello F06 devono coincidere in F08. Il controllo usa le serie aggiunte successivamente senza ricostruirle. Le richieste poi ineseguite rimangono controllate dal simulatore. Le verifiche non certificano la negoziabilità storica. Le diverse composizioni, le ripartenze e gli scenari riutilizzano osservazioni comuni.
