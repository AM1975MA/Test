# Perseo · ET168 A–E · 19 dicembre 2026

**Decisione.** Tenere UNICA e i layer invariati. La volatilità distingue bene gli strumenti poco mobili fra tutti gli idonei. Aggiungere la dinamica PCA e il contesto di gruppo migliora di pochissimo l’errore medio. Il filtro del 20% lascia passare tutte le aperture di UNICA, incluse quelle stagnanti.

[Protocollo](https://github.com/AM1975MA/Test/blob/a1f2bfa1dc6c807d39be8e9caede2a8cd57d2938/docs/perseo/esperimenti/2026-12-19_ET168ABCDE_v1.md) · [Previsioni bloccate](https://github.com/AM1975MA/Test/commit/d381e90021ecc13dcc8877d7ab0ae3aed1103b75)

## A · Domanda e copertura

Mandato della chat ETF dopo ET167. Prevedere la stagnazione e quantificare i forti rialzi persi. Tutti gli 84.278 abbinamenti ETF e piano P01 nel 2022–2026. Dal gennaio 2024 ai piani di ottobre 2026, 1.080.013 esiti validi su 1.163.740 previsioni. Storico già esplorato. Rendimenti da apertura alla quinta chiusura, tutte le cinque chiusure con scambi richieste come in ET166. Giorni sovrapposti, ticker correlati, panieri separati. I risultati si riferiscono agli esiti osservabili. Tra gli esclusi al 20% mancano 0, 300 e 16.518 esiti rispettivamente. Possibile selezione per liquidità e fine serie.

102 aggiornamenti mensili su finestra crescente dal 2022. Dati di mercato fino alla chiusura precedente, etichette entrate solo dopo la quinta chiusura. Statistiche sufficienti cumulative, imputazione media, standardizzazione storica. Stagnazione se il rendimento finale resta fra −0,30% e +0,30%. Regressione Ridge binaria con penalità media 0,01. Punteggi troncati in [0,1] solo per l'errore quadratico di Brier. Per ordinare si usano i punteggi grezzi. Parità risolte in ordine originale. Il filtro precede la verifica degli esiti.

## B · Quanto aggiunge la PCA al modello di volatilità?

Volatilità dei log rendimenti a 5, 20 e 60 sedute, almeno 80% di dati, deviazione standard limitata a 0,01–20% giornaliero, log della volatilità in percentuale e suo quadrato. Contesto con 16 caratteristiche dinamiche PCA e 8 di gruppo da ET167. Il completo unisce i due insiemi. Brier più basso è migliore.

|Paniere|Frequenza storica|Contesto|Volatilità|Completo|Riduzione relativa vs volatilità e intervallo simultaneo|
|---|---:|---:|---:|---:|---:|
|USA|0,151247|0,150839|0,112140|0,112038|+0,091% [−0,014%, +0,192%]|
|EU|0,156192|0,151736|0,127679|0,127641|+0,029% [−0,126%, +0,209%]|
|TR|0,172599|0,167484|0,138870|0,138865|+0,004% [−0,097%, +0,109%]|

Bootstrap circolare di 2.000 campioni, blocchi di tre rinnovi, copertura nominale familiare 95% con Bonferroni. Solo 34 rinnovi per paniere. Tutti gli intervalli includono zero.

## C · Chi viene escluso

Ogni giorno si esclude il 20% a punteggio più alto arrotondato per eccesso. Risultati del modello completo. La verifica aggiuntiva del percorso richiede che tutte le cinque chiusure rimangano entro ±0,30% dall’apertura. Non misura gli estremi intraday.

|Paniere|Stagnazione generale|Stagnanti fra esclusi|Quota di tutti gli stagnanti intercettati|Sempre in fascia fra esclusi|Quota di tutti i percorsi sempre in fascia intercettati|
|---|---:|---:|---:|---:|---:|
|USA|18,46%|5.427 / 11.360 (47,77%)|54,49%|32,76%|98,08%|
|EU|19,25%|9.663 / 21.330 (45,30%)|48,39%|27,30%|94,00%|
|TR|21,98%|98.015 / 184.345 (53,17%)|48,34%|34,98%|90,53%|

Con sola volatilità le precisioni terminali sono 47,66%, 45,50%, 53,12%. La quota di percorsi sempre in fascia intercettati è già 98,00%, 94,09%, 90,53%. Molti titoli che finiscono vicino al punto di partenza si sono mossi nel frattempo.

## D · Opportunità perse

Quota di tutti gli ETF-giorno con rialzo finale almeno +3% esclusi dal modello completo. Fra parentesi la quota al 20% con sola volatilità.

|Paniere|Filtro 10%|Filtro 20%|Filtro 30%|Casuale atteso al 20%|
|---|---:|---:|---:|---:|
|USA|0 / 5.410|85 / 5.410 = 1,57% (1,31%)|5,06%|21,05%|
|EU|1 / 6.816|137 / 6.816 = 2,01% (2,04%)|8,26%|20,23%|
|TR|23 / 60.773|108 / 60.773 = 0,18% (0,19%)|2,15%|20,03%|

Al 20%, fra gli scartati sale almeno del 3% lo 0,75%, 0,64%, 0,059%. Con forte rialzo definito su una qualsiasi delle cinque chiusure si perdono 104 / 7.026, 170 / 8.547 e 141 / 77.265 eventi. Per soglia terminale +2% se ne perde il 3,19%, 3,32%, 0,55% e per +5% lo 0,74%, 0,98%, 0,011%. Evitati anche 83, 135 e 341 cali almeno del 3%. Il confronto casuale è l’attesa esatta della selezione uniforme giornaliera. Nessuna deduzione di rendimento da queste frequenze.

## E · Aperture UNICA D2

Sulle 66 / 67 / 66 aperture originali il modello completo e la sola volatilità non escludono alcuna posizione al 20%. Fra i 198 esiti disponibili si osservano 7 / 6 / 5 stagnazioni terminali, tutte mantenute. La prima posizione UNICA nella graduatoria di stagnazione si trova al 22,37% / 24,82% / 22,44%. Al 30% il completo esclude 2 / 3 / 1 posizioni, di cui appena 1 / 1 / 0 stagnanti e nessun forte rialzo osservato. Sensibilità descrittiva su sei casi.

Su 34 / 33 / 34 rinnovi completi (escluso EU j50 per una gamba mancante), il filtro principale conserva 22 / 16 / 18 rialzi forti. Differenziale nullo anche simulando risparmio di 15 o 30 pb sul peso escluso. I 1.000 controlli casuali a pari esposizione coincidono con UNICA perché il peso da escludere è zero. Nessuna evidenza di vantaggio. Per confronto, il solo contesto taglia 13 / 10 / 4 aperture, perde 4 / 4 / 1 forti rialzi e non intercetta alcuna stagnazione nei rinnovi completi. Rispetto a UNICA perde 49,82 / 38,53 / 21,07 pb medi contro 44,87 / 31,72 / 19,82 pb dei controlli, senza risparmi. La scelta casuale ha margine effettivo in soli 6 / 6 / 4 rinnovi. Liquidità a rendimento zero, USD per USA ed EUR per EU e TR, nessuna ricostruzione del CAGR.

## Ripresa e replica

ET169 proposto per distinguere una pausa insolita dalla bassa volatilità abituale, a rischio comparabile su tutti gli idonei e con verifica separata sui candidati UNICA. Conferma indipendente aperta su nuovi piani P01. Nessuna revisione esterna.

Da et con gli input privati ET165–167, forecast ET119 e Perseo_Q_Ricerca_20261213.zip nelle posizioni degli elenchi SHA-256, eseguire bash et168/replica.sh. Impronte dei riferimenti ET167 in references.sha256. I dati pred seguono piano, indice seduta, indice ticker, peso UNICA, rendimento, picco alle chiusure, frequenza, contesto, volatilità, completo. Ignorare i picchi per rendimenti mancanti. ranks usa indici da zero per gli ultimi tre modelli, paths contiene differenziali casuali sui piani completi. I CSV riportano frazioni salvo esplicita percentuale o punti base. In economic le colonne da unica_bp a random0 sono in punti base. In plans i rendimenti sono decimali. check confronta i prezzi e le aperture con gli esiti e verifica i conteggi delle esclusioni.
