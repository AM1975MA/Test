# F13 · Crescita ordinaria e protezione dei mesi eccezionali

29 dicembre 2026 · [Piano preregistrato](https://github.com/AM1975MA/Test/blob/875a304a9f1fbad0b2a854e4ff86ba0772dc03a5/research/perseo_20261124/et/f13/PIANO.md) · [Sensibilità alle parità](https://github.com/AM1975MA/Test/blob/597a2e12b07c0661de72073ce7728fe95d988c7c/research/perseo_20261124/et/f13/SENSIBILITA.md) · [Conferma del rientro](https://github.com/AM1975MA/Test/blob/3fd031c12a532ce4fd5e1567f06abff70af39250/research/perseo_20261124/et/f13/RIENTRO.md) · [Replica](REPLICA.md)

**Decisione.** La prova principale P si ferma a +1,56% nei 44 mesi ordinari TR contro +3,25% di F12 F. La variante esplorativa Z arriva a +6,08% e conserva il fattore di crescita dei 13 mesi eccezionali in c1. Il vantaggio iniziale dipende dal 2021 e lascia invariato il lungo recupero del 2022–23. Nessuna delle 26 varianti supera tutti i nove criteri nel catalogo TR. Tenere Z, J e il confronto K per una verifica su date nuove, senza promozioni operative. Conservare T e Q, F come confronto diretto ed EJ come riferimento storico.

## Il confronto richiesto

10.000 € simulati su TR, scenario c1. Gennaio 2020 – ottobre 2026 con ultima valutazione all'apertura del 2 novembre. Il periodo iniziale comprende i 47 mesi fino a novembre 2023 incluso. Una volta concluse le simulazioni si distinguono i mesi in cui EJ (H) ha guadagnato almeno il 10% e tutti gli altri. Si mantiene per ogni composizione la maschera EJ c1, anche negli stress. I rendimenti dei mesi selezionati sono composti, senza ricalcolare gli ordini. La colonna dei 13 mesi esprime il fattore composto della strategia in percentuale di quello di EJ. Le date iniziali forti sono giugno e novembre 2020 e luglio 2022. I rendimenti 44 e 3 si combinano moltiplicando i rispettivi fattori di crescita.

| Strategia | 44 ordinari | 3 forti iniziali | 1 dic 2023 | 13 forti / EJ | CAGR | Calo max | Saldo finale |
|---|---:|---:|---:|---:|---:|---:|---:|
| I · S&P 500 | +20,13% | +20,78% | 14.509 € | 17,71% | 13,43% | −30,84% | 23.655 € |
| T · F11 | +2,15% | +50,14% | 15.337 € | 99,23% | 38,78% | −23,76% | 93.899 € |
| F · F12 | +3,25% | +50,15% | 15.503 € | 99,11% | 39,00% | −23,64% | 94.923 € |
| P · F13 principale | +1,56% | +50,14% | 15.248 € | 99,17% | 38,20% | −23,70% | 91.238 € |
| C · previsione ordinaria | +4,57% | +50,16% | 15.701 € | 96,25% | 38,26% | −23,79% | 91.513 € |
| W · rientro settimanale | +3,12% | +50,16% | 15.485 € | 99,18% | 38,90% | −23,66% | 94.438 € |
| J · conferma su 21 sedute | +4,35% | +50,15% | 15.668 € | 99,25% | 39,15% | −23,67% | 95.612 € |
| K · senza filtro mensile | +5,16% | +50,16% | 15.790 € | 97,87% | 40,00% | −23,71% | 99.678 € |
| Z · conferma e quote di F12 | +6,08% | +50,15% | 15.928 € | 99,18% | 39,41% | −23,80% | 96.850 € |

[Catalogo principale](risultati/catalogo_TR.csv) · [Conferma](rientri/catalogo_TR.csv) · [Rendimenti mensili](risultati/sintesi_mesi.csv) · [Rendimenti annuali](rientri/anni.csv)

## Cinque ipotesi e rispettivi esiti

1. **Riconoscimento anticipato.** Su TR sono disponibili 69 previsioni mensili, di cui 58 su mesi poi ordinari e 11 su mesi poi eccezionali. Il filtro considera ordinari 51 dei 58 e anche 7 degli 11 eccezionali. L'errore di Brier scende da 0,13785 per la frequenza passata a 0,13481. Un errore minore è preferibile. Il miglioramento è modesto. A e B trasmettono gli stessi piani su TR dopo gli altri vincoli. Per 24 previsioni autorizzate la probabilità eguaglia la frequenza storica. Escludendo le parità si riducono a tre gli eccezionali ammessi per errore. Il filtro più severo riduce però C dal +4,57% al +1,46% sui 44 mesi. Sul medesimo insieme ridotto di alternative il selettore PS si ferma al +0,85% contro +3,60% di PM. [Errori e copertura](risultati/previsione.csv) · [Sensibilità](sensibilita/catalogo_TR.csv).
2. **Modello ordinario dedicato.** Sui 58 mesi ordinari con entrambi i pronostici, l'errore quadratico medio in radice del differenziale fra indice e T scende da 4,47 a 3,98 punti logaritmici percentuali. La precisione del segno passa dal 48,28% al 46,55%. C supera A nei 44 mesi iniziali (+4,57% contro +3,37%). Senza filtro di regime R raggiunge +5,12% ma conserva solo l'86,28% del fattore composto di EJ nei mesi eccezionali. [Confronti](risultati/confronti_c1.csv).
3. **Primo ETF.** Tutti i piani mantengono il nome al primo posto di T. L'effettivo importo può cambiare quando si modifica la quota indice. S sostituisce con l'indice solo il secondo e ottiene +0,50% nei 44 mesi. D non genera segnali su TR. V ne genera 39 ma in tutte le 834 sedute interessate i pesi attivi sommano già al 100%. Nessuna liquidità implicita utilizzabile. D e V coincidono con T nel catalogo TR e restano inconcludenti. [Interventi](risultati/interventi.csv) · [Cassa](risultati/cassa.csv).
4. **Rientro dinamico.** Il modello settimanale usa l'esito congiunto a 5 e 10 sedute. Su TR il Brier scende da 0,21273 a 0,20700, mentre peggiora leggermente negli USA e in EU. W interrompe prima l'incremento di C. A marzo 2021 W rende +2,42% contro +3,92% di C. A settembre 2025 recupera il rialzo con +17,62% contro +13,86%. U anticipa il rientro dalla quota originaria di T, scende a −0,69% sui 44 mesi e conserva il 100,64% del fattore di EJ. Le varianti E e L raggiungono rispettivamente −1,80% e +1,72% nei 44 mesi. [Date](risultati/cambi.csv).
5. **Obiettivo congiunto.** Il selettore P usa la crescita nei mesi ordinari, penalità per perdite e stallo e un filtro sui mesi eccezionali passati. Su TR sceglie T 29 volte, C 20, U 18, S 10 e A 5. Il piano effettivo coincide con N, che ottimizza solo gli ordinari. Rispetto a G, che ottimizza la sola crescita, cambia per 13 sedute, tutte dal 2024. P passa una sola condizione delle nove fissate, la conservazione del fattore sui 13 mesi forti di F12. Il filtro storico non garantisce il risultato della selezione successiva. Nelle 90 metà P migliora gli ordinari iniziali di F in 59 casi. [Scelte](risultati/selettore.csv) · [Azioni](risultati/differenze_TR.csv) · [Criteri](risultati/criteri_c1.csv).

## Come funziona Z e dove guadagna

Dopo la prima prova si è verificata una conferma del rientro a 21 sedute. Z mantiene i nomi di T e parte dalla ripartizione tra parte attiva e indice di F12 F. Se il modello prevede un mese ordinario, l'indice sale a 63 sedute e il suo vantaggio previsto rispetto a T supera 0,25 punti logaritmici, Z assegna altri 25 punti all'indice, fino al 75%, rispettando le riserve. Per togliere l'incremento richiede il segnale di ripartenza settimanale e una crescita di EJ positiva e superiore all'indice sia a 5 sia a 21 sedute. Ogni mese rivaluta l'allocazione. I saldi usati per decidere arrivano all'apertura precedente.

- **2021.** Z rende +30,85% contro +27,36% di F. I maggiori vantaggi sono marzo (+1,23 punti) e agosto (+0,92). Escludendo il solo marzo il vantaggio nei mesi ordinari resta di 1,52 punti. Escludendo tutto il 2021, sui 32 ordinari residui Z perde il 18,93% e F il 18,93% arrotondato. Il vantaggio scompare.
- **Da gennaio 2022 a novembre 2023.** Z guadagna il 4,99%, praticamente come F. Senza il forte luglio 2022 i restanti 22 mesi perdono il 5,25% contro il 5,24%. Restano 342 sedute in stallo prolungato fino a fine 2023. Servono ancora 592 giorni dal 21 aprile 2022 al primo tratto di 21 sedute consecutive sopra quel livello, dal 4 dicembre 2023.
- **Dal 2024.** Nei 25 mesi ordinari successivi Z rende +1,09% contro +1,86% di F. Il CAGR dell'intero tratto scende dal 66,01% al 65,59%. Con capitale riavviato a gennaio 2024 Z raggiunge 66,29% contro 66,24%. Le differenze di capitale e delle quote intere incidono.
- **Mesi eccezionali.** Nei tre iniziali il fattore composto di Z supera quello di F dello 0,006% circa. Nei 13 totali Z guadagna +803,19% contro +802,52% di F, cioè il 100,074% del fattore di F. Tutti e 13 restano almeno a +10%, minimo +10,80%. Tre singoli mesi rendono leggermente meno di F. K ha il CAGR più elevato su TR ma perde l'1,25% del fattore composto di F. Z soddisfa cinque condizioni delle nove. Restano aperti calo massimo, crescita dal 2024 e due misure di stallo.

[Esclusione degli anni](risultati/anni_ordinari.csv) · [Periodi](risultati/contributi.csv) · [Dipendenza](rientri/dipendenza.csv) · [Mesi forti](rientri/mesi_forti.csv) · [Recupero](rientri/recuperi.csv)

## Trasferibilità e limiti

| Catalogo c1 | Ordinari iniziali F → Z | CAGR F → Z | Calo max F → Z | Metà con ordinari migliori | Conservano anche entrambe le finestre forti |
|---|---:|---:|---:|---:|---:|
| TR | +3,25% → +6,08% | 39,00% → 39,41% | −23,64% → −23,80% | 27/30 | 11/30 |
| USA | +17,11% → +50,13% | 35,38% → 40,38% | −37,65% → −27,88% | 17/30 | 2/30 |
| EU | −19,71% → −22,10% | 16,19% → 14,63% | −19,88% → −19,88% | 17/30 | 10/30 |

Ogni catalogo usa i propri mesi ordinari iniziali, 44 su TR e USA e 42 su EU. Sugli USA quasi tutto il vantaggio deriva dal ritorno agli ETF di T. Il controllo X con i soli pesi passivi di F ottiene già il 40,45% e T il 42,18%. Su EU l'estensione penalizza sia i mesi ordinari sia gli eccezionali. Dei 90 panieri sovrapposti, 61 migliorano gli ordinari iniziali di F, 27 preservano anche il fattore sui forti totali e 23 quello su entrambe le finestre forti. Solo 6 superano tutte le condizioni. Sul catalogo TR l'intervallo simultaneo al 95% della differenza media mensile logaritmica Z meno F nei 44 ordinari è da −0,096 a +0,219 punti con blocchi di sei mesi. Comprende lo zero anche a tre e dodici mesi. Le bande coprono ciascuna famiglia di confronti separatamente. La selezione esplorativa dopo molte prove e la dipendenza delle metà limitano la generalizzazione.

| TR | 44 ordinari F → Z | CAGR F → Z | 13 forti F → Z, rendimento composto |
|---|---:|---:|---:|
| Base, una seduta | +3,25% → +6,08% | 39,00% → 39,41% | +802,52% → +803,19% |
| Base, due sedute | +6,60% → +13,99% | 33,93% → 34,78% | +598,01% → +595,15% |
| Stress, una seduta | −10,40% → −7,03% | 26,37% → 26,85% | +576,34% → +567,58% |
| Stress, due sedute | −6,94% → −1,78% | 21,20% → 21,68% | +403,56% → +396,55% |

Il vantaggio sugli ordinari sopravvive nei quattro scenari TR. Il fattore dei mesi forti scende rispetto a F nei tre scenari più severi. Il caso base usa quantità intere, budget 95%, cassa presente prima delle vendite, costo fisso unitario, capienza 10%, 15 punti base più 10 sugli stop. Stress all'1% con 30 più 50. Imposte escluse. [Scenari](rientri/catalogo_TR.csv) · [USA](rientri/catalogo_USA.csv) · [EU](rientri/catalogo_EU.csv) · [Robustezza](risultati/tenuta.csv) · [Bande](rientri/bande_c1_ord47.csv)

## Verifiche e punto di ripresa

La controprova indipendente ha ricostruito le 61.768 stime disponibili su 93 composizioni e le scelte di memoria, senza difformità. Il margine minimo osservato sulle etichette è di 18 sedute per le previsioni mensili e 5 per quelle settimanali. La stima condizionata richiede sei ordinari maturi, quella generale nove mesi. In 215 revisioni è pronta soltanto la prima, utilizzabile da R. Nelle finestre esterne i voti usano esclusivamente esiti interni terminati da almeno altre cinque sedute. Nessun trasferimento di capitale. Controlli di troncamento a 36, 48, 72 mesi su previsioni e conti c1 dei cataloghi e sui selettori in tutte le composizioni.

Riconciliati 5.376 conti principali, 2.688 per le parità e 1.920 per il rientro, per complessivi 9.984 conti, 16.995.160 saldi e 10.873.552 movimenti simulati. Scarto massimo inferiore a un miliardesimo di unità monetaria. Le verifiche sui supplementi adattano il controllo per eventi della prova principale. Ripetendo le analisi sui conti congelati i tre insiemi di risultati coincidono.

Le verifiche cominciano dalle serie storiche e dai piani preesistenti. L'audit [Alfy 01](https://github.com/AM1975MA/Test/blob/d47a85bda0455d503b32279e542ab62cc57aa56a/research/perseo_20261124/et/alfy/README.md) ha segnalato rettifiche confermate successivamente e limiti delle anagrafiche. L'effetto specifico su F13 non è quantificato. Non è accertata la disponibilità in tempo reale dei dati a monte, la negoziabilità storica sul broker o la liquidità effettiva. Prima di considerare un cambio operativo, verificare Z e J su nuove date e su un archivio datato per disponibilità delle informazioni. La domanda ancora aperta riguarda i 22 ordinari del 2022–23, in particolare la distinzione tra rimbalzi temporanei e recuperi durevoli.

[Verifica delle stime](revisione/README.md) · [Conto](verifica_conto/README.md) · [Totali](risultati/contabilita.csv) · [Impronte](privati.sha256)
