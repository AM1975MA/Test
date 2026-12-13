# HF06 · Metodo e replica

[Rapporto](README.md) · [Protocollo HF06](../../../docs/perseo/esperimenti/HF06_20261213.md) · [Estensione successiva HF06B](../../../docs/perseo/esperimenti/HF06B_20261213.md) · [Impronte](results/SHA256SUMS)

## Precedenti e input

[U60](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u60/RAPPORTO_PERSEO_U60.md) ha già confrontato sedute positive fra ETF simili. [U95](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u95/VICINO_AL_MASSIMO.md) ha considerato la distanza dal massimo. Q3 nel pacchetto Q usa anche efficienza e quota dei rialzi su 21 sedute. HF06 misura il contributo di ulteriori proprietà del percorso condizionatamente alla posizione e alle informazioni di prezzo del modello attuale.

Usare le cartelle hf_mensile e hf_incremento di questa revisione, compresi i risultati. La [scheda HF01](../../../docs/perseo/esperimenti/HF01_20261213.md) identifica gli archivi originali. Perseo_Q_Ricerca_20261213.zip ha SHA-256 471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424. Perseo_ETF_test_20261212.zip ha SHA-256 a6846e5cf170bd6ec3f5075ea1a22f250fa882f7fa54dbd101680558afef18b2. Entrambi verificati. La rete usa le previsioni HF01 congelate identificate da 028d12c8f5734751a26179904cfedc8b4b6347c611c48a2dee842fbc307de116. Nessuna nuova inferenza delle reti. Si applicano i limiti di [HF01](../hf_mensile/REPLICA.md), compresa la configurazione originale di esecuzione. Dati di prezzo, disponibilità storica, universo, distribuzioni, cambio e sovrapposizione con il preaddestramento non sono certificati. La ricerca storica è esplorativa.

## Comandi

Linux e Python 3.12 con le dipendenze di Q come in [HF05](../hf_valore/REPLICA.md). Estrarre in directory separate. Eseguire in una nuova copia di lavoro, con spazio per le matrici temporanee.

~~~bash
export PERSEO_Q=/dati/Q
export PERSEO_ARC=/dati/archivio
test -e "$PERSEO_ARC/inputs" || ln -s "$PERSEO_Q/inputs" "$PERSEO_ARC/inputs"
cd research/perseo_20261124/hf_percorso
bash run.sh
sha256sum results/SHA256SUMS
python lettore.py
~~~

Il manifesto rigenerato deve avere SHA-256 5647c3acf81ca0ad067f8c03becfe3c3a014ea3b87d8011792cb4001a1231423. Le fasi replicate in una seconda directory hanno restituito i 66 file di dati identici byte per byte. Senza gli archivi, è possibile verificare le tabelle e generare il lettore con pandas.

~~~bash
(cd results && sha256sum --quiet -c SHA256SUMS)
python lettore.py
~~~

## Come leggere i calcoli

1. [percorso.py](percorso.py) riusa la rosa e il calendario di [HF02](../hf_incremento/fit02.py). 2.640 linee fra il 2020 e ottobre 2026, 1.869 valutate dal 2022. Ogni data comprende Top 10 ed eventuali titolari esterni, senza duplicazioni. L’indice row rimanda a HF01. I prezzi originali e i pesi delle reti non sono inclusi. La validità per la previsione richiede aperture e volumi positivi agli estremi per l’intera rosa. Nessuna esclusione basata sull’esito nelle simulazioni del conto.
2. La finestra contiene le ultime 64 chiusure finite e positive antecedenti. Su n = 21 e 63 variazioni usiamo il logaritmo del prezzo relativo alla prima chiusura. La scala è il maggiore fra 10⁻⁸ e la deviazione standard campionaria delle variazioni logaritmiche per radice di n. Gli scarti dalla retta e dal massimo progressivo sono normalizzati per la scala. La durata è la sequenza più lunga sotto il massimo divisa per n. La concentrazione è la somma dei tre maggiori movimenti assoluti divisa per la somma di tutti. Nella Top 10 il minimo di ciascuna misura riceve 1, il massimo 0, con ranghi intermedi uniformi e parità medie. La media degli otto ranghi produce quality. Il modello Stabile aggiunge a Prezzo 0,005 × (quality − 0,5). Le righe esterne hanno valore neutro.
3. [Invarianze](results/invarianze.csv). Invertire l’ordine delle variazioni mantiene rendimento, volatilità, efficienza, quota di rialzi, concentrazione e scarto quadratico dalla retta. Quest’ultimo si riflette nel tempo con segno opposto. La rotazione ciclica di metà finestra ne cambia il valore. Durata e profondità possono cambiare già con l’inversione. Il test di [cronologia](prefissi.py) ripete gli adattamenti su prefissi e su dati futuri perturbati in 14 prove. Scarto nullo sulle caratteristiche e inferiore a 5 × 10⁻¹⁹ sulle stime.
4. Adattamento crescente a ogni inizio trimestre, con soli esiti interamente maturati prima del trimestre, almeno 12 origini per conto. Regressione ridge 0,10, pesi uniformi fra conti, date e linee all’interno della data. Variabili centrate per rosa e scalate sul passato come in HF02. Il controllo Prezzo riproduce le differenze di HF02 con scarto massimo per linea inferiore a 1,7 × 10⁻¹⁷. I valori esportati sono relativi alla rosa. La costante di mercato comune si annulla nelle differenze. L’aggiunta di ciascun blocco rimuove la proiezione lineare ponderata sui controlli di training e stima la correzione sui residui. La perdita finale è la parte positiva del rendimento cambiato di segno. È distinta dal massimo calo nel corso della finestra.
5. Le sigle Esteso ed EstesoP identificano il controllo con frequenza delle variazioni logaritmiche positive ed efficienza firmata a entrambi gli orizzonti e lo stesso con Percorso. Efficienza è il movimento netto diviso per la somma dei movimenti assoluti. Ordine esclude la concentrazione, P21 e P63 isolano gli orizzonti. Toto aggiunge a Percorso la sola differenza fra quantili 90 e 10 a 21 sedute del modello da 2,5 miliardi di parametri.
6. [coppie.py](coppie.py) orienta i differenziali dal rango migliore al successivo. Tolleranza di parità 10⁻¹². Una parità vale metà per l’accuratezza, il confronto diretto HF06 ripartisce a metà la preferenza. Nel sottogruppo comparable lo scarto fra rendimenti a 21 variazioni non supera metà della volatilità giornaliera media della coppia per radice di 21. Rapporto fra la maggiore e la minore volatilità entro 1,25. Per il massimo calo si usano solo sequenze complete di aperture finite e positive. Le sensibilità applicano gli stessi punteggi a date locali, periodo dal 2023, mese intero ed esiti D2 rettificati. Le stime alle origini non sono ricostruite sui prezzi corretti.
7. [parita.py](parita.py) studia anche le quasi parità successive. Qui a parità si mantiene il rango migliore, come in assenza di accordo. Per questo la colonna vs_rank di HF06B può differire leggermente da HF06. Nelle tabelle B_parita si usano tutti i mesi disponibili per ciascun mercato. B_bande usa mesi comuni separatamente per il rendimento e il calo. I 30 confronti hanno un unico quantile simultaneo, con gli stessi ricampionamenti e diverse maschere di disponibilità. Il lettore mostra le medie per mercato nella selezione delle quasi parità e le medie comuni nella selezione generale.

## Incertezza, scelte e controlli

Media all’interno del mese prima del bootstrap. Si conservano i buchi sul calendario, 12.000 campioni appaiati a blocchi circolari di 6 mesi, anche 3 e 12, seme 20261212. Quantile 95% del massimo assoluto standardizzato. Famiglie separate di 33 confronti principali, 42 economici e 30 successivi. Le bande economiche sono sui log mensili annualizzati. Sette contrasti economici hanno esiti coincidenti senza variabilità, gli altri 35 intervalli includono zero. Le correzioni non eliminano la selezione sullo storico già noto.

[conto06.py](conto06.py) riproduce i vincoli di HF02. Si filtrano le alternative prima della scelta, mantenendo il piano originale tra le possibilità. Il punteggio economico è il peso della posizione per lo scarto previsto fra entrante e uscente meno il costo incrementale stimato sullo stato del conto. Il veto è terminale. Il preventivo può essere negativo quando un piano richiede meno operazioni. [conto06b.py](conto06b.py) applica anche la soglia sulle previsioni e il premio di preferenza di 25 punti base sul differenziale prima di moltiplicarlo per il peso. Tra più candidati vale il migliore vantaggio netto positivo. Il premio resta escluso dal patrimonio.

C01 parte da 10.000 nel gennaio 2020, USD negli USA ed EUR negli altri due panieri. Cassa senza interessi, imposte escluse. Costi di 15 punti base per lato più 1 per ordine, stress con 30, ritardo di una seduta, combinazione con altri 10 punti base sugli stop. Le azioni e gli attriti sono simulati separatamente a ogni passo. I conti hanno tutti i 58 mesi della prova. I codici delle posizioni sono anonimi e locali a ciascuna esportazione. L’ultima apertura serve solo a valorizzare.

I due gruppi di 72 percorsi includono i controlli F7 e UNICA ripetuti. Per gruppo 124.848 valorizzazioni, 84 controlli di cronologia e rispettivamente 37.338 e 36.802 eseguiti. Errore massimo della ricostruzione patrimoniale sotto 3 × 10⁻¹¹. Le anomalie di volume e minimo rimangono in [conto_sedute](results/conto_sedute.csv) e [B_conto_sedute](results/B_conto_sedute.csv). I [criteri economici](results/conto_criteri.csv) richiedono anche tenuta negli stress, dopo omissioni, dal 2023 e senza i mesi decisivi. La seconda analisi del conto è descrittiva.

La revisione indipendente ha riprodotto le 17 colonne di previsione, le 5.679 righe di confronti tra coppie sui quattro campioni, le 396 righe di inferenza predittiva, le 252 economiche, le 90 successive e 2.784 decisioni per ciascun gruppo sperimentale di 48 percorsi. I patrimoni concordano entro l’arrotondamento a sei decimali. [Verifiche automatiche](verifica.py)
