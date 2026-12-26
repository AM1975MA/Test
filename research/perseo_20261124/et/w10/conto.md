# W10 · Conto e controlli

Ripristinare W09 e la sua variante senza Q, poi le due matrici Xetra di ET206 nella cartella conto_TR. Le impronte sono indicate in et208/conto/fonti.sha256. Dalla radice eseguire `OPENBLAS_NUM_THREADS=1 python -B W10/conto_test.py --nominale`.

## Regole

Il simulatore Python esegue il piano e i segnali di rischio di t meno il ritardo. Il conto parte con 10.000 liquidi. Lo stop usa la chiusura precedente disponibile alla seduta di esecuzione e la distanza del piano ritardato. Se il titolo apre sotto soglia, il prezzo di partenza è l'apertura. Altrimenti la vendita avviene sulla soglia se il minimo la raggiunge. Lo slittamento si sottrae al prezzo. Uno stop può seguire un acquisto nella stessa seduta. Restano attivi lo shock sistemico ove previsto dalla variante e le condizioni di rientro SHOCK_DEPTH. Il patrimonio giornaliero precede le operazioni, inclusa l'ultima apertura di sola valutazione.

Per le quote intere si arrotonda per difetto il 95% di ciascun obiettivo monetario diviso per il prezzo di apertura. Il 5% è una riduzione del capitale di riferimento prima delle spese, non una garanzia sulla cassa netta. Le vendite finanziano gli acquisti, poi si applicano gli stop. Ogni eseguito costa una unità più la percentuale per lato prevista dallo scenario. Le frazioni di riferimento mantengono la compensazione simultanea originaria. Le quantità ricavate al prezzo di apertura presuppongono che quel prezzo rimanga accessibile durante il dimensionamento.

TR con quote intere usa le barre nominali Xetra e i dividendi accreditati alla data presente in archivio, senza reinvestirli. Le date effettive di pagamento non sono verificate. Gli altri due cataloghi e il confronto frazionario impiegano le serie di W09 senza Q. In assenza di prezzo di apertura si rinvia il ribilanciamento. Il conto nominale riporta l'ultima apertura disponibile per valorizzare la posizione.

Nel solo stress del volume gli acquisti si riducono all'1% della mediana delle 20 sedute precedenti, con arrotondamento per difetto alle unità. Le sedute prive di quantità ricevono zero. Per TR nominale anche le barre non valide ricevono zero nel calcolo storico. La quota eccedente è annullata fino al prossimo ribilanciamento. Il contatore comprende richieste ridotte e azzerate. Le uscite sono sempre integrali per la quantità richiesta. Un prezzo osservato non prova la disponibilità di controparti. Il limite storico non rappresenta la profondità del book di Trade Republic.

## Verifica

Le 24 repliche W09 senza Q di E0414 e S11 su tre cataloghi e quattro scenari concordano su 8.552 movimenti e 41.616 patrimoni giornalieri. Lo scarto massimo assoluto del patrimonio è inferiore a 1,4 × 10⁻⁹ in valuta locale. Altre 12 simulazioni da gennaio 2024 a quote intere comprendono 1.401 movimenti e 8.612 valorizzazioni. Controlli su prezzo di apertura, tocco dello stop, costi, data, integrità delle quote, ordine delle esecuzioni, cassa, consistenza delle posizioni e ricostruzione giornaliera del patrimonio dai movimenti. Il minimo di cassa delle 12 simulazioni intere a fine seduta supera 444 unità di conto. Il file conto_test.csv contiene le misure per singola prova. I controlli verificano la contabilità delle simulazioni, senza attestare eseguiti del broker.

## Volumi Xetra osservati dopo l'esecuzione simulata

Diagnosi aggiunta dopo la registrazione del piano. Da eseguire dopo i conti con `python -B W10/conto_volumi.py`. Il programma legge gli ordini TR già decisi e somma gli acquisti e le vendite in valore assoluto per titolo e seduta. Divide questa quantità per il volume consuntivo della medesima seduta. In assenza di volume positivo lascia il rapporto indefinito e registra il caso a parte. Il dato consuntivo non entra nella selezione o nel dimensionamento. Una quota superiore al 100% indica che gli scambi registrati su Xetra sono insufficienti a documentare quel riempimento. Anche una quantità minore può essere irrealizzabile al prezzo specifico dell'apertura o dello stop. Manca il book della sede effettiva del broker.

| Caso base TR | Ordini | Coppie titolo e seduta | Volume assente o nullo | Oltre il 5% | Oltre il 100% | Massimo su volume positivo |
|---|---:|---:|---:|---:|---:|---:|
| Ridge 0,1 + UNICA | 291 | 274 | 1 | 39 | 3 | 1.226,8% |
| Locale | 295 | 280 | 1 | 40 | 3 | 1.148,2% |
| Esteso | 247 | 236 | 0 | 46 | 0 | 62,7% |
| E0414 storica | 150 | 145 | 0 | 29 | 3 | 637,2% |
| S11 storica | 116 | 112 | 0 | 28 | 3 | 630,8% |

Le tre eccedenze di E0414 e S11 ricadono sulle stesse operazioni del 2026. Si tratta dell'acquisto del 2 luglio, della vendita del 4 agosto e dello stop del 30 ottobre. Con una seduta di ritardo le eccedenze diventano rispettivamente cinque e sei. Nello stress combinato scompaiono per tutti e cinque i modelli, ma una vendita per il riferimento e una per Locale restano senza volume positivo. L'Esteso supera ancora il 5% in sei casi, tutti in vendita. Il limite storico dell'1% riguarda solo gli acquisti. Gli stress combinano più modifiche e quindi non isolano l'effetto di quel limite.

Il riepilogo è in conto_volumi.csv. Il dettaglio per strumento, giornata e quantità resta privato in conto_volumi_privato.csv.gz.
