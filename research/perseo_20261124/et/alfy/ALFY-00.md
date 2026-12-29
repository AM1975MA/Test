# ALFY-00 · controllo tecnico superato

[Piano antecedente alle misure](PIANO.md) · 29 dicembre 2026. **Autorizzato il solo audit ALFY-01.** Il risultato non certifica dati di mercato e non seleziona modelli. Nessun test su prezzi reali è stato eseguito prima del controllo.

Simulazioni con due incrementi uniformi indipendenti fra −1,1% e +1,1% per seduta, prezzi iniziali 100. In ogni replica 100 decisioni a 5 sedute e 23 a 21. Unità di inferenza = replica, 100 per riga. L'IC di ciascuna data è calcolato sul rendimento comune. Gli intervalli al 95% sono marginali su medie fra repliche. Niente costi in questa prova. Ogni riga ha due test bilaterali con 99 gradi di libertà.

|H|Sonda|IC medio|Sharpe medio|p IC|p Sharpe|
|---:|---|---:|---:|---:|---:|
|5|Momentum 63|−0,000247|−0,0894|0,856|0,181|
|5|Ridge volatilità|−0,000896|−0,0308|0,445|0,687|
|5|Ridge residuo|−0,000688|−0,0291|0,548|0,696|
|21|Momentum 63|−0,003527|−0,0600|0,205|0,398|
|21|Ridge volatilità|0,001541|0,0393|0,550|0,573|
|21|Ridge residuo|0,002864|0,0407|0,257|0,556|

Nessun rifiuto a 5%, anche prima della correzione. Minimo p grezzo 0,1812. Tutti i p Holm sono 1. Con informazione futura intenzionale isolata, IC 1, Sharpe medio 52,83 e 25,02. Il controllo positivo verifica la sensibilità a un errore macroscopico. Non esclude distorsioni piccole o specifiche dei dati. Le 11 verifiche deterministiche includono due varianti del test di causalità e due orizzonti. Prova a 1.000 strumenti separata dalle 100 simulazioni da 64.

[12 confronti](results/00_tests.csv) · [800 righe comprese le sonde contaminate](results/00_seeds.csv) · [Controlli](results/00_tests.txt) · [Impronte](results/gate00.json). Nuovo controllo completo se cambiano gli input del gate. Le sonde Ridge sono esclusivamente diagnostiche. Nessuna autorizzazione a stimare risultati economici.
