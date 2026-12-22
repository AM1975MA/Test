# EQ04 · Quanto conta leggere il trend ogni settimana?

22 dicembre 2026 · [Piano](https://github.com/AM1975MA/Test/blob/8147f8a9035d6eb34f91813205121500c3f391be/research/perseo_20261124/equity/eq04/PIANO.md) · [Avvisi](https://github.com/AM1975MA/Test/blob/c363f06e29a3d3301d3da0cbd9450b1bee36b2da/research/perseo_20261124/equity/eq04/ALLARMI.md) · [Diagnosi successiva](https://github.com/AM1975MA/Test/blob/3d866f619dc24271bfe00633d62537b1b2ec91bb/research/perseo_20261124/equity/eq04/ESTENSIONE.md) · [Rapporto interattivo](Perseo_EQ04.html)

**Lettura settimanale dei tre livelli, decisione mensile. Due criteri su quattro raggiunti.** Il beneficio rispetto alla lettura mensile del ciclo emerge sui dieci titoli, ma la vecchia graduatoria TCM di EQ03 preserva un rendimento superiore. A due titoli il percorso settimanale peggiora il risultato. Il solo mercato settimanale su dieci titoli merita una verifica separata. Nessun aggiornamento operativo.

## 1. Confronto previsto

L legge la fase di titolo, gruppo e mercato una volta al mese. W osserva anche le settimane intermedie, sempre su tutti e tre i livelli. Il Brier del verso è l'errore quadratico medio della probabilità di rialzo tra i movimenti effettivi di ampiezza almeno 10%. È preferibile un valore basso. Le graduatorie usano le medie aritmetiche lorde di 34 finestre da apertura ad apertura successive al piano. Le finestre di 21 sedute possono sovrapporsi e sono separate dai conti mensili.

| Criterio | L mensile | W settimanale | W meno L, intervallo 95% | Superato |
|---|---:|---:|---:|---|
| Brier del verso | 0,245456 | 0,244805 | −0,000651 [−0,003562, +0,002151] | Sì |
| Media Top 2 | 0,989% | 0,928% | −0,061 punti [−2,145, +2,163] | No |
| Media Top 10 | 3,555% | 4,161% | +0,606 punti [−1,103, +2,200] | Sì |
| Anni con media Top 2 superiore a L | — | 1 su 3 | Solo 2025, servivano almeno due anni | No |

Nessuno dei tre intervalli esclude lo zero. Metodo appaiato, 10.000 estrazioni in blocchi circolari di tre date. Le 34.000 righe titolo-mese non sono indipendenti. A ±20% e ±30% il Brier del verso passa rispettivamente da 0,231472 a 0,231297 e da 0,187533 a 0,187433. TCM di EQ03 resta migliore anche sul verso a ±10% con 0,242006. [Probabilità](probabilita.csv) · [Graduatorie da 1 a 50](graduatorie.csv) · [Differenze](differenze.csv) · [Piani](piani.csv).

## 2. Cosa accade a un portafoglio mensile?

Simulazione con 10.000 USD dal 2 gennaio 2024 al 2 novembre 2026. Posizioni frazionarie a pesi uguali, nessun intervento intermedio. Costi di 1 USD + 15 punti base per ordine. WT, WC, WM aggiungono al ciclo mensile L la memoria settimanale rispettivamente del titolo, dei pari o del mercato. Per WM si includono SPY e la partecipazione del catalogo. TCM conserva i regimi semplici di EQ03 senza ciclo. Nessuna delle varianti usa stop o gestione UNICA.

| Modello | CAGR Top 2 | CAGR Top 10 | Calo max Top 10 | Sharpe Top 10 | Sortino Top 10 | 2026 parziale Top 10 |
|---|---:|---:|---:|---:|---:|---:|
| TCM | −2,28% | 37,34% | 53,38% | 0,95 | 1,72 | −4,62% |
| L | −15,77% | 25,18% | 55,98% | 0,73 | 1,27 | +4,46% |
| W | −18,58% | 31,83% | 50,88% | 0,82 | 1,48 | −12,91% |
| WT | −10,61% | 29,98% | 51,00% | 0,80 | 1,38 | −6,70% |
| WC | −33,27% | 36,61% | 47,86% | 0,90 | 1,67 | −12,57% |
| WM | −15,77% | 39,35% | 48,99% | 0,97 | 1,76 | +7,25% |

A 30 punti base per ordine il CAGR Top 10 è 22,27% per L, 28,84% per W, 36,14% per WM e 33,99% per TCM. La vecchia coppia EQ02 50/50 con costi ordinari riproduce 36.022,88 USD e 57,19% di CAGR con calo massimo del 54,71%. Per l'anno parziale 2026 perde il 34,39%. Le varianti nuove non la superano sul periodo completo.

Patrimonio prima degli ordini, calo massimo sulle aperture giornaliere, Sharpe e Sortino sui 34 rendimenti mensili con riferimento zero. Nessuna liquidazione finale, tassa o conversione. Le aperture assenti sono valorizzate alla chiusura precedente solo per la valutazione. Nessun eseguito usa una quotazione assente. [26 conti riconciliati](conti.csv) · [Rendimenti mensili](rendimenti.csv).

### Stabilità del risultato

- W cambia la coppia di L in 7 date su 34, con 3 miglioramenti e 4 peggioramenti a 21 sedute. Cambia i primi dieci in 21 date, migliorando 13 volte. Il vantaggio finale Top 10 di W rispetto a L scende dal 15,78% al −0,81% escludendo novembre 2024 dai rendimenti già prodotti.
- WM non cambia le prime due azioni. Sui dieci titoli cambia 7 piani su 34. Migliora 6 volte a 21 sedute e 6 volte anche fra piani successivi prima dei costi. Il 4 novembre 2024 sostituisce ATNI e CASK con AAOI e CPRI, pari a +15,80 punti sul paniere fino al piano successivo. Omettendo novembre 2024 il patrimonio relativo WM contro L resta a +13,15% contro +35,50% sul periodo intero.
- Il confronto più severo è con TCM. WM termina con il 4,21% di capitale in più, ma la fascia di ricampionamento va da −37,51% a +80,88%. Omettendo febbraio 2024 il vantaggio diventa −10,54%. Analisi successiva alla lettura del miglior risultato, senza correzione per i confronti multipli. I mesi civili possono comprendere parti di due piani. Le commissioni fisse hanno peso diverso su patrimoni diversi. [Scambi](scambi.csv) · [Sensibilità a 21 sedute](sensibilita.csv) · [Concentrazione di conto](concentrazione.csv).

## 3. Segnali di deterioramento che scompaiono entro il piano

Per la diagnosi si conta un avviso se anche un solo livello mostra distribuzione, inizio ribasso o accelerazione ribassista. Fra le 20 scelte precedenti EQ02 del 2026, 12 avevano un avviso alla vigilia del piano e 9 hanno perso nelle 21 sedute successive. Altre 6 avevano un avviso solo intermedio, di cui 5 in perdita. Le 2 senza alcun avviso hanno guadagnato. Esempio del 2 giugno 2026, PLUG. Il gruppo segnalava distribuzione il 15 maggio, poi tornava in inizio rialzo il 1° giugno. Il titolo ha perso il 31,81% in 21 sedute.

Sul periodo intero, 17 delle 68 selezioni avevano un avviso solo intermedio. Di queste 9 hanno perso e 8 guadagnato. Un veto basato su qualunque avviso avrebbe escluso 66 delle 68 selezioni e 33.966 delle 34.000 osservazioni del catalogo. Risultato descrittivo, nessuna esclusione applicata. [Dettaglio](storico.csv) · [Avvisi](allarmi.csv) · [Percorsi](coppie.csv) · [Fasi](fasi.csv).

## 4. Definizioni e controlli temporali

- Alla seconda apertura USA del mese si usa lo storico fino alla chiusura precedente. Ogni venerdì precedente alla data del segnale e dopo il segnale mensile passato si prende l'ultima chiusura disponibile. Il venerdì coincidente con il segnale è già nella lettura mensile. 142 letture aggiuntive, 28 piani con quattro e 6 con cinque. Nessun ribilanciamento settimanale. [Calendario](calendario.csv).
- Ogni lettura ricostruisce 40 gruppi Ward dagli ultimi 126 rendimenti logaritmici centrati e normalizzati. Il gruppo è la media semplice dei rendimenti dei pari escluso il titolo. I pari possono cambiare e le transizioni risentono anche della composizione. Il mercato è SPY. La partecipazione è la quota positiva a 21 sedute fra i pari e nel catalogo.
- Se il rendimento a 21 sedute è non negativo, una settimana negativa indica distribuzione. Altrimenti, trend a 21 sedute prima non positivo oppure rendimento a 63 sedute non positivo indicano inizio rialzo. Negli altri casi si distingue accelerazione rialzista da rialzo maturo confrontando le ultime due settimane di cinque sedute. Sul ramo a 21 sedute negativo, una settimana positiva indica accumulazione. Altrimenti, valore precedente non negativo oppure rendimento a 63 sedute non negativo indicano inizio ribasso. Negli altri casi si distingue accelerazione ribassista da esaurimento. Le etichette sono convenzioni quantitative. Non dimostrano acquisti istituzionali o svolte future.
- L conserva TCM, fasi, persistenza del segno fino a otto blocchi di cinque sedute, velocità e accelerazione normalizzate, rapporto di volatilità 10/42, partecipazione, divergenze e stato precedente. W aggiunge media e variazione percorsa oltre lo spostamento netto, saldo distribuzione meno accumulazione, volatilità, accelerazione e partecipazione delle settimane intermedie. Definizioni esatte e scale in [ciclo.py](ciclo.py).
- Stima mensile multinomiale di EQ03 su sette fasce a ±10%, ±20% e ±30%. Campione in espansione. Al primo piano 40 mesi di esempi con ultimo esito il 4 dicembre 2023, all'ultimo 73 mesi con ultimo esito il 2 settembre 2026. Il codice passa solo le aperture precedenti al piano e accetta gli esiti chiusi prima della decisione. L'ordinamento usa il rendimento atteso, con medie storiche delle fasce limitate a ±100%. [Tempi di tutte le stime](tempi.csv).
- Controlli su tutte le 34 date con dati troncati e barre del giorno del piano alterate ed escluse, controlli delle 142 letture e delle probabilità, 20 ristime su quattro date con inizializzazione precedente. Graduatorie riprodotte e differenza massima nulla. Il primo controllo parziale è stato avviato prima del completamento di WC, poi ripetuto integralmente a stime concluse. [Controlli](controlli.csv) · [Ristime](ristime.csv).
- **Limite.** Il walk-forward è condizionato all'universo fisso di 1.000 azioni. Il catalogo [IWV del 18 dicembre 2026](../eq01/DATI.md) è successivo alla fine del test e può omettere le società uscite. Le rettifiche sono quelle dell'estrazione. Le date sono già state usate per la ricerca. Prima di considerare un impiego operativo occorrono composizioni storiche, dati delle uscite e date nuove.

## Replica

Dalla radice del pacchetto privato EQ02 aggiungere le cartelle eq03 e tmp03 del pacchetto EQ03 e la cartella eq04. Usare le dipendenze congelate di EQ02. I dati elaborati, le previsioni, i coefficienti, le identità dei gruppi e gli eseguiti simulati sono in tmp04 nell'archivio privato. [Impronte](privato.sha256).

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c eq04/input.sha256
for step in ciclo stima verifica misure conti allarmi concentrazione rapporto
do
  python -B eq04/$step.py || exit 1
done
```
