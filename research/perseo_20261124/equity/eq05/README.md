# EQ05 · Quanto proteggere le coppie originali di EQ02?

22 dicembre 2026 · [Piano prima del calcolo](https://github.com/AM1975MA/Test/blob/3419947848cfb13154f53b7f35dae2df2f2dc235/research/perseo_20261124/equity/eq05/PIANO.md) · [Diagnosi successiva](https://github.com/AM1975MA/Test/blob/1d2b0934cd5c13b897454a32687f5455c0ecc4d3/research/perseo_20261124/equity/eq05/ESTENSIONE.md) · [Rapporto interattivo](Perseo_EQ05.html) · [Controllo EQ04](../eq04/README.md)

**Nessuna variante supera i cinque criteri.** Fra le quattro letture settimanali, D offre il miglior compromesso osservato tra rendimento e calo massimo. Rispetto alla versione di D con sole letture mensili, la memoria settimanale migliora il calo di appena 0,09 punti e perde 1,24 punti di CAGR. Non si promuove alcun cambiamento.

## 1. Risultato sul catalogo completo

Dal 2 gennaio 2024 al 2 novembre 2026, 10.000 USD, frazioni, ordini alla seconda apertura mensile. Costi di 1 USD e 15 punti base per ordine. Liquidità infruttifera. Nessuno stop, imposta, cambio o vendita conclusiva. EQ02 indica la coppia finale di A/B con pesi uguali, compreso F7, come nel controllo EQ04. Si isola l'effetto del rischio rispetto alla stessa coppia senza le protezioni di UNICA.

| Regola | Capitale USD | CAGR | Calo max | Sharpe | Sortino | 2026 parziale | Quota investita¹ |
|---|---:|---:|---:|---:|---:|---:|---:|
| EQ02 50/50 | 36.023 | 57,19% | 54,71% | 1,07 | 2,11 | −34,39% | 100% |
| A · Penalità | 30.672 | 48,51% | 54,63% | 0,99 | 1,79 | −50,33% | 100% |
| B · Pesi individuali | 26.557 | 41,15% | 36,11% | 1,06 | 2,21 | −22,86% | 66,62% |
| C · Sostituzione | 16.963 | 20,50% | 56,62% | 0,60 | 1,06 | −35,73% | 100% |
| D · Esposizione | 28.661 | 45,00% | 35,47% | 1,11 | 2,34 | −22,83% | 70,53% |

¹ Media delle esposizioni obiettivo ai 34 piani. Il 2026 va dal 2 gennaio al 2 novembre, senza annualizzazione. Calo massimo sulle aperture giornaliere, Sharpe e Sortino annualizzati dai 34 rendimenti mensili con riferimento zero. Gli arrotondamenti delle differenze sono indipendenti. [Conti](conti.csv) · [Rendimenti](mesi.csv) · [Decisioni](decisioni.csv).

A cambia 11 piani, migliorando il rendimento lordo tra piani in 5. C cambia 15 piani e migliora solo 4 volte. Il 2 aprile 2025 C sostituisce CAPR con GDDY e perde 20,47 punti sulla coppia rispetto al controllo fino al piano successivo. Il 4 marzo dello stesso anno A e C avevano migliorato il risultato di 12,88 punti sostituendo WVE con USLM. [Sostituzioni](sostituzioni.csv).

## 2. Robustezza e ruolo delle settimane

| Variante | CAGR a lettura solo mensile | CAGR settimanale | Δ CAGR mediano vs EQ02² | CAGR migliore² | Calo inferiore² | Criteri |
|---|---:|---:|---:|---:|---:|---:|
| A | 46,11% | 48,51% | −13,32 punti | 3/20 | 6/20 | 0/5 |
| B | 47,76% | 41,15% | −7,16 punti | 3/20 | 20/20 | 2/5 |
| C | 20,12% | 20,50% | −25,38 punti | 0/20 | 5/20 | 0/5 |
| D | 46,25% | 45,00% | −5,50 punti | 4/20 | 20/20 | 3/5 |

² Confronti appaiati settimanali con EQ02 sulle 20 maschere fisse da 800. I campioni si sovrappongono e condividono addestramento e segnali di rischio dell'universo completo. D riduce il calo di 15,15 punti in mediana. Con sole letture mensili D registra calo 35,56%, Sharpe 1,17, Sortino 2,56 e 2026 −23,83%. B mensile ottiene Sharpe 1,19 e Sortino 2,69. Aggiungere le settimane peggiora il CAGR di B in tutte le 20 maschere e quello di D in 15 su 20.

D supera le soglie di riduzione del calo di almeno cinque punti, Sharpe superiore e miglioramento del 2026. Perde 12,18 punti di CAGR contro il massimo di tre previsto e non raggiunge una mediana non negativa della differenza. L'intervallo centrale al 95% della differenza di CAGR D meno EQ02 va da −71,71 a +10,82 punti. Per D settimanale meno mensile va da −11,16 a +12,92. Sono 10.000 ricampionamenti appaiati dei rendimenti netti in blocchi circolari di tre mesi, senza riaddestramento. Con soli 34 mesi e più confronti l'incertezza è elevata.

Sotto stress combinato (30 punti base e un giorno di ritardo), EQ02 ottiene 31,75% di CAGR con calo 58,19%, D 29,88% con calo 35,65%. [Criteri](criteri.csv) · [Differenze](differenze.csv) · [756 conti](campioni.csv).

## 3. Quanto dipende dal tenere liquidità?

Controlli aggiunti dopo i risultati primari, senza cambiare la strategia. La coppia fissa al 70% investito usa un peso scelto dopo l'osservazione dell'esposizione media. Il controllo progressivo impiega invece solo la media degli obiettivi di D precedenti, iniziando dal 100%.

| Controllo | Quota media | CAGR | Calo max | 2026 parziale |
|---|---:|---:|---:|---:|
| 70% fisso | 70,00% | 41,90% | 41,99% | −23,40% |
| Media precedente D | 70,31% | 46,83% | 41,39% | −23,56% |
| D settimanale | 70,53% | 45,00% | 35,47% | −22,83% |

Il confronto con la media progressiva attribuisce a D un calo inferiore di 5,92 punti a fronte di 1,83 punti di CAGR in meno. Sul 2026 il vantaggio si riduce a 0,73 punti. La liquidità spiega buona parte della protezione osservata. L'esposizione variabile può aiutare sul calo di picco, senza evidenza solida di superiorità sul rendimento. [Liquidità](liquidita.csv) · [Attribuzione](attribuzione.csv).

## 4. Procedura e verifiche

- **Graduatoria.** [Codice di replica](origine.py). Stesso U94, priorità, sostituzioni F7 e maschere D di EQ02. Confronto esatto dei risultati originari e controllo delle coppie sul catalogo. I due titolari precedono le riserve U94 in ordine invariato. Le sostituzioni rispettano la diversificazione di correlazione del ranking. Il livello di rischio del gruppo usa invece i 40 gruppi Ward di EQ04. La graduatoria iniziale resta congelata nelle quattro varianti, A e C possono modificare la coppia finale. B e D la mantengono.
- **Walk-forward.** Il ranking si riaddestra secondo EQ02. L'ultimo esito di U94 al primo piano del 3 gennaio 2024 era il 4 dicembre 2023, con 40 mesi di esempi. Al 2 ottobre 2026 era il 2 settembre 2026, con 73 mesi. I campi di M4–M6 restano vuoti quando manca una proposta registrata. Repliche fino a quattro date con interruzione dello storico e perturbazione dell'ultima barra, stesse graduatorie e coppie. Per il rischio si ricalcolano tutte le 142 letture e le 34 decisioni con dati troncati alla chiusura disponibile. Il livello di rischio usa formule congelate e nessun esito futuro. [Tempi](tempi.csv) · [Prefissi](prefissi.csv) · [Chiusure](letture.csv).
- **Memoria.** Fasi di EQ04 nell'ordine accumulazione, inizio rialzo, accelerazione rialzista, rialzo maturo, distribuzione, inizio ribasso, accelerazione ribassista, esaurimento ribassista. Punteggi rispettivi 0,25 / 0 / 0 / 0,25 / 0,60 / 0,85 / 1 / 0,45. Media normalizzata delle letture dall'ultimo piano e della vigilia, con pesi decrescenti 1, 0,7, 0,49 e così via dal presente al passato. Il rischio individuale è 50% titolo, 35% gruppo e 15% SPY. I controlli mensili usano la vigilia e, per la persistenza in C, tre osservazioni mensili. [Codice](rischio.py) · [Punteggi e percorsi](memoria.csv).
- **A** aggiunge 8 volte il rischio al numero di posizione. **B** riduce ciascuna metà del capitale del 75% del rispettivo rischio. **C** sostituisce al massimo un titolare con rischio almeno 0,45, deterioramento simultaneo su almeno due livelli in due delle ultime tre letture e una riserva compatibile con rischio inferiore di almeno 0,20. **D** sottrae al 100% il 75% della media fra rischio del mercato e rischio medio dei due gruppi. B e D trattengono il residuo in liquidità. Le soglie sono ipotesi di ricerca fissate nel piano.
- **Controlli.** Verificati 95.732 eseguiti simulati sui 756 conti principali, inclusi quelli di controllo, e ricostruite le variazioni di patrimonio. Tutte le operazioni seguono il piano mensile o il ritardo previsto. [Verifica](verifica.csv). Il controllo alternativo ha rilevato un errore numerico al limite incluso di 0,20. Correzione a 12 decimali e riesecuzione integrale dei conti. Cambiano 13 scelte del solo controllo mensile C fra tutte le maschere, una sul catalogo completo. Le quattro varianti settimanali restano identiche. I file correnti sostituiscono i risultati preliminari.
- **Limite.** [Dati e composizione](../eq01/DATI.md). Selezione IWV del 18 dicembre 2026 posteriore al test, possibili società uscite mancanti e rettifiche dell'estrazione. Walk-forward condizionato al pannello. Campione già studiato. Per decidere servono composizioni dell'epoca, titoli usciti e date nuove.

## Replica

Dalla radice del pacchetto privato EQ02 aggiungere eq03, eq04, tmp04 e la cartella eq05. Usare le dipendenze congelate EQ02. [Impronte in ingresso](input.sha256) e [impronte dei risultati privati](privato.sha256). Nel file conti.npz le righe seguono campioni.csv. Il vettore lengths separa gli eseguiti concatenati in fills. In plans.npz gli assi dei pesi sono modello, replica, piano e posizione.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c eq05/input.sha256
for step in origine rischio conti misure verifica rapporto
do
  python -B eq05/$step.py || exit 1
done
```
