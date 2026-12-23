# Prevedere il segno degli ETF a 20 sedute

**Sul catalogo Trade Republic la combinazione tra sequenza dei rendimenti e residuo sale dal 55,49% al 58,51% di accuratezza bilanciata sui movimenti di almeno il 3%.** È una pista esplorativa. Nel gruppo che Perseo individua in anticipo come più esposto a movimenti ampi, nessuno dei dieci modelli nuovi supera il settore. Conservare i riferimenti attuali. Nessuna modifica a ORIG, F7 o UNICA.

## Come leggere il risultato

A ogni rinnovo il modello prende posizione sul segno prima dell’apertura. Solo dopo venti sedute sappiamo quali ETF hanno effettivamente guadagnato o perso almeno il 3%. La distinzione conta perché il vantaggio si riduce quando includiamo i movimenti piccoli. La misura principale dà lo stesso peso alla capacità di riconoscere rialzi e ribassi. Il 50% corrisponde a dire sempre rialzo.

| Catalogo TR | Esiti | Residuo R | Sequenza O | Combinazione OR | OR meno R |
|:--|--:|--:|--:|--:|--:|
| Almeno 3% in valore assoluto | 12.957 | 55,49% | 57,01% | **58,51%** | +3,02 pp |
| Tra 0 e 3%, estremi esclusi | 24.468 | 52,06% | 50,23% | **50,26%** | −1,80 pp |
| Tutti i movimenti diversi da zero | 37.425 | 51,93% | 52,80% | **52,83%** | +0,90 pp |

Fra gli estremi, OR riconosce il **55,05% dei rialzi** contro il 48,91% di R. Sui ribassi arriva al **61,97%** contro il 62,07%. In termini di singole previsioni corregge 1.754 errori e ne introduce 1.251. Sui movimenti piccoli il saldo diventa negativo di 757. Su tutti i rendimenti non nulli l’accuratezza grezza scende dal 56,20% al 55,52%, mentre quella bilanciata sale. Dipende dal peso che si assegna ai due versi.

## Il segnale che merita una verifica

**O** usa cinque misure. Le prime due indicano se i rendimenti più alti si concentrano all’inizio o alla fine di una finestra di 20 e 252 sedute. Altre due misurano il movimento delle ultime 5 e 20 sedute in rapporto alla volatilità. La quinta confronta la velocità delle ultime 5 sedute con quella delle ultime 20. Una regressione logistica regolarizzata impara il peso di ciascuna misura usando solo risultati già maturati.

**R** è il segno del residuo originale di ET172. **S** è il segnale settoriale di L04S3. **OR** assegna O alla metà degli ETF con il segnale O più distante dalla neutralità e R agli altri. La soglia si ricalcola ogni mese nell’insieme esaminato, prima di sapere quali saranno gli estremi. Per una rosa ristretta come F7, la metà si calcola nella rosa. La forza del segnale è una graduatoria, senza garanzia probabilistica.

| Dove si applica O sul catalogo TR | Estremi valutati | O | R sugli stessi casi | Differenza |
|:--|--:|--:|--:|--:|
| Intero catalogo | 12.957 | 57,01% | 55,49% | +1,52 pp |
| Metà con segnale più forte | 6.342 | 59,79% | 54,29% | +5,50 pp |
| Quarto con segnale più forte | 3.262 | 61,38% | 54,07% | +7,31 pp |

Quando O e R concordano arrivano al 61,92% su 6.702 estremi. Sui casi concordi i due metodi danno per definizione la stessa risposta. Né il consenso né il quarto più forte rappresentano il risultato sull’intero catalogo. Il quarto più forte è una diagnosi successiva, senza una verifica statistica dedicata.

## Quanto regge il vantaggio sul catalogo?

| Periodo TR | R | OR | Differenza |
|:--|--:|--:|--:|
| 2024 | 59,96% | 61,46% | +1,51 pp |
| 2025 | 53,05% | 60,87% | +7,82 pp |
| Gennaio–ottobre 2026 | 52,69% | 53,09% | +0,40 pp |

**Senza il 2025 il vantaggio scende a 0,76 punti.** L’intervallo simultaneo al 95% della differenza OR meno R va da −3,23 a +8,91 punti con blocchi di tre mesi e da −2,40 a +8,04 con blocchi di sei. Le stime sono compatibili anche con un peggioramento. Le differenze sono calcolate prima dell’arrotondamento.

| Area e catalogo | Estremi | R | OR | Panieri migliori di R | Δ mediano |
|:--|--:|--:|--:|--:|--:|
| TR | 12.957 | 55,49% | 58,51% | 90/90 | +2,98 pp |
| USA | 1.177 | 56,46% | 57,08% | 51/90 | +0,16 pp |
| EU | 1.584 | 53,23% | 53,26% | 21/90 | −0,93 pp |

I 90 panieri TR condividono date e strumenti. Il risultato è stabile cambiando composizione, ma solo **42 su 90** raggiungono il margine di tre punti su R. La mediana di OR è 58,84%. La differenza mediana è calcolata sui confronti appaiati. I controlli esteri mostrano guadagni inferiori sul catalogo e un esito mediano negativo in EU.

## La prova principale sul decile A2

A2 seleziona in anticipo il 10% degli ETF idonei con rango ORIG per cui L03 prevede il movimento più ampio. Dei 4.661 casi TR selezionati, 3.961 hanno un esito osservabile e 2.659 raggiungono la soglia, di cui 1.559 rialzi e 1.100 ribassi. La tabella riporta i richiami ponderati e la loro media. Per considerare il progresso netto serviva almeno il 62,89%, oltre a stabilità temporale, salvaguardia dei due versi e bande positive.

| Metodo | BA | Rialzi | Ribassi |
|:--|--:|--:|--:|
| S · settore di riferimento | **59,89%** | 72,09% | 47,69% |
| R · residuo | 50,78% | 22,30% | 79,26% |
| Conf · conferma precedente L04S4 | 60,40% | 70,76% | 50,04% |
| V · volatilità e asimmetria | 51,25% | 44,33% | 58,17% |
| H · massimi e persistenza | 51,40% | 44,44% | 58,36% |
| O · sequenza dei rendimenti | 56,02% | 55,27% | 56,77% |
| N · notte e seduta | 55,12% | 57,20% | 53,04% |
| P · ETF correlati e inversione | 57,86% | 57,24% | 58,49% |
| Logistica congiunta | 54,94% | 50,55% | 59,34% |
| Alberi con boosting | 55,58% | 51,39% | 59,77% |
| Mix · media delle cinque logistiche | 55,85% | 54,11% | 57,59% |
| S2Mix · due parti S e una Mix | **58,62%** | 69,96% | 47,29% |
| SMix · pesi uguali | 57,85% | 66,79% | 48,90% |

Il migliore dei dieci nuovi modelli, S2Mix, perde 1,27 punti contro S e lo batte in 1/90 panieri TR. Le bande della differenza vanno da −4,84 a +2,15 punti e da −4,89 a +2,26. Su 852 coppie stabili riduce i falsi cambi da 325 a 308. Su 584 inversioni, quelle con entrambi i versi corretti scendono da 146 a 128. Anche restringendo il test alla metà più convinta di ciascun modello nessuno supera S sugli stessi casi. Conf è un risultato precedente, ancora esplorativo.

**Ordinare bene e prevedere il verso sono due compiti diversi.** Nei 33 mesi con entrambi i versi SMix distingue meglio i rialzi dai ribassi nelle coppie dello stesso mese, con AUC 59,40% contro 56,63%. Mantenendo il numero di rialzi indicato da S e riassegnandoli secondo SMix, la BA si ferma al 57,88%. Si correggono 161 errori e ne compaiono 187. Con P si ottiene 57,12% e con SMix sulla metà debole di S il 58,09%. Scartare queste tre varianti.

## Dove si può usare la combinazione?

| Perimetro TR | Estremi | S | R | OR |
|:--|--:|--:|--:|--:|
| Decile A2 | 2.659 | 59,89% | 50,78% | 54,76% |
| Primo decile ORIG | 2.410 | 55,59% | 54,73% | 56,98% |
| Primi 10 ORIG | 205 | 49,52% | 53,74% | 57,41% |
| Titolari F7 | 46 | 61,87% | 48,48% | 56,69% |

Il risultato sul catalogo non autorizza un filtro sui titolari. Fra i soli F7 osserviamo 33 rialzi estremi e appena 13 ribassi. OR perde 5,18 punti rispetto al settore. Mantenere separati previsione del segno, scelta dei nomi e conto. Non sono stati simulati ordini, costi, CAGR o drawdown.

## Protocollo e decisione

I tre mercati sono stati addestrati separatamente a partire dai piani di aprile 2022. Le prime 34 aperture mensili di ciascun mercato da gennaio 2024 a ottobre 2026 formano la verifica. Si usano prezzi rettificati fino alla chiusura precedente e soltanto esiti già conclusi. Ogni esito va dall’apertura alla ventesima chiusura e richiede volumi positivi in tutte le sedute. Su TR mancano 9.994 esiti su 47.450 e altri 31 sono nulli. Nessun rimpiazzo. Il filtro di osservabilità può selezionare strumenti più liquidi. I cataloghi sono ricostruiti.

La BA assegna peso uniforme alle date, poi alle famiglie e alle linee entro famiglia e calcola separatamente il richiamo dei due versi. I 20.000 ricampionamenti per lunghezza mantengono insieme i mesi dei modelli. Correzione Bonferroni per dieci contrasti primari e per quattro in ciascuna estensione. Le estensioni B e C dipendono dagli esiti precedenti. Le correzioni interne non eliminano questa selezione. Il riesame indipendente ha riprodotto il primario TR e riaddestrato il segnale O con un secondo ottimizzatore, con gli stessi 47.450 segni e le stesse selezioni mensili della metà superiore.

**Decisione di ricerca.** Congelare OR come confronto sul catalogo TR. Su nuove date con composizioni dell’epoca, misurare il vantaggio su R e O e verificare separatamente il decile A2 contro S. Il punto critico è riconoscere in anticipo dove l’informazione di O è utile. Conservare F7 e UNICA senza modifiche.

[Letteratura e ipotesi](FONTI.md) · [Piano iniziale](PIANO.md) · [Blocco prima degli esiti](BLOCCO.md) · [Piano B](PIANO_B.md) · [Piano C](PIANO_C.md) · [Replica e dizionario](RIPRODUZIONE.md) · [Verifica principale](audit_sc.txt) · [Verifica supplementare](audit_c.txt)
