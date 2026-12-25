# Replica W03

Estrarre l'archivio privato Perseo_W03.zip in una cartella nuova. Dalla radice verificare con sha256sum --quiet -c CONTENUTI_W03.sha256. I risultati, i confronti statistici e il rapporto si possono ricostruire direttamente con python W03/statistica.py, python W03/wolfram.py e python W03/rapporto.py. Il rapporto viene scritto in /mnt/data. Gli esiti grezzi annuali sono cumulati, compresi gli anni parziali.

## Input e motori

Ripartire dalla replica privata W02 in Library /ETF, Perseo_W02.zip, SHA-256 c4140560c135998584cdda9f09efca80a30acf6cbf34c7206974dd06be3bdb43. Seguire W02/RIPRISTINO.md per ricostruire l'ambiente W02 senza modificare gli archivi di origine. Nella stessa radice estrarre W03. I dati dei singoli strumenti restano privati. Il file W03/fonti.sha256 verifica i pannelli F29, le barre nominali, le matrici preparate da EQ12, i motori di ET182, ET193, ET207 e i due confronti W02. Le matrici sono quelle della replica originale. Versioni usate Linux x86_64, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++ con C++17.

Lanciare bash W03/replica.sh. La replica usa gli ordini LEAN privati inclusi per il confronto finale. Per rigenerarli usare LEAN=1 bash W03/replica.sh dopo aver ripristinato dalla procedura W02 i quattro file con impronte in lean206/metadata.sha256, con SDK .NET 10 e QuantConnect.Lean 2.5.18356. La verifica confronta ogni ordine e patrimonio giornaliero. Il nome EUR nelle uscite LEAN significa area EU e metodo R. I dati di mercato per LEAN si rigenerano sotto feed03. Non servono credenziali di broker.

Valutare W03/confronti.wl con Wolfram Language. Le 12 serie arrotondate a dieci decimali sono in ordine R, T, P, E per TR, USA ed EU. Il risultato originale è in wolfram_output.txt. Le colonne riportano i 12 CAGR, poi le nove differenze, i limiti inferiori e superiori. I risultati Python e Wolfram provengono da generatori casuali distinti.

## Traccia di controllo

- I codici dei candidati concatenano R per rango o Q per quarta potenza, 10 per 0,1, 01 per 0,01 o 100 per 1 e L per secondo libero o C per filtro di correlazione. I primi tre candidati sono i Ridge lineari senza filtro, a partire dal riferimento. I piani regionali precedenti non alimentano alcuna previsione.
- File fit, interni, verifiche e conti_interni per la maturazione. Candidati e criteri per le decisioni. Gli indici numerici sono a base zero negli array names di F29. Il conto economico interno è limitato a intervalli completi prima dell'embargo. Il suo ultimo valore è osservato all'apertura prima del nuovo ribilanciamento. Il conto esterno ha una sola storia di posizioni per regola.
- File audit, secondo, orologi e lean per i controlli. Risultati, mesi, ordini e nav documentano le prove principali. Coppie, rimozioni, settembre, sostituzioni, robustezza e pari documentano gli approfondimenti successivi. La colonna comuni in rango considera i mesi con esito a 21 sedute valutabile, le colonne uguali, uno e zero in qualita si riferiscono invece a tutti i 55 piani. Il percentile nel primo decile ha soglia 0,90. Le bande della famiglia ulteriore sono solo diagnostiche.
- Cronologia del collaudo. La prima interfaccia sperimentale passava i passi della matrice dello stop in byte invece che in elementi. I tre tentativi sono stati respinti dal controllo del motore e scartati prima di produrre conti W03. La versione inclusa usa passi 2 e 1. R replica tutte le cinque simulazioni UNICA TR di W02. Il controllo finale comprende i confronti LEAN.

Archivio di ricerca storica. Nessun ordine reale. Gli input senza prova della loro versione storica mantengono il limite indicato in README.md.
