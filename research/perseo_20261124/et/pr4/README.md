# Perseo ETF · G6B con il limite di volume all’1%

**WB combina i pesi di G6B con la scelta di ETF più liquidi di G3-W.** Su TR con due sedute di ritardo e volume all’1% porta i 22 mesi difficili al +2,67%, i 47 al +11,82% e i 13 rialzi al +405,26%. È la prima variante da verificare accanto a G6B. Due sostituzioni sono decisive per raggiungere insieme gli obiettivi.

## Il confronto richiesto

10.000 € simulati dal 2 gennaio 2020 all’apertura del 2 novembre 2026. Scenario v2, esecuzione alla seconda apertura utile secondo il calendario del simulatore, quantità intere e limite dell’1% per strumento e seduta. Rendimenti composti dopo i costi ipotizzati, prima delle imposte. I saldi comprendono le quote ancora detenute.

| Strategia | 22 difficili | Altri 47 | 13 forti | Saldo finale | Calo massimo |
|---|---:|---:|---:|---:|---:|
| G6B | −1,74% | +7,55% | +359,28% | 48.540 € | −25,63% |
| RQK | −5,64% | +7,66% | +360,05% | 46.737 € | −25,00% |
| G3-W | +0,13% | −1,99% | +434,57% | 52.460 € | −25,28% |
| **WB** | **+2,67%** | **+11,82%** | **+405,26%** | **58.006 €** | **−24,90%** |
| WB2 · verifica | +2,70% | +11,42% | +408,27% | 58.163 € | −24,91% |

**Rispetto a G6B**, WB guadagna 4,40 punti sui 22 e 4,27 punti sui 47. I 69 mesi insieme salgono dal +5,69% al +14,81%. Il fattore di crescita dei 13 aumenta del 10,01%. Il saldo sale di 9.467 € rispetto a G6B, di 11.270 € rispetto a RQK e di 5.547 € rispetto a W, al netto degli arrotondamenti. W da solo rimane superiore sui 13.

**Il risultato dei 22 migliora in 20 mesi su 22** rispetto a G6B, con 11 rendimenti positivi come prima. Sui 47 il vantaggio è meno diffuso. WB supera G6B in 17 mesi, rimane sotto in 26 e pareggia in 4. Dal 2024 guadagna 4,27 punti in questo gruppo. Il 2024 da solo spiega più dell’intero vantaggio logaritmico sui 47. [Conti TR](out/TR.csv) · [Contributi annuali](out/anni.csv)

**Perché RQK perde terreno.** Sui 22, con il solo filtro K sui piccoli incrementi G6B passa da −1,74% a −0,84%. Con il solo rinvio RQ scende a −6,11%. Assieme arrivano a −5,64%. Condizionare il rinvio alla possibilità di cedere l’intera posizione in una seduta in base alla mediana nota recupera parte della perdita, ma i 22 rimangono a −2,12%. Le interazioni dipendono anche dagli ordini successivi.

## Quali strategie erano già più forti

Ho confrontato 50 serie, 46 percorsi patrimoniali distinti su TR v2. Il confronto copre le famiglie recuperate con vincoli allineabili. Non è un censimento di ogni simulazione storica Perseo. I risultati storici su calendari diversi o senza limite di volume non entrano nella classifica.

| Precedente | 22 difficili | Altri 47 | 13 forti | Saldo |
|---|---:|---:|---:|---:|
| F13 Z | −3,42% | −3,59% | +397,00% | 46.277 € |
| I150 | −1,66% | +6,16% | +365,03% | 48.553 € |
| G3-W | +0,13% | −1,99% | +434,57% | 52.460 € |
| F26-B | +8,88% | −2,09% | +354,12% | 48.412 € |
| F26-F | +12,35% | −2,09% | +339,90% | 48.387 € |
| F26-L | +13,45% | −2,81% | +285,22% | 42.477 € |

**G3-W era più forte per saldo e picchi.** I150 batteva G6B di appena 13,04 € a parità di condizioni. F26-B, F26-F e F26-L erano molto più efficaci nei 22 mesi, perdendo terreno nei 47. Nessuno dei 46 percorsi raggiungeva entrambi gli obiettivi. F26-B è distinta da G6B. [Prime 42 serie](out/storico.csv) · [Famiglia F26](out/f26.csv)

Tre combinazioni superano i criteri su TR v2. W con i pesi I150 raggiunge 56.305 €, W con G6B e K arriva a 57.533 € e WB a 58.006 €. Nel confronto aggiuntivo il piano di F26-F con G6B porta i 22 a +6,27% e i 47 a +7,87%, sacrificando però il 6,44% del fattore dei 13. Il limite di ricerca era il 2%. Si conserva WB, più semplice della combinazione con K.

## Come funziona WB e cosa cambia nelle vendite

G6B porta le quote indice di Z dallo 0%, 25%, 50%, 75% allo 0%, 0%, 75%, 100%, entro l’esposizione disponibile. All’ingresso W controlla se l’1% della mediana dei volumi al prezzo precedente basta per eseguire l’importo stimato. Quando è insufficiente, cerca nello stesso catalogo un sostituto che copra l’importo e abbia almeno il doppio della capacità. Servono 63 intervalli completi, correlazione almeno 0,90 e scarto quadratico medio entro metà della volatilità dell’originale. Fra gli idonei sceglie lo scarto più basso. Restano i pesi G6B, la gestione della cassa e gli stop.

| Indicatore TR v2 | G6B | RQK | WB |
|---|---:|---:|---:|
| Eseguiti simulati | 1.634 | 1.511 | 1.403 |
| Sedute con vendita ordinaria incompleta | 410 | 394 | 329 |
| Episodi consecutivi per titolo | 83 | 82 | 63 |
| Episodi di almeno 5 sedute | 32 | 30 | 23 |
| Episodio più lungo in sedute | 44 | 44 | 45 |
| Sedute con vendite e acquisti incompleti | 335 | 297 | 264 |
| Cassa media disponibile | 20,81% | 21,78% | 20,22% |
| Sedute di stallo nel 2022–24 | 365 | 373 | 297 |

WB riduce il numero di ritardi ma l’episodio peggiore dura una seduta in più. Un episodio termina anche se cambia il piano. I giorni di stallo contano dal 63º giorno consecutivo sotto il massimo. Le spese monetarie salgono da 5.694 a 5.968 € mentre la somma dei costi in rapporto al patrimonio giornaliero scende da 2.856 a 2.676 punti base. [Vendite incomplete](out/attese.csv)

**Controllo sul conto di riferimento.** WB applica sempre il limite dell’1% e le due sedute in v2. Per stimare il bisogno all’ingresso, W storico usa il patrimonio precedente di Z c1 simulato in parallelo e il piano Z. WZ2 usa invece il patrimonio di Z v2 e raggiunge 58.160 €. WB2 stima anche il fabbisogno con piano e patrimonio di G6B v2. I sostituti passano da 31 a 27 e il saldo a 58.163 €. Sono verifiche aggiunte dopo il confronto primario. [Piano della verifica](OMBRA.md) · [Risultati](out/ombra.csv)

## Due sostituzioni determinanti

Ogni omissione elimina una sola sostituzione di WB, mantenendo le altre e ricalcolando l’intero conto. In 29 casi su 31 i criteri restano soddisfatti. In tutti i casi il saldo rimane superiore a G6B. Le date indicate sono quelle dei piani.

| Prova su WB | 22 difficili | Altri 47 | Saldo |
|---|---:|---:|---:|
| Tutte le sostituzioni | +2,67% | +11,82% | 58.006 € |
| Senza il 9 febbraio 2023 | −0,34% | +11,29% | 56.584 € |
| Senza il 4 settembre 2024 | +2,67% | +5,56% | 52.225 € |
| Senza entrambe | −0,34% | +5,08% | 50.879 € |

I due cambi insieme spiegano circa il 75% del margine finale su G6B. L’esclusione congiunta lascia +4,82% di saldo relativo. Anche per WB2 la stessa prova lascia +5,01%, ma i due obiettivi mensili vengono meno. La rimozione è una diagnosi retrospettiva. [31 omissioni](out/omissioni.csv) · [Rimozione congiunta](out/congiunte.csv)

**La liquidità spiega solo una parte del guadagno.** Appena 3 sostituzioni su 31 sono all’interno del medesimo gruppo W17. Sui due casi decisivi ho simulato anche lo scambio delle quantità negoziabili fra i due strumenti, mantenendo i rispettivi prezzi. Nel primo il modello attribuisce circa 454 € alla capienza e 968 € al cambio di strumento. Nel secondo 4.841 € alla capienza e 940 € al cambio di strumento. Sono effetti sul saldo finale con tutte le conseguenze successive. Le quattro celle sono una stima ipotetica e i contributi di episodi separati non si sommano. [Metodo](CAPIENZA.md) · [Attribuzione](out/capienza.csv)

## Quanto regge il vantaggio

| WB rispetto a G6B | 22 di WB | 47 di WB | Scarto del saldo |
|---|---:|---:|---:|
| TR · due aperture, 1% | +2,67% | +11,82% | +19,50% |
| TR · una apertura, 1% | −2,02% | +9,23% | +14,66% |
| TR · due aperture, 1% e costi alti | −1,91% | −2,41% | +17,45% |
| TR · due aperture, 10% | +3,90% | +32,10% | +2,26% |
| TR · una apertura, 10% | −3,45% | +28,17% | −1,88% |
| USA · due aperture, 1% | +33,90% | +167,34% | +2,25% |
| Europa · due aperture, 1% | +11,05% | +58,67% | +12,27% |

Su 30 metà sovrapposte di TR il saldo cresce in 23, con variazione mediana +3,04%. I 22 migliorano in 25, i 47 in 13. Solo un sottoinsieme raggiunge tutti i criteri. Anche G6B aveva i 22 positivi in una sola metà. Negli USA migliorano 9 saldi con 21 parità, in Europa 21. Gli intervalli simultanei al 95% della variazione finale di WB rispetto a G6B includono lo zero. Da −5,99% a +51,90% per sei confronti e da −7,50% a +54,39% per dieci. Le bande descrivono l’incertezza del campione già studiato. [Metà dei cataloghi](out/meta.csv) · [Intervalli](out/blocchi.csv) · [Sensibilità a 12 confronti](out/banda12.csv)

**Decisione.** Tenere G6B come base, WB come prima variante di ricerca e WB2 come controllo a vincoli allineati. RQK rimane il confronto al 10%. Confrontare su nuove date i sostituti entro la stessa esposizione economica e quelli che la cambiano, separando capienza, inseguimento del rendimento e residui di vendita. A parità di regola, verificare soprattutto i 47 e i costi. Mancano contabili reali contemporanee TR. Nessun aggiornamento operativo.

## Come leggere la prova

Gli 82 mesi sono ripartiti come in PR3. I 13 forti sono i mesi di H TR c1 con rendimento almeno del 10%. I 22 vanno da gennaio 2022 a novembre 2023 escluso luglio 2022. I 47 sono il complemento. Le etichette sono retrospettive e non entrano nelle previsioni. I rendimenti dei gruppi si compongono moltiplicando i fattori di crescita. Per il confronto principale si richiedono 22 positivi, 47 sopra G6B e RQK, saldo sopra G6B e perdita relativa sul fattore dei 13 entro il 2%, con recupero logaritmico almeno triplo sui 69 in caso di rinuncia.

Il limite è applicato sul minore tra la mediana delle 20 sedute precedenti e il volume finale del giorno. Il secondo è usato solo per simulare l’esecuzione. Costi di 1 unità per eseguito più 15 punti base e scarto protettivo di 10 punti base. Sotto stress le componenti variabili salgono a 30 e 50 punti base. Sono stati eseguiti 270 conti completi e 8.100 su sottocataloghi. Il controllo TradingCalc 2.17.0 su 15 serie anonime di 1.741 rendimenti giornalieri ha confermato le cinque misure contabili e di rischio entro 2 × 10⁻¹⁵. [Verifica](out/tc.csv)

[Piano iniziale](https://github.com/AM1975MA/Test/blob/0157e85f54467693c0a70789ebe409cb6fea8073/research/perseo_20261124/et/pr4/PIANO.md) · [Estensione F26-F](TRASFERIMENTO.md) · [Conti USA](out/USA.csv) · [Conti EU](out/EU.csv) · [Replica e limiti](REPLICA.md)
