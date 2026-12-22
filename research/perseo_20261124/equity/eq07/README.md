# EQ07 · Quali segnali di accelerazione proteggono la coppia?

22 dicembre 2026 · [Piano registrato prima dei calcoli](https://github.com/AM1975MA/Test/blob/61ec620186c5506e4372d68b362b3e1850ec4d79/research/perseo_20261124/equity/eq07/PIANO.md) · [Rapporto interattivo](Perseo_EQ07.html) · [D3 originale](../eq06/segnali.py)

**Mantenere D3 congelata per la ricerca azionaria.** Nello scenario base ha il CAGR, lo Sharpe e il Sortino più alti sul paniere completo. A protegge meglio e sacrifica rendimento. F recupera parte delle salite dopo un allarme rientrato, ma aumenta le perdite. Nessuna variante batte contemporaneamente D3 sulle quattro metriche in nessuno dei quattro scenari del paniere completo. Nessun cambio operativo per TR.

## 1. Quali livelli servono?

Sulle stesse coppie EQ02, ogni strategia misura l’accelerazione del rischio e modifica soltanto la liquidità al piano mensile. Per C il rischio è la media dei due titoli. B usa i rispettivi gruppi escludendo il titolo dal calcolo dei pari. A usa SPY. La D di EQ07 combina titolo e cluster, mentre quella di EQ05 era una regola di esposizione diversa. [Pesi e segnali](piani.csv) · [Letture per data](percorso.csv).

| Regola | CAGR | Calo max | Sharpe | Sortino | 2026¹ | Peso² | Tagli su 34 | Costi USD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D3 · Cluster + mercato | 63,17% | 31,57% | 1,27 | 3,65 | −17,85% | 71,71% | 18 | 2.276 |
| A · Mercato | 53,75% | 28,62% | 1,24 | 3,11 | −11,91% | 67,57% | 20 | 1.860 |
| B · Cluster | 34,90% | 32,74% | 0,96 | 2,17 | −21,44% | 62,72% | 22 | 1.315 |
| C · Titolo | 36,05% | 33,15% | 0,92 | 2,23 | −21,74% | 61,89% | 23 | 1.442 |
| D · Titolo + cluster | 46,49% | 36,56% | 1,17 | 2,76 | −22,11% | 69,20% | 20 | 1.767 |
| E · Tre livelli | 52,25% | 34,25% | 1,14 | 3,07 | −17,97% | 72,21% | 19 | 2.020 |
| F · Rientro parziale | 62,63% | 37,44% | 1,23 | 3,13 | −25,00% | 77,33% | 18 | 2.540 |

¹ Dal 2 gennaio al 2 novembre 2026 senza annualizzazione. ² Media delle esposizioni obiettivo ai piani. Ciascuna regola genera 127 ordini sul catalogo completo. 10.000 USD frazionabili dal 2 gennaio 2024 all’apertura del 2 novembre 2026. CAGR calcolato sulla durata effettiva, calo massimo in valore assoluto sulle aperture giornaliere. Sharpe e Sortino annualizzati dai 34 rendimenti da prima apertura a prima apertura, soglia zero e scarto quadratico al ribasso su tutti i mesi. Costi di 1 USD + 15 punti base per eseguito. Liquidità infruttifera, senza stop, imposte, cambio né vendita finale.

- **Mercato.** A limita il calo di 2,95 punti rispetto a D3 e perde 9,42 punti di CAGR. Nel 2026 parziale migliora il rendimento in tutti i 20 sottopanieri.
- **Cluster.** Il solo cluster è debole. Aggiungerlo al mercato in D3 migliora il rendimento sul catalogo e in 17 dei 20 sottopanieri rispetto ad A. Il rischio di mercato sembra la componente difensiva più utile qui.
- **Titolo.** Aggiungere il titolo alla media tra cluster e mercato (E) porta il CAGR dal 63,17% al 52,25% e il calo dal 31,57% al 34,25%. L’esposizione media è simile. La prova riguarda la gestione dei pesi, non il valore del titolo nel ranking.
- **Liquidità.** Al peso medio fisso del 71,71%, il CAGR di controllo è 42,84% e il calo 42,79%. B e C rendono rispettivamente 2,94 e 1,32 punti meno dei propri controlli fissi. Le [quote costanti](liquidita.csv) usano medie dell’intero periodo e servono solo alla diagnosi ex post.

## 2. Conviene attenuare gli allarmi rientrati?

F dimezza la riduzione di D3 quando il rischio finale è sotto 0,50. Cambia sette piani. Fra gli ordini coinvolti, guadagna terreno in tutti e tre i casi del 2025 e lo perde in tutti e quattro nel 2026. Tra il 2 dicembre 2025 e il 5 gennaio 2026 il vantaggio è di 7,30 punti. Tra il 3 marzo e il 2 aprile 2026 perde 4,39 punti. [Effetti fra ordini](effetti.csv) e [rendimenti di calendario](mesi.csv) usano confini diversi.

A costi ordinari F chiude con 39.673 USD contro 40.046 di D3, calo peggiore di 5,88 punti. Vince sul CAGR in 11/20 sottopanieri, sul calo solo in 1/20. Omettendo un mese di calendario alla volta, senza rifare le scelte, F termina davanti in 4/34 esclusioni. A–E in 0/34 ciascuna.

## 3. Quanto è solido il risultato?

[20 sottopanieri](campioni.csv) da 800 titoli, statici, sovrapposti, stratificati per settore. D3 ha CAGR mediano 32,20% e calo mediano 37,88%. Δ mediano indica la mediana delle differenze di CAGR appaiate contro D3 in punti percentuali. Le vittorie confrontano ogni variante con D3 sul medesimo sottopaniere. L’ultima colonna riguarda il catalogo completo.

| Regola | CAGR mediano | Calo mediano | Δ mediano | CAGR migliore | Calo minore | Sharpe migliore | Sortino migliore | Intervallo Δ CAGR corretto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 27,15% | 33,97% | −3,04 | 3 | 19 | 10 | 5 | −65,93 / 10,14 |
| B | 14,59% | 38,26% | −17,57 | 0 | 6 | 0 | 0 | −124,76 / 5,27 |
| C | 18,09% | 38,40% | −12,09 | 1 | 6 | 2 | 2 | −91,60 / 0,54 |
| D | 24,01% | 37,35% | −8,23 | 1 | 4 | 3 | 3 | −99,29 / 16,79 |
| E | 29,98% | 35,53% | −2,48 | 4 | 12 | 6 | 6 | −50,47 / 13,33 |
| F | 32,76% | 42,44% | 0,37 | 11 | 1 | 6 | 1 | −17,33 / 17,25 |

I [quattro criteri di EQ06](criteri.csv) sono CAGR >50%, calo <40%, Sharpe e Sortino sopra EQ02. Li superano D3, A, E e F sul catalogo, al massimo 3/20 nei sottopanieri per ciascuna strategia. La correzione Bonferroni per sei confronti porta tutti gli intervalli del Δ CAGR a includere zero. [Dettaglio](differenze.csv) con 10.000 ricampionamenti mensili appaiati a blocchi circolari di tre mesi, intervalli percentili ordinari e corretti, livello familiare nominale 95%. La correzione non copre gli esperimenti precedenti. Sono prove sullo stesso storico.

### Stress su costi e ritardo

Ogni cella indica CAGR e calo massimo. [Conti](conti.csv).

| Regola | Base | 30 pb | Una seduta dopo | 30 pb e ritardo |
|---|---:|---:|---:|---:|
| D3 | 63,17% / 31,57% | 59,38% / 32,06% | 49,37% / 33,37% | 45,91% / 33,95% |
| A | 53,75% / 28,62% | 50,33% / 29,05% | 37,11% / 30,99% | 34,06% / 31,52% |
| B | 34,90% / 32,74% | 32,20% / 33,16% | 31,50% / 33,77% | 28,87% / 34,38% |
| C | 36,05% / 33,15% | 33,33% / 33,45% | 25,39% / 37,57% | 22,89% / 37,89% |
| D | 46,49% / 36,56% | 43,24% / 36,81% | 35,09% / 37,39% | 32,10% / 37,88% |
| E | 52,25% / 34,25% | 48,72% / 34,84% | 37,72% / 38,07% | 34,53% / 38,72% |
| F | 62,63% / 37,44% | 58,58% / 37,61% | 50,02% / 37,19% | 46,28% / 37,60% |

Con una seduta di ritardo F supera il CAGR di D3 in 16/20 sottopanieri e con lo stress combinato in 14/20. In entrambi i casi riduce il calo solo in 3/20. Sul catalogo D3 mantiene il miglior Sharpe e Sortino in ogni scenario. A resta l’alternativa difensiva da verificare insieme a D3 su date nuove, con soglie congelate.

## Verifiche e limiti

Il [ranking](tempi.csv) U94 in espansione usa 40–73 esiti mensili già maturati. M4–M6 e F7 verificati dove risultano candidati. [Quattro ricostruzioni](prefissi.csv) a dati troncati e barre del giorno del piano perturbate confermano ranking e coppie. [142 chiusure settimanali e 34 finali](letture.csv) riprodotte su dati disponibili alla data. Il piano interroga le letture passate degli attuali titolari. Ordine alla seconda apertura mensile in base. [Secondo calcolo](verifica.py) con punteggi interi su 34 piani e 21 universi, verifica dei pesi, del contante e delle date. 588 conti e 74.284 eseguiti simulati. D3 identica a EQ06 per pesi, saldi ed eseguiti su tutti gli 84 conti di riferimento.

**Limite del walk forward.** L’universo IWV del 18 dicembre 2026 è posteriore al periodo. Possono mancare società uscite, le serie rettificate sono rivedibili e gli stessi mesi hanno orientato lo sviluppo delle ipotesi. La validazione richiede composizioni storiche dell’epoca e date nuove.

## Replica

Estrarre i pacchetti privati da EQ02 a EQ07 nella stessa radice, con le dipendenze congelate di EQ02. Il prezzo e le quantità simulate sono conservati in privato. decisioni.csv e memoria.csv ricostruiscono il passaggio EQ05. In tmp07/simulazioni.npz gli assi dei saldi sono modello, scenario, replica, seduta. Gli eseguiti concatenati in fills seguono campioni.csv e sono separati da lengths.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for source in eq0{5,6,7}/{input,privato}
do
  sha256sum --quiet -c "$source.sha256"
done
for step in replica strategie simula verifica misure rapporto
do
  python -B eq07/$step.py
done
```
