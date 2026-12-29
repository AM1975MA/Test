# Procedura di replica · ALFY-00 e ALFY-01

Python 3.12.16, Linux, quattro processi, un thread numerico ciascuno. Le versioni dirette sono in pyproject.toml e la risoluzione in uv.lock. Usare una copia di lavoro nuova e conservare i risultati originali per il confronto.

```bash
set -euo pipefail
uv sync --frozen
uv run --frozen python run.py 00
uv run --frozen python run.py verify
uv run --frozen python parquet01.py
uv run --frozen python audit01.py "$ARCHIVI"
uv run --frozen python verify01.py "$ARCHIVI"
```

La variabile ARCHIVI indica la directory privata con una sola copia per ciascuno dei sette ZIP in inputs.sha256, anche in sottocartelle. Le sole prime tre esecuzioni Python non richiedono dati di mercato. Il programma di verifica del gate legge impronte del codice, configurazione, piano e output ALFY-00. Non cambiare codice e usare un vecchio verdetto. I tempi e gli avvisi di pytest possono variare, confrontare i valori numerici. Il ramo non comprende altri stadi.

- **00.** Le verifiche tecniche e la sonda su rumore devono riuscire prima che si possano aprire gli archivi. La tabella 00_seeds contiene l'indice figlio di SeedSequence, non il seed globale. Controllo di riproducibilità sulla prima replica, ricalcolo statistico su tutte le 100 in verify01.py.
- **Esempio.** parquet01.py genera esclusivamente dati fittizi marcati SYNTH e sede SYNX. Il campo universo TR è un valore di prova. 360×64 = 23.040 barre. Riscontrate 6.912 righe di feature, chiavi identiche per entrambi i target e controllo dei rendimenti contro i prezzi originali. Alla coda gli esiti non maturi restano nulli. La funzione freeze scarta conservativamente le revisioni arrivate oltre il cutoff della seduta. Non ricostruisce la storia dei singoli fornitori. Il calendario è esterno e il registro degli eventi deve essere completo. Un esempio di formato non certifica l'importazione di una nuova fonte reale.
- **01.** audit01.py verifica le impronte e genera gli aggregati e i Parquet privati di diagnosi. verify01.py ricontrolla numeri e date con altri registri e somme cumulative, genera le differenze di calendario e scrive gate01.json. Il codice di uscita zero di questa procedura significa audit completato. Verificare sempre il campo pass_gate. Per gli archivi in esame è falso. L'adattatore è circoscritto alle sette versioni controllate. Esige nuova certificazione se cambiano gli input.
- **Quarantena.** Le matrici dei prezzi storici non sono incluse nel repository. La directory private nel pacchetto contiene conteggi per serie, date dei riscontri e identificativi per l'audit. La directory synthetic è separata dai dati degli archivi.

## Tracciabilità

EQ17 fornisce pannelli, barre di conto, cache e registri delle correzioni. F29 contiene la versione di confronto e l'anagrafica U64. W17 fornisce l'incrocio degli identificativi. Questi tre hash corrispondono anche al [manifesto di F10](https://github.com/AM1975MA/Test/blob/a66d1b968a65af96366a4a0233548fcdfc03ab09/research/perseo_20261124/et/f10/archivi.sha256). W18 offre le risposte storiche dei candidati ammessi, controllate contro le loro impronte individuali. OLC108 contiene le serie Xetra EUR e la tabella di ammissione del catalogo scaricato. 149etf_raw ed EU155 completano le verifiche di copertura, senza sostituire i cataloghi né ridefinire le date.

Per la geometria dei prezzi si misura il maggiore tra lo sforamento relativo sopra il massimo e quello sotto il minimo. Le prove sull'ADV utilizzano unicamente il conto nominale TR con calendario controllato. In 01_TR_liquidita, unrestricted applica i controlli di barra e soglia, no_repairs esige 21 sedute senza le correzioni indicate, no_repairs_253 ne richiede 253. susceptible include potenziali effetti su 253 sedute. Il calcolo alternativo sulla sola finestra di 21 è in 01_riscontro.json. La prima data di possibile riscontro è diversa dal momento effettivo di pubblicazione.

Lo spread diagnostico usa la media di 21 coppie completate, con rettifica a zero dei valori negativi dopo l'aggregazione. Le coppie che attraversano un evento sono escluse e la finestra incompleta restituisce un valore mancante. [Formula Abdi–Ranaldo e varianti](https://ba-odegaard.no/teach/notes/liquidity_estimators/abdi_ranaldo_high_low_estimator/lectures_high_low_ar.pdf). Nessuna stima di spread effettivo del broker.

## Limiti della verifica

Letture e ricontrolli eseguiti nello stesso ambiente. Non sono una revisione esterna. Calendari di riferimento exchange_calendars 4.13.4. La sede europea è inferita dal suffisso e NYSE è il calendario USA di confronto. L'audit non attesta che ogni ETF fosse effettivamente negoziabile. I calcoli scartano gli OHLC non coerenti e non inventano costi per sedute assenti. Il pagamento a ultimo prezzo valido al delisting è una convenzione di simulazione da applicare alla notifica, non un eseguito documentato.
