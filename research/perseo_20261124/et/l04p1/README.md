# L04P1 · I movimenti collettivi anticipano il segno?

**23 dicembre 2026 · Non integrare la combinazione SG.** Nel decile A2 di Trade Republic, il settore S ottiene il 59,89% di accuratezza bilanciata e il settore con la PCA il 59,16%. Nei tre cataloghi nessuna prova primaria supera tutti i criteri. I risultati riguardano il verso degli estremi a venti sedute. Nessun aggiornamento di UNICA, ORIG, F7 o dei pesi di portafoglio.

[14 fonti e revisione SciSpace](https://github.com/AM1975MA/Test/blob/4422ea87e16904aaccc030946399d10bd9f39b69/research/perseo_20261124/et/l04p1/RICERCA.md) · [Piano iniziale](https://github.com/AM1975MA/Test/blob/4422ea87e16904aaccc030946399d10bd9f39b69/research/perseo_20261124/et/l04p1/PIANO.md) · [Blocco prima dello scoring](https://github.com/AM1975MA/Test/commit/84c650d5d052616d4ff85d240996210d05ad6afd) · [Controllo supplementare](https://github.com/AM1975MA/Test/commit/a08c18fb4a67aef78f7bd14097115a5915b611de) · [Replica](RIPRODUZIONE.md) · [Verifica indipendente](audit.txt)

## 1. Dalla letteratura alla domanda

I lavori selezionati mostrano che alcune componenti spiegano una quota consistente dei movimenti comuni e che sottrarre la componente dominante può rendere visibili raggruppamenti differenti. La previsione direzionale su ETF resta una questione empirica. L04P1 ha quindi separato il modo dominante M dai cinque successivi G. Per ogni ETF il modello ricostruisce il movimento recente degli altri strumenti lungo i fattori stimati. Confronta la configurazione su 5, 10, 20, 40 e 60 sedute con i casi passati di rialzo e ribasso estremo già chiusi. Somiglianza gaussiana, stesso peso per ciascun mese utilizzabile e per i due versi. Il punteggio è una differenza di somiglianze, non una probabilità calibrata.

La quota mediana di varianza spiegata da M sui 34 rinnovi è 45,71% in TR, 42,08% in USA e 55,11% in EU. Per G è 29,52%, 37,39% e 29,65% rispettivamente. Le mediane sono separate. [Spettro per data](spectrum.csv). Il segnale principale SG usa due parti del rango con segno del settore e una di G. Pesi fissati per contenere lo scostamento dal controllo, senza scelta dai risultati.

## 2. Il segno è più affidabile?

BA è la media dei richiami dei rialzi e dei ribassi con pesi uniformi fra date, famiglie e linee. A2 è il decile di ampiezza prevista da L03. Il denominatore include gli estremi osservabili, almeno ±3% in venti sedute. Tutti gli idonei ricevono il segnale prima dell’apertura. [Esiti per perimetro e metodo](summary.csv).

| A2 | Estremi | BA settore S | BA gruppo G | BA SG | Δ SG−S | Banda a 6 mesi, punti | Panieri entro i margini |
|---|---:|---:|---:|---:|---:|---:|---:|
| TR | 2.659 | 59,89% | 57,38% | 59,16% | −0,73 | −5,41 a +3,55 | 0/90 |
| USA | 197 | 47,01% | 52,81% | 52,25% | +5,24 | −2,38 a +12,09 | 4/90 |
| EU | 280 | 56,25% | 47,58% | 55,20% | −1,05 | −4,05 a +2,00 | 0/90 |

La differenza di BA è positiva in 17 panieri TR, 84 USA e 16 EU. Mediane appaiate −0,65, +4,26 e −1,36 punti. Le rose si sovrappongono e condividono il modello stimato sul catalogo. Non sono campioni indipendenti. [Panieri](baskets.csv).

Su TR il richiamo dei rialzi passa da 72,09% a 73,95%, quello dei ribassi da 47,69% a 44,36%. Nei 303 estremi in cui SG modifica S corregge 145 errori e ne introduce 158. Il saldo è +21 fra i rialzi e −34 fra i ribassi. Sono conteggi semplici, distinti dalla BA. [Sostituzioni del settore](switch.csv).

## 3. Stabilità e inversioni

| Coppie A2 | Verso stabile | Danni S → SG | Inversioni vere | Esatte S → SG |
|---|---:|---:|---:|---:|
| TR | 852 | 148 → 171 | 584 | 146 → 136 |
| USA | 72 | 10 → 15 | 54 | 6 → 12 |
| EU | 74 | 18 → 17 | 60 | 16 → 15 |

Su TR i cambi a verso invariato passano da 325 a 323. La riduzione di due nasconde 23 nuovi danni netti e 25 recuperi in meno (177 → 152). I cambi totali su 3.753 coppie adiacenti scendono da 1.502 a 1.457. Fra le 584 inversioni, i cambi segnalati passano da 224 a 216. Un’inversione è esatta solo se entrambi i segni sono corretti. Senza finestre sovrapposte i danni passano da 141 a 165 su 784, le inversioni esatte da 135 a 125 su 562. [Finestre disgiunte](disjoint.csv).

Per SG servivano almeno +3 punti di BA con limite inferiore sopra zero, danni entro +2 e inversioni esatte sopra −5 punti. [Bande simultanee](bands.csv) con 10.000 ricampionamenti appaiati per ciascuna lunghezza di blocco (3 e 6 mesi) e sensibilità escludendo un anno alla volta. Nessuna delle tre condizioni robuste passa in TR. Negli USA la quota di danni cresce di 6,94 punti e l’intervallo per il guadagno di BA include zero. In EU il vantaggio di BA manca. Le bande correggono per tre misure entro una lunghezza e un mercato, non per tutta la ricerca Perseo.

## 4. Informazione dei gruppi e controlli

| Modello A2 TR | BA | Cambi dannosi | Inversioni esatte |
|---|---:|---:|---:|
| Settore S | 59,89% | 148 | 146 |
| Vicini correlati P di L04SC1 | 57,86% | 87 | 101 |
| Solo serie individuale I | 51,54% | 233 | 132 |
| Primo modo M | 47,93% | 49 | 9 |
| Modi 2–6 G | 57,38% | 280 | 176 |
| Modi 1–6 F | 56,66% | 236 | 171 |
| Settore con I | 59,08% | 160 | 131 |
| Settore con G | 59,16% | 171 | 136 |
| Settore con F | 59,80% | 179 | 131 |
| Settore con G permutato | 58,09% | 173 | 153 |

**Diagnosi successiva alla lettura dei risultati.** G supera I di 5,83 punti, ma la banda esplorativa a sei mesi va da −3,47 a +13,66. Contro i dieci vicini di P perde 0,49 punti. Aggiungendo S, SG supera SI di 0,08 punti e il controllo permutato di 1,06. Anche qui le bande includono zero. Il controllo permutato è una singola prova di controllo, senza valore di test di randomizzazione.

G da solo centra 30 inversioni in più rispetto a S, con 132 danni in più. La banda a sei mesi sulla quota di inversioni esatte va da −9,14 a +26,86 punti, quella sui danni da +7,92 a +23,08 punti. Il costo in stabilità è più documentato del guadagno sulle inversioni. [Confronti aggiuntivi](extra.csv) · [Casi concordi e discordi](votes.csv).

## 5. Limiti e ripresa

Sul catalogo completo la BA di S → SG è 54,79 → 55,16% in TR, 53,96 → 54,22% in USA, 53,57 → 50,24% in EU. Sul catalogo TR i danni salgono da 744 a 831. Nel decile ORIG TR la BA sale da 55,59 a 55,96%, nei primi dieci cala da 49,52 a 46,71%. Su F7 TR solo cinque coppie estreme. L’effetto di A2 cambia nel tempo. Su TR BA di S → SG nel 2024 59,14 → 60,29%, nel 2025 59,04 → 54,62%, nel 2026 fino al rinnovo di ottobre 62,95 → 62,59%. [Risultati annuali](annual.csv).

Copertura TR A2 di 4.661 segnali, 3.961 esiti valutabili. 700 esiti esclusi. La negoziazione lungo l’intera finestra è un criterio di valutabilità ex post, mai un ingresso nel segnale. Su 2.418 estremi con dati più completi BA 59,45% contro 58,91%. Ripristinando S sugli altri si arriva a 59,44%, ancora sotto S. [Copertura](coverage.csv). Nel ricalcolo indipendente, un pareggio numerico cambia un segno SG su 47.450 righe TR, fuori da A2 e dagli estremi di catalogo. Nessun effetto sulle conclusioni. [Pareggi](ties.csv).

**Conservare S per A2.** I dati sono ricostruiti, con serie corrette e cataloghi storici già studiati. Il walk-forward protegge la sequenza temporale dei calcoli, ma non elimina il rischio di revisione delle serie, la dipendenza fra ETF né la selezione delle ipotesi dallo storico. Questa prova non dimostra causalità economica. Per una nuova ipotesi confrontare l’ordine temporale delle rotazioni con le sole somme di P1, congelando il test prima degli esiti. Richiedere periodi nuovi e universi dell’epoca. P2–P6 restano proposte.
