# F06 · Dove nasce il guadagno o la perdita di H

La diagnosi riguarda il piano H di F05 e il conto con metodo C, scenario centrale a una seduta in più. Il confronto copre 82 mesi, dall'apertura di gennaio 2020 a quella del 2 novembre 2026. Si usano la prima e la seconda posizione nell'ordine fissato nel piano di ogni seduta. Gli strumenti non vengono riordinati in base al rendimento successivo.

## Dove guardare

**In TR, 31 dei 38 mesi in perdita lo sono già nel piano H ritardato ideale.** In sette il piano sarebbe stato positivo e il conto finisce negativo. Succede anche il contrario in tre mesi. Il confronto è condizionato all'esito finale e non identifica in anticipo il mese in cui intervenire.

| Area | Mesi in perdita su 82 | Fra questi, selezione sotto indice a pari esposizione | Fra questi, indice negativo | Fra questi, piano ritardato negativo |
|---|---:|---:|---:|---:|
| TR | 38 | 33 | 22 | 31 |
| USA | 28 | 20 | 18 | 23 |
| EU | 33 | 23 | 25 | 28 |

Nei 38 mesi negativi TR l'indice contribuisce per −45,94 punti logaritmici, la cassa per −0,02, la prima e la seconda posizione per −115,30 e −25,06, il ritardo per −15,66 e il residuo per +11,38. La somma prima degli arrotondamenti dà −190,60. Ventotto mesi hanno un residuo sfavorevole. Un mese di forte protezione può compensarne molti, come nel marzo 2020 con +29,02 punti logaritmici di residuo. In ottobre 2026 il conto perde il 16,77% semplice, malgrado il lieve guadagno dell'indice. Il piano assegna al primo strumento mediamente il 91,03% e il contributo relativo della prima posizione raggiunge −19,52 punti logaritmici. Il peso medio ordinario su 82 mesi è 78,31% per la prima e 21,49% per la seconda. Un contributo più grande della prima dipende anche dalla maggiore esposizione.

Su tutti gli 82 mesi TR, la selezione contribuisce per +122,14 punti logaritmici e il residuo per −54,28. Il ritardo contribuisce per +30,07 punti fino al 2025 e −23,51 nei dieci mesi 2026. Non si può attribuire la perdita sistematicamente al giorno di attesa. Nelle 30 metà TR la selezione è favorevole in 24, ma solo in 13 limitando la verifica al 2025. Al netto di tutti i passaggi il conto supera il riferimento ampio ideale in 13 metà nell'intero periodo. Il residuo è sfavorevole in tutte e 30. Il confronto esplorativo contro la concentrazione sul primo dà +15,29 punti logaritmici a favore delle due posizioni nel catalogo TR e scarto positivo in 19 metà su 30. Il guadagno medio sulle metà è però −0,22 punti. Sostituire il secondo strumento con il primo è un confronto diverso dal sostituirlo con l'indice.

La scomposizione coincide con il rendimento del conto su tutti i 93 percorsi con errore cumulato massimo sotto 3 × 10⁻¹³ punti logaritmici. Nei cataloghi TR e USA nessun intervallo del piano usa un'apertura mancante. In EU il piano usa quattro intervalli con almeno un'apertura mancante e il riferimento due. Nessuna posizione attiva inizia prima di una prima apertura osservata.

## Come leggere i risultati

Tutte le colonne di contributo sono punti logaritmici cumulati, cioè 100 volte il logaritmo naturale del rapporto fra due valori, anche se il periodo è inferiore a un anno. La somma di indice, cassa, primo, secondo, ritardo e residuo coincide con la variazione logaritmica del conto. Per esempio, un valore x corrisponde al fattore moltiplicativo exp(x/100). Le differenze di CAGR hanno altre unità.

- **Indice** è il rendimento del riferimento ampio di ciascuna area a investimento pieno, senza attriti e con reinvestimento delle distribuzioni. **Cassa** misura lo scarto fra l'indice investito nella stessa proporzione totale del piano H e l'indice investito al 100%. La parte liquida rende zero.
- **Primo e secondo** misurano il contributo di ciascuna posizione rispetto all'indice per la quota di capitale che le compete. La somma è la selezione a parità di esposizione. Il piano ideale prima del ritardo include già le decisioni a monte su nomi, pesi e astensione. Il confronto misura le posizioni effettivamente proposte e non separa il merito dei singoli modelli che le hanno prodotte.
- **Ritardo** è lo scarto fra il piano ideale spostato di una seduta e lo stesso piano senza spostamento. Si parte liquidi nella prima seduta della simulazione ritardata. I piani ideali riequilibrano a ogni apertura con quantità frazionarie, senza attriti.
- **Residuo** è lo scarto fra il conto H con C di F05 e il piano ideale a una seduta. Include protezioni, esposizione effettiva, ribilanciamenti, disponibilità di cassa, regole sui dividendi, esecuzione e costi. Per attribuirlo a una singola regola servono i confronti separati sui conti.
- **Secondo contro primo** confronta il piano ideale con uno che investe tutta la quota investita prevista sul primo strumento mantenendo lo stesso peso totale. Conta il vantaggio rispetto alla concentrazione sul primo. È una lettura alternativa, da non sommare alle sei componenti principali.

Per ogni intervallo fra aperture, il rendimento semplice del titolo deriva dal prezzo finale più la distribuzione se dovuta, diviso il prezzo iniziale, meno uno. Negli USA e in Europa si usano le serie rettificate di F05. Per TR la distribuzione è quella di competenza della seduta successiva. Chiamando b il rendimento dell'indice, w₁ e w₂ i pesi, r₁ e r₂ i rispettivi rendimenti, il fattore di riferimento prima della selezione è A = 1 + (w₁ + w₂)b. Per ciascuna posizione eᵢ = wᵢ(rᵢ − b) e x = (e₁ + e₂)/A. Il contributo logaritmico di ciascuna è 100 (eᵢ/A) log(1+x)/x. Per x uguale a zero si usa il limite unitario del rapporto fra log(1+x) e x. Così l'ordine di inserimento delle due posizioni non altera il risultato. Il programma verifica l'identità giornaliera, mensile e sull'intero percorso prima dell'arrotondamento.

Le aperture seguono le valorizzazioni di F05. Le colonne incerte_0, incerte_1 e incerte_indice contano gli intervalli in cui almeno un'apertura rilevante manca secondo il marcatore di F05, rispettivamente nei due piani e nel riferimento. La valorizzazione riportata può differire da un prezzo negoziabile. I mesi in perdita sono individuati dopo l'osservazione del conto H con C. Sono un sottoinsieme diagnostico, senza uso predittivo. Le 30 metà per area condividono periodi e strumenti. L'esercizio è descrittivo e non dimostra causalità.

## Riproduzione

Usare le directory dei piani F06 e dei risultati F05, con una cartella separata per gli esiti. Richiede Python 3.12 con asserzioni attive, NumPy e pandas.

```bash
python3 -B scomponi.py "$PIANI" "$F05" "$USCITA"
```

[Cataloghi interi](cataloghi.csv) e [controlli di quadratura](riscontri.csv) comprendono tre aree. I file mesi_TR, mesi_USA e mesi_EU mostrano le componenti mensili dei cataloghi. I file schede_TR, schede_USA e schede_EU coprono ciascun catalogo e le sue 30 metà. La colonna n indica i mesi di ciascuna riga. Le colonne massa_1 e massa_2 sommano i pesi giornalieri del piano iniziale. Dividere per sedute per ottenere i pesi medi. Il [riepilogo delle metà](meta.csv) include media e mediana degli scarti cumulati fra le metà, anche quando il numero di mesi negativi differisce. I contatori con suffisso sotto identificano mesi con lo scarto indicato negativo. Il file riscontri riporta i saldi teorici da 10.000 unità iniziali in euro per TR ed EU e dollari per USA. Solo il saldo conto_finale proviene dal conto con gli attriti di F05.
