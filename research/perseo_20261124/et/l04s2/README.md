# L04S2 · Dove si perde il segno di R?

**Decisione del 23 dicembre 2026.** Su Trade Republic manterrei ORIG per la graduatoria e F7 per i titolari. Terrei separata la previsione dell’ampiezza L03 dal giudizio sul segno. R resta un indicatore da osservare. Non ci sono prove sufficienti per usarlo come filtro, per invertire le sue chiamate o per cambiare le protezioni di UNICA. EQ10 è separato.

## 1 · Che cosa misura il test

Tra gennaio 2024 e ottobre 2026 osserviamo la prima apertura di 34 piani P01. Per ogni ETF, R è la previsione del rendimento residuo dopo le componenti di mercato e di gruppo di ET172. Verifichiamo se il suo segno anticipa il **rendimento dell’ETF** dall’apertura alla ventesima chiusura. R pari a zero dà una chiamata positiva. Un movimento forte ha rendimento almeno +3% o al massimo −3%.

La prima domanda riguarda la frequenza dei movimenti forti fra gli esiti osservabili. La seconda misura la direzione fra i movimenti che si sono effettivamente verificati. La terza riguarda tutti i rendimenti diversi da zero. Solo al termine delle venti sedute sappiamo quali casi erano estremi.

L’accuratezza bilanciata (BA) è la media fra il richiamo dei rialzi e quello dei ribassi. Una previsione sempre positiva ottiene il 50% anche se prevalgono i rialzi. Ogni data con eventi pesa uguale, ogni famiglia della data riceve la stessa quota e la divide fra le sue linee valutabili. Sommiamo le celle ponderate della matrice di confusione prima di calcolare i due richiami. Incidenza e conteggi sono invece per singola linea.

| TR, selezione prima degli esiti | Osservabili / scelti | Forti | Incidenza | BA sui forti | BA sui non nulli |
|---|---:|---:|---:|---:|---:|
| Catalogo idoneo | 37.456 / 47.450 | 12.957 | 34,59% | 55,49% | 51,93% |
| Idonei con rango ORIG | 37.007 / 46.442 | 12.771 | 34,51% | 55,57% | 51,96% |
| Decile A2 di L03 | 3.961 / 4.661 | 2.659 | 67,13% | 50,78% | 49,47% |
| Decile B a 20 sedute | 3.951 / 4.661 | 2.686 | 67,98% | 50,42% | 49,95% |
| Decile volatilità a 60 sedute | 3.972 / 4.661 | 2.703 | 68,05% | 50,86% | 50,30% |
| Decile ORIG | 4.101 / 4.661 | 2.410 | 58,77% | 54,73% | 53,73% |
| Decile media ranghi A2 e ORIG | 4.085 / 4.661 | 2.718 | 66,54% | 52,67% | 51,01% |

Replica L04S1 su P01 riuscita. Il 54,93% di L04S1 su tutte le aperture giornaliere riguarda un campione diverso. Su TR mancano 9.994 esiti del catalogo. Il protocollo richiede prezzi di ingresso e uscita validi e volume positivo in tutte le venti sedute. Conserviamo le selezioni originarie senza sostituzioni. La disponibilità degli esiti può dipendere dagli ETF scelti. Le graduatorie hanno lo stesso numero di posti, ma copertura osservata diversa.

## 2 · L03 concentra i movimenti forti

A2 stima la probabilità di uno scostamento mensile dalla mediana di almeno cinque punti percentuali. Usiamo soltanto il suo ordinamento. B di L04S1 stima direttamente il rischio di superare il 3% in valore assoluto a venti sedute. Il risultato è simile anche selezionando con la sola volatilità. Su 4.661 posti del decile A2, 3.984 coincidono con il decile di volatilità e 3.960 con B. A0 e A2 selezionano gli stessi ETF sia nel decile sia nei primi dieci del catalogo in tutte le aree. Questo confronto non distingue il valore della calibrazione delle probabilità.

**La perdita è asimmetrica.** Nel decile A2, R riconosce 369 dei 1.559 rialzi forti e 842 dei 1.100 ribassi. I richiami ponderati sono 22,30% e 79,26%. Fra gli estremi R chiama rialzo solo nel 23,58% dei casi, contro il 58,63% osservato. Nei primi dieci A2 riconosce appena 5 rialzi forti su 145.

**Diagnosi esplorativa successiva.** Per capire se basti correggere la soglia zero, misuriamo quanto spesso R assegni un punteggio maggiore al rialzo rispetto al ribasso in una coppia della stessa data. L’AUC considera tutte le coppie di linee, metà credito ai pareggi e peso uguale alle date con entrambe le classi. Nei 33 rinnovi confrontabili scende da 0,625 sul perimetro comune a 0,552 nel decile A2. Nei primi dieci A2 è 0,488 contro 0,618 sulle stesse 22 date. Si indebolisce anche l’ordinamento. Una traslazione uniforme della soglia lascia l’AUC invariata.

## 3 · ORIG e titolari

| TR | Esiti | Forti | Date con entrambi i versi | BA sui forti |
|---|---:|---:|---:|---:|
| Primi 10 ORIG scelti prima dell’idoneità | 290 / 318 | 192 | 9 | 52,58% |
| Primi 10 ORIG fra gli idonei | 308 / 340 | 205 | 9 | 53,74% |
| Primi 10 rappresentanti | 314 / 340 | 211 | 11 | 53,44% |
| Primi 10 A2 | 300 / 340 | 259 | 22 | 47,35% |
| Primi 10 media ranghi | 311 / 340 | 252 | 13 | 51,67% |
| Coppia U109 | 66 / 68 | 46 | 4 | 45,20% |
| Coppia F7 | 66 / 68 | 46 | 4 | 48,48% |

I primi dieci ORIG anteriori al filtro perdono 22 posizioni per inidoneità. I rappresentanti coincidono con i primi dieci idonei in 278 posti su 340. Solo **29 titolari F7 su 68** appartengono ai primi dieci ORIG idonei. U109 e F7 condividono 66 posti su 68. Le differenze fra questi gruppi non isolano l’effetto causale di un singolo passaggio.

Su F7 ci sono estremi in 31 rinnovi, entrambi i versi in soli quattro. R riconosce **6 rialzi su 33 e 11 ribassi su 13**. Il totale grezzo è 17 su 46. Il 48,48% ponderato va letto con questa scarsità di casi. Sul complesso dei non nulli F7 la BA è 44,96%.

## 4 · Quanto è stabile il risultato?

| BA fra gli estremi TR | 2024 | 2025 | 2026 fino a ottobre |
|---|---:|---:|---:|
| Universo comune | 60,02% | 53,17% | 52,75% |
| Decile A2 | 49,58% | 53,17% | 50,83% |
| Decile ORIG | 54,03% | 54,85% | 55,47% |
| F7 | 39,56% | 55,88% | 52,38% |

Il decile ORIG ha l’andamento annuale più regolare fra queste righe. È una lettura descrittiva di tre periodi. Nel confronto a quattro celle le BA sono 53,07% per le metà alte di entrambe le graduatorie, 54,58% per A2 alta e ORIG bassa, 53,31% per A2 bassa e ORIG alta e 53,88% per entrambe basse.

| Contrasti primari TR in punti di BA | Differenza | Blocchi di 3 mesi | Blocchi di 6 mesi |
|---|---:|---:|---:|
| A2 decile meno comune | −4,79 | [−9,70 / −0,24] | [−9,61 / +0,44] |
| ORIG decile meno comune | −0,85 | [−5,68 / +2,85] | [−6,04 / +2,97] |
| Interazione fra le due metà | −0,94 | [−13,69 / +20,13] | [−12,26 / +17,71] |
| F7 meno catalogo | −7,00 | [−21,96 / +5,46] | [−22,83 / +4,31] |

**Nessuno dei quattro contrasti supera la regola fissata.** Bootstrap circolare appaiato, 5.000 repliche per lunghezza, seme 17205, correzione di Bonferroni sui quattro confronti per lunghezza. Occorre escludere zero nello stesso verso a entrambe le lunghezze e mantenere il verso omettendo ciascun anno. Il divario A2 rimane negativo escludendo un anno per volta, ma la banda a sei mesi include zero. Con soli 34 rinnovi le bande sono approssimative. I dati sono già stati usati nello sviluppo della ricerca.

## 5 · Trasferimento e selezione dei dieci

| Area | BA comune | BA decile A2 | BA decile ORIG | BA F7 | Mediana A2 meno comune nei panieri |
|---|---:|---:|---:|---:|---:|
| TR | 55,57% | 50,78% | 54,73% | 48,48% | −5,07 punti |
| EU | 53,26% | 51,46% | 49,36% | 57,78% | −1,33 punti |
| USA | 56,87% | 54,69% | 62,24% | 56,60% | −1,97 punti |

Ogni mercato ha 90 panieri di verifica ET182. I modelli conservano l’allenamento sull’intero universo. Le maschere condividono strumenti e date. Su TR il decile A2 fa peggio dell’universo comune in tutti e 90 i panieri. Nel confronto descrittivo diretto ORIG supera A2 in 90 su 90 con differenza mediana di 4,09 punti e la media dei ranghi in 88 su 90. ORIG supera però il perimetro comune solo in 11 su 90. La ripetizione su panieri sovrapposti non equivale a 90 verifiche indipendenti.

Abbiamo scelto dieci ETF fra i primi venti ORIG, prima per R decrescente e poi per R diviso per la volatilità a 60 sedute. Misuriamo la variazione del numero di rialzi forti meno ribassi forti per 100 posti rispetto ai dieci ORIG. Entrambi i gruppi devono avere dieci esiti completi nella stessa data.

| Area | Mesi completi R / R scalato | Variazione R | Variazione R scalato | Mediana panieri R / R scalato |
|---|---:|---:|---:|---:|
| TR | 15 / 15 | −7,33 | −6,00 | −6,15 / −7,32 |
| EU | 10 / 9 | −1,00 | −4,44 | −5,71 / −5,71 |
| USA | 34 / 34 | +10,00 | +10,59 | +5,59 / +5,59 |

Sui 15 mesi TR completi il saldo ORIG è 32 per 100, scende a 24,67 con R e a 26 con R scalato. Su EU è valutabile il riordino per 89 panieri su 90. Il vantaggio USA non si trasferisce a TR. Il saldo è un conteggio di eventi. Non misura CAGR, ampiezza delle perdite o costi di esecuzione.

## 6 · Implicazione matematica

Per il segno fra gli estremi la quantità di interesse è la probabilità di rialzo forte divisa per la somma delle probabilità di rialzo e ribasso forti. L03 informa sull’ampiezza. Il segno di una media residua e il segno del rendimento totale possono divergere, anche in presenza di una corretta previsione della componente residua.

La verifica successiva che raccomando è registrare in anticipo sui candidati ORIG e sui titolari F7 le due probabilità delle code a venti sedute, distinguendo la componente comune dal residuo. Confrontarle con R e con le frequenze storiche già disponibili, mantenendo separati richiamo dei rialzi, richiamo dei ribassi e calibrazione. L04S1 aveva già respinto le alternative direzionali A, B e C. Ripetere la stessa taratura sullo stesso periodo non risolve la mancanza di nuove date. Per promuovere un cambiamento servono composizioni dell’epoca e date nuove. Nessuna prova di un meccanismo causale economico deriva dal solo ordinamento temporale.

## 7 · Fonti e verifiche

- [Piano prima degli esiti](https://github.com/AM1975MA/Test/blob/97a75e32cf86541d8d7e3bdefcde104701568168/research/perseo_20261124/et/l04s2/PIANO.md) · [Blocco delle selezioni](https://github.com/AM1975MA/Test/commit/ebe06c8924d302a60489c039bb3554ef8c15832f) · [Risultati primari](https://github.com/AM1975MA/Test/commit/9d40678fa807a9c2221085b063601b07c2b4e621) · [L04S1 e rassegna precedente](https://github.com/AM1975MA/Test/blob/5064dd503227bdef6260739ad1ca41536729dbfd/research/perseo_20261124/et/l04s1/README.md).
- Controllo indipendente dei calendari e delle graduatorie originarie, delle 55.088 righe congelate e delle 222.768 selezioni mensili. Secondo calcolo dai prezzi Q con rettifiche locali, 6.552 gruppi sull’intero periodo, 24 bande e 546 riordini. Tutti concordano. Previsioni walk-forward e maschere precedono gli esiti. La valutazione resta retrospettiva.
- SciSpace, integrazione mirata di quattro lavori tramite abstract e schede. [Blitz, Huij e Martens](https://scispace.com/papers/residual-momentum-xwijn32uv4ib) motivano la separazione fra fattori comuni e componente specifica. [Zaremba, Umutlu e Maydybura](https://scispace.com/papers/less-pain-more-gain-volatility-adjusted-residual-momentum-in-2v9rzfwj2h) motivano il controllo per volatilità. Il momentum residuo storico di questi lavori è diverso dalla previsione R di Perseo.
- [Traub e coautori](https://scispace.com/papers/overcoming-common-flaws-in-the-evaluation-of-selective-233l1ylsx0) motivano il confronto fra errore e copertura. [Liang, Peng e Sun](https://scispace.com/papers/selective-classification-under-distribution-shifts-4m8cxxj05m) motivano la verifica su distribuzioni diverse. Nessuno di questi lavori valida la soglia o la graduatoria di Perseo.

