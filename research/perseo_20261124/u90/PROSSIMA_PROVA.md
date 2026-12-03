# Dopo U90 · Verificare quanto conta la data di selezione

**Esperimento proposto.** Dividere il capitale in due metà. Una mantiene le rotazioni mensili U90 alla prima apertura. L’altra ricalcola da zero l’intera selezione mensile all’undicesima apertura del calendario di rotazione, usando solo informazioni già disponibili. Ogni metà opera su un ciclo mensile, con gli stessi criteri di selezione, pesi momentum, riserva, stop e rientri. Lo scopo è capire se una leadership emersa dopo la prima rotazione possa entrare in portafoglio prima del mese successivo. La seconda metà resta liquida prima del suo primo segnale. Occorre ricostruire segnali, fit e conferme alla nuova data. La graduatoria mensile archiviata per la prima apertura da sola è insufficiente.

Nella verifica della promozione, ritardare di una seduta il nastro di U90 a 15 pb ha spostato il CAGR USA dal 47,35% al 52,37%, quello europeo dal 24,65% al 19,00% e quello TR dal 32,01% al 35,10%. Questo stress riguarda l’esecuzione di scelte già fissate. È un motivo per studiare la sensibilità al calendario. Il risultato della nuova selezione a metà mese deve ancora essere misurato.

Usare le stesse due date sui tre panieri e il periodo comune 2 gennaio 2020–13 novembre 2026. Riportare U90 originale, sola coorte spostata, portafoglio combinato e un controllo con la seconda metà eseguita alla nuova data ma con la selezione del primo giorno congelata. Quest’ultimo controllo isola il valore dell’informazione arrivata nel frattempo. Simulare costi e ticket sugli ordini effettivi del conto e verificare quanto cambia con 30 pb per lato. Valutare CAGR e MaxDD, numero di nuove esposizioni, quanti rimbalzi sono anticipati e a quale costo. Confrontare con il criterio di progetto di +2 punti di CAGR e massimo un punto di peggioramento del drawdown su ciascun paniere. Fissare il protocollo prima del replay. La prova proposta non è ancora stata eseguita.

## Controlli preliminari sulla coppia U90

Rotazioni complete dal 2020 con segnale attivo e aperture iniziali e finali osservate. I delta misurano il rendimento lordo sul capitale della coppia, prima di riserva, stop e costi. Sono medie per ciclo sui casi coperti e non rendimenti annuali del conto.

| Controllo | USA | Europa | TR |
|---|---:|---:|---:|
| Il favorito U90 supera l’altro ETF a fine ciclo | 42/75 | 23/48 | 34/60 |
| Favorire il leader solo se prevaleva in oltre metà delle sedute, altrimenti 50/50. Δ medio per ciclo rispetto ai pesi U90 | +0,002 pp | −0,087 pp | −0,082 pp |
| Sostituire la seconda gamba alla rotazione col primo candidato alternativo ammissibile nella graduatoria originaria. Δ medio rispetto alla coppia U90 | −1,392 pp | −0,820 pp | +1,033 pp |
| Cicli con prezzi disponibili per il confronto precedente | 73 | 34 | 51 |
| Attendere cinque sedute e sostituire la seconda gamba solo se è in perdita e lo sfidante la supera. Δ medio su tutti i cicli coperti, interventi / cicli | −0,30 pp · 17/73 | −0,08 pp · 5/33 | −0,02 pp · 20/51 |

Lo sfidante è il primo ETF per rango tra quelli con stato OK nell’audit U87, con i vincoli originari di famiglia e cluster. Conserva il peso assegnato alla gamba B. Nel controllo dopo cinque sedute il confronto usa la quinta chiusura e l’ordine la sesta apertura. Il filtro di continuità è una traduzione esplorativa di un risultato pubblicato su azioni. La verifica locale mostra scarso valore aggiunto per questa specifica sui tre panieri. [Da, Gurun e Warachka (2014)](https://doi.org/10.1093/rfs/hhu003)

Rigenerare i singoli casi con `python diagnosi_coppia.py /percorso/cache_quotazioni_U87`. [Calcolo](diagnosi_coppia.py) · [Esiti per rotazione](risultati/DIAGNOSI_COPPIA.csv) · [Stress nativo di U90 e metodo](RAPPORTO.md)
