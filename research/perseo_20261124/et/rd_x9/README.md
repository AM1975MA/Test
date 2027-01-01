# Perseo ETF · X9 · Convenienza del cambio del secondo ETF

1 gennaio 2027 · Pipeline quantitativa ETF · Ricerca storica successiva a X8. Si mantiene Z come riferimento. Nessuna modifica operativa.

## Mappa della verifica

- [Protocollo](PIANO.md). Tre mercati, tutte le partenze a 5 e 21 sedute, costi e ritardi. I mesi eccezionali sono definiti solo per la valutazione.
- [Universo e segnali](base.py) e [controllo di copertura](coverage.py). La prima posizione di Z rimane invariata nel piano. La sostituzione del secondo si interrompe al cambio della coppia, all'azzeramento del peso o alla fine del ciclo.
- [Cambi isolati](labels.py). Stato iniziale della singola scelta prelevato dal conto Z, con cassa, ordini pendenti, posizioni, blocchi e memoria del motore. Confronto in euro con ritorno al piano. Verifiche di parità con il calcolo dall’inizio.
- [Apprendimento](learn.py). Stima mensile ad espansione con esiti completamente osservati prima della previsione. Escludere le variabili future anche dalle statistiche di standardizzazione.
- [Conto continuo](sim.py) e [valutazione](analysis.py). Il calcolo per singolo cambio descrive il beneficio locale. I percorsi completi misurano il risultato sul patrimonio tenendo conto delle scelte precedenti.
- [Verifica supplementare](CONFERMA.md) e [conferme storiche](confirm.py). Distinguere le regole esplorative dalla regola principale. [Controllo di concentrazione](europe.py) con esclusione a turno dei mesi di proposta e separazione della base patrimoniale dal guadagno monetario.

## Replica locale

In una nuova cartella collocare il codice nella sottocartella x9. Sono richiesti Linux, Bash, unzip, sha256sum, Python 3.12.16 con NumPy 2.3.5, pandas 2.2.3, PyArrow 25.0.1 e SciPy 1.17.0. Usare un interprete con asserzioni attive. Il primo argomento è la cartella dei nove archivi verificati da X8, il secondo è il pacchetto completo X8. Nessuna richiesta di rete.

```bash
bash x9/run.sh /percorso/archivi /percorso/Perseo_X8.zip
```

I risultati di ricerca, le serie, gli ordini e il rapporto dettagliato sono conservati nel fascicolo privato del progetto. Le note di ripresa e la decisione sono registrate in Smart Wiki. I controlli sullo stesso campione verificano la ripetibilità del calcolo. La verifica su nuove date resta aperta.
