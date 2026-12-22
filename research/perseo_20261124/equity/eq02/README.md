# EQ02 · Riaddestrare sulle azioni migliora X?

22 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/f89ef5da8f5effb5124b3591969d00b19fd91830/research/perseo_20261124/equity/eq02/PIANO.md) · [Rapporto interattivo](Perseo_EQ02.html) · [Sintesi dei 48 confronti](out/sintesi.csv) · [Riproduzione e controlli](RIPRODUZIONE.md)

**X recupera soprattutto in condizioni di esecuzione difficili. UNICA rimane il riferimento nel caso base.** La versione azionaria di X migliora di 1,02 punti di CAGR sulla versione iniziale sul catalogo intero e di 15,99 punti sotto stress. Anche nel secondo caso l'incertezza è ampia. Nessun cambio operativo per TR.

## Che cosa cambia

- **A · Ibrida** riproduce EQ01, con selezione azionaria e calibrazioni ETF per i pesi dinamici, il riesame settimanale e il Freno. Tutte le matrici dei conti coincidono con quelle originali.
- **B · Azionaria** conserva gli stessi 34 piani di selezione e riaddestra i moduli appresi sulle azioni. Ricalcola i segnali di rischio trasferibili. SPY resta il riferimento di mercato.
- **C · Mista** apprende congiuntamente da azioni ed ETF USA. Cambiano anche le coppie in 25 dei 34 piani. La componente comune è bilanciata per dominio, poi si tiene conto del mercato di destinazione. Gli ETF restano esclusi dagli acquisti. Questa C indica l'addestramento misto e non la lista dinamica della ricerca ETF.

Le formule fisse e le soglie operative restano congelate. Le azioni della fotografia IWV del dicembre 2026 sono selezionate retrospettivamente. Tutti i 1.000 titoli possono essere acquistati. L'effetto del riaddestramento comprende il diverso numero di esempi e la diversa ammissione agli eventi storici. Non identifica unicamente un effetto di classe dello strumento.

## Campione principale

Dal 2 gennaio 2024 al 2 novembre 2026, 10.000 USD liquidi, frazioni, piani alla seconda apertura mensile. Costi di 1 USD e 15 punti base per ordine. Lo scenario combinato include 30 punti base, una seduta di ritardo e altri 10 punti base sugli stop. Rendimenti al netto degli attriti simulati, prima di imposte e cambio. Sharpe e Sortino sui 34 rendimenti mensili con riferimento zero. Calo massimo sulle aperture giornaliere.

| Modello | CAGR | Calo max | Sharpe | Sortino | CAGR stress | 2026 parziale |
|---|---:|---:|---:|---:|---:|---:|
| A UNICA | 56,12% | 45,52% | 1,13 | 2,58 | 11,82% | −39,25% |
| A UO | 54,93% | 45,52% | 1,08 | 2,58 | 11,15% | −39,25% |
| A X | 28,28% | 51,26% | 0,74 | 1,34 | −4,18% | −45,72% |
| A E0414 | 42,94% | 57,15% | 0,83 | 1,73 | −4,30% | −46,04% |
| B UNICA | 55,14% | 45,40% | 1,12 | 2,51 | 13,12% | −38,96% |
| B UO | 49,71% | 45,42% | 1,04 | 2,34 | 10,29% | −38,98% |
| B X | 29,30% | 50,96% | 0,74 | 1,38 | 11,81% | −42,67% |
| B E0414 | 9,43% | 76,52% | 0,47 | 0,95 | −8,89% | −70,53% |
| C UNICA | 9,77% | 41,67% | 0,42 | 0,74 | −11,64% | −14,93% |
| C UO | 8,75% | 40,91% | 0,40 | 0,70 | −13,48% | −12,38% |
| C X | 12,85% | 49,57% | 0,49 | 0,84 | 2,61% | −9,02% |
| C E0414 | 8,63% | 69,31% | 0,38 | 0,77 | 9,80% | −45,43% |

Il 2026 è misurato dal 2 gennaio al 2 novembre, senza annualizzare. SPY guadagna l'11,62% in tale intervallo e il 19,61% annualizzato sull'intera finestra, con calo massimo del 19,77% e Sharpe 1,67, senza costi. Anche il migliore dei dodici casi base rimane sotto SPY per Sharpe.

### Selezione e gestione

Sulle stesse coppie di A e B il semplice 50/50 con costi segna 57,19% di CAGR e un calo massimo del 54,71%. Per C il 50/50 rende il 38,13% annuo con calo massimo del 62,51%. Il deterioramento della versione mista interessa sia la scelta dei titoli sia la gestione. Nel 2026 il 50/50 di C ottiene +6,47%, contro −9,02% di X mista.

[Controllo A](out/A/controllo50.csv) · [B](out/B/controllo50.csv) · [C](out/C/controllo50.csv) · [Coppie per mese](out/scelte.csv) · [Decisioni e segnali](out/segnali.csv) · [Curve mensili](out/curve.csv)

### Robustezza

Sui 20 sottocampioni statici sovrapposti di 800 azioni, X azionaria sale dal 13,77% al 18,07% di CAGR mediano rispetto ad A. Nei confronti appaiati migliora soltanto 9 volte su 20 e la mediana delle differenze è −2,53 punti. La differenza fra mediane e la mediana delle differenze misurano cose diverse. Sotto stress migliora in 18 casi su 20, con mediana del CAGR da −10,68% a +4,74%. La mediana dei miglioramenti è +9,63 punti. X azionaria resta in perdita su 9 dei 20 sottocampioni nello stress e supera UNICA azionaria in 13.

Sul catalogo intero il 95% centrale delle differenze di CAGR di X azionaria rispetto ad A va da −36,04 a +40,44 punti nella base e da −21,18 a +49,79 nello stress combinato. Rispetto a UNICA azionaria gli intervalli sono da −71,51 a +1,75 punti e da −36,91 a +29,58. Sono ricampionamenti circolari appaiati dei 34 mesi già osservati, 12.000 estrazioni, blocchi di 6 mesi. Sensibilità con blocchi di 3 e 12 in [intervalli.csv](out/intervalli.csv). Nessuna prova di superiorità stabile.

## Diagnosi successiva su X

Il passaggio da A a B riduce gli ordini da 407 a 271, gli stop da 73 a 39 e i costi cumulati da 5.380 a 3.813 USD sul conto base. La diminuzione degli stop non garantisce perdite più piccole. Il Freno riaddestrato tende ad allargare le distanze e può lasciare più rischio per operazione.

Sono state provate le 16 combinazioni dei quattro moduli fra A e B, incluse le due estremità già osservate. Per ripartire le interazioni si media il contributo marginale di ogni modulo su tutti gli ordini di sostituzione, secondo il valore di Shapley. Nella base DIN apporta +13,68 punti di CAGR, O_7 +3,93, Freno −10,36 e segnali di mercato −6,24, salvo arrotondamenti. Gli effetti descrivono l'applicazione di moduli già stimati. DIN di B ha appreso da esiti generati con le protezioni di B anche se viene successivamente applicato con quelle di A.

La combinazione esplorativa con soli DIN e O_7 di B e protezioni di A raggiunge CAGR 44,18%, calo 41,51%, Sharpe 0,92 e Sortino 1,91. Supera X di A in 17/20 sottocampioni nella base. La mediana è 27,97%, vicina a UNICA di A al 27,77%. Sotto stress rende il 4,07% sul catalogo e −2,69% di mediana. Varrebbe una verifica su date nuove, con composizioni storiche e titoli usciti, prima di ogni ulteriore valutazione.

[Contributi](out/componenti.csv) · [Tutte le combinazioni](out/fattoriale.csv). Codice binario con pesi 1 per DIN, 2 per O_7, 4 per Freno e 8 per i segnali di mercato della versione B. Lo zero indica X di A e 15 indica X di B.
