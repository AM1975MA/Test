# Verifica indipendente F21

Dopo la ricostruzione degli ingressi privati e dei conti, eseguire dalla radice con le asserzioni attive.

```bash
OPENBLAS_NUM_THREADS=1 python3 -B f21/revisione/riesame.py
OPENBLAS_NUM_THREADS=1 python3 -B f21/revisione/dissenso.py
```

La prima procedura accetta anche il nome di una singola area per controllarla senza scrivere i risultati. La ricostruzione segue il [piano](../PIANO.md) e usa solo i file degli ingressi e dei conti. Si condiziona alle serie di patrimonio simulate. Il [riscontro contabile](../audit/) verifica separatamente l’esecuzione.

## Selezioni e cronologia

[scelte.csv](scelte.csv) aggrega un’area, uno scenario di apprendimento e una popolazione. I conti sono le composizioni, con tre decisioni per mese fra C, A e P. Il conteggio delle scelte comprende quelle obbligate all’avvio. Le stime sono i singoli punteggi finiti. Lo scarto è il massimo errore assoluto sui punteggi. Le colonne con suffisso 36 coprono gennaio 2022 – dicembre 2024, quelle con 82 l’intero periodo.

Per ogni conto si verifica l’identità di Z e g con le versioni archiviate. Una scansione calcola la distanza dall’ultima uguaglianza o superamento del massimo. Per ogni mese si fa avanzare il confine dei dati ammessi fino all’ultima chiusura distante almeno cinque sedute dall’inizio del mese. Si ammettono al massimo 30 osservazioni. Prima della dodicesima maturata si controllano la scelta di avvio e l’assenza di stime. Lo stato di g alla vigilia pesa il doppio quando coincide con lo stato storico alla vigilia del mese di origine. I pesi hanno emivita di dodici mesi e si normalizzano sulla finestra ammessa. I punteggi usano logaritmi di rapporti e somme compensate, con tolleranza assoluta 10⁻¹². Si controllano tutte le scelte, le numerosità interne e la copia giornaliera di pesi, limiti e modalità prima del ritardo. Per C la modalità è fissa e i pesi e i limiti sono quelli dell’alternativa selezionata. I giorni operativi escludono l’ultima data di valorizzazione.

## Stagnazione

[stallo.csv](stallo.csv) riporta i risultati dei cataloghi e i conteggi delle 30 metà per area. Lo stallo conta le sedute dal giorno seguente il primo saldo di gennaio 2022 al primo saldo di gennaio 2025 compreso in cui il massimo risale ad almeno 63 sedute. Il picco storico decorre dal 2020. Le sensibilità misurano il massimo ripartendo dal primo saldo di gennaio 2022, la soglia a 42 e 84 sedute e lo spostamento dei due estremi di una seduta verso il passato. I rendimenti sono composti in percentuale.

Le sei verifiche confrontano ciascuna regola con Z. Occorrono almeno 21 sedute di stallo in meno, almeno due punti percentuali in più sugli ordinari brevi locali, conservazione del calo massimo nei 36 mesi rispetto al picco storico, del rendimento continuo dei 36 mesi, del fattore composto nei mesi forti di H c1 sull’intero periodo e del numero di tali mesi con guadagno della regola almeno pari al 10%. Le colonne con suffisso _30 contano le metà che superano ogni controllo. La colonna tutti6 richiede la simultaneità di queste sei condizioni. Il confronto limitato ai soli mesi forti dei 36 e il calo rispetto al massimo locale sono sensibilità aggiuntive. I dieci criteri ereditati sono verificati nel [riscontro contabile](../audit/).

## Divergenze fra i selettori

[dissenso.csv](dissenso.csv) separa i 36 mesi secondo lo stato di g noto alla vigilia, sempre nello scenario di stima c1 o c2, anche sotto stress. Una scelta diversa fra A e P può dare piani equivalenti. Si contano separatamente differenze di peso e di difesa durante il mese. Le modalità S, M, F e C, che applicano la stessa forma di stop, sono equivalenti a parità di pesi. Una modalità diversa può anche restare inattiva per l’intero mese.

Le differenze espresse in punti base sono somme di differenziali logaritmici di P rispetto ad A sui due conti continui, misurati tra le prime aperture di possibile applicazione di due piani mensili successivi. La seconda misura limita il conteggio ai mesi con piano diverso. I conteggi per le metà si sommano su 30 composizioni, le differenze di rendimento si mediano sulle 30 composizioni. Le decisioni precedenti hanno lasciato posizioni e liquidità potenzialmente diverse. Il differenziale descrive le traiettorie e non identifica l’effetto causale della scelta del singolo mese.

Queste verifiche condizionate allo stesso storico non costituiscono una conferma su dati nuovi. Le composizioni, le finestre, le regole e gli stress si sovrappongono.
