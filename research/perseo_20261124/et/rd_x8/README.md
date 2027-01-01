# Perseo ETF · X8 · Dalla previsione al rendimento

1 gennaio 2027 · Pipeline quantitativa ETF · Studio retrospettivo su TR, USA ed EU a 5 e 21 sedute.

Il [piano](PIANO.md) fissa la regola di scelta, il trattamento delle date senza previsioni, i confronti e i criteri di verifica. [X8EU](EU.md) precisa il controllo di copertura europeo e [X8D](ATTRIBUZIONE.md) la simulazione senza costi. I riferimenti rimangono Z e I150. Nessuna modifica operativa.

## Lettura

- [Copertura](out/copertura.csv) e [controllo europeo](out/copertura_eu.csv). Separare l'assenza di un segnale dall'assenza di un esito futuro misurabile. Un ciclo privo di segnale adotta le scelte di Z.
- [Contabilità](out/contabilita.csv) e [riscontro](out/tc.csv). Il confronto esterno riguarda quattro statistiche su rendimenti già simulati.
- [Confronti del triennio](out/triennio.csv), [sensibilità](out/stress.csv) e [mesi forti](out/picchi.csv). In ciascuna cella usare la mediana delle partenze. Una differenza appaiata tra due metodi variabili può differire dalla sottrazione delle loro mediane. Le partenze si sovrappongono.
- Il criterio congiunto richiede rendimento totale e ordinario superiori, nessun picco peggiorato e calo massimo non maggiore. Servono un cambio effettivo del piano e almeno un picco con segnale attivo. Le date dei picchi restano quelle di Z c1 in tutti gli scenari.
- La simulazione supplementare ricalcola l'intero conto a commissioni e slittamento sugli stop nulli usando gli stessi segnali. Le serie giornaliere, le risposte storiche, gli ordini e il rapporto dettagliato restano nell'archivio privato di ricerca.

## Replica locale con gli archivi di origine

Su Linux creare una directory di lavoro vuota con il codice in `x8`. Occorrono Bash, unzip, sha256sum e Python 3.12.16 con NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 e PyArrow 25.0.1. La cartella indicata come argomento deve contenere i nove archivi già disponibili all’autore, identificati da [fonti.sha256](fonti.sha256). Il motore è quello di rd_x3 alla revisione indicata nel piano.

```bash
bash x8/run.sh /percorso/archivi
```

Per ripetere anche il controllo numerico supplementare, copiare prima in `private8` le sei risposte già registrate `tc_*_out.json`. Le richieste sono ricalcolate localmente. Nessuna nuova chiamata di rete. Il programma scrive nella directory di lavoro in `tmp8`, `private8` e `x8/out`. Non usare l’opzione Python -O perché disabilita i controlli.

Il codice di simulazione è in [core.py](core.py), [europa.py](europa.py) e [sim.py](sim.py). [analysis.py](analysis.py) calcola i rendimenti e gli intervalli per famiglia di confronti. [attrib.py](attrib.py) scompone il divario sui mesi forti e ordinari e ricostruisce i conti senza costi. La validazione su una nuova storia di mercato resta aperta.
