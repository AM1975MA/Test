# Perseo HF07 · Volatilità e stabilità nei pesi di UNICA

13 dicembre 2026 · [Esamina le 50 modifiche ai pesi nel file HTML](Perseo_HF07.html) · [Dati e codice congelati](https://github.com/AM1975MA/Test/tree/f5f9783272f5cd9db5293d620ee837e3906d0247/research/perseo_20261124/hf07_unica) · [Replica e verifiche](REPLICA.md)

**Manteniamo UNICA invariata.** La combinazione riduce in media il calo della coppia fino alla decisione successiva nei tre panieri. Quando ricalcoliamo il conto con le sue difese, solo in Europa migliorano sia la crescita sia il calo massimo. L’effetto europeo è piccolo, dipende da pochi mesi e resta compatibile con zero. La stabilità da sola merita di essere seguita in Europa su nuove decisioni.

## Quali ordini cambiano

[La regola](unica.py) mantiene i due ETF di UNICA. Ogni volta che UNICA stabilisce i pesi, usiamo esclusivamente le chiusure precedenti all’apertura. Confrontiamo i due ETF su due aspetti.

- **Volatilità**. Preferiamo la deviazione standard campionaria più bassa degli ultimi 21 rendimenti semplici.
- **Stabilità del percorso**. Su 21 e 63 variazioni confrontiamo lo scostamento dalla retta tra inizio e fine, la profondità delle flessioni dai massimi, la durata massima sotto il massimo e la quota del movimento concentrata nelle tre sedute più mosse. Per i primi due indici misuriamo lo scarto quadratico medio in radice sui log-prezzi, rapportato alla volatilità logaritmica dell’orizzonte. Vince chi ha più indicatori favorevoli su otto. Gli ex aequo non assegnano voti.

**Se i due giudizi concordano**, spostiamo fino a 10 punti del peso della coppia verso l’ETF indicato. Se il secondo ETF è più stabile e meno volatile, un 75/25 diventa 65/35. Se il primo è preferibile, un 66,67/33,33 diventa 75/25. Resta invariato il verso della preferenza di UNICA, con la possibilità di arrivare alla parità. Restano invariati anche il capitale obiettivo destinato alla coppia, la cassa obiettivo, il calendario e le regole difensive. L’esposizione realizzata può cambiare perché le difese dipendono dall’andamento del conto. Si conservano i pesi originali con una sola posizione, pesi pari, dati insufficienti, pareggio o disaccordo.

| [Piani](results/piani.csv) | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Tutte le decisioni | 58 | 58 | 78 |
| Due ETF attivi | 57 | 57 | 77 |
| Accordo fra le misure | 26 | 29 | 38 |
| Già al limite del 75% nella direzione indicata | 11 | 13 | 19 |
| **Piani modificati** | **15** | **16** | **19** |
| Di cui riduzioni del sovrappeso iniziale | 9 | 8 | 8 |
| Di cui aumenti del sovrappeso iniziale | 6 | 8 | 11 |

## Quanto anticipano i due segnali

Nei [periodi con esiti verificabili](results/finestre_sintesi.csv) osserviamo prima i singoli ETF e poi la coppia pesata, a quote fisse fino all’apertura del piano successivo, prima dei costi e delle difese. La prima coppia di righe include anche i casi in cui il titolo preferito è già al 75%.

| Esito favorevole / casi verificabili | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| L’ETF indicato rende più dell’altro | 13/26 | 13/28 | 24/37 |
| L’ETF indicato ha un calo massimo minore | 22/26 | 17/28 | 24/37 |
| La coppia modificata rende più di UNICA | 6/15 | 9/16 | 14/18 |
| La coppia modificata ha un calo massimo minore | 11/15 | 9/16 | 12/18 |

Su TR manca un esito completo fra i 19 interventi. Con i prezzi rettificati D2, 14 casi su 19 rendono di più, ma la media per mese di intervento passa da +7,20 a −3,03 punti base. Anche l’entità dei risultati conta.

Per la [stima su 48 mesi comuni](results/finestre_principali.csv) aggreghiamo prima i periodi di ciascun mese, includendo i piani validi senza intervento con differenza zero. Gli scarti medi di rendimento sono **−14,36, +0,79 e +1,44 punti base**, rispettivamente per USA, Europa e TR. I cali massimi si riducono in media di **8,01, 1,35 e 5,39 punti base**. Gli intervalli simultanei al 95% della combinazione contro UNICA includono zero in tutti e sei i confronti. La sola volatilità mostra un vantaggio sul calo negli USA con blocchi di 6 e 12 mesi, che perde supporto con blocchi di 3 mesi.

## Cosa resta sul conto

[Conti C01](results/metriche.csv) dal 3 gennaio 2022 al 2 novembre 2026, 58 mesi. Costi di 15 punti base per lato più 1 per ordine, prima delle imposte. Il calo massimo è la perdita percentuale dal massimo precedente, misurata alle aperture e riportata in valore assoluto. Gli scarti in punti percentuali (pp) sono calcolati prima degli arrotondamenti.

| Dal riferimento UNICA alla combinazione | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| CAGR | 50,30% → 46,89% | 24,36% → 24,77% | 42,65% → 42,48% |
| Calo massimo | 24,84% → 27,39% | 18,83% → 18,28% | 26,31% → 26,31% |
| Volatilità annua | 25,48% → 25,49% | 19,01% → 18,94% | 25,61% → 25,41% |
| Ordini | 418 → 418 | 261 → 259 | 403 → 403 |
| Stop | 56 → 56 | 10 → 10 | 38 → 38 |
| Costi cumulati nella valuta del conto | 11.753 → 11.155 | 3.257 → 3.275 | 5.830 → 5.823 |

| [Scarto del CAGR rispetto a UNICA](results/confronti.csv) in pp | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Solo volatilità | −4,96 | −1,06 | −1,85 |
| Solo stabilità | −3,13 | +1,00 | +0,25 |
| **Insieme** | **−3,41** | **+0,41** | **−0,17** |
| Riequilibrio neutro sulle date di accordo | −1,71 | +0,12 | −0,34 |
| Insieme, spostamento limitato a 5 pp | −2,67 | +0,23 | −0,05 |
| Insieme, richieste 64 sedute complete | −3,41 | +0,43 | +0,20 |
| Insieme, prezzi di esecuzione D2 | −3,41 | +0,41 | −0,40 |
| Insieme, maggiori costi e ritardo | −3,41 | +0,30 | −0,48 |
| Insieme, dal 2023 | −3,50 | +0,58 | −0,44 |

### Perché il risultato cambia fra i panieri

**USA.** Nella [verifica successiva](results/B_contributi.csv), ridurre soltanto il sovrappeso costa 2,70 pp di CAGR. Rafforzarlo soltanto costa 0,72 pp. Gli effetti interagiscono. Il 5 gennaio 2026 la coppia passa da 75/25 a 65/35. Il 3 febbraio, pur con il medesimo nuovo piano, il moltiplicatore difensivo è 1,00 anziché 0,25 nella replica che omette quel cambio. Il ribasso fino al 5 febbraio amplifica il divario. Omettere solo la scelta di gennaio recupera 2,07 pp, lasciando −1,34 pp rispetto a UNICA. [Tracce giornaliere](results/B_tracce.csv.xz)

**Europa.** La stabilità da sola aggiunge 1,00 pp di CAGR e peggiora il calo massimo di 0,27 pp. Con la conferma della volatilità il guadagno scende a 0,41 pp e il calo migliora di 0,55 pp rispetto a UNICA. Il guadagno della combinazione resta positivo in ogni [omissione singola](results/omissioni.csv), con minimo +0,22 pp. Escludendo i tre mesi più favorevoli, dicembre 2024, maggio 2023 e luglio 2024, il saldo logaritmico diventa negativo. Anche la stabilità da sola, pur superando le soglie economiche europee, resta incerta.

**Trade Republic.** Richiedere le ultime 64 sedute complete riduce da 19 a 17 i cambi e porta lo scarto a +0,20 pp. Con lo stesso vincolo e i prezzi rettificati D2 si torna a −0,03 pp. La riduzione della volatilità annua della variante principale, circa 0,20 pp, lascia il calo massimo quasi invariato.

## Decisione di ricerca

Nessun paniere supera tutti i [criteri sul conto](results/criteri_conto.csv). In Europa la combinazione resta sotto i +0,50 pp richiesti e rende meno della sola stabilità. Tutti i 33 intervalli simultanei principali sui differenziali logaritmici annualizzati includono lo zero, anche ripetendo il confronto dal 2023 e con blocchi diversi. Lo storico è già stato studiato. La regola rimane disponibile per simulazioni future, senza modifiche operative.

[Protocollo HF07](https://github.com/AM1975MA/Test/blob/4d66b9f445db93dfe10291cfc8d619ddc251c224/docs/perseo/esperimenti/HF07_20261213.md) · [Approfondimento HF07B, deciso dopo i primi risultati](https://github.com/AM1975MA/Test/blob/60b48507fce006955d1e4416832be415a42e0285/docs/perseo/esperimenti/HF07B_20261213.md) · [Bande economiche](results/conto_bande.csv) · [Bande sui periodi fra piani](results/finestre_bande.csv)
