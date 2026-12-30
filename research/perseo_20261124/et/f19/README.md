# F19 · Il costo di aspettare prima di cambiare ETF

30 dicembre 2026 · Chat Perseo «Ottimo procedi» dopo F18 · [Piano registrato prima delle simulazioni](https://github.com/AM1975MA/Test/blob/6b0fc2ecfb3ad24e33c8385c17df39a8d9674cae/research/perseo_20261124/et/f19/PIANO.md) · [Quadro completo](risultati/quadro.csv) · [Replica](REPLICA.md)

**Decisione. Conservare F13 Z come riferimento e F17 g in osservazione.** La regola principale F19 P migliora i mesi ordinari TR nello scenario base, ma non supera la verifica combinata. Il vantaggio cambia segno con una seduta in più di ritardo. Il calo massimo peggiora e il capitale finale simulato passa da 96.850 € a 79.122 € su 10.000 iniziali. Nessun ordine reale.

## Che cosa cambia su TR

Con c1, il risultato sui 22 mesi ordinari passa da −5,25% a +0,93%. I 6,17 punti di differenza si dividono in 4,96 dalle posizioni e dai proventi, 1,15 da minori costi e 0,07 dai prezzi di esecuzione. Il conto prevale in 13 mesi su 22. Aprile 2022 pesa molto. Togliendo a entrambi il mese di massimo vantaggio logaritmico restano 2,19 punti di beneficio. [Attribuzione](risultati/attribuzione.csv) · [Mesi](risultati/mesi_attribuiti.csv) · [Esclusione del mese più favorevole](risultati/dipendenza.csv).

I 22 sono mesi selezionati a consuntivo fra gennaio 2022 e novembre 2023. Luglio 2022 è forte su H e si esclude solo nella diagnostica. Nei 23 mesi continui si passa da +4,99% a +11,83%. I 44 ordinari su 47 iniziano a gennaio 2020 e terminano a novembre 2023. Includendo dicembre 2023 per la misura dello stallo, le sedute trascorse da almeno 63 sedute sotto il massimo salgono da 342 a 405. La pausa massima sull’intera storia passa da 497 a 592 giorni di calendario.

| TR c1 | 22 ordinari | 44 ordinari | 23 continui | Fattore forti / Z | ≥10% su 13 | CAGR | Calo max | Costi 22 | Eseguiti |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Z | −5,25% | +6,08% | +4,99% | 100,000% | 13 | +39,41% | −23,80% | 8,22% | 1.082 |
| g | −5,17% | +6,16% | +5,07% | 100,835% | 13 | +39,54% | −23,78% | 8,05% | 1.038 |
| R | −2,46% | +10,70% | +8,07% | 98,067% | 10 | +35,04% | −25,36% | 7,14% | 979 |
| D | −1,73% | +11,53% | +8,88% | 96,086% | 12 | +38,85% | −23,02% | 7,49% | 1.051 |
| C | −1,48% | +11,82% | +9,16% | 98,204% | 11 | +35,89% | −25,70% | 7,31% | 1.014 |
| I | −1,48% | +11,82% | +9,16% | 98,191% | 11 | +35,12% | −27,00% | 7,31% | 1.008 |
| F | −1,48% | +11,82% | +9,16% | 102,355% | 12 | +35,92% | −27,09% | 7,31% | 1.014 |
| W | −0,84% | +12,54% | +9,87% | 102,483% | 12 | +35,10% | −27,17% | 7,50% | 1.028 |
| A | +1,02% | +14,05% | +11,92% | 100,085% | 12 | +35,49% | −26,35% | 7,13% | 990 |
| P | +0,93% | +13,94% | +11,83% | 99,978% | 12 | +35,35% | −26,35% | 7,05% | 960 |

Sui 13 mesi forti di H il rendimento composto di Z è +803,19%, quello di P +803,00%. I fattori di capitale sono 9,0319 e 9,0300. L’apparente parità nasconde due problemi. Ad agosto 2025 si passa da +12,24% a +9,08% e si perde una soglia. Senza aprile 2026, il mese più favorevole alla differenza logaritmica sui forti, P rimane sotto di 38,13 punti cumulati. Il totale dei rialzi non misura i risultati negli altri mesi.

Dal 2024 in avanti il conto continuo P rende +216,87%, Z +317,52%. A giugno 2026 P perde il 4,37% mentre Z guadagna il 7,72%. Il problema precede questo episodio. Fino a dicembre 2025 il CAGR di P è 30,75% contro 32,86% di Z. Ripartendo da 10.000 a gennaio 2024 le due crescite annue sono 51,65% e 66,29%. [Rendimenti per anno](risultati/annuali.csv) · [Confronti mensili](risultati/mensili_c1.csv).

## I cinque controlli sul metodo

1. **Differenziale tra i due ETF.** R applica un rinvio meccanico di tre sedute dopo 12 eventi maturi. D sceglie in base al differenziale lordo tra il maggiore alleggerimento e il maggiore incremento, escluso l’indice. D porta il −2,46% di R a −1,73% nei 22. Sul periodo intero D ha il CAGR più vicino a Z tra le otto varianti. Perde comunque una soglia forte. L’azione rinvia l’intero riequilibrio ordinario, con gli stop attivi.
2. **Costo economico.** C usa il vantaggio netto fra due patrimoni a dieci aperture, partendo dal medesimo conto e con una sola deviazione. Migliora D di 0,26 punti nei 22, con un CAGR più basso e 11 soglie su 13. Nelle 66 occasioni interne valutabili su TR c1, il rinvio fisso di tre sedute risparmia in media 1,70 punti base di spese e perde 28,63 punti base netti per evento. Una minore spesa può accompagnarsi a un peggior prezzo di rientro o a una posizione meno redditizia.
3. **Memoria di ETF e settore.** I corregge l’errore fuori campione del modello globale per lo stesso ETF sul medesimo lato. F corregge l’errore residuo di I per settore o famiglia. Se coincidono entrambe le gambe, si contano due contributi. Su 66 decisioni con esito solo 14 uscite e 9 ingressi hanno un precedente in famiglia su un ETF diverso. C, I e F coincidono nei 22. L’errore quadratico medio in radice sul netto a tre sedute è 231 punti base per la media storica, 252 per il modello globale e 254 con le famiglie. Nei 22 le cifre corrispondenti sono 153, 150 e 149. L’informazione locale è scarsa. [Copertura](risultati/copertura.csv) · [Errori](risultati/errori.csv).
4. **Tutela dei grandi vincitori.** W raddoppia il valore del bersaglio netto positivo se il detenuto è già salito di almeno il 10% in 21 sedute, quello negativo se è il candidato a essere forte. Il peso della riga nella regressione rimane invariato. W guadagna 0,64 punti su F nei 22 e conserva il 102,48% del fattore composto di Z. Rimangono 12 soglie su 13 e il calo massimo raggiunge −27,17%.
5. **Quando intervenire.** A sceglie fra agire subito o rinviare di 1, 3 o 5 sedute. P aggiunge il filtro di g sui piccoli acquisti. A arriva a +1,02% nei 22, P a +0,93%. Il filtro riduce gli eseguiti di altri 30 ma non migliora il rendimento. Sul conto continuo P rinvia 61 volte su 79 occasioni. Sceglie 21 volte una seduta, 13 volte tre e 27 volte cinque. La durata media passa da 3,20 programmate a 3,02 effettive. Nei 22 la spesa simulata scende da 1.234 € a 1.094 €, su patrimoni diversi. [Attese](risultati/attese.csv) · [Passaggi tra regole](risultati/fattori.csv).

### Il modello sa scegliere la data?

Per isolare il momento scelto si confronta A con la media esatta delle assegnazioni casuali delle stesse durate entro anno e finestra. È una diagnosi aggiuntiva successiva ai primi risultati TR. Si usano i rami interni sullo stesso percorso Z con una deviazione alla volta. Questi esiti possono sovrapporsi e non si sommano come rendimenti di un conto. Le azioni realizzate da P possono differire perché il suo stato evolve.

Sui 25 cambi ricadenti nei 22 ordinari, A aggiunge in media 24,29 punti base rispetto al cambio immediato. Una distribuzione casuale delle stesse durate ne aggiungerebbe 22,19. Il contributo della scelta delle date è solo 2,10 punti base. Dal 2024, su 33 eventi, A ne rinvia 31. Perde 79,11 punti base per evento contro 38,86 a parità di frequenze casuali. Sull’intero periodo la differenza di scelta è −21,78 punti base. L’attesa fissa di una seduta vale +16,82 punti base per evento, ma appena +1,08 escludendo il 2026. Non si introduce una nuova regola sulla base di questa lettura. [Durate](risultati/durate.csv) · [Panieri](risultati/durate_panieri.csv) · [Azioni appaiate](risultati/deviazioni.csv).

Dal 2024 la differenza di scelta di A rispetto all’assegnazione casuale delle stesse durate è negativa anche negli USA (−13,52 punti base per evento) e in EU (−12,90). Nei panieri c1 solo 11 TR, 4 USA e 6 EU su 30 per area presentano un contributo positivo della scelta del momento. Le frequenze annue effettive sono note solo a posteriori e servono qui come confronto descrittivo.

## Mercati, costi e ritardo

L’ultima coppia di colonne indica quanti criteri su dieci supera P. Gli ordinari usano le date locali di H. Il fattore dei rialzi è il rapporto tra patrimoni composti sulle stesse date forti. La differenza di costi è P meno Z sulla somma delle spese mensili normalizzate per il capitale a inizio mese. Non equivale alla percentuale di capitale iniziale consumata.

| Mercato | Mesi | Z ordinari | P ordinari | Z CAGR | P CAGR | Fattore P/Z | P ≥10% | Δ costi 82 pp | vs Z | vs g |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TR c1 | 22 | −5,25% | +0,93% | +39,41% | +35,35% | 99,98% | 12/13 | −1,54 | 4 | 4 |
| TR c2 | 22 | +0,04% | −0,66% | +34,78% | +32,25% | 95,10% | 11/13 | −1,18 | 4 | 4 |
| TR s1 | 22 | −11,02% | −14,88% | +26,85% | +22,00% | 97,57% | 9/13 | −2,36 | 3 | 3 |
| TR s2 | 22 | −8,67% | −11,98% | +21,68% | +20,07% | 97,00% | 8/13 | −2,60 | 3 | 3 |
| USA c1 | 23 | +34,15% | +51,98% | +40,38% | +40,48% | 85,91% | 8/10 | −0,81 | 6 | 6 |
| USA c2 | 23 | +31,17% | +38,03% | +36,19% | +34,90% | 92,76% | 8/10 | −0,82 | 7 | 7 |
| USA s1 | 23 | +22,61% | +39,65% | +33,77% | +33,98% | 85,90% | 8/10 | −1,31 | 8 | 8 |
| USA s2 | 23 | +19,36% | +27,46% | +29,37% | +28,94% | 92,90% | 7/10 | −1,27 | 7 | 7 |
| EU c1 | 20 | −8,05% | −5,44% | +14,63% | +12,80% | 95,07% | 3/6 | −0,62 | 6 | 6 |
| EU c2 | 20 | −8,67% | −10,88% | +16,48% | +13,81% | 99,42% | 4/6 | −0,35 | 3 | 3 |
| EU s1 | 20 | −13,88% | −13,48% | +7,18% | +5,26% | 94,34% | 2/6 | −0,63 | 4 | 4 |
| EU s2 | 20 | −15,80% | −17,50% | +9,17% | +7,98% | 98,81% | 2/6 | −0,63 | 3 | 3 |

c1 e c2 applicano un ritardo di una e due sedute, limite del 10% sui volumi, 15 punti base per lato, altri 10 sugli stop e un’unità monetaria per eseguito. s1 e s2 usano lo stesso modello del rispettivo ritardo, limite dell’1%, 30 punti base per lato e 50 extra sugli stop. Capitale 10.000 € su TR ed EU e 10.000 $ su USA, quote intere e imposte escluse. [c2](risultati/mensili_c2.csv) · [s1](risultati/mensili_s1.csv) · [s2](risultati/mensili_s2.csv).

Nello scenario c1 gli USA migliorano negli ordinari recenti ma conservano solo l’85,91% del fattore composto dei rialzi. L’EU recupera 2,61 punti sui 20 ordinari locali e ne perde 2,86 sui 42 iniziali. Senza il 2026 il CAGR passa dal 35,10% di Z al 38,65% di P negli USA e dal 14,21% al 10,98% in EU. Il dato europeo richiede prudenza anche sul confronto più breve.

## Tenuta sui 90 panieri

| Confronto | Ordinari migliori | Forti salvi | Entrambi | Costi ridotti | 10 su 10 | Δ mediana ordinari | Δ mediana CAGR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| c1 vs Z | 50 | 26 | 14 | 90 | 6 | 1,30 | 0,02 |
| c1 vs g | 48 | 23 | 13 | 87 | 6 | 0,92 | −0,12 |
| c2 vs Z | 36 | 10 | 4 | 87 | 2 | −1,36 | −0,64 |
| c2 vs g | 36 | 13 | 5 | 77 | 1 | −1,43 | −0,66 |
| s1 vs Z | 48 | 20 | 9 | 88 | 5 | 0,32 | −0,12 |
| s1 vs g | 48 | 17 | 8 | 87 | 4 | 0,09 | −0,13 |
| s2 vs Z | 32 | 8 | 2 | 88 | 1 | −0,86 | −0,80 |
| s2 vs g | 30 | 16 | 5 | 75 | 1 | −1,12 | −0,87 |

Le prime cinque misure sono conteggi su 90. Le due differenze mediane sono punti percentuali. Per superare il confronto occorre migliorare gli ordinari in entrambe le finestre, mantenere fattore e numero dei rialzi, CAGR, calo massimo, durata della pausa e stallo iniziale, e ridurre i costi normalizzati su entrambe le finestre di spesa. Le metà sono correlate. [Risultati per area](risultati/panieri.csv) · [Risultati congiunti](risultati/panieri90.csv).

In c1 P riduce entrambi i costi in 90 panieri su 90, migliora gli ordinari recenti in 50 e conserva numero e fattore dei rialzi in 26. L’intersezione è di 14 panieri. Supera tutti i criteri rispetto a Z in 6 casi, contro 20 per g. In c2 i 6 diventano 2.

### Incertezza sul vantaggio dei 22

Differenza logaritmica mensile P meno Z su TR c1, moltiplicata per 100. Intervalli simultanei al 95% da 10.000 ricampionamenti appaiati per blocchi circolari. Ogni famiglia contiene 96 confronti entro scenario, finestra e dimensione del blocco. Le medie dei 30 panieri usano le date disponibili per ciascun mese.

| Blocco | Media | Limite inf. | Limite sup. | p corretta |
| --- | ---: | ---: | ---: | ---: |
| 3 | 0,287 | −0,562 | 1,136 | 0,9499 |
| 6 | 0,287 | −0,609 | 1,183 | 0,9473 |
| 12 | 0,287 | −0,485 | 1,059 | 0,8610 |

Tutti e tre gli intervalli includono zero. Il vantaggio osservato non è confermato da questo controllo. [Bande del catalogo](risultati/bande_c1_catalogo.csv) · [Medie dei 30 panieri](risultati/bande_c1_media30.csv). Le altre esecuzioni sono nella stessa cartella. Il riuso dello storico fra versioni rimane un limite anche dopo la selezione annidata.

## Verifiche e decisione di riesame

Il walk-forward aggiorna ogni mese le stime su esiti conclusi da almeno cinque sedute. Si usano i soli eventi interni di Z per ciascuna composizione e ritardo, senza adattamento ai saldi esterni. Dopo le prime 12 osservazioni, si sceglie tra media e tre regressioni Ridge sulle ultime 48 previsioni interne concluse, con minimo otto. Le correzioni locali possono rimanere disattivate. Il piano di base Z e il filtro g provengono dai rispettivi archivi congelati. I mesi forti di H sono etichette assegnate solo per le misure a consuntivo.

[Verifica dei conti](audit/README.md) su 3.840 percorsi, 6.536.600 saldi e 4.036.808 eseguiti. Scarto massimo 8,73e-11 unità monetarie. Gli stop durante le attese sono 4.549. Il collaudo ha rilevato 105 anomalie inserite. [Replica delle stime e delle decisioni](revisione/README.md). La seconda implementazione ha controllato 15.249 episodi, 13.004 previsioni interne concluse e 242.042 decisioni su 3.072 percorsi delle regole in prova, senza divergenze. Ha riprodotto il vantaggio netto su 411 casi direttamente confrontabili. Le altre 768 traiettorie sono i due riferimenti.

Nell’EU si osservano 11 episodi con almeno un’apertura imputata al terzo giorno nel marzo 2026, uno sul catalogo e dieci sulle metà. Il bersaglio lordo D dipende direttamente da tale apertura. Togliendo gli episodi dalla sua stima a parità di stato del conto si osservano zero cambi di decisione sul catalogo e sei nella sola metà 01A, tre in c1 e tre in s1. Il controllo non ricostruisce le traiettorie che ne sarebbero seguite. [Sensibilità EU](risultati/sensibilita_eu.csv).

Il pannello storico resta quello congelato di F18, con valutazione finale il 2 novembre 2026. [Alfy 01F](../alfy/f01/README.md) segnala revisioni e instabilità nel 2026, soprattutto in Europa. Le famiglie statiche, gli strumenti cessati, i volumi e la disponibilità dei dati a ciascuna data rimangono da certificare. Il ramo sperimentale Alfy è separato. Gli otto giorni di soli prezzi successivi non completano un altro mese simulabile. Rimane aperta la prova su periodi nuovi di Z, g e P di F18 già congelati. F19 P rimane una prova diagnostica separata.

**Prossima priorità.** Prima di introdurre altre variabili, misurare se il modello sa astenersi quando nessuna durata batte il cambio immediato e la media storica con sufficiente margine dopo i costi. Fissare il criterio sugli errori interni, confrontarlo con lo stesso numero di rinvii distribuiti casualmente e controllare tutte le durate senza scegliere a posteriori il periodo favorevole. Mantenere invariati i riferimenti e la verifica indipendente.

Archivio privato Perseo_F19.zip, grafico Perseo_F19_log.png e rapporto interattivo Perseo_F19.html nella cartella ETF. [Impronte del calcolo privato](privati.sha256).
