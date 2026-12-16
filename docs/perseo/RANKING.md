# R01 · scegliere quale ETF sostituire

> **Specifica di replica.** Il test originario R01 è stato respinto sui prezzi. In ET80 si sono riutilizzati i vincoli sulle sostituzioni. [Stato](STATO.md) · [Nuove priorità](LINEA_RICERCA.md)

[Indice](README.md) · [Disegno e P02](../superpowers/specs/2026-12-12-perseo-design.md) · [Regressione parallela](RENDIMENTI.md) · [Conto](PROTOCOLLO.md)

**Domanda.** A nomi disponibili, pesi e difese invariati, quanto si recupera scegliendo direttamente la migliore azione tra quelle praticabili? La correlazione di rango può crescere mentre si perdono i vincitori in testa. In [F24](DECISIONI.md) è successo. Anche una previsione ben calibrata sull’intero paniere può sovrastimare il vincitore, come in [M6](MODELLI.md).

## Ingresso comune a R01 ed E01

Il primo evento F7 attivo del mese è l’unica opportunità. Fuori da tale evento si riprende il piano base alla successiva decisione F7 anche inframensile, preservando lo stato reale del conto simulato. Il riferimento operativo della prova è UNICA con i nomi F7. Il mantenimento qui significa eseguire il piano UNICA senza sovrascriverlo. Può già comportare ordini rispetto alle posizioni detenute.

1. Ricostruire il pannello F32 al solo dato disponibile. Servono almeno 20 rappresentanti, entrambi i titolari rappresentati e due posizioni obiettivo positive. Congelare prima degli esiti i primi dieci per posizione ORIG. Il titolare può essere fuori dai dieci. In assenza dei requisiti conservare il piano e annotare il motivo.
2. Generare l’azione 0 e le sostituzioni di una sola posizione. Lo sfidante è tra i dieci, diverso dai due titolari, di famiglia e cluster diversi da quelli della gamba mantenuta. Nessun recupero dal rango 11. Applicare gli altri vincoli del conto. Tenere il peso della posizione sostituita, senza ricalcolarlo dopo la scelta.
3. Per ogni azione calcolare prima della decisione il maggior costo stimato di transizione rispetto al piano, in frazione di NAV. Usare le ultime quotazioni ammesse e gli stessi arrotondamenti e lotti del motore. Sono inclusi ticket e costo proporzionale sulle differenze rispetto alle posizioni detenute. Lo scarto può essere negativo. Se il preventivo manca per un’azione valida, conservare il piano, segnalare la data e separarla nelle metriche. Per lo stress tenere fissa la regola di stima base.
4. Massimizzare il punteggio incluso lo zero. A parità entro 1e−12 preferire il piano, poi posizione ORIG minore, gamba 1 e ID stabile crescente. Applicare il veto di riserva F32 sulla proposta migliore. Se bocciata, conservare il piano senza ripescaggi. Registrare proposta prima del veto, azione finale, obiettivo, ordine ed eseguito. Vietato usare l’apertura futura nel preventivo.

## Modello della prova originaria

Al posto della classifica di tutti i duelli F33, ogni esempio è l’intero insieme di azioni di **una** decisione. Un errore che rinuncia a 3 punti di rendimento pesa più di uno che ne perde 0,1. Tutte le caratteristiche derivano dalla medesima lista F32 di otto campi già disponibili. Usare ORIG, top2, top10, VOL, mom21, MOM, mom126 e distance. Normalizzarle con media e deviazione ponderate del solo training E01, scala unitaria se costante. Niente identificativi di mercato, data o ticker. Non aggiungere filtri di conferma al primo esperimento.

Siano w il peso della gamba, x i campi normalizzati, c il differenziale di costo preventivato, i lo sfidante, j l’uscente, R il rendimento semplice lordo tra le due aperture definite in [E01](RENDIMENTI.md). In unità decimali, per ciascuna azione a,

~~~text
s(0) = u(0) = 0
s(a) = w × βᵀ(x_i − x_j) − c(a)
u(a) = w × (R_i − R_j) − c(a)
a*   = argmax_a u(a)
L_t  = max_a {s(a) − s(a*) + u(a*) − u(a)}
fit  = argmin_β {media_ponderata(L_t) + 0,10 × ||β||² / 2}
~~~

La perdita è convessa in β. È almeno zero perché include a*. Per l’azione scelta dal modello, il termine di punteggio rispetto ad a* è non negativo, quindi la perdita maggiora il rimpianto della decisione. Risolvere il programma quadratico con una variabile ausiliaria per evento e un vincolo per azione. Verificare a mano il massimo su ogni evento, tolleranza 1e−8. Non interpretare s come rendimento previsto. Il valore u è un’approssimazione lineare per confrontare proposte. Il verdetto economico usa il conto integrale con prezzi, vincoli e costi effettivi una sola volta.

Allenare solo su insiemi con tutti gli esiti delle azioni maturi e validi, prima dei veti finali. Le azioni già escluse per vincoli strutturali non vi rientrano. Rendere esplicita la quota di insiemi incompleti. Anche con esiti assenti si conserva il piano effettivamente generato in tempo reale. Su campioni incompleti presentare la sensibilità sul supporto comune e non certificare la generalizzazione. Seguire il [calendario comune](PROTOCOLLO.md). Il singolo mese ha un solo voto per conto.

## Controlli e decisione

| Controllo | Cosa si isola |
|---|---|
| Piano UNICA intatto | Valore netto dell’intervento |
| Stesso calcolo con β = 0 | Quanto si guadagna solo risparmiando attrito |
| Stessa rosa con β di E01 | Diversa funzione di perdita a parità di informazioni e decisione |
| ORIG su dieci | Per ogni gamba proporre il miglior rango ammissibile solo se superiore al titolare. Scegliere il massimo recupero di posizioni, poi le parità comuni. Quantifica il riordino elementare |
| F7, ACCORDO e risultati F33–35 congelati | Confronti storici distinti con propri pesi e proprie rose. Non attribuire la differenza alla sola funzione di perdita |

**Metrica primaria R01.** Riduzione del rimpianto medio rispetto al piano, in pb di NAV per evento, valutando l’azione dopo veto. Per ogni data il rimpianto è il massimo di u meno u dell’azione finale. Con il medesimo insieme il miglioramento rispetto all’azione 0 equivale alla media di u scelto. Riportare anche quanto perde rispetto al migliore ex post dopo i vincoli. Richiedere segno favorevole nei tre panieri e il controllo congiunto del [protocollo](PROTOCOLLO.md). Un vantaggio concentrato in pochi casi non autorizza il passaggio a V01.

**Diagnosi della testa.** Per il solo ordinamento dei ticker usare βᵀx. Calcolare Spearman per data, richiamo dei veri migliori dieci tra i primi venti, frazione di scelte nel peggiore decile e rendimento dei primi due compatibili. Il richiamo sull’universo è calcolato prima della rosa. Nella rosa misurare il rango del vincitore e la frequenza con cui la scelta supera il titolare. Riportare sempre quanti esiti mancano. Escludere dalle sole correlazioni i ranghi costanti e contarli. Per valutare la dipendenza dalla scelta mostrare punteggi, margini previsti E01 e realizzati delle stesse proposte prima e dopo veto.

## Prove manuali per l’agente

- Con peso 0,40, differenziale lordo di 3% e costo differenziale di 20 pb sul NAV, u vale 100 pb. A 40 pb lordi vale −4 pb. Il primo batte il piano, il secondo perde.
- Con azioni 0, A, B, valori realizzati 0, 100, −4 pb e punteggi 0, 20, 30 pb, il rimpianto è 104 pb e la perdita è 114 pb. Se B è vietata, si torna a 0 e il rimpianto è 100 pb.
- Un duplicato della stessa famiglia con risultato migliore non può raddoppiare il peso dell’evento o alterare il set dei rappresentanti dopo averne visto l’esito.
