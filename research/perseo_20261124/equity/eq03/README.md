# EQ03 · Regimi di titolo, gruppo e mercato

22 dicembre 2026 · [Piano](https://github.com/AM1975MA/Test/blob/d290f33396296a562395cf5617473aade913c44d/research/perseo_20261124/equity/eq03/PIANO.md) · [Diagnosi complementare](https://github.com/AM1975MA/Test/blob/70eda199adca1123fa66c1770e5f6e6abb157a99/research/perseo_20261124/equity/eq03/DIAGNOSI.md) · [Sensibilità successiva](https://github.com/AM1975MA/Test/blob/0bbbf7341df00f2daf39d42ce01165706a08ec37/research/perseo_20261124/equity/eq03/SENSIBILITA.md) · [Rapporto interattivo](Perseo_EQ03.html) · [Origine EQ02A](../eq02a/README.md)

**Il modello a tre regimi supera tre criteri su quattro.** Il gruppo merita una verifica separata. Il guadagno medio dei primi due titoli è fragile, sui primi dieci la media scende. Nessun filtro sul paniere e nessun cambio operativo.

## 1. Risultato del confronto principale

Tutti i modelli vedono le 1.000 azioni. B è la nuova base statistica EQ03 e differisce dalla configurazione B di EQ02. T aggiunge lo stato del titolo, C quello dei suoi pari, M quello di SPY. H aggiunge l'affidabilità storica. I rendimenti sono medie aritmetiche lorde in USD di selezioni equiponderate a 21 sedute. Alcune finestre si sovrappongono. Non concatenarle per ottenere rendimento annuo o drawdown.

| Criterio fissato | B | TCM | Differenza e intervallo centrale 95% | Esito |
|---|---:|---:|---:|---|
| Errore Brier del verso, movimenti ≥10% | 0,242393 | 0,242006 | −0,000387 [−0,005701, +0,004788] | Migliora di poco |
| Top 2 | −0,23% | +2,79% | +3,02 punti [−0,93, +6,90] | Migliora |
| Top 10 | +4,88% | +4,44% | −0,43 punti [−2,21, +1,63] | Peggiora |
| Anni con media Top 2 superiore a B | — | 3 su 3 | Vantaggi di 4,92, 2,83 e 0,97 punti | Supera 2 su 3 |

Le differenze usano i valori non arrotondati. Le fasce derivano da 10.000 ricampionamenti appaiati di mesi in blocchi circolari di tre. Sono incerte con sole 34 date. Per il Brier il denominatore è il numero di eventi nel campione estratto. [Differenze](differenze.csv) · [Rendimenti per piano](mesi.csv) · [Tutte le graduatorie](graduatorie.csv).

| Segnali aggiunti | Brier del verso ↓ | Top 1 | Top 2 | Top 5 | Top 10 | Top 20 | Top 50 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nessuno, B | 0,24239 | 4,93% | −0,23% | 1,93% | 4,88% | 4,07% | 3,72% |
| T | 0,24226 | 7,31% | 2,11% | 4,24% | 4,45% | 3,53% | 3,30% |
| C | 0,24081 | 2,42% | 3,09% | 3,34% | 4,40% | 4,10% | 3,47% |
| M | 0,24414 | 5,23% | −0,01% | 4,50% | 4,39% | 3,71% | 3,24% |
| TC | 0,24086 | 5,46% | 3,39% | 4,51% | 4,58% | 4,04% | 3,36% |
| TM | 0,24382 | 7,94% | 2,61% | 3,22% | 4,37% | 4,01% | 3,01% |
| CM | 0,24197 | 3,07% | 1,40% | 3,17% | 5,63% | 4,10% | 2,87% |
| TCM | 0,24201 | 3,93% | 2,79% | 2,72% | 4,44% | 3,93% | 3,24% |
| TCMH | 0,24205 | 4,49% | 1,40% | 2,91% | 4,45% | 3,73% | 3,22% |
| U94 precedente | — | 7,14% | 5,40% | 2,46% | 1,35% | 1,59% | 1,48% |

Media dell'universo +1,62%. Le coppie definitive di EQ02 rendono in media +5,71% sulle stesse 34 finestre, più di TCM. La media 2026 di EQ02 è −3,58%, con mediana −4,99%. TCM nel 2026 fa +3,28% con mediana −3,70%. Tolto a posteriori il piano del 2 aprile da +69,81% (AAOI e WVE), i nove piani rimanenti di TCM hanno media −4,12% e B −5,22%. Il 2026 di C passa da +6,28% a −0,81% senza il proprio miglior piano. Sul periodo intero togliendo il miglior mese TCM passa a +0,44%. [Sensibilità](sensibilita.csv) · [Pesi probabilistici e scelte](scelte.csv).

## 2. Il segnale utile del gruppo

Il punteggio di Brier è l'errore quadratico medio delle probabilità, inferiore se la previsione è migliore. Il gruppo da solo migliora il verso rispetto a B di 0,001587 a 10% (intervallo della differenza da −0,003072 a −0,000068). Il vantaggio Top 2 è +3,32 punti, con intervallo da +0,02 a +6,79. Sono confronti esplorativi multipli senza correzione. A 20% l'errore direzionale di C è 0,22843 contro 0,22906 di B, a 30% 0,18450 per entrambi circa. M da solo peggiora il verso a 10%. SPY era in rialzo in 25 date, in transizione in 5 e in ribasso in sole 4. La prova riguarda la selezione, non il suo impiego nel controllo dell'esposizione.

Nelle 20 selezioni EQ02 del 2026, 14 hanno perso su 21 sedute. Di queste 12 non presentavano alcun livello ribassista. Fra le cinque con tutti i segnali positivi, tre hanno perso. Ad esempio il 4 maggio e il 2 giugno 2026 MU aveva tre segnali rialzisti in entrambe le letture. Su 21 sedute ha poi guadagnato il 92,47% nel primo caso e perso lo 0,81% nel secondo. Il 2 giugno anche PLUG presentava tre rialzi e ha perso il 31,81%. Questi esempi suggeriscono di distinguere l'evoluzione del trend dal suo livello. [Coppie precedenti](coppie_precedenti.csv) · [Conteggi](diagnosi.csv) · [Stati per combinazione](regimi.csv) · [Calendario](calendario.csv).

## 3. L01–L04

- **L01, ampiezza.** Tra i 100 titoli con più alta probabilità di movimento assoluto TCM, il 56,41%, 27,88% e 12,85% supera o raggiunge rispettivamente il 10%, 20%, 30%. Nelle ultime 100 posizioni sono il 10,35%, 0,68% e 0,06%. Selezionando i 100 titoli solo per volatilità passata si ottiene già il 56,29%, 27,59%, 12,85%. Il Brier a 10% vale 0,19355 contro 0,19231 di B e 0,21020 delle frequenze storiche.
- **L02, direzione.** Su 34.000 osservazioni ci sono 10.172 movimenti assoluti di almeno il 10%, di cui il 59,20% positivi. Nei decili estremi della probabilità condizionata TCM la quota positiva fra i movimenti è 58,40% contro 51,91%. A 20% è 62,50% contro 60,78%, a 30% 72,07% contro 76,36%. I decili sono formati prima di conoscere il risultato. Il verso è valutato solo sugli eventi, che non sono noti al momento della selezione. [Decili](decili.csv) · [Probabilità ed errori](probabilita.csv).
- **L03, storico.** Per ciascun titolo si accumula il miglioramento del Brier sul verso a 10% delle stime B rispetto alla frequenza storica contemporanea, solo fra gli eventi conclusi. La somma viene divisa per il numero di eventi più 12 e scalata per 100. TCMH peggiora leggermente il Brier a 10% e riduce la media Top 2 dal 2,79% all'1,40%.
- **L04, rendimento atteso.** Sette probabilità derivano dalla stessa distribuzione multinomiale. Si moltiplicano per la media dei rendimenti già noti di ciascuna fascia, limitati a ±100% solo per questa stima. Il punteggio è la somma dei contributi medi positivi e negativi per fascia, con spareggio alfabetico. Gli esiti realizzati restano integrali. Il modello non stima la massima perdita intraperiodo.

## 4. Metodo, limiti e replica

Rendimenti da apertura ad apertura. Previsioni alla seconda seduta mensile con chiusure fino alla vigilia. Stati positivi se entrambi i rendimenti passati a 21 e 63 sedute sono positivi, negativi se entrambi negativi, altrimenti transizione. In regimi.csv U indica rialzo, D ribasso, R transizione. Gruppi Ward mensili su 126 rendimenti logaritmici centrati e normalizzati, taglio a 40 gruppi. La media semplice di ciascun orizzonte esclude il titolo. I due dati di chiusura mancanti sono riportati dalla vigilia. Nessuna apertura mancante agli estremi.

B usa rendimenti a 5, 21, 63, 126 sedute, volatilità a 21 e 63, distanza dal massimo e rendimento relativo a SPY a 63 sedute. In B esiste quindi già informazione sul trend. Il test aggiunge gli stati espliciti, interazioni con tendenza e volatilità e prodotti tra stati. Nessuna ottimizzazione delle soglie. Stima logistica a sette classi con penalità ridge, nuovo adattamento a ogni piano. Controllati i 34 tagli con ultima barra perturbata e 36 ristime su quattro date, mantenendo l'inizializzazione numerica precedente. [Tempi](tempi.csv) · [Controlli](controlli.csv) · [Ristime](ristime.csv).

La fotografia IWV del 18 dicembre 2026 è posteriore al 2 novembre. Mancano composizioni contemporanee e possibili società uscite. Le serie sono rettificate all'estrazione e le date già studiate. [Origine dei dati](../eq01/DATI.md). Nessuna conclusione operativa su TR. Per il riesame dare priorità a serie comprensive di uscite, poi a prove su date nuove, congelando le scelte prima della valutazione.

Estrarre Perseo_EQ02.zip privato e affiancare eq03 a eq02. Usare le dipendenze di [EQ02](../eq02/RIPRODUZIONE.md). Eseguire dalla radice. Il file privato stime.npz contiene le probabilità in ordine B, T, C, M, TC, TM, CM, TCM, TCMH dalla coda negativa a quella positiva. Le date ix sono posizioni nel calendario EQ02. [Impronte private](privato.sha256).

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c eq03/input.sha256
python -B eq03/modello.py
python -B eq03/misure.py
python -B eq03/diagnosi.py
python -B eq03/verifica.py
python -B eq03/sensibilita.py
python -B eq03/rapporto.py
```
