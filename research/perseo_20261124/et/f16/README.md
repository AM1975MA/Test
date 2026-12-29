# F16 · Perché il miglioramento di F15 scompare separando la cassa

29 dicembre 2026 · Perseo ETF · [Piano registrato](<https://github.com/AM1975MA/Test/blob/847369ebf32217a439a7b4d9e92d8aa2416f7f99/research/perseo_20261124/et/f16/PIANO.md>) · [Tutte le prove](risultati/quadro.csv) · [Replica](REPLICA.md) · [Provenienza e impronte](archivi.sha256)

**Conservare F13 Z come riferimento di ricerca.** La prova principale P peggiora i 22 ordinari da −5,25% a −5,66% e supera quattro criteri su otto. Resta sopra +10% in ciascuno dei 13 mesi forti ma perde lo 0,49% del loro fattore composto. Il patrimonio finale simulato da 10.000 € passa da 96.850 € a 95.978 €. Non vi sono evidenze per sostituire Z. Il conto comprende costi simulati, senza imposte. Non sono stati effettuati ordini reali.

## Cosa insegna il riesame

La diagnosi di F15 ha generato un controllo verificabile. Se il vantaggio fosse legato al momento in cui h riduce l'indice, ci aspetteremmo di conservarlo quando quella modifica non può finanziare gli altri ETF. Separando i budget, il vantaggio di 1,23 punti diventa −0,03. Questo riduce la credibilità della spiegazione basata sul segnale. Non dimostra che il meccanismo si ripeterà.

La procedura annidata tiene il futuro fuori dalle stime all'interno di questa prova. Il ricercatore conosceva però i mesi deboli quando ha progettato F16. Nessun criterio interno può cancellare tale conoscenza. Fra le 12 varianti nuove, scegliendo a posteriori d si racconterebbe un recupero di 1,26 punti. Con P, scelta prima dei calcoli, si perdono invece 0,41 punti. La distanza di 1,67 punti illustra il rischio della selezione a posteriori, senza stimarne la distorsione attesa. I 90 panieri condividono titoli e date.

Nel riesame conserverei il registro di tutte le ipotesi e un confronto principale per ciclo. La verifica più utile cerca di smentire una spiegazione, cambiando una sola condizione e misurando la differenza. Lascerei ferme le regole sulle date già studiate. Per riesaminare la selezione servono osservazioni successive mai usate, o una correzione degli input documentata seguita da una nuova replica. Una replica corretta sul vecchio campione resta storica.

## TR, 10.000 € e una seduta di ritardo

I 22 mesi vanno da gennaio 2022 a novembre 2023 escluso luglio 2022. I 44 iniziano a gennaio 2020 e terminano a novembre 2023. Sono rendimenti cumulati, escludendo i mesi in cui il nucleo H c1 ha guadagnato almeno il 10%. Le classificazioni sono fisse fra scenari della stessa composizione. Nei 23 mesi effettivi della finestra, includendo luglio, Z guadagna il 4,99% e P il 4,53%. In tutto il campione i 69 ordinari composti danno +7,23% con Z, +6,79% con P. I soli 13 forti danno +803,19% con Z e +798,79% con P. I due gruppi vanno concatenati moltiplicando i fattori.

| Regola | 22 ordinari | 44 ordinari | Fattore forti / Z | CAGR | Calo max | Stallo pre 2024¹ | Criteri su 8 | Panieri su 90² |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Z · riferimento | −5,25% | +6,08% | 100,00% | 39,41% | −23,80% | 342 | — | — |
| h · F15 | −4,02% | +7,45% | 100,08% | 39,73% | −23,72% | 340 | — | — |
| a · Z separato | −4,93% | +6,24% | 99,58% | 39,45% | −23,83% | 341 | 6 | 2 |
| b · h separato | −4,96% | +6,20% | 99,61% | 39,44% | −23,82% | 340 | 6 | 0 |
| o · Z ottimizzato | −5,34% | +5,79% | 100,09% | 39,40% | −23,81% | 354 | 3 | 2 |
| d · h ottimizzato | −3,99% | +7,31% | 100,12% | 39,70% | −23,73% | 352 | 7 | 3 |
| e · h separato e ottimizzato | −4,97% | +6,20% | 99,59% | 39,44% | −23,83% | 341 | 6 | 1 |
| r · probabilità | −6,76% | +1,39% | 97,93% | 37,98% | −23,36% | 405 | 2 | 1 |
| v · anche gravità | −6,92% | +1,71% | 97,92% | 38,07% | −23,69% | 405 | 2 | 0 |
| x · anche rientro | −7,27% | +1,33% | 97,92% | 38,01% | −23,71% | 405 | 2 | 0 |
| N · una seduta | −4,60% | +6,65% | 100,02% | 39,52% | −23,78% | 341 | 8 | 2 |
| L · penalità ritardo | −5,66% | +5,46% | 99,51% | 39,23% | −23,77% | 342 | 4 | 2 |
| C · una seduta e veto | −4,60% | +6,65% | 100,02% | 39,52% | −23,78% | 341 | 8 | 2 |
| **P · ritardo e doppio veto** | **−5,66%** | **+5,46%** | **99,51%** | **39,23%** | **−23,77%** | **342** | **4** | **2** |

¹ Sedute trascorse da almeno 63 sedute senza eguagliare il massimo. Pausa massima di P e Z pari a 497 giorni. ² Panieri che superano tutti gli otto criteri rispetto alla propria Z, escludendo i cataloghi. [Criteri singoli](risultati/criteri_c1.csv) · [Mesi forti](risultati/rialzi.csv) · [Risultati annuali](risultati/anni.csv) · [Dipendenza dal mese migliore](risultati/dipendenza.csv).

## I cinque risultati

1. **Liquidità.** Le disponibilità per l'indice vengono assegnate ogni mattina sulla quota Z, al netto delle posizioni già possedute, includendo margine di prezzo e commissioni. Gli altri ETF utilizzano solo il residuo. Si tratta di due budget sugli acquisti di uno stesso conto. Restano comuni il capitale e le conseguenze dei prezzi precedenti. In c1 b meno a vale −0,0345 punti nei 22 mesi, contro +1,2297 di h meno Z. In c2 i due scarti sono −2,0939 e −2,4361. Separatamente, sostituendo solo i movimenti dell'ETF indice di Z con quelli di h a quantità invariate sugli altri ETF, il contributo è −0,0335 punti e il residuo +1,2632. Il conto combinato viola il budget preventivo in cinque sedute ordinarie, fino a 35,96 €. È una [scomposizione contabile](risultati/scomposizione.csv). In caso di presenza dell'indice fra gli attivi l'intero strumento è attribuito alla componente indice. Nessun incrocio sul catalogo TR.
2. **Quantità.** La massimizzazione della frazione minima acquistata coincide con l'enumerazione in [5.000 casi](risultati/ottimo.txt). La gestione successiva del residuo è euristica. Con o la soluzione cambia in 97 delle 265 occasioni con più richieste rispetto al riparto ordinario sulle stesse richieste. Con d cambia in 98 su 263. L'incremento di d su h è solo 0,0304 punti nei 22 mesi. Per d contro Z lo stallo cresce di dieci sedute, il vantaggio scende a −0,0025 punti senza settembre 2022 e a −2,75 punti con due sedute di ritardo. [Acquisti](risultati/esecuzione.csv).
3. **Ritardo.** La previsione mensile dello scarto relativo a Z tra due e una seduta considera anche gli effetti persistenti delle allocazioni passate. Errore quadratico medio in radice, in punti base logaritmici, fra previsione nulla e adattiva sui nove candidati diversi da Z. TR 26,78 → 27,36, USA 12,83 → 13,11, EU 12,47 → 13,00. La penalità modifica la scelta rispetto a C in 50 degli 82 mesi TR, compresi i mesi iniziali senza libertà di scelta nel denominatore. Il rendimento dei 22 si riduce di 1,06 punti. [Errori](risultati/ritardo.csv) · [Scelte](risultati/selezione.csv).
4. **Gravità.** Su TR 109 delle 308 settimane valutabili registrano un calo almeno del 3% dall'apertura di base nelle successive 21 sedute, con gravità media 5,81%. L'errore condizionato scende da 2,470 a 2,460 punti. Il Brier della probabilità peggiora da 0,2401 a 0,2488 e l'errore sulla perdita attesa sale da 3,204 a 3,260 punti. La stessa direzione dei tre cambiamenti si ritrova in USA ed EU. Una migliore stima dell'entità a evento avvenuto non risolve il problema di prevedere l'evento. [Previsioni](risultati/previsioni.csv).
5. **Ricomposizione.** Il veto limita le perdite sui forti già conclusi. Non cambia la scelta finale sui tre cataloghi, dove P coincide con L e C con N. Cambia 102 scelte di P rispetto a L su 7.380 mesi-paniere delle metà. P mantiene 13 mesi sopra soglia su TR ma novembre 2024 scende dal 12,06% all'11,54%. C supera gli otto criteri sul catalogo, poi perde 0,63 punti rispetto a Z togliendo settembre 2022. In c2 C perde 0,87 punti rispetto a Z sull'intera finestra ordinaria. [Diario TR](risultati/decisioni_TR.csv).

## Cosa pesa nei 22 mesi

[Analisi aggiuntiva](<https://github.com/AM1975MA/Test/blob/879ffbf29565bc46b29415afb1f68bf4a47f79a3/research/perseo_20261124/et/f16/LETTURA.md>) dopo i risultati. La scomposizione utilizza il valore iniziale effettivo di ciascun mese e pesa ciascun contributo per il prodotto dei fattori dei mesi selezionati precedenti. Mantiene fermi gli ordini. Non simula come sarebbero cambiati gli acquisti rimuovendo un costo.

| Contributo a Z | Punti percentuali |
|---|---:|
| ETF indice, movimenti fra aperture e distribuzioni | −2,6242 |
| Altri ETF, movimenti fra aperture e distribuzioni | +8,1867 |
| Dall'apertura al prezzo dello stop prima dello slittamento | −3,1712 |
| Slittamento dello stop | −0,0764 |
| Costo fisso | −1,9512 |
| Costo proporzionale | −5,6122 |
| **Resa netta, prima dell'arrotondamento delle voci** | **−5,2484** |

Sono 320 eseguiti, compresi tre stop. I 62 eseguiti pari ad almeno un quinto del patrimonio assorbono 3,89 dei 7,56 punti di costo. I 140 sotto il 5% assorbono 1,31 punti. P ha nove eseguiti in meno e recupera solo 0,062 punti di costi, mentre la componente di mercato cala di 0,469 punti. Il controllo successivo più utile sarebbe stimare prima dell'ordine il vantaggio di un grande cambio rispetto al mantenimento della posizione corrente, includendo costi, rischio e rialzo perso. Non si può considerare recuperabile l'intero costo, né dedurre che eliminare gli stop sia conveniente. [Conti](risultati/costi_TR.csv) · [Dimensioni](risultati/taglie_TR.csv) · [Mesi](risultati/costi_mensili_TR.csv).

## Trasferibilità e controlli

| Catalogo c1 | Mesi ordinari nella finestra | Z | P | CAGR Z → P | Calo massimo Z → P | Criteri P | Metà con rendimento ordinario migliore | Metà con 8 criteri |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TR | 22 | −5,25% | −5,66% | 39,41 → 39,23% | −23,80 → −23,77% | 4/8 | 5/30 | 0/30 |
| USA | 23 | +34,15% | +34,17% | 40,38 → 40,41% | −27,88 → −27,88% | 8/8 | 3/30 | 0/30 |
| EU | 20 | −8,05% | −8,30% | 14,63 → 14,52% | −19,88 → −19,88% | 4/8 | 12/30 | 2/30 |

Nelle 30 metà TR lo scarto mediano P−Z è −0,256 punti nei mesi ordinari della finestra e −0,183 punti sul CAGR. In 15 metà si preserva il fattore forte, in tre si migliora il CAGR. Lo scarto fra i cataloghi USA è solo +0,021 punti. I numeri di mesi ordinari cambiano con l'area, come cambiano con il paniere. I confronti sono sempre appaiati. I campi ord22 e ord47 indicano la finestra TR di riferimento, n_ord22 e n_ord47 il numero effettivo per catalogo.

| TR | 22 ordinari Z → P | Fattore forte P / Z | CAGR Z → P | Criteri P | Metà con 8 criteri |
|---|---:|---:|---:|---:|---:|
| c1 | −5,25 → −5,66% | 99,51% | 39,41 → 39,23% | 4/8 | 2/90 |
| c2 | +0,04 → −0,17% | 100,02% | 34,78 → 34,75% | 5/8 | 8/90 |
| s1 | −11,02 → −10,82% | 98,61% | 26,85 → 26,72% | 5/8 | 3/90 |
| s2 | −8,67 → −8,55% | 99,19% | 21,68 → 21,67% | 5/8 | 4/90 |

Gli intervalli simultanei al 95% della differenza media mensile in punti logaritmici includono zero per P, C e d contro Z nei 22 ordinari TR per tutti i blocchi di 3, 6 e 12 mesi. A sei mesi P è −0,0197 con intervallo da −0,0666 a +0,0272. Le bande usano 10.000 ricampionamenti circolari appaiati, 186 confronti per scenario e finestra fra cataloghi e medie delle metà, senza contare come evidenza le serie costanti. Non correggono tutta la ricerca precedente. [Bande](risultati/bande_c1_ord22.csv) · [Confronti](risultati/confronti_c1.csv).

Pannello e regole a monte congelati. I tre cataloghi e le 90 metà sono stati rieseguiti in quattro scenari, con ripartenza aggiuntiva dei cataloghi nel 2024. Le nuove stime settimanali sono basate sul percorso c1. Le scelte mensili usano risultati interni c1 e c2 maturi con embargo, mai i saldi dei vincitori come capitale di ripartenza. L'orizzonte delle osservazioni settimanali si sovrappone. Per calendario e criteri si veda il [piano](PIANO.md).

La [riconciliazione](audit/totali.csv) ha controllato 4.608 conti, 7.843.920 saldi e 4.973.570 movimenti senza difformità, errore massimo inferiore a 7 × 10⁻¹¹. La [verifica cronologica separata](revisione/verifica.csv) ha replicato le 93 sequenze e 30.504 scelte senza discrepanze assumendo gli stati di F15. Il [collaudo](verifica_conto/collaudo.txt) ha rilevato 69 anomalie introdotte. Il simulatore consente più di due posizioni effettive per componente indice e code di vendita. Resta incerta la disponibilità storica degli ETF, delle quotazioni e dei volumi al momento della decisione. Restano limiti di sopravvivenza, correzioni storiche e assenza di eseguiti reali del broker. L’[audit Alfy 01D](https://github.com/AM1975MA/Test/blob/de74ef17dd705f1082757bf78f9ecdc387d10969/research/perseo_20261124/et/alfy/d01/README.md) ha segnalato revisioni e lacune negli eventi storici. Le sue correzioni non sono state innestate nella serie congelata. Per riepilogo, diagramma logaritmico e file privati si veda la cartella ETF.
