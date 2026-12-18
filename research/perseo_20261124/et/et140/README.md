# ET140 · Bilanciare i segnali e selezionare le previsioni più sicure

18 dicembre 2026 · [Protocollo](../../../../docs/perseo/esperimenti/2026-12-18_ET140ABC_v1.md) · [Misure e anni](summary.csv) · [Bande](bands.csv)

**Conservare P come confronto individuale. Nessuna promozione.** Il bilanciamento recupera parte dei ribassi persi dalla regressione ordinaria. P originale resta migliore. La dispersione dei segnali è una pista per l’Europa. L’astensione non supera P sugli stessi cinque in alcun mercato.

Primi piani mensili gennaio 2024–ottobre 2026, storico dal 2022 per la stima progressiva. USA in USD, EU e Trade Republic (TR) in EUR. Stessi dieci ETF R di ET139 con dieci esiti validi. Rialzi e ribassi ad almeno 5 punti percentuali dalla mediana mensile P01 fra aperture. Il segno è relativo. Neutri esclusi dalla misurazione del segno. Nessuna variazione di layer, ordini o portafogli.

La balanced accuracy (BA) è la media delle percentuali di rialzi e di ribassi riconosciuti, 50% per una previsione costante su entrambe le classi presenti. A e C usano eventi ETF-mese aggregati. B usa maggioranze mensili senza pareggi. AUC aggregata e Brier nelle tabelle CSV. I punteggi bilanciati non sono probabilità calibrate. Questi risultati non misurano il rendimento.

## A · Classi con uguale peso

P è il segnale di ET131. U e A applicano la stessa regressione logistica al logit di P, rispettivamente con pesi uniformi e peso totale identico per classe. La differenza A−U isola il bilanciamento.

| Mercato | P | U | A | Ribassi U | Ribassi A | Ribassi P |
|---|---:|---:|---:|---:|---:|---:|
| USA | 53,21% | 43,29% | 38,96% | 6/71 | 25/71 | 26/71 |
| EU | 55,91% | 48,15% | 46,80% | 0/55 | 25/55 | 34/55 |
| TR | 55,23% | 48,03% | 51,16% | 5/105 | 42/105 | 65/105 |

In TR passando da U ad A i rialzi riconosciuti scendono da 126 a 86 su 138. Riportare le odds bilanciate alla prevalenza storica ripristina le BA di U. In USA la regressione inverte l’ordine di P in 17 mesi su 33 con entrambi i sistemi di peso. L’instabilità della pendenza merita cautela. [Controllo](slope.csv)

## B · Prevedere se prevalgono i rialzi

Base M, media fra i dieci di log(P/(1−P)) ponderata per la probabilità di estremo q. Ogni riga aggiunge solo le variabili indicate a M. B le include tutte. Non si sceglie una variante a posteriori.

| Modello | USA, 26 mesi | EU, 29 mesi | TR, 31 mesi |
|---|---:|---:|---:|
| M | 37,50% | 53,19% | 38,64% |
| X · media e quota positiva dei segnali ET119 fuori dai dieci | 38,19% | 50,98% | 31,14% |
| D · deviazione standard dei logit P e media di abs(P−O) | 45,83% | 75,00% | 52,73% |
| T · ultimo saldo e media esponenziale, emivita tre piani maturi | 43,06% | 50,25% | 40,68% |
| K · quadrato di M e variazione mensile | 61,81% | 53,43% | 41,14% |
| B · tutte le aggiunte | 55,56% | 48,04% | 43,18% |

B riconosce 4/8, 8/12 e 4/11 maggioranze negative. Traslare il logit dei singoli P per applicare il segnale comune B senza modificare l’ordine dà J. La BA individuale scende al 52,96%, 47,56% e 44,62%.

### Quale informazione aggiungono le funzioni?

**Europa.** D classifica correttamente 17/17 maggioranze positive e 6/12 negative. AUC 0,760 e Brier 0,219 contro 0,554 e 0,245 per M. Nel 2026 D riconosce solo 1/5 maggioranze negative. Il guadagno D−M di 21,81 punti ha una banda a tre mesi da −26,87 a +70,49 punti. La dispersione distingue gruppi con la stessa media ma diversa concordanza dei dieci.

**USA.** K migliora di 24,31 punti contro M. Le bande a 6 e 12 mesi sono positive, quella a 3 mesi va da −7,09 a +55,70 punti. Il quadrato consente una relazione non lineare con il livello. La variazione aggiunge il confronto col piano precedente.

**[Scomposizione esplorativa](extra.csv)** definita [dopo la prima lettura](diagnosi.md). EU, dispersione da sola 67,89%, disaccordo da solo 46,08%. USA, variazione da sola 74,31% con 7/8 maggioranze negative, quadrato da solo 34,03%. Nel 2026 la variazione USA prevede otto mesi negativi su otto, con quattro corretti. In TR la media q esterna raggiunge 54,32% ma AUC 0,45 e Brier 0,270. Nessun indicatore dimostra informazione aggiuntiva stabile. Il logit e il quadrato modificano la forma del modello. Dispersione, altri ETF e ritardi includono osservazioni assenti dalla sola media contemporanea.

## C · Astenersi sui segnali meno decisi

Si trattengono i cinque J con minore entropia binaria, equivalente alla maggiore distanza da 0,5. L’entropia riordina la confidenza, non introduce nuove osservazioni. Cinque è una quota sperimentale, non una scelta di portafoglio.

| Mercato | J tutti | C sui cinque | J scartati | P stessi cinque | Cinque casuali, media | Percorsi casuali almeno pari a C |
|---|---:|---:|---:|---:|---:|---:|
| USA | 52,96% | 56,56% | 49,74% | 57,17% | 52,92% | 145/1.000 |
| EU | 47,56% | 52,31% | 42,29% | 56,15% | 47,37% | 115/1.000 |
| TR | 44,62% | 43,60% | 45,49% | 55,48% | 44,56% | 646/1.000 |

Rialzi e ribassi mantenuti rispettivamente 51/96 e 32/71 USA, 26/54 e 30/55 EU, 58/138 e 59/105 TR. In TR 46 ribassi restano esclusi e solo 25 dei 59 mantenuti sono riconosciuti. [Percorsi](random.csv)

## Replica e decisione

Nessuno dei 36 contrasti supera i criteri su tutte le durate. Bande simultanee al 95% su BA con blocchi di 3, 6 e 12 mesi e 12.000 bootstrap sincronizzati. Due repliche a 6 mesi escluse per classe assente. Le analisi aggiuntive non appartengono alla famiglia principale. Campione già esplorato.

Da research/perseo_20261124/et eseguire `bash et140/replica.sh`. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Verificati 1.740 punteggi per metodo, maturazione strettamente anteriore, registri congelati, BA e AUC principali e regressioni A e B con secondo solutore. Replica interna con 11 CSV identici.

[Protocollo](https://github.com/AM1975MA/Test/commit/21ecdfd77aaf05c58fd95c24d965c169e4538e0f) · [Previsioni](https://github.com/AM1975MA/Test/commit/6a6318ea0c61efc00ebcc216e95dbad9be4fa21b) · [Misure e piano aggiuntivo](https://github.com/AM1975MA/Test/commit/ff9f6417ee861bcb5f4c08d268035093b62c7880) · [Variabili](features.csv) · [Mesi](monthly.csv)

Proposta di riesame su date nuove, tenere P immutato e verificare separatamente dispersione e variazione contro M e previsione costante, con attenzione al richiamo dei mesi negativi. Nessun cambiamento a UNICA, E14 o V01.