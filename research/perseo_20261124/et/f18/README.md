# F18 · Apprendimento nel paniere liquido e costo dei rialzi persi

30 dicembre 2026 · Perseo ETF · [Piano iniziale](https://github.com/AM1975MA/Test/blob/9756445bc8847dbba909be8fa3448d3d973a0095/research/perseo_20261124/et/f18/PIANO.md) · [Quadro dei due blocchi](insieme_quadro.csv) · [Replica](REPLICA.md) · [Grafico e archivio privato](#controlli-e-replica)

**Conservare F13 Z come riferimento.** F17 g resta in osservazione. La ricomposizione principale P scende al −6,73% nei 22 mesi ordinari e conserva 11 rialzi su 13. La memoria breve B recupera 2,88 punti nei 22, con costi maggiori e un fattore composto nei 13 mesi eccezionali inferiore del 9,20%. Con due sedute di ritardo B perde anche il vantaggio ordinario. La prova non autorizza cambi operativi.

## Lettura dei risultati TR

10.000 € iniziali, costi simulati inclusi, imposte escluse. Scenario base c1 con una seduta di ritardo. I mesi forti sono quelli in cui il nucleo H c1 ha guadagnato almeno il 10%. Le stesse date sono mantenute per ogni variante di quel paniere. Sono note solo a posteriori. I 22 ordinari escludono luglio 2022 dall’intervallo gennaio 2022 – novembre 2023. I 44 ordinari partono da gennaio 2020 e terminano a novembre 2023. CAGR e calo usano tutti gli 82 mesi. Il rapporto dei fattori confronta i prodotti dei moltiplicatori mensili di ciascuna regola e di Z nei 13 mesi forti.

| Regola | 22 ord. | 23 consecutivi | 44 ord. | Costi 22 | Rialzi ≥10% | Fattore / Z | CAGR | Calo max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Z · controllo | −5,25% | +4,99% | +6,08% | 1.234 € | 13 | 100,00% | 39,41% | −23,80% |
| g · F17 | −5,17% | +5,07% | +6,16% | 1.210 € | 13 | 100,83% | 39,54% | −23,78% |
| L · memoria lunga | −6,79% | +4,08% | +2,70% | 1.250 € | 12 | 87,44% | 37,03% | −23,03% |
| B · memoria breve | −2,37% | +8,90% | +7,22% | 1.277 € | 12 | 90,80% | 38,90% | −22,52% |
| M · memoria adattiva | −4,49% | +6,52% | +5,23% | 1.260 € | 12 | 90,77% | 38,85% | −22,95% |
| S · scelta condizionata | −6,97% | +3,08% | +4,15% | 1.245 € | 12 | 94,28% | 39,58% | −22,82% |
| E · solo esposizione | −5,22% | +0,41% | +6,11% | 1.090 € | 12 | 92,91% | 37,98% | −23,74% |
| **P · principale** | **−6,73%** | **−1,19%** | **+4,41%** | **1.104 €** | **11** | **86,94%** | **37,90%** | **−22,99%** |

Il capitale finale simulato è 96.850 € con Z, 97.458 € con g, 94.457 € con B e 89.899 € con P. Nella ripartenza a gennaio 2024 con apprendimento preservato il CAGR è rispettivamente 66,29%, 62,84%, 63,82% e 64,41%. [Annuali fino a ottobre 2026](insieme_annuali.csv) · [Mesi](insieme_mensili_c1.csv).

## 1. Quante opportunità c’erano

Nei 22 mesi ordinari TR sono disponibili 3.034 osservazioni ETF-mese con entrambi gli estremi di prezzo, circa 138 candidati al mese. Il 47,2% è positivo nella media delle quote mensili. La mediana mensile media è −0,70%, il 90° percentile medio è +2,54%. Si tratta di obiettivi lordi tra la terza apertura e la prima del mese successivo. Il percentile descrive la distribuzione osservata, senza dire quali ETF fosse possibile riconoscere prima. Il primo della graduatoria M rende in media −1,19% contro −0,63% del riferimento sugli stessi tratti. Lo batte 12 volte su 22, ma perde in media 0,56 punti. [Opportunità per mese](risultati/opportunita.csv) · [Graduatorie](risultati/graduatoria.csv).

## 2. Scelta, esposizione, esecuzione

Il riferimento di mercato ricostruito alle aperture per le 22 finestre complete perde il 9,31%, senza costi. Per Z il diverso ammontare investito aggiunge 0,96 punti e la scelta degli ETF rispetto al mercato aggiunge 14,46 punti. Il passaggio dal prezzo di apertura ai prezzi effettivi degli stop sottrae 3,45 punti, di cui 0,08 di slittamento. Le commissioni sottraggono 7,91 punti. La somma prima degli arrotondamenti restituisce −5,25%. La componente stop misura lo scarto di esecuzione rispetto all’apertura. Non stima l’effetto di rimuovere la protezione.

La scomposizione giornaliera confronta i capitali finali del conto e del mercato. Ogni differenziale di rendimento è ponderato per la crescita del conto prima della seduta e quella dell’indice dopo la seduta. In F17 il collegamento dei contributi usa il solo capitale di inizio mese e produce −7,56 punti di commissioni sullo stesso flusso di 1.233,86 €. Le due convenzioni rispondono a domande diverse. Per il confronto dei dieci criteri continua a valere il costo diviso per il capitale iniziale di ogni mese. [Attribuzione](risultati/attribuzione.csv).

Il confronto tra conti cambiando una decisione per volta mostra da dove viene il peggioramento di P nei 22. Cambiare il secondo ETF con fiducia (S−Z) costa 1,72 punti. Dimezzare la parte attiva senza fiducia e con indice in calo (E−Z) aggiunge 0,03 punti. L’interazione residua P−S−E+Z aggiunge 0,21 punti. Totale −1,49 punti prima degli arrotondamenti. [Confronti fattoriali](insieme_fattori.csv).

In giugno 2022 P riduce la perdita di Z dal −10,06% al −5,06%. In luglio raccoglie +5,94% contro +10,80%. Nei due mesi insieme P fa +0,58% contro −0,34%. Sui 23 consecutivi è invece in perdita. In agosto 2026 la sostituzione del secondo ETF porta S al +8,28% contro +12,59% di Z. Sono due cause distinte di rinuncia ai rialzi. E riduce la pausa massima da 497 a 348 giorni, ma scende al +0,41% nei 23 consecutivi.

## 3. Quando la classifica smette di distinguere gli ETF

Nelle 30 previsioni disponibili dei 44 ordinari iniziali la correlazione media di Spearman tra punteggio M ed esito è −0,010. Nei 22 è −0,042 e nei 25 ordinari dal 2024 è +0,057. La differenza fra periodi resta visibile togliendo i rialzi eccezionali. Nei mesi forti con previsione disponibile la media è +0,125 su 11 casi. Negli USA e in EU le correlazioni delle rispettive finestre ordinarie brevi sono −0,092 e +0,106. Il deterioramento non è uniforme. [Periodi](risultati/periodi.csv).

Su TR la fiducia si attiva in soli quattro dei 22 mesi, tutti consecutivi da agosto a novembre 2022. In quelle quattro occasioni il capolista rende mediamente −3,29%, il secondo ETF previsto da Z +0,74%. La sostituzione vince solo in agosto. Negli ordinari dal 2024 la fiducia compare in 24 mesi su 25. Una buona media sull’intero campione maschera quindi un problema di tempismo. [Decisioni](risultati/azioni.csv) · [Primo cambio di ciascun mese](risultati/sostituzioni.csv).

## 4. Come cambia la memoria

Ogni mese si riaddestrano due regressioni Ridge sulle nove variabili storiche di F08 per la parte densa dell’universo che supera il filtro F14. Il filtro usa il controvalore medio alle aperture e non coincide con ADV21 calcolato alle chiusure in Alfy. Una regressione conserva la storia a pesi uguali, l’altra usa un’emivita di sei mesi. Si sceglie sullo storico interno di previsioni mature in base a qualità e stabilità del rango. Gli esiti vengono utilizzati soltanto dopo la fine del mese bersaglio e cinque sedute di embargo. I conti esterni proseguono senza trasferire capitale tra modelli. Z e g restano congelate.

M sceglie B in 12 dei 22 mesi. L’incremento di M su Z scende da +0,75 a −0,98 punti togliendo aprile 2023. Per B si passa da +2,88 a +1,24 punti. B porta i costi da 1.234 € a 1.277 € e peggiora gli altri tre scenari. Nei rialzi di dicembre 2023, febbraio 2026 e agosto 2026 B ottiene rispettivamente +37,47%, +19,05% e +8,26% contro +45,64%, +25,06% e +12,59% di Z. Contare i soli superamenti del 10% sottostima il costo delle rinunce. [Dipendenza dal mese](insieme_dipendenza.csv).

### Approfondimento sul secondo ETF

Il [riesame](https://github.com/AM1975MA/Test/blob/0accf246913c8f2632ed4594826c753a77269022/research/perseo_20261124/et/f18/RIESAME.md) successivo alle prove rileva che il capolista di M supera il secondo ETF di Z solo 6 volte su 22. In 18 date il secondo di Z non appartiene alla sezione classificata. Confronto a quantità costanti sulla prima sostituzione programmata con quota attiva positiva, senza stop o costi. Lo scarto lordo medio è −3,05 punti. I rendimenti dei conti possono avere segno diverso perché cambiano pesi, durata, stop e altri ordini. [Confronto diretto](risultati/contro_secondo.csv).

Il [supplemento esplorativo](https://github.com/AM1975MA/Test/blob/79897c42c5529ea766c11b32e82db581c6df938a/research/perseo_20261124/et/f18/COMPARABILI.md) vieta il cambio se al secondo ETF manca un punteggio. Il corrispettivo b di B passa al −4,35% nei 22 e al 95,88% del fattore composto dei rialzi. Il CAGR sale al 39,58%, con calo massimo −24,70%. Le varianti m, s e p chiudono i 22 a −5,12%, −6,32% e −6,30%. p conserva 11 rialzi e l’87,08% del fattore. Nel verificatore del supplemento la scelta di m richiede il confronto con la memoria lunga dopo lo stesso veto sul secondo titolo. Il controllo originario assumeva L senza tale veto. La verifica adattata e la ricostruzione delle decisioni dai punteggi coincidono. Nessun aggiustamento dei risultati delle simulazioni.

## 5. Confronti e verifica indipendente aperta

| Catalogo c1 | Ordinari locali | Z | g | B | P | p | Fattore P / Z | P migliora gli ordinari nelle 30 metà | P supera 10 criteri |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TR | 22 | −5,25% | −5,17% | −2,37% | −6,73% | −6,30% | 86,94% | 26 | 0 |
| USA | 23 | +34,15% | +34,37% | +21,99% | +27,81% | +27,81% | 93,45% | 14 | 1 |
| EU | 20 | −8,05% | −7,87% | −8,51% | −6,92% | −7,18% | 95,24% | 24 | 1 |

Sui 90 panieri P migliora gli ordinari in 64, preserva numero e fattore dei rialzi in 7, soddisfa entrambe le richieste in 4 e tutti i criteri in 2. Per p i conteggi sono 64, 17, 11 e 8. Su TR nessuna delle dieci nuove regole supera tutti i criteri in alcuna delle 30 metà. Le metà sono sovrapposte tra coppie e condividono le date. [Per area](insieme_panieri.csv) · [Totali](panieri90.csv).

| 22 ordinari TR | Z | B | P |
|---|---:|---:|---:|
| c1 · una seduta | −5,25% | −2,37% | −6,73% |
| c2 · due sedute | +0,04% | −1,39% | −5,25% |
| s1 · stress, una seduta | −11,02% | −11,93% | −13,63% |
| s2 · stress, due sedute | −8,67% | −10,66% | −12,14% |

Finestre e costi sono descritti nel piano. Per TR c1 nessuno dei differenziali dei 22 nel blocco principale ha una banda simultanea al 95% che escluda zero. Su blocchi da sei mesi B−Z vale +0,136 punti logaritmici medi mensili, con banda da −0,399 a +0,671. P−Z vale −0,072 con banda da −1,009 a +0,866. I 10.000 ricampionamenti circolari appaiati per blocchi di 3, 6 e 12 mesi correggono 72 confronti per finestra e scenario in ciascun blocco di ricerca, incluse due repliche nel supplemento. Non correggono l’intera esplorazione precedente. [Bande principali](risultati/bande_c1_catalogo.csv) · [Bande del supplemento](comparabili/risultati/bande_c1_catalogo.csv).

**Controllo parziale, 2–12 novembre 2026.** A posizioni residue ferme, sui soli prezzi di apertura, senza nuovi ordini, stop o distribuzioni, TR c1 registra Z −0,0541%, g −0,0561%, P −0,0497%. Per USA sono −0,0062%, −0,0062%, +0,8396% e per EU −0,2909%, −0,2814%, −0,2334%. Allineamento iniziale e otto sedute successive verificati su tutte le composizioni, anche negli altri scenari. Prezzi nello stesso archivio storico, finestra breve e piani assenti. Questi dati non convalidano la strategia. [Cataloghi](risultati/novembre.csv) · [Panieri](risultati/novembre_panieri.csv).

Per la conferma restano congelati Z, g e P. Primo anno completo successivo alla registrazione, gennaio–dicembre 2027, con esiti registrati prima di ogni aggiornamento, stessi controlli su costi, opportunità e rialzi. I dati dovranno includere universi, eventi, segnali, volumi ed esecuzioni datati e coerenti. I limiti documentati in [Alfy 01E](../alfy/e01/README.md) restano aperti, inclusi strumenti cessati e disponibilità storica su TR. Il ramo Alfy sperimentale resta separato. Nessun ordine reale.

## Controlli e replica

Riconciliati 4.608 conti per combinazione di regola, scenario, composizione e avvio, comprese le due regole di controllo, contando una sola volta le ripetizioni Z, g, L ed E. Sono 7.843.920 saldi e 5.060.872 eseguiti. Scarto massimo inferiore a 9 × 10⁻¹¹. Il collaudo ha intercettato 51 alterazioni su 51. [Conti](audit/totali.csv) · [Supplemento](comparabili/audit/totali.csv).

La [replica della cronologia](revisione/README.md) ha individuato due falsi segnali di fiducia USA da arrotondamento su medie esattamente nulle. Corretto il confronto con tolleranza 10⁻¹² prima dei conti USA definitivi. Nessuna differenza residua sui 7.626 mesi-paniere né nella [replica del supplemento](comparabili/revisione/verifica.csv). Il [riscontro dei coefficienti](risultati/controllo_ridge.csv) confronta 11.820 regressioni con una soluzione distinta ai minimi quadrati penalizzati, scarto massimo dei punteggi inferiore a 6 × 10⁻¹⁵. Questi controlli riguardano il calcolo sul pannello congelato.

Archivio privato Perseo_F18.zip e grafico Perseo_F18_log.png nella cartella ETF. [Istruzioni](REPLICA.md) · [Impronte del blocco principale](privati.sha256) · [Impronte del supplemento](comparabili/privati.sha256).
