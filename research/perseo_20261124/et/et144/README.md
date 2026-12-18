# ET144 A–E · Dove si perde capacità predittiva nella graduatoria di R

18 dicembre 2026 · [Protocollo registrato](https://github.com/AM1975MA/Test/blob/f7bff497baf8b54e77a1154e6f35dd9146d2bbaa/docs/perseo/esperimenti/2026-12-18_ET144ABCDE_v1.md) · [Previsioni congelate per data](https://github.com/AM1975MA/Test/blob/23ea6fa2e51e59eca79b3a8972ec0d5bf9b8a029/research/perseo_20261124/et/et144/lock.csv)

R concentra gli estremi. Già nei primi 50 il modello A distingue meno bene quali ETF avranno un movimento forte. La direzione rimane debole anche sul paniere intero. Nessun punto di taglio dimostrato e nessuna modifica a R, UNICA o agli altri layer.

## Campione e definizioni

Tutte le 58.030 righe idonee dal 2022, una linea rappresentativa per famiglia P01 e data. Stima separata per mercato, a finestra crescente con esiti chiusi prima del piano. Da gennaio 2024 a ottobre 2026 inclusi, 37.519 previsioni, 35.957 esiti validi, 4.455 estremi. USA 2.343 su 2.414, EU 3.545 su 3.548, TR 30.069 su 31.557. Ottobre 2026 senza esiti validi USA e TR. I mancanti restano fuori dalle misure senza rimpiazzo. Le righe di uno stesso mese condividono il contesto. I 33, 34 e 33 mesi valutabili contano ciascuno allo stesso modo nel rispettivo mercato.

A e B usano le classi ET119, almeno 5 punti percentuali sopra o sotto la mediana dei rappresentanti validi. D usa il rendimento semplice tra aperture, in USD per USA e in EUR per EU e TR. Un rialzo relativo può corrispondere a una perdita assoluta. Per ogni AUC servono entrambe le classi nello stesso mese e nello stesso gruppo. 0,5 equivale a ordine casuale. Il Brier misura l'errore quadratico delle probabilità, più basso è meglio.

## A e B · Evento e direzione

| Mercato | AUC estremo A / q congelata | Brier A / q | AUC segno B / P / sign | Brier B / P | AUC rialzo A×B / p |
|---|---|---|---|---|---|
| USA | 0,835 / 0,836 | 0,1228 / 0,1291 | 0,527 / 0,553 / 0,629 | 0,2459 / 0,2424 | 0,765 / 0,782 |
| EU | 0,814 / 0,815 | 0,0695 / 0,0719 | 0,462 / 0,514 / 0,503 | 0,2643 / 0,2563 | 0,798 / 0,793 |
| TR | 0,851 / 0,851 | 0,0865 / 0,0926 | 0,545 / 0,589 / 0,572 | 0,2542 / 0,2396 | 0,812 / 0,814 |

A migliora robustamente il Brier contro storia e q in tutti i panieri, con ordine quasi invariato. B sui soli estremi ha 31, 25 e 33 mesi con entrambe le code. Il Brier peggiora rispetto a P in modo robusto su TR. Solo su TR il Brier del prodotto per i rialzi migliora robustamente rispetto a p (0,0651 contro 0,0671). Un'AUC elevata sui rialzi contro tutti può derivare dalla separazione dei neutri. Per il ribasso A×(1−B), AUC 0,824 / 0,795 / 0,843 contro 0,841 / 0,790 / 0,843 di down, sempre in ordine USA, EU, TR.

## C e D · Crescita

| Mercato | Spearman C / R | Errore percentile C su 100 | MAE guadagno / storia (pp) | MAE perdita / storia (pp) | MAE rendimento D / storia (pp) | Spearman D |
|---|---|---|---|---|---|---|
| USA | −0,049 / −0,001 | 25,34 | 2,84 / 3,25 | 2,13 / 2,48 | 3,70 / 3,60 | 0,005 |
| EU | 0,007 / −0,019 | 24,99 | 2,02 / 2,04 | 1,88 / 1,94 | 2,65 / 2,60 | −0,042 |
| TR | 0,062 / −0,021 | 24,98 | 2,07 / 2,34 | 1,65 / 1,98 | 2,97 / 2,91 | 0,020 |

Prevedere sempre il 50° percentile costa circa 25 punti. C non mostra vantaggi robusti. D stima meglio l'ampiezza dei guadagni sui casi effettivamente positivi in USA e TR. Il vantaggio sulle perdite non supera tutti i controlli simultanei. Combinando probabilità e ampiezze il MAE complessivo peggiora numericamente ovunque. Le probabilità positiva e negativa sono normalizzate se la somma supera uno.

## E · Restringendo il confronto ai primi di R

| Mercato | AUC A tutti → 50 → 20 → 10 → 5 | Estremi tutti → 10 | Rialzi / ribassi nei 10 | AUC B nei 10 (mesi) |
|---|---|---|---|---|
| USA | 0,835 → 0,756 → 0,631 → 0,595 → 0,667 | 18,7% → 50,6% | 29,1% / 21,5% | 0,585 (23) |
| EU | 0,814 → 0,682 → 0,612 → 0,620 → 0,578 | 8,3% → 32,1% | 15,9% / 16,2% | 0,331 (14) |
| TR | 0,851 → 0,619 → 0,626 → 0,582 → 0,576 | 12,1% → 76,3% | 44,5% / 31,8% | 0,364 (16) |

Su date appaiate, AUC A nei dieci meno universo −0,238 / −0,197 / −0,254 (31 / 31 / 25 mesi). Il calo rispetto al paniere è robusto a 50, 20 e 10 ovunque e a 5 in USA ed EU. Tra soglie adiacenti non è stata provata una rottura. La composizione cambia restringendo il campione. B nei dieci rimane sotto i 24 mesi richiesti ovunque. Nei primi due B è misurabile solo 4 / 3 / 4 volte, sul primo mai.

| Percentile futuro medio per posizione R | 1 | 2 | 3–5 | 6–10 | 11–20 | 21–50 | oltre 50 |
|---|---|---|---|---|---|---|---|
| USA | 48,4 | 55,1 | 49,9 | 53,1 | 51,7 | 47,9 | 51,2 |
| EU | 51,1 | 49,2 | 50,4 | 59,5 | 49,9 | 48,4 | 50,0 |
| TR | 55,9 | 57,8 | 57,0 | 52,3 | 48,4 | 52,7 | 49,9 |

Nessuna fascia si discosta robustamente da 50. Nei dieci il percentile futuro medio di R è 51,9 / 54,9 / 54,7, contro 48,5 / 49,6 / 54,4 di A×B, 50,2 / 51,5 / 53,2 di C e 49,0 / 47,9 / 51,7 di D. Limitando ai piani con 50 esiti completi di R (33 / 33 / 25 mesi), R scende su TR a 50,6 e il saldo rialzi meno ribassi passa da +12,7 a +5,2 punti. La sensibilità al campione sconsiglia di fissare K su questo storico.

## Controlli e replica

Bande simultanee al 95% per mercato e famiglia, massimo degli scarti assoluti standardizzati con deviazione bootstrap per metrica, blocchi circolari sincronizzati di 3, 6 e 12 mesi, 12.000 repliche per durata, nessuna replica omessa. Robustezza richiesta a tutte e tre le durate. Le serie con meno di 24 mesi non hanno banda. Storico già esplorato, bande condizionate alle previsioni, nessuna correzione per l'intero programma di ricerca. Disponibilità storica dei titoli e rendimenti totali da verificare. Nessuna simulazione del conto.

Dal percorso research/perseo_20261124/et del ramo di ricerca usare bash et144/replica.sh con PERSEO_Q impostata al percorso assoluto dell'archivio privato originale. Dipendenze ET119–143 del ramo e archivio Q verificato in panel.py. Python 3.12, numpy 2.3.5, pandas 2.2.3, scipy 1.17, scikit-learn 1.8. Replica integrale verificata con SHA-256 e controllo separato di 714 sottoinsiemi con scikit-learn e SciPy.

[Misure globali](global.csv) · [Mensili](monthly.csv) · [Fasce e cumulati](positions.csv) · [Mesi completi R](complete.csv) · [Bande](bands.csv). N conta le previsioni, n gli esiti validi, ext gli estremi nelle tabelle di posizione. global.csv riporta medie mensili anche per i conteggi. Nelle tabelle monthly_* ogni riga è un gruppo mensile, rho riguarda l'ordine in esame, A e B misurano i rispettivi modelli al suo interno. Valori mancanti indicano misure non definite. Il pacchetto in Library include pred.csv.gz, collegabile tramite row a ET119.