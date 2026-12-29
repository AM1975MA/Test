# F07 · Quando conviene lasciare spazio al mercato?

29 dicembre 2026 · Chat ETF «Credo che sia necessario trovare una strategia autoadattiva che segua il mercato. Valuta questa ipotesi». [Diagnosi F06D](../f06d/README.md) · [Piano iniziale](PIANO.md) · [Convenzioni](DETTAGLI.md) · [Confronto diretto](PIANO_B.md) · [Sensibilità](PIANO_C.md) · [Replica](REPLICA.md) · [Controllo](verifica/README.md)

**Decisione di ricerca.** Mantenere H con esecuzione EJ come controllo. Conservare L come candidata da osservare in parallelo su TR. L accompagna meglio il rialzo del 2021 e riduce la profondità delle perdite. La pausa più lunga si accorcia di soli dieci giorni. Il vantaggio finale dipende dal periodo di osservazione e dalla finestra scelta. Il test iniziale M fallisce. Le estensioni L e S sono esplorative. Nessuna variazione al sistema operativo, a BP o ai risultati storici W11.

## 1. La lunga pausa è reale

Con 10.000 € iniziali EJ arriva al 1° dicembre 2023 con 11.739 €, L con 14.528 € e l'ETF passivo I con 14.509 €. Nel solo mese di dicembre EJ passa a 16.984 € (+44,67%). Questo incremento di 5.245 € rappresenta l'83,67% dell'utile 2023. L nello stesso mese passa a 21.072 € (+45,04%). La concentrazione in un mese rende poco informativo il solo dato annuale.

Il problema iniziale si vede nel 2021. EJ è investita in 251 sedute su 255 e guadagna il 4,96%, contro il 35,51% di I. Anche azzerando i costi sale solo al 9,82%. Nel 2021 nessuna delle 30 metà TR batte I. Nel 2020–22 le spese e lo slittamento sugli stop valgono circa 1.736 € a movimenti invariati. Eliminare gli stop e gli avvisi collegati nella simulazione porterebbe il triennio a −9,24%. [Saldi mensili](risultati/saldi_mensili_TR.csv) · [Controprove](../f06d/risultati/varianti_TR.csv)

## 2. Cosa si adatta

Il piano H seleziona gli strumenti come in F06 e usa le regole di esecuzione EJ. Ogni mese F07 decide quale parte dell'obiettivo assegnare a H, all'ETF ampio della stessa area o alla cassa. Gli ordini passano da un unico conto, con copertura degli acquisti prima degli incassi delle vendite. La frazione del piano non coincide necessariamente con quella effettivamente investita.

- **M, ipotesi iniziale.** Se il conto EJ batte I sulla maggioranza delle finestre disponibili di 3, 6 e 12 mesi, conserva EJ. Altrimenti libera metà del capitale. La assegna al riferimento se anche il voto sul mercato è positivo, alla cassa negli altri casi. Il voto relativo è corretto in 40 mesi su 79 su TR. I successivi risultati si misurano tra le aperture di esecuzione.
- **N, selezione mensile.** Fra sei alternative sceglie in base alla crescita e al calo dei precedenti 12–24 mesi, su conti interni separati. Esegue il piano scelto sul conto esterno. In TR, dopo i 12 mesi iniziali, seleziona 42 volte EJ, 26 la metà fissa e due M. Il 2023 viene trascorso interamente nella metà fissa. Il saldo esterno cresce del 39,74%, contro il 58,49% di EJ.
- **L, confronto fra gli ETF in ingresso e il mercato.** Misura il rendimento delle precedenti 63 sedute fino all'apertura della vigilia. Se il riferimento sale e il paniere selezionato per il nuovo mese, ponderato per i pesi investiti, gli resta dietro o lo eguaglia, L assegna metà al riferimento e metà a EJ. Altrimenti mantiene EJ, anche quando mancano dati. Nella quota EJ continuano ad applicarsi i piani e le difese giornaliere. In TR la condizione si verifica in 29 mesi su 82, con 31 cambi di allocazione.
- **S, doppia condizione.** Parte da L e richiede anche il voto debole su EJ. Riduce a 17 i mesi con l'indice e a 16 i cambi. Recupera circa 5 punti di crescita annua rispetto a L dal 2024, ma lascia sul campo parte del vantaggio iniziale. Sul periodo intero rende 0,03 punti annui meno di EJ.

Le altre prove isolano la sostituzione completa (R) o parziale (P) basata sul voto, la sola direzione del mercato (T), la sostituzione completa con il confronto diretto (D), la soglia per i costi (A), il mercato a 63 giorni con mezza cassa quando non sale (V), la sua combinazione con L (C) e finestre di 42 o 84 sedute (B e Q). F è il 50/50 fisso. I simula l'acquisto del riferimento con i vincoli del conto. Nel 2020–22 I rende il 25,43% cumulato su TR. L'indice ideale, investito al 100%, rende il 30,70%. [Voti](risultati/voti.csv) · [Segnali e risultati successivi](risultati/segnali_TR.csv)

## 3. Confronto TR con 10.000 € iniziali

Scenario centrale con una seduta di ritardo. Tutti i rendimenti in tabella sono annui composti, salvo il 2023 che è una singola annualità. Ultimo periodo di 34 mesi con continuità del conto, gennaio 2024–ottobre 2026. Calo massimo sulle aperture dell'intero periodo. Il saldo finale è arrotondato all'euro.

| Regola | 2020–22 | 2023 | Dal 2024 | 82 mesi | Calo max | Saldo |
|---|---:|---:|---:|---:|---:|---:|
| EJ | 2,33% | 58,49% | 63,66% | 32,55% | −25,13% | 68.600 € |
| I passivo | 7,84% | 19,54% | 17,45% | 13,43% | −30,84% | 23.655 € |
| F metà fissa | 5,33% | 39,89% | 38,97% | 23,17% | −25,89% | 41.543 € |
| M voto | 0,40% | 50,61% | 56,13% | 27,94% | −27,78% | 53.860 € |
| N selezione | 2,69% | 39,74% | 58,96% | 28,76% | −25,18% | 56.269 € |
| **L metà adattiva** | **8,75%** | **63,84%** | **53,25%** | **33,12%** | **−23,08%** | **70.649 €** |
| D sostituzione completa | 14,69% | 65,72% | 42,81% | 32,56% | −21,92% | 68.632 € |
| A soglia di costo | 8,75% | 63,84% | 53,50% | 33,21% | −23,26% | 70.970 € |
| S doppia condizione | 5,10% | 60,63% | 58,25% | 32,52% | −24,94% | 68.482 € |

L passa da 10.000 a 12.862 € a fine 2022, EJ a 10.716 €. Il calo massimo del triennio migliora da −21,60% a −19,54%. Sul periodo intero il rapporto CAGR/calo assoluto passa da 1,30 a 1,44. L richiede 1.001 movimenti contro 948 di EJ, con 261 € in più di costi fissi e proporzionali. A differenza della simulazione continua, facendo ripartire i conti da 10.000 € a gennaio 2024 il CAGR è 62,98% per EJ e 54,15% per L. I riferimenti W11 con proprie regole e date restano separati.

La pausa di EJ dal 21 aprile 2022 al 14 dicembre 2023 dura 602 giorni. L recupera il 4 dicembre dopo 592 giorni. Il calo interno alla pausa migliora da −21,12% a −17,69%. D recupera il 29 agosto dopo 495 giorni, ma dal 2024 rinuncia a 20,86 punti annui rispetto a EJ. [Periodi](risultati/cataloghi_TR.csv) · [Anni](risultati/anni.csv) · [Pause](risultati/pause.csv)

## 4. Perché i risultati cambiano

Nei 15 mesi in cui L ha inserito l'indice nel 2020–22, I ha battuto EJ 13 volte nel mese successivo all'esecuzione. Nel 2023 succede 4 volte su 5. Dal 2024 solo 3 volte su 9. Nella finestra dal 3 settembre al 2 ottobre 2024 EJ fa +24,43%, I +0,90% e L +12,76%. Il costo di perdere pochi grandi rialzi pesa più del numero di successi. Nell'insieme dei 29 mesi di intervento la differenza di crescita logaritmica fra L ed EJ è quasi nulla (−0,04 punti). Altri +2,98 punti maturano fuori da queste finestre, quando contano anche le posizioni ereditate, gli ordini rinviati e l'arrotondamento delle quantità. Quei punti non misurano la qualità del segnale da solo.

**Il risultato dipende dalla data di chiusura.** Alla valorizzazione di fine settembre 2026 L è a 78.874 € ed EJ a 81.508 €. In ottobre L perde il 10,43%, EJ il 15,84%. La minore perdita porta L davanti di 2.049 €. A fine 2025 L era già avanti di 0,63 punti di CAGR. Azzerando solo ottobre 2026 per entrambi, a durata invariata, il vantaggio complessivo di 0,57 punti diventa −0,65. Azzerando il 2021 diventa −1,97. Sono verifiche aritmetiche sul percorso osservato. Non rappresentano nuove operazioni. [Errori](risultati/errori.csv) · [Dipendenza](risultati/dipendenza_TR.csv)

## 5. Robustezza e decisione

| Scenario TR | CAGR EJ | CAGR L | Calo EJ | Calo L | Metà con CAGR migliore per L |
|---|---:|---:|---:|---:|---:|
| Centrale, 1 seduta | 32,55% | 33,12% | −25,13% | −23,08% | 26/30 |
| Centrale, 2 sedute | 29,04% | 29,58% | −26,42% | −26,16% | 29/30 |
| Costi alti, 1 seduta | 22,90% | 23,15% | −26,82% | −24,82% | 25/30 |
| Costi alti, 2 sedute | 18,65% | 18,70% | −27,30% | −26,41% | 26/30 |

Nel caso centrale L prevale contemporaneamente per CAGR e calo in 26 metà TR e migliora la crescita iniziale in 29. Il vantaggio mediano sul CAGR è 2,11 punti. Rispetto alla metà fissa il CAGR sul catalogo è superiore di 9,95 punti. A ottiene il CAGR centrale più alto ma negli stress scende sotto EJ, come D. L conserva solo 0,045 punti di vantaggio nello stress più severo. Con finestre di 42, 63 e 84 sedute i CAGR iniziali sono 4,68%, 8,75%, 6,34%. I CAGR complessivi diventano 32,35%, 33,12%, 30,29%. Tutte le finestre migliorano il primo triennio e il calo assoluto nel caso centrale. Solo la centrale migliora anche il rendimento totale.

| Area, scenario centrale | CAGR EJ | CAGR L | Calo EJ | Calo L | Vittorie L sul CAGR |
|---|---:|---:|---:|---:|---:|
| TR | 32,55% | 33,12% | −25,13% | −23,08% | 26/30 |
| USA | 45,25% | 38,80% | −27,88% | −27,88% | 8/30 |
| EU | 14,61% | 14,56% | −23,14% | −21,47% | 22/30 |

La banda simultanea al 95% della crescita logaritmica annua di L meno EJ sul catalogo TR è da −8,50 a +9,36 punti, con stima +0,43. È compatibile con un vantaggio e con una perdita. I 90 sottoinsiemi sono sovrapposti, l'ETF di mercato è comune per area e i dati erano già stati esaminati. Il riscontro indipendente del calcolo copre 6.144 conti, con 10.458.560 saldi e 5.246.759 movimenti simulati. I piani a monte di F06 sono assunti come dati.

**Riesame.** Congelare L, EJ e S per il confronto su mesi ancora da osservare. Registrare anche i cambi mancati e i prezzi denaro/lettera. Riesaminare il rendimento nei mesi di intervento, la durata della pausa e il costo dei migliori rialzi persi. Prima di considerare un cambiamento servono nuovi dati, inclusa la disponibilità degli strumenti su TR alla data. Le simulazioni non includono imposte e non stimano un rendimento futuro garantito. [Confronti](risultati/confronti_c1.csv) · [Bande](risultati/bande_completo_c1.csv) · [USA](risultati/cataloghi_USA.csv) · [EU](risultati/cataloghi_EU.csv)
