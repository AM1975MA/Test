# ET203 · Revisione indipendente dei conti di X

[Protocollo](PIANO.md) · [Controllo delle scelte](SCELTE.md) · [Codice contabile](revisore.py)

## Copertura e repliche

Ho verificato contro OLC108 le serie nominali dei [239 ISIN distinti](out/audit_prezzi.csv) selezionati nei piani X dal 2024. Corrispondono aperture, minimi, massimi, chiusure, volumi, dividendi, frazionamenti e flag di osservazione. Nessuna serie necessaria assente, nessun frazionamento nel periodo. A e B replicano esattamente ET202B, compresi saldi, azioni, conteggi e 303.414 eseguiti L e P e 917.829 eseguiti D2. Questi sono controlli tecnici su dati già studiati.

## Quadratura e possibili limiti di esecuzione

- Nei [3.640 percorsi TR L e P](out/audit.csv) ho controllato tutti i 765.513 eseguiti simulati. Verifiche su appartenenza al paniere, permessi alla seduta effettiva, titolari del piano pertinente anche con ritardo, quote intere, stop, commissioni, margine, cassa, distribuzioni e valorizzazione. Riconciliati i [tagli di quantità](out/audit_tagli.csv) per volume o permesso. Errore massimo sul patrimonio inferiore a un milionesimo di euro.
- Per i [5.460 percorsi frazionari D2](out/audit_D2.csv) TR, EU e USA ho verificato 2.292.249 eseguiti, compreso lo storico precedente alla finestra di confronto. Ho ricostruito la cassa e il patrimonio di ogni percorso, controllato costi, prezzi, soglie sugli stop effettuati e permessi sugli acquisti. Errore massimo inferiore a un milionesimo nelle unità del conto.
- Sul catalogo nello scenario base ho aggregato per titolo e seduta le quantità assolute degli ordini di ciascuna variante e confrontato l'importo in quote con il [volume giornaliero Xetra](out/audit_volumi.csv). Il 3 giugno 2025 L supera la giornata intera con A e Q al 193,4% e D al 177,3%. Il massimo di C su L è 37,9%. Su P nessuna variante supera la giornata intera, ma D e A arrivano al 38,4%, C al 7,6%. I vincoli di acquisto usano volumi storici e le vendite restano ipoteticamente eseguibili.

## Esito e diagnostica

Ho ricostruito dai saldi 50 riepiloghi di CAGR, calo massimo, Sharpe e Sortino e tutti i [20 confronti economici rispetto ad A](out/audit_soglie.csv), compreso Q diagnostico. Nessuna variante supera tutti i criteri. Su P, a C e D manca solo il saldo relativo positivo senza i tre mesi più favorevoli. C passa da +3,08% senza il primo a −3,65% senza i primi due e −9,09% senza tre. D passa da +2,31% a −3,47% e −5,65%. I piani originari restano fermi durante le omissioni.

Per le [192 verifiche sul catalogo](out/audit_parita.csv) ho ricostruito l'esposizione valorizzando le quantità dopo gli scambi di apertura e prima degli stop. Ho ricalcolato la volatilità da finestre esplicite dei soli rendimenti già conclusi. Su P a pari rischio stimato C perde 2,14 punti di CAGR rispetto ad A e D perde 0,39. La riscalatura è una diagnosi senza ulteriori costi di negoziazione. Ho riconciliato anche le [48 bande simultanee](out/bande.csv) con blocchi di 3, 6 e 12 mesi, usando i calendari del piano e i rapporti mensili diretti dei patrimoni. Tutte comprendono zero.

Dalla cartella lab, dopo le analisi e le diagnosi, eseguire `python et203/revisore.py`. L'opzione `--prezzi` esegue solo la verifica OLC108. La revisione usa i piani e i registri simulati conservati. Restano aperti gli ordini omessi, le revisioni dei dati, la negoziabilità a ogni data, la profondità e l'esecuzione reale su TR.
