# W21 · Quanto aggiunge ogni layer alla combinazione dei 13?

28 dicembre 2026 · Chat ETF «Prova», ripresa della proposta in chiusura di W20. Base [6c4255e](https://github.com/AM1975MA/Test/commit/6c4255e26be24bb0cdad7d03d3a3e2b1887e8449). Storico già valutato in W19–20. Esperimento esplorativo condizionato ai segnali esistenti, nessuna promozione o operazione. Nessun modello scelto per la sua performance. Le nuove griglie e la funzione obiettivo sono scelte di ricerca W21.

1. Quale contributo ha ciascun layer da solo? Partire da D di W20, voto diviso fra repliche della stessa coppia grezza con sostegno dato dalle posizioni attive. Confrontare con D ciascun layer tarato separatamente, mantenendo gli altri invariati. Conservare anche i singoli valori fissi.
2. Cosa resta nella strategia? Comporre tutte le sette tarature nello stesso conto (T), poi togliere una modifica alla volta mantenendo le altre sei invariate. Misurare T meno ciascuna rimozione. Gli effetti non si sommano. Verificare contro Ridge fisso 0,1 + UNICA (R), D, XD101 e Ridge sulla stessa esposizione ripartita in parti uguali (R010).
3. Quanto è robusto il risultato? Applicare le stesse scelte a esecuzione ritardata di una seduta e allo stress severo W20, separare i cataloghi completi, omettere il 2026 e misurare sensibilità al miglior mese. TR primario, USA ed EU confronti. Nessun limite imposto al drawdown.

### Griglia per layer

Prima opzione = D. Solo il parametro indicato cambia nelle prove individuali.

- L08, aggregazione. Esponente della molteplicità della coppia nel denominatore del voto 1 / 0,5 / 1,5, normalizzazione sulla giornata. Cambia il grado di correzione dei duplicati.
- L09, sostituzioni. Ai due nomi del segnale precedente ancora sostenuti dare priorità moltiplicando il voto per 1 / 1,05 / 1,15 ai soli fini della graduatoria. Ordinamento di D nelle parità. Ripartire l'importo sui voti effettivi. Stato continuo dalla formazione, anche fra mesi.
- L10, costi. A nomi attivi identici evitare il ribilanciamento dei pesi obiettivo se lo scarto assoluto massimo per ETF dall'ultimo obiettivo è sotto 0 / 2 / 5 punti percentuali di portafoglio. Non bloccare stop, rientri o riduzioni di esposizione totale. Applicare dopo L11–12, prima dei vincoli del conto.
- L11, dipendenza. Ridurre di 0 / 15 / 30% l'esposizione quando i due ETF hanno correlazione dei rendimenti logaritmici pari o superiore a 0,80 nelle ultime 63 sedute terminate, minimo 42 coppie valide. Nessun aumento in caso di dati mancanti.
- L12, ripartizione. Confrontare D con ripartizione uguale a pari capitale, proporzioni di D su budget standard (100% con due, 50% con uno), ripartizione uguale su budget standard.
- L13, uscita. Distanza dinamica W20 / fissa 5,5% / dinamica moltiplicata per 0,8 / dinamica moltiplicata per 1,2. Controllare le distanze valide sui titoli.
- L14, rientro. Dopo stop mantenere il calendario SHOCK_DEPTH / anticipare / ritardare di una seduta sia la prima conferma possibile sia la scadenza, mai nella seduta dello stop. Congelare i due tempi allo stop. Resto del conto identico.

### Walk-forward e misure

Tre cataloghi e 30 panieri W17 per area. Stessi input e calendario W20 (impronte in input.sha256). Ricostruire da W19 le proposte dei 13, verificare R, D, R010, XD101 con gli archivi W20. Conservare le regole temporali di Ridge, S11 e delle altre proposte. Storia di U109/F7/U76 e universo retrospettivo già condizionanti. Previsioni a monte ereditate. 34 decisioni da gennaio 2024 a ottobre 2026. Per ciascun conto e mese, simulazioni progressive interne delle celle fisse dall'apertura di aprile 2022 all'apertura del primo giorno del mese precedente, ordini al taglio esclusi. Mai usare il mese da prevedere per la taratura. Massimizzare per singolo layer la crescita logaritmica cumulata netta meno la perdita logaritmica massima dal picco. Preferire D se il vantaggio è al massimo 0,02 in unità logaritmiche, altrimenti il massimo con ordine di griglia in parità. L'ottimizzazione riguarda parametri, mai la scelta di uno dei 13. Nessuna seconda ottimizzazione sulla composizione né sui test esterni. Verificare tempi, prefissi, appartenenza, ordini e saldi.

Capitale 10.000 EUR per TR ed EU e USD per USA, quote intere sul 95%, ticket 1, 15 pb per lato, 10 pb ulteriori sugli stop. TR nominale e dividendi separati, ante imposte. Stress severo con ritardo, 30 pb, ulteriori 50 sugli stop e acquisti limitati all'1% del volume mediano precedente di 20 sedute. Verificare su TR intero gli acquisti contro i volumi disponibili.

CAGR netto di attriti, calo massimo, Sharpe, ordini, costi e saldi. Mediane appaiate, conteggi, decimo percentile. Famiglia principale sui rendimenti annui di base, 7 aggiunte, 7 rimozioni e 4 confronti della composizione, per 3 aree e 2 livelli (108 contrasti). Intervalli descrittivi simultanei 95% con massimo standardizzato, 10.000 ricampionamenti circolari sincronizzati di 6 mesi, senza ristima. Verifiche di sensibilità descrittive. Date e titoli sovrapposti, 90 panieri non indipendenti. Cercare coerenza di segno fra aggiunta e rimozione, rischio e ritardo. Nessuna attestazione di superiorità prospettica.
