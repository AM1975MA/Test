# ET197 r1 · Revisione indipendente

**Esito.** Nessuno dei 12 confronti supera tutti i criteri economici sul nominale. Il filtro D manca anche la soglia del segnale rispetto ad A. La riduzione dei problemi di volume giustifica un indicatore di eseguibilità separato. Non basta a validare l’esclusione preventiva.

## Controlli ripetibili

Eseguire da lab con `python et197/revisore.py` dopo i conti e le misure del segnale. La revisione usa le matrici private e gli eseguiti simulati. Non richiama il filtro o il motore contabile. Riutilizza la logica di controllo indipendente ET196 per prezzi, quote e stop.

- Ricostruiti 3.196 elenchi per prefissi del campione dei controvalori ET196, inclusi i 90 ordinamenti casuali fissi e le quote mensili per gruppo. Le 43 scelte per variante e per elenco, sia con sia senza il vincolo di cluster, rispettano l’ammissibilità. Il riscaldamento è comune.
- [Quadratura](out/revisione.csv) su 7.520 conti, compresi F7 e il controllo DIN senza O_7, quattro scenari e quattro modalità. A riproduce esattamente ET196 per NAV, movimenti, azioni e numero di eseguiti. La modalità chiusa è confrontata con il nominale. Verificati 1.726.742 eseguiti simulati compresi quelli ripetuti tra scenari, prezzi di apertura e stop, costi, capienza quando richiesta, margine, quote intere, saldi, distribuzioni e patrimonio. Errore massimo sul patrimonio inferiore a 0,000001 euro.
- Zero acquisti fuori dal piano efficace. Sul nominale 1.213 acquisti nei conti simulati sarebbero stati esclusi dal nuovo elenco prima della sua efficacia. Per B, C e D sui tre modelli principali sono zero nello scenario ordinario e otto con ritardo. Il blocco immediato elimina tutti i casi. D continua a perdere rispetto alla mediana casuale.
- [Soglie ricalcolate](out/revisione_soglie.csv) direttamente dai NAV. Le quantità sono frazioni. Per E si prende la mediana dei singoli confronti, incluso il peggiore degli stress e il maggiore calo aggiuntivo per replica. Superiori conta i controlli superati in CAGR. Senza3 elimina fino a tre mesi di vantaggio relativo. Come controprova esplorativa, senzaTrePeggiori elimina i tre mesi peggiori del candidato. Anche con questo vantaggio D resta sotto A in termini cumulati del 17,52% con UNICA, del 20,59% con UO e dello 0,98% con X. Per X lo scarto dipende quindi in gran parte da pochi mesi.

## Riserva

La soglia di volume è fissa e ignora la dimensione effettiva del singolo ordine. I volumi osservati sono un sostituto imperfetto della liquidità disponibile sulla sede di esecuzione. La capienza limita solo gli acquisti. Anche includendola restano operazioni su A di importo superiore al volume giornaliero osservato per il titolo. La graduatoria storica dei CAGR va interpretata con questo limite. Gli elenchi E hanno dimensioni e gruppi abbinati, ma non lo stesso numero di famiglie o lo stesso ricambio di D. I dati dei fondi sopravvissuti, le classificazioni a posteriori e i 34 mesi già studiati impediscono di considerare questo confronto una conferma prospettica.
