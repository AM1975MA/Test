# ET135 · Controprova della profondità dinamica

18 dicembre 2026 · [Protocollo](https://github.com/AM1975MA/Test/commit/5ed80fdaef3934b8ea0af49486c62c30e65c0681) · [Graduatorie congelate](https://github.com/AM1975MA/Test/commit/9b511d8c13916c857e958d169ee29667afcd1820)

**D non supera la verifica.** Il vantaggio minimo richiesto di 0,01 su R per NDCG@10 manca in tutti i panieri. In USA la differenza cambia segno omettendo le tre date più favorevoli. In EU e TR è già negativa. La variante dinamica non supera in modo robusto neppure X, che applica il prodotto dei ranghi all’intero paniere.

| Paniere | Mesi con rialzi | Δ NDCG@10 D − R | Banda simultanea 95%, blocchi 6 | Δ senza le tre date più favorevoli | Δ D − X |
|---|---:|---:|---:|---:|---:|
| USA | 32 | +0,00737 | [−0,01530, +0,03004] | −0,00321 | +0,02710 |
| EU | 30 | −0,00049 | [−0,00150, +0,00052] | −0,00054 | −0,00542 |
| TR | 28 | −0,01015 | [−0,08830, +0,06801] | −0,03840 | −0,00280 |

| Paniere | Mesi T2 | K mediana | Mesi con variazione nei primi due D contro R | Rialzi R → D | Ribassi R → D | Δ T2 | Δ T2 estesa |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 33 | 18 | 0 | 20 → 20 | 18 → 18 | 0 | 0 |
| EU | 34 | 27 | 0 | 13 → 13 | 11 → 11 | 0 | 0 |
| TR | 28 | 182,5 | 5 | 27 → 27 | 23 → 21 | +0,02763 | +0,02345 |

Il numero di osservazioni con i primi due di ORIG fuori dal filtro passa da 10 a 14 in USA, da 7 a 4 in EU e da 42 a 19 in TR. Più accesso non garantisce una posizione di testa. In TR, dei 42 esclusi da venti, sei compaiono fra i primi due di D. Nella misura estesa sono disponibili tutti i primi due delle 14 graduatorie in ogni mese completo dal 2024 (33, 34 e 33). I limiti per i valori mancanti coincidono con la stima estesa. In ET134 la condizione sui primi due riguardava un diverso insieme di metodi.

In TR la differenza di NDCG@10 fra D e ORIG e quella fra DI e ORIG hanno bande positive a tutte le lunghezze. Questi sono confronti con l’ordine originale, insufficienti per attribuire il risultato alla profondità dinamica. La lettura resta esplorativa sullo storico riutilizzato.

## Replica

Da `research/perseo_20261124/et` eseguire `OPENBLAS_NUM_THREADS=1 python -B et135/review.py` per ricostruire gli ordini senza esiti. La verifica parte dai file delle previsioni, calcola la profondità con somma a precisione migliorata e risolve i pari merito delle frazioni esatte in ordine ET90. Corrispondono 174 profondità e 522.270 posizioni di nove graduatorie.

Con `--score` si controllano anche le date e gli esiti, usando il lettore indipendente di ET132. Per ogni mese si ricavano i pesi di ciascuna riga e si applicano i limiti sugli esiti mancanti al peso netto del confronto. Le bande usano le molteplicità mensili di ciascun campione circolare e il massimo standardizzato dei contrasti variabili.

La replica conferma 420 righe di sintesi, 84 conteggi di variazioni, 33 riepiloghi di accesso e 57 intervalli per i valori mancanti. Sono riprodotti 342 risultati del bootstrap su 114 contrasti e tre lunghezze. Per ciascuna lunghezza 13 contrasti sono costanti e restano fuori dal calcolo del massimo. Fra i contrasti variabili, due bande escludono lo zero a tre mesi, due a sei mesi e nove a dodici mesi. Nessuna di queste riguarda D contro R o D contro X.
