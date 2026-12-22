# EQ06 · Accelerazione del rischio e peso delle coppie EQ02

22 dicembre 2026 · [Piano e soglie registrate prima dei calcoli](https://github.com/AM1975MA/Test/blob/87a98bd56f1776669edfeda04d030650b8833de1/research/perseo_20261124/equity/eq06/PIANO.md) · [Rapporto interattivo da scaricare](Perseo_EQ06.html) · [Piani e segnali](piani.csv) · [Risultati completi](campioni.csv)

**D3 è la prima candidata per una verifica su date nuove.** Sul paniere completo, nello scenario base, è la sola a superare insieme CAGR del 50%, calo massimo inferiore al 40%, Sharpe e Sortino superiori a EQ02. D5 aggiunge 0,98 punti di CAGR rispetto a D3 al prezzo di 13,10 punti di calo in più. D4 difende meglio il capitale e rimane investita in media per meno della metà. Nessun cambio operativo per TR.

## 1. Cosa cambia a parità di ranking?

Conto simulato da 10.000 USD dal 2 gennaio 2024 all’apertura del 2 novembre 2026. Due azioni su 1.000, frazioni, 1 USD e 15 punti base per eseguito. Liquidità infruttifera, senza imposte, cambio né liquidazione finale. Rendimento composto annualizzato sulla durata effettiva. Calo massimo sulle aperture giornaliere, espresso come perdita positiva. Sharpe e Sortino annualizzati sui 34 rendimenti da prima apertura a prima apertura, soglia zero e scarto quadratico al ribasso calcolato su tutti i mesi. Il 2026 è parziale fino al 2 novembre.

| Strategia | Finale USD | CAGR | Calo max | Sharpe | Sortino | 2026 | Peso medio¹ |
|---|---:|---:|---:|---:|---:|---:|---:|
| EQ02 50/50 | 36.023 | 57,19% | 54,71% | 1,07 | 2,11 | −34,39% | 100% |
| B mensile | 30.235 | 47,76% | 37,39% | 1,19 | 2,69 | −23,36% | 64,57% |
| D settimanale | 28.661 | 45,00% | 35,47% | 1,11 | 2,34 | −22,83% | 70,53% |
| UNICA A | 35.333 | 56,12% | 45,52% | 1,13 | 2,58 | −39,25% | — |
| D1 · Rischio elevato | 35.083 | 55,73% | 46,17% | 1,07 | 2,20 | −34,40% | 95,33% |
| D2 · Due conferme | 32.235 | 51,14% | 46,17% | 1,02 | 2,11 | −34,40% | 89,36% |
| **D3 · Accelerazione** | **40.046** | **63,17%** | **31,57%** | **1,27** | **3,65** | **−17,85%** | **71,71%** |
| D4 · Rientro lento | 23.109 | 34,39% | 26,07% | 1,13 | 2,52 | −20,57% | 47,71% |
| D5 · B + D | 40.733 | 64,15% | 44,67% | 1,21 | 2,76 | −30,54% | 81,01% |

¹ Media dei pesi obiettivo sui 34 piani. Le otto regole mensili generano 127 ordini ciascuna. UNICA A conserva i pesi originali, le modifiche inframensili e gli stop al 5,5% dalla chiusura precedente, con 498 ordini di cui 129 stop. Il peso mensile non è comparabile. Costi cumulati 2.276 USD per D3 e 9.288 per UNICA. I confronti usano i valori non arrotondati.

## 2. La protezione dipende dal momento o dalla liquidità?

D3 usa il rischio medio istantaneo di cluster e mercato. Su tre letture cerca un aumento positivo che superi di almeno 0,20 la variazione precedente, con livello almeno 0,50. Al piano riduce il peso complessivo di 0,75 volte il livello più alto che ha soddisfatto i requisiti. Nessun ordine settimanale e nessuna sostituzione. D1 interviene in 3 piani, D2 in 8, D3 in 18, D4 in 34 e D5 in 19.

Al 71,71% fisso, stessa coppia e costi, il CAGR è 42,84% e il calo 42,79%. D3 migliora rispettivamente di 20,33 e 11,22 punti. È un [controllo a posteriori](liquidita.csv) che usa la media dell’intero periodo, separato dalle decisioni. La coincidenza tra tagli e mesi sfavorevoli spiega parte del risultato osservato. Rimane da verificare se si ripeta.

- Marzo 2025, mese più favorevole al capitale relativo contro EQ02. D3 punta al 25% su CRVS e WVE insieme. Rendimento mensile −6,36% contro −22,49%. Omettendo marzo, il capitale finale relativo di D3 scende del 7,98% sotto EQ02.
- Dicembre 2025, mese meno favorevole. D3 limita l’esposizione al 40,94% e guadagna 8,84% contro 21,29%. Il segnale può persistere fino al piano anche se il livello finale è tornato a zero.
- D3 conserva il vantaggio su EQ02 in 32 delle 34 esclusioni di un singolo mese. Si omette il rendimento in entrambe le serie senza ricalcolare i piani. Il [rendimento di calendario](mesi.csv) include il periodo prima del nuovo ordine.

## 3. Quanto è stabile?

| D3 rispetto a | Δ CAGR pieno | Intervallo 95%¹ | Δ CAGR mediano² | CAGR migliore | Calo minore | Sharpe migliore | Sortino migliore |
|---|---:|---:|---:|---:|---:|---:|---:|
| EQ02 | +5,98 | −39,40 / +34,94 | +2,57 | 12 | 20 | 19 | 19 |
| B mensile | +15,41 | −10,97 / +58,90 | +4,54 | 16 | 11 | 13 | 17 |
| D settimanale | +18,17 | −5,60 / +58,51 | +6,02 | 19 | 11 | 18 | 20 |
| UNICA A | +7,05 | −44,67 / +64,43 | +6,48 | 13 | 18 | 14 | 14 |

¹ Punti percentuali, 10.000 ricampionamenti appaiati a blocchi circolari di tre mesi, seme 20261222, durata invariata. Tutti gli intervalli attraversano zero. Sono descrittivi e non correggono la selezione fra varianti ed esperimenti precedenti. ² Mediana delle differenze appaiate e conteggi su 20 sottopanieri statici di 800 azioni, stratificati per settore e sovrapposti. [Tutti i confronti](differenze.csv) · [Criteri e mediane](criteri.csv).

D3 ha CAGR mediano 32,20% e calo mediano 37,88%. Solo 3/20 soddisfano i quattro criteri. D5 arriva al 32,27% con calo 49,05% e 2/20. D1, D2 e D4 si fermano a 0/20. Per D3 la riduzione del calo è molto più frequente rispetto a EQ02 che rispetto a B o D.

| [Scenario](conti.csv) | CAGR D3 | Calo D3 | Sharpe D3 | Sortino D3 | CAGR EQ02 | CAGR B | CAGR D | CAGR UNICA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Base | 63,17% | 31,57% | 1,27 | 3,65 | 57,19% | 47,76% | 45,00% | 56,12% |
| 30 pb | 59,38% | 32,06% | 1,22 | 3,42 | 52,24% | 44,72% | 41,73% | 42,38% |
| Ritardo di una seduta | 49,37% | 33,37% | 1,12 | 3,01 | 36,03% | 36,93% | 32,88% | 25,14% |
| Entrambi | 45,91% | 33,95% | 1,07 | 2,80 | 31,75% | 34,11% | 29,88% | 11,82% |

Lo stress combinato aggiunge 10 pb agli stop di UNICA secondo il motore originale. D3 supera ciascuno dei quattro controlli su tutte e quattro le metriche in ogni scenario del catalogo pieno. Con ritardo scende sotto l’obiettivo assoluto del 50%.

## 4. Controlli temporali e replica

- [Ranking EQ02](tempi.csv) ristimato in espansione con 40–73 esiti mensili U94 già maturati. M4–M6 e F7 verificati dove risultano candidati. Sei date senza proposte hanno i campi M vuoti. Le 34 coppie coincidono con EQ02. [Quattro repliche troncate](prefissi.csv) con perturbazione delle barre del giorno del piano confermano graduatorie e coppie.
- [142 letture settimanali](letture.csv) e 34 chiusure finali riprodotte su dati troncati. Al piano si interrogano i segnali passati dei due titoli appena scelti. Le settimane non conoscono i futuri titolari. Pesi ricostruiti separatamente per tutti i [34 piani e 21 universi](verifica.csv). I file decisioni.csv e memoria.csv riproducono il passaggio EQ05, piani.csv documenta EQ06.
- 756 conti e 125.366 eseguiti simulati. Verifica di cassa, ordini e pesi su 672 conti mensili, controllo dei restanti 84 sul broker originale UNICA con pesi congelati. I quattro riferimenti riproducono i saldi precedenti.
- **Walk forward condizionato al catalogo.** Composizione IWV del 18 dicembre 2026 successiva al test, possibili società uscite assenti e prezzi rettificati rivedibili. Storico già usato per la ricerca. Fissare D3 e confrontarla con EQ02, B, D e UNICA su date nuove e componenti disponibili all’epoca, incluse le società uscite.

Per la replica estrarre gli archivi privati EQ02, EQ03, EQ04, EQ05 ed EQ06 nella stessa radice, con le dipendenze congelate EQ02. Gli archivi privati conservano le serie di prezzo e i movimenti. In tmp06/simulazioni.npz gli assi dei saldi sono modello, scenario, replica, seduta. Gli eseguiti mensili seguono l’ordine di campioni.csv escludendo UNICA, che si trova in tmp06/unica/conti.npz.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for source in eq05/input eq05/privato eq06/input eq06/privato
do
  sha256sum --quiet -c "$source.sha256"
done
for step in replica unica segnali simula misure verifica rapporto
do
  python -B eq06/$step.py
done
```
