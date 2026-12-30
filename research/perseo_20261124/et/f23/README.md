# F23 · Quando conviene attendere prima di cambiare ETF

30 dicembre 2026 · Chat Perseo «Sono d’accordo. Salva questa linea di ricerca su smart wiki e procedi». [Piano iniziale](https://github.com/AM1975MA/Test/blob/b8dfce3753d99b822c9c7964357f53a9dfc25f02/research/perseo_20261124/et/f23/PIANO.md) · [F22S](../f22s/README.md) · [F22](../f22/README.md) · [Replica e dizionario](REPLICA.md)

**Decisione. F13 Z resta il riferimento.** E, la regola principale, riduce la perdita negli ordinari brevi e preserva i mesi eccezionali su TR. Aumenta però il tempo in stallo. Una verifica aggiuntiva X limita le attese ai casi in cui il mercato è calmo e il conto g è già in stallo. Recupera cinque sedute delle 21 richieste, con esiti migliori sullo storico TR a una seduta. La regola è nata dopo aver visto l’errore di E. Su due sedute di ritardo il vantaggio negli ordinari scompare.

## Risultato economico

Simulazione con costi e quote intere, prima delle imposte. TR, catalogo intero a una seduta di ritardo. Gennaio 2020 – ottobre 2026, 82 mesi, ultimo saldo il 2 novembre. Il CAGR è annualizzato. Le altre percentuali di rendimento sono cumulate.

| Conto | 22 ordinari | Gen 22 – nov 23 | 2022–24 | Stallo triennio | Stallo 82 mesi | CAGR | Calo massimo | Mesi forti ≥10% | Fattore forti |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Z · F13 | −5,25% | +4,99% | +145,90% | 319 | 492 | 39,41% | −23,80% | 13/13 | 9,032× |
| g · F17 | −5,17% | +5,07% | +146,00% | 318 | 491 | 39,54% | −23,78% | 13/13 | 9,107× |
| T · F22 | +8,08% | +19,73% | +176,14% | 362 | 539 | 41,17% | −26,19% | 13/13 | 9,062× |
| H e A · F23 | +3,11% | +14,25% | +136,18% | 345 | 524 | 36,63% | −23,34% | 11/13 | 8,424× |
| B e C · F23 | +2,10% | +13,13% | +134,38% | 363 | 542 | 36,21% | −24,32% | 11/13 | 8,427× |
| D · F23 | +1,81% | +12,81% | +133,61% | 363 | 542 | 36,40% | −23,36% | 11/13 | 8,425× |
| E · F23 principale | −2,12% | +8,45% | +139,24% | 366 | 539 | 39,10% | −23,82% | 13/13 | 9,164× |
| X · verifica successiva | −2,12% | +8,45% | +154,05% | 314 | 487 | 40,21% | −23,76% | 13/13 | 9,117× |

[Conti ed esiti](risultati/stallo.csv) · [Spese](risultati/quadro.csv) · [Annualità](risultati/annuali.csv) · [X](doppia/stallo.csv) · [Spese X](doppia/costi.csv)

Gli ordinari escludono a consuntivo luglio 2022 dai 23 mesi fino a novembre 2023. Togliendo a entrambi i conti i tre mesi più favorevoli a E contro Z, il vantaggio negli ordinari scende da 3,12 a 0,27 punti. I 44 ordinari dal 2020 passano dal +6,08% di Z al +9,57% di E e X. Il fattore dei mesi forti moltiplica i rendimenti lordi di capitale, costi già detratti, nei 13 mesi definiti a posteriori su H storico. Le maschere non entrano nell’apprendimento. I rendimenti elevati sono simulati su date già esaminate.

Su 10.000 € il saldo finale è 96.850,35 € per Z, 95.367,17 € per E e 100.727,33 € per X. Nei 22 ordinari E e X riducono gli eseguiti da 320 a 258 e le spese da 1.233,86 a 1.068,31 €. Sugli 82 mesi Z, E e X spendono rispettivamente 8.338,79, 8.021,25 e 8.318,36 €. La spesa normalizzata sul capitale a inizio di ogni mese passa da 28,81 a 27,57 e 27,52 punti cumulati. Il risparmio in euro di X sul totale è modesto.

## Perché E perde 47 sedute

Lo stallo parte dalla 63ª seduta sotto il massimo precedente. [Scomposizione mensile](risultati/percorso_c1.csv) e [azioni aggregate](doppia/azioni.csv).

| Sedute in stallo | 2022 | 2023 | 2024 | Totale |
|---|---:|---:|---:|---:|
| Z | 119 | 173 | 27 | 319 |
| E | 119 | 168 | 79 | 366 |
| X dopo la diagnosi | 119 | 168 | 27 | 314 |

Il massimo del 21 aprile 2022 viene recuperato il 24 agosto 2023 da E e X, il 31 agosto da Z. Il cambiamento è piccolo rispetto alle 350 sedute di attesa massima di Z. Nel 2024 E perde 16 sedute a giugno, 23 a luglio, 10 ad agosto e 3 a settembre rispetto a Z. A fine giugno è sotto il proprio massimo del 6,95% contro lo 0,86% di Z. Il 2024 chiude a +51,43% contro +60,82%.

Nelle nove attese di E nel 2022–23 ricorrono sia calma sia stallo di g. Nelle quattro del 2024 c’è solo calma. Il controllo [X definito dopo la prova](https://github.com/AM1975MA/Test/blob/da0318bf47c5598817b51c0467de5b9eed7afb86/research/perseo_20261124/et/f23/DIAGNOSI.md) richiede entrambe le condizioni e lascia invariati ingressi, previsioni, orizzonti e soglia di prudenza. Il 2024 risale a +60,81%. Questo confronto misura l’effetto dell’intero percorso modificato. Non permette di attribuire a un solo ordine le 52 sedute. E rispetta 4/9 obiettivi e 8/10 criteri storici contro Z. X rispetta 8/9 e 10/10. Manca il requisito di scendere a 298 sedute o meno nel triennio. Senza i tre mesi di maggior vantaggio nel triennio X mantiene solo +0,76 punti di distacco, rispetto a +8,15 iniziali. [Omissioni E](risultati/omissioni.csv) · [Omissioni X](doppia/stallo.csv).

## I cinque punti della ricerca

Il confronto previsionale parte dallo stesso stato di g per ogni proposta. A 21 sedute, il differenziale è il saldo con cambio intero meno quello con attesa temporanea, in punti base del capitale di vigilia. Su TR c1 si osservano 65 proposte con stima e risultato, 42 nel triennio e 25 negli ordinari brevi. Il vantaggio medio del cambio è rispettivamente +30,16, +16,44 e −23,08 punti base. È la differenza tra esiti simulati sovrapponibili. Non equivale al rendimento dei conti autonomi.

1. **Opportunità collettive.** A riduce l’errore quadratico medio di H dello 0,27% e resta peggiore della media storica dell’1,06%. Le variabili includono dispersione, partecipazione, rango effettivo e concentrazione della correlazione. I vicini sono disponibili su 65/65 previsioni valutabili di TR c1. A e H producono lo stesso risultato economico sul catalogo TR c1.
2. **Probabilità e importi.** B migliora su A dello 0,54%. Il Brier scende appena da 0,26180 a 0,26177. Il cambio pieno vince 33 volte su 65. Il beneficio medio quando vince è 165 pb contro 109 pb persi quando è sfavorevole. La probabilità media stimata da B è il 41% contro il 50,8% osservato. Con gli stessi pesi la scomposizione in probabilità e importi ricostruisce la media ponderata. Da sola non crea informazione aggiuntiva.
3. **Propagazione.** C guadagna lo 0,56% su B. Contro la media la riduzione è solo 0,04%, con errore assoluto medio più alto, 146,16 contro 143,22 pb. Sui soli ordinari la riduzione è 9,81%, sul triennio 0,20%. A due sedute perde lo 0,66% sull’intero storico. Nelle 42 proposte distanziate di almeno 21 sedute migliora dello 0,33% a una seduta. C isolata migliora dell’1,89% sullo stesso stimatore senza i tre ingressi di propagazione, ma perde lo 0,40% contro la media. Solo 32 metà su 90 vedono C battere sia H sia la media.
4. **Più scadenze.** D peggiora del 2,26% contro la media. Per C la fascia predittiva centrale al 90% copre l’83,1% degli esiti e quella al 50% il 40%. Otto casi superano il 95° percentile e tre cadono sotto il 5°. La previsione della parte fra la quinta e la ventunesima seduta mostra più segnale su TR. La differenza fra previsioni riduce l’errore del 6,83%. Una stima diretta aggiuntiva, sui soli esiti congiuntamente maturi, lo riduce del 6,35%, ma lo peggiora del 3,63% a due sedute. A una seduta la stima diretta batte la media in 40 metà su 90. Il segno del differenziale realizzato a 5 e 21 coincide in 56 casi su 65. Questa persistenza è osservabile solo dopo la prima fase. Non può essere usata come segnale all’ingresso.
5. **Quanto cambiare.** Sullo stato comune, una frazione intermedia supera entrambi gli estremi in 9 casi su 65 a posteriori. Senza margine, 18 scelte intermedie e un differenziale medio di −28,90 pb rispetto al cambio intero. Con margine, E seleziona 10 attese, 55 cambi pieni e nessuna quota intermedia. Le 4 attese utili evitano complessivamente 180 pb e le altre 6 sacrificano 713 pb, per −8,19 pb medi sulle 65 proposte. Negli ordinari il contributo è +2,89 pb. Il conto autonomo incontra situazioni diverse, con 13 attese su 80 proposte e 67 cambi pieni. In TR la scelta della quantità intermedia non spiega il miglioramento.

[Proposte](risultati/proposte.csv) · [Errori](risultati/errori.csv) · [Distribuzione](risultati/distribuzione.csv) · [Precisione dei panieri](risultati/precisione_panieri.csv) · [Scadenze](risultati/orizzonti.csv) · [Fasi](risultati/tempi.csv) · [Fasi sui panieri](risultati/tempi_panieri.csv) · [Quote](risultati/quote.csv)

## Robustezza e decisione

| TR | Ordinari Z / E / X | Stallo 2022–24 Z / E / X | CAGR Z / E / X |
|---|---|---|---|
| Base a una seduta | −5,25 / −2,12 / −2,12% | 319 / 366 / 314 | 39,41 / 39,10 / 40,21% |
| Base a due sedute | +0,04 / −0,16 / −0,16% | 355 / 355 / 355 | 34,78 / 34,31 / 34,70% |
| Stress a una seduta | −11,02 / −10,46 / −10,46% | 432 / 447 / 431 | 26,85 / 26,40 / 26,91% |
| Stress a due sedute | −8,67 / −7,89 / −7,89% | 432 / 432 / 432 | 21,68 / 21,53 / 21,68% |

In USA c1 le sedute di stallo nel triennio restano 292 con tutte e tre le regole e il CAGR è circa il 40,38%. In EU c1 passano da 287 a 336 con E, tornando a 287 con X. Il CAGR europeo scende dal 14,63% al 12,43% con E e al 14,54% con X. Sui [90 panieri](risultati/stallo_panieri.csv) c1 E raggiunge il taglio di 21 sedute in 3 casi, l’aumento di due punti negli ordinari in 9, la tutela dei mesi forti in 42 e i nove obiettivi insieme in un solo caso. Per [X](doppia/stallo.csv) i conteggi sono 4, 6, 40 e zero. I panieri non sono indipendenti.

Con ripartenza a gennaio 2024 E raggiunge il 59,23% di CAGR contro il 66,29% di Z. Sullo storico continuo senza il 2026 E arriva al 32,31% e Z al 32,86%. Le [bande simultanee](risultati/bande_c1_catalogo.csv) di E contro Z includono zero sui 36 e 82 mesi per tutte le lunghezze dei blocchi. Con sei mesi di blocco sono da −0,534 a +0,382 e da −0,247 a +0,209 punti di rendimento logaritmico medio mensile. Le serie brevi sono solo descrittive. X è esclusa dalle bande del piano iniziale.

[Audit](audit/README.md) su 3.072 conti, 5.229.280 saldi e 3.139.182 eseguiti senza discrepanze oltre tolleranza. [Replica delle stime](revisione/maturazione.csv) su 15.169 episodi e 106.183 scelte, 12.592 esiti valutabili con previsione a 21 sedute. I [384 conti supplementari](doppia/totali.csv) di X sono verificati nello stesso modo insieme ai controlli già conteggiati. I dati non dimostrano eseguibilità sul broker o disponibilità storica delle classificazioni. Resta necessario un periodo indipendente.

**Prossimo passo.** Congelare Z ed X per il confronto su date complete successive. Come ipotesi distinta, studiare il momento del riesame alla quinta seduta, con i soli dati osservabili allora e includendo il costo di un’eventuale seconda operazione. Misurare separatamente il rischio di perdere un rialzo iniziale e il vantaggio residuo. Verificare la disponibilità storica di flussi e composizioni prima di introdurli. Nessun aggiornamento della strategia operativa.
