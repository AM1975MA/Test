# Perseo · ET132, ET133 e ET133B · La graduatoria di L07

18 dicembre 2026 · [Rapporto](Perseo_ET132_133.html) · [Tabella dei risultati](Perseo_ET132_133_classifiche.csv) · [Controllo ET132](revisione.md) · [Controllo ET133](b/revisione.md)

**Quale ordinamento colloca più in alto gli ETF che il mese successivo superano nettamente gli altri?** Il controllo R ottiene il punteggio medio più alto nei tre panieri. Il candidato prefissato M fallisce. Si mantiene L07 invariato e si conserva R come ipotesi da verificare su date nuove. I risultati riguardano il solo ordinamento. Restano congelati L01–06 e L08–15, inclusi idoneità, rappresentanti, rischio, direzione, rosa, titolari e conto. Nessuna modifica a UNICA, E14 o V01.

## Campione e criterio

Primo piano mensile da gennaio 2022 a ottobre 2026. Si usano 174 piani, 170 completi e 58.030 osservazioni di rappresentanti idonei. Per ogni famiglia vale il rappresentante P01. Si misura il rendimento dall’apertura del piano all’apertura del mese seguente in USD per USA e in EUR per EU e Trade Republic (TR). Un rialzo forte supera di almeno 5 punti percentuali la mediana dei rappresentanti validi del paniere, un ribasso forte resta almeno 5 punti sotto. Un ETF può quindi essere un vincitore relativo anche in un mese negativo.

La NDCG@10 attribuisce a ogni rialzo nei primi dieci un peso pari a 1/log₂(1 + posizione). Si divide la somma per il massimo realizzabile nel mese e si dà uguale peso ai mesi. Il valore ideale è 1. Il campione principale dal 2024 richiede almeno un vincitore, un altro esito valido e dieci posti osservabili per tutti i metodi. Nessun reintegro dopo aver letto gli esiti. Si separano mesi privi di vincitori e liste incomplete. Restano 25 mesi comuni ai tre panieri. Lo storico è già stato esaminato in ricerche precedenti.

| Paniere | Mesi | L07 | ORIG | VOL | ET90 | P | S | M | R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 32 | 0,3083 | 0,3041 | 0,3438 | 0,3499 | 0,3396 | 0,3469 | 0,3369 | **0,3610** |
| EU | 30 | 0,3196 | 0,3196 | 0,2745 | 0,2864 | 0,3006 | 0,3092 | 0,3006 | **0,3306** |
| TR | 28 | 0,3898 | 0,2931 | 0,3633 | 0,3898 | 0,4206 | 0,4287 | 0,4191 | **0,4338** |

## Due passaggi separati

1. **ET132.** Ricostruita la scelta trimestrale L07 di ET130 e controllate le 95 misure mensili AUC, con errore assoluto massimo di 4,44 × 10⁻¹⁶. Il confronto include l’ordine originale ORIG, la volatilità relativa a 63 sedute VOL ed ET90, che stima la probabilità di rialzo forte. ET90 precede L07 in USA. In EU L07 è quasi identico a ORIG in media. In TR L07 ed ET90 coincidono nell’ordine.
2. **ET133.** Dopo ET132 si riordinano solo i primi venti di ET90, con identica composizione. [S04, Poh e altri](https://scispace.com/papers/building-cross-sectional-systematic-strategies-by-learning-46lmy28g7i) motiva il confronto tra apprendimento su coppie P e su liste S. [S01, Gong e Müller](https://scispace.com/papers/on-the-predictability-of-etf-returns-with-technical-6313gsn6gg07) orienta la scelta dei segnali tecnici. S06 di Zhang e altri suggerisce cautela sulla stabilità dei coefficienti. Sono adattamenti. I tre articoli non dimostrano l’efficacia delle varianti su questi panieri.

P confronta ogni rialzo con gli altri esiti tramite perdita logistica pesata per differenza di sconto nelle posizioni iniziali. S concentra la probabilità sui rialzi tramite entropia incrociata di lista. **M**, candidato principale, media i due punteggi. Si usano sei segnali ET131 depurati linearmente da volatilità e probabilità di estremo, più la posizione ORIG trasformata. Stime trimestrali per mercato con penalità fissa su dati già scaduti prima del trimestre. **R**, controllo senza stima, ordina per prodotto crescente tra posizione ET90 e posizione ORIG nell’intero insieme idoneo. In caso di parità prevale il miglior rango ET90.

## Perché R rimane in verifica

ET133B approfondisce R dopo la lettura di ET133. Si confrontano tutti gli otto metodi con 12.000 ricampionamenti sincronizzati su calendario, 84 contrasti e bande simultanee al 95%. Con blocchi di tre e sei mesi tutte le bande includono zero. Con dodici mesi solo otto lo escludono. La scelta retrospettiva di R rimane un limite.

| Paniere | R − L07 | Banda a 6 mesi | Senza i tre mesi più favorevoli | Variazione rialzi / ribassi nei dieci |
|---|---:|---:|---:|---:|
| USA | +0,0527 | [−0,0226, +0,1279] | +0,0272 | +16 / −1 |
| EU | +0,0110 | [−0,0780, +0,1000] | −0,0266 | +6 / +4 |
| TR | +0,0440 | [−0,0694, +0,1574] | −0,0013 | +14 / −3 |

I conteggi sono occorrenze mensili. In EU la perdita dei primi due posti (−0,0395) è compensata dai posti 3–10 (+0,0505). In USA sui soli 25 mesi comuni R scende sotto ET90. A rischio simile R ordina correttamente meno coppie di L07 in ciascun mercato nella media mensile. Questo controllo ha solo 97 coppie USA e 47 EU, contro 5.031 TR. Il miglioramento della testa non basta a dimostrare una migliore previsione del segno.

Tre piani EU hanno una chiusura locale precedente all’apertura ma successiva alla data di conoscenza di UNICA. Escludendo dalla sola misura le due date interessate dal 2024, R vale 0,3469 contro 0,3318 di L07. Disponibilità storica dei cataloghi e rettifiche dei prezzi restano da certificare. Prima di un eventuale avanzamento occorrono nuove date e il rispetto congiunto della regola registrata, inclusi stabilità, vantaggio medio minimo di 0,01 e controllo dei ribassi.

## Replica e traccia delle decisioni

Da `research/perseo_20261124/et` eseguire `bash et132/replica.sh`. Ambiente verificato con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0. Servono gli archivi dei test precedenti e la copia autorizzata di `inputs/ETF/Perseo_Q_Ricerca_20261213.zip` con SHA-256 `471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424`. Gli script verificano impronte iniziali e finali, posizioni, coefficienti, misure e rapporto.

- [ET132](../../../../docs/perseo/esperimenti/2026-12-18_ET132_v1.md) · [protocollo](https://github.com/AM1975MA/Test/commit/d044f325b10671d168769aa3cc9f496ebd7d2e74) · [graduatorie](https://github.com/AM1975MA/Test/commit/e6976deef9edf68ec861234781bda8945ccd8939) · [misura](https://github.com/AM1975MA/Test/commit/35179a0128edad3efd7de29eed647e717bf86c36). [Sintesi](out/summary.csv), [mesi](out/monthly.csv), [copertura](out/coverage.csv), [bande](out/bands.csv), [spostamenti](out/flows.csv). Gli indici 0, 1, 2 indicano rispettivamente posti 1–2, 3–10, 11 e oltre.
- [ET133](../../../../docs/perseo/esperimenti/2026-12-18_ET133_v1.md) · [protocollo](https://github.com/AM1975MA/Test/commit/1fdad970e080c18bbf36a9d4d5fc39a20ce08fef) · [stime](https://github.com/AM1975MA/Test/commit/497f9bb72c9eefdd52d8ee542d263c9d9b26f79b) · [prima misura](https://github.com/AM1975MA/Test/commit/911e0f4e7a2893990e75fc57f473526d44a06ea3). [Coefficienti](b/fit.csv), [risultati](b/summary.csv), [calendario](b/known.csv), [cambi](b/changes.csv), [bande](b/bands.csv).
- [ET133B](../../../../docs/perseo/esperimenti/2026-12-18_ET133B_v1.md) · [protocollo](https://github.com/AM1975MA/Test/commit/c68ba2bc9a5fb365d9ab6a9c6cb6acc5a7468933) · [prima diagnosi](https://github.com/AM1975MA/Test/commit/a41b49332c0e4130414ae03f081ea526d7875a1d). [Confronti](c/bands.csv), [contributi](c/contributions.csv), [dettaglio](c/parts.csv).
- [Rettifica](../../../../docs/perseo/esperimenti/2026-12-18_ET133_rettifica.md) · [regola](https://github.com/AM1975MA/Test/commit/f8f8cb68212ebbcd43400b4c24eda940ddd730fc) · [nuove posizioni](https://github.com/AM1975MA/Test/commit/c0f174c6d88b6eba5986a03fd025929a47a5f5a5) · [risultati definitivi](https://github.com/AM1975MA/Test/commit/41deacd15db5a07dccb81806320f8bbf6d90c4c7). Il prodotto intero elimina gli errori di arrotondamento nelle somme di logaritmi a parità di prodotto. [23 posizioni in 11 piani](b/ties.csv) cambiano. Dal 2024 i componenti dei primi 2, 5 e 10 restano gli stessi. Cambia la misura di R per aprile 2026 in EU e la media passa da 0,3298 a 0,3306. Sono superati i numeri iniziali che dipendono da R.
