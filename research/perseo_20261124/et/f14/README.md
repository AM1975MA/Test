# F14 · Perché il recupero del 2022–23 resta incompleto

29 dicembre 2026 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/f18b91b960b27099d98db65eae6f6ffb01c58032/research/perseo_20261124/et/f14/PIANO.md) · [Supplemento sulla quota passiva](https://github.com/AM1975MA/Test/blob/2e97783475d491ed2c0e3a19ecf4bf1042851f6d/research/perseo_20261124/et/f14/PASSIVO.md) · [Replica](REPLICA.md) · [Esiti per scenario](sintesi/confronto.csv)

**Decisione. Tenere F13 Z come riferimento di ricerca per TR.** Nessuna delle 17 varianti rende positivi i 22 mesi ordinari del 2022–23 nel catalogo TR in c1. Nessuna supera tutti gli otto criteri. La prova principale P peggiora il risultato e rinuncia a parte del rialzo di dicembre 2023. La difesa selettiva B sfiora l'obiettivo, ma il beneficio scompare eliminando un solo mese. Il supplemento U difende i rialzi sul catalogo TR e peggiora nei panieri ridotti. Nessuna modifica operativa.

## Come leggere i numeri

I 22 mesi sono quelli da gennaio 2022 a novembre 2023 escluso luglio 2022. I 44 iniziano a gennaio 2020 ed escludono anche giugno e novembre 2020. A posteriori si compongono i rendimenti mensili dei conti già eseguiti. Per ogni composizione, i mesi forti sono quelli in cui EJ (H) in c1 ha guadagnato almeno il 10%. La maschera resta fissa per confrontare regole e scenari. Nei 13 mesi forti TR la colonna relativa è il prodotto dei fattori di crescita della variante diviso per quello di Z. Mantenere 13 mesi sopra soglia può nascondere la perdita di una parte consistente dei rialzi.

Su TR si parte da 10.000 € simulati. Il periodo intero va dal 2 gennaio 2020 all'apertura del 2 novembre 2026, 82 mesi conclusi a ottobre. Rendimenti dei sottoinsiemi cumulati, CAGR annualizzato sull'intera durata, calo massimo calcolato sui saldi giornalieri di apertura. Saldi al netto degli attriti modellati, prima delle imposte.

| Conto TR in c1 | 22 ordinari | 44 ordinari | Forti / Z | CAGR | Calo max | Saldo finale |
|---|---:|---:|---:|---:|---:|---:|
| I · S&P 500 | −8,68% | +20,13% | 17,85% | 13,43% | −30,84% | 23.655 € |
| F12 F | −5,24% | +3,25% | 99,93% | 39,00% | −23,64% | 94.923 € |
| F13 J | −6,79% | +4,35% | 100,07% | 39,15% | −23,67% | 95.612 € |
| F13 K | −4,73% | +5,16% | 98,68% | 40,00% | −23,71% | 99.678 € |
| **F13 Z** | **−5,25%** | **+6,08%** | **100,00%** | **39,41%** | **−23,80%** | **96.850 €** |
| F14 P · selettore principale | −7,42% | +3,64% | 94,25% | 37,82% | −23,72% | 89.536 € |
| F14 B · difesa selettiva | −4,93% | +6,43% | 99,99% | 39,50% | −23,77% | 97.262 € |
| F14 U · meno indice | −4,04% | +5,04% | 100,56% | 39,43% | −23,45% | 96.956 € |
| F14 E · selettore supplementare | −6,99% | +4,13% | 100,46% | 39,27% | −23,35% | 96.163 € |

Il 2022 ordinario di Z perde il 14,86%. Da gennaio a novembre 2023 recupera l'11,29%, insufficiente per tornare al livello di partenza. Con luglio 2022 il periodo completo di 23 mesi chiude a circa +4,99%. La pausa più lunga di Z dura 497 giorni fino al primo superamento del massimo, ma servono 592 giorni dal 21 aprile 2022 all'inizio di 21 sedute consecutive sopra quel livello. B e U richiedono ancora 592 giorni, P ne richiede 602. I tempi misurano il recupero della curva effettiva, inclusi i mesi forti.

[Rendimenti e scelte mensili](sintesi/mensili.csv) · [Singoli episodi](sintesi/episodi.csv) · [Recuperi](risultati/recuperi.csv) · [Anni](risultati/anni.csv) · [Anni del supplemento](passivo/anni.csv)

## Risposte ai cinque punti

### 1. Quali opportunità esistevano?

Per i 22 mesi deboli di TR il filtro restituisce da 88 a 228 strumenti, in media 139. Nessun estremo mancante per questi 22 mesi. La media equiponderata lorda è positiva in 9 mesi su 22, il novantesimo percentile in 16. In media mensile la platea rende −0,48%, il novantesimo percentile +2,72% e la proposta selezionata in anticipo −0,40%. La proposta batte la media soltanto 11 volte. Il primo titolo di Z passa lo stesso filtro solo 4 volte su 22. Il requisito di controvalore seleziona un universo diverso da quello di Z. Un'esclusione non dimostra l'impossibilità di negoziare il titolo.

La prova usa le composizioni congelate W17. Dal quarto mese applica [il filtro](occasioni.py) sulle informazioni fino alla vigilia, 50 sedute valide su 63, prezzo fino a 9.500, capienza di almeno una quota all'1% della mediana su 20 sedute e controvalore medio su 21 sedute di almeno un milione di unità locali, stimato all'apertura. La graduatoria divide il rendimento logaritmico a 63 sedute meno metà di quello a cinque per la volatilità sull'orizzonte. Servono estremi utilizzabili e almeno 49 variazioni valide. I rendimenti diagnostici vanno dall'apertura seguente alla prima del mese successivo, con distribuzioni TR. Le statistiche trasversali sono lorde e hanno un ingresso diverso dal conto continuo. I percentili sono osservabili solo a posteriori. Restano due estremi mancanti nel catalogo TR sull'intero campione filtrabile.

**Limite aperto.** Il pannello non ricostruisce tutte le ammissioni, le revoche e il book del broker alla data. Lo storico congelato è esposto alla selezione dei sopravvissuti e a rettifiche confermate successivamente, già segnalate nell'[audit Alfy](https://github.com/AM1975MA/Test/blob/d47a85bda0455d503b32279e542ab62cc57aa56a/research/perseo_20261124/et/alfy/README.md). L'effetto specifico su F14 resta da quantificare.

[Opportunità per area e gruppo](sintesi/opportunita.csv) · [Distribuzione mese per mese](audit/opportunita_mensili.csv)

### 2. Il modello riconosce le transizioni?

L'indice I definisce le quattro classi su 21 sedute. La fascia laterale vale mezza deviazione standard mensile stimata sulle ultime 63 variazioni. Sopra la fascia si ha rialzo, sotto la fascia si ha rimbalzo se le ultime cinque sedute sono positive, altrimenti ribasso. Per le previsioni future la fascia è quella già nota al momento della decisione.

Sulle 308 settimane TR valutabili la classe più probabile è corretta nel 37,01% dei casi contro il 32,47% delle frequenze storiche. Ma il punteggio di Brier, che premia probabilità più vicine all'esito e migliora scendendo, peggiora da 0,654 a 0,659. Negli USA passa da 0,667 a 0,675, in EU migliora da 0,680 a 0,668. **Su TR le quattro classi diventano di fatto due.** Nelle 96 settimane avviate nei 22 mesi ordinari il modello indica 50 volte lateralità e 46 rialzo. Non indica mai come classe prevalente i 16 ribassi e gli 8 rimbalzi poi osservati. Sono finestre sovrapposte, alcune terminano nel mese successivo.

[Transizioni](sintesi/transizioni.csv) · [Classi](sintesi/stati.csv) · [Errori e allarmi](sintesi/previsioni.csv)

### 3. Lo specialista laterale aiuta?

Con lateralità prevalente, A trasferisce 25 punti dalla quota attiva all'indice, C alla cassa. A porta i 22 mesi a −3,62% ma lascia solo 11 dei 13 forti sopra soglia. C peggiora a −6,57%. S sostituisce soltanto il secondo ETF con la prima proposta mensile diversa dal primo titolo. S arriva a −5,06% sui 22 e +2,80% sui 44. Il selettore P mantiene S da aprile a dicembre 2023. Nei primi otto mesi di questo tratto si concentra l'intero svantaggio di P nei 22 ordinari. A novembre P guadagna +5,09% contro +8,55% di Z. A dicembre, fuori dai 22 mesi, P guadagna +37,03% contro +45,64%. Lo scarto è di 8,60 punti a precisione piena. I valori mensili includono gli effetti delle decisioni precedenti.

### 4. Quando ridurre l'esposizione?

In TR su 308 previsioni valutabili Z perde su 109 orizzonti. D segnala rischio sopra il 50% solo 11 volte, 5 corrette. Nei primi undici mesi del 2022 non dà alcun segnale. La probabilità di perdita peggiora rispetto alla frequenza cumulativa in tutti e tre i cataloghi. B blocca la riduzione se EJ sale nelle ultime cinque sedute o se la probabilità di rialzo eccezionale supera la propria base storica. Restano tre segnali, uno corretto. B soddisfa sette criteri su otto, ma perde lo 0,011% relativo del fattore composto nei 13 forti e rende meno di Z in sei. Eliminando gennaio 2023 il suo vantaggio sui 22 diventa −0,23 punti.

R distingue un tentativo di rimbalzo, I positivo a cinque sedute ma non a 21, da un seguito positivo. Stima su tutte le settimane la probabilità che l'indice non salga e la consulta soltanto durante i tentativi. Nei 22 mesi si osservano 18 tentativi, 8 fallimenti e 4 allarmi, uno corretto. R chiude a −5,34%. M abbina B e A con precedenza a B. L estende il veto anche ad A. M migliora entrambi i periodi ordinari in numerosi panieri ma in nessuna delle 90 metà conserva il fattore dei mesi forti di Z.

[Controlli e abbinamenti](risultati/catalogo_TR.csv) · [Dipendenza da un mese](risultati/dipendenza.csv) · [Riscontri per paniere](sintesi/robustezza.csv)

### 5. La combinazione adattiva protegge i grandi rialzi?

P guadagna +751,24% nei 13 mesi forti contro +803,19% di Z. Li mantiene tutti sopra il 10%, ma perde il 5,75% del fattore di crescita. Il veto sui mesi forti già conclusi non può anticipare il costo del primo errore su un rialzo nuovo. G, che seleziona per solo rendimento, restituisce su TR gli stessi risultati di P. N, che usa l'utilità ordinaria senza veto, lascia invariato il −7,42% e conserva ancora meno dei forti. P migliora le due finestre ordinarie e conserva fattore e conteggio dei forti in 4 panieri su 90, di cui nessuno dei 30 TR. Supera tutti gli otto criteri soltanto in 2 su 90.

| Catalogo c1 | Mesi ordinari nella finestra breve | Z | P | CAGR Z | CAGR P | Forti P / Z |
|---|---:|---:|---:|---:|---:|---:|
| TR | 22 | −5,25% | −7,42% | 39,41% | 37,82% | 94,25% |
| USA | 23 | +34,15% | +35,11% | 40,38% | 42,55% | 105,74% |
| EU | 20 | −8,05% | −8,02% | 14,63% | 14,62% | 100,01% |

P supera gli otto criteri sul catalogo USA, ma solo una metà USA su 30 migliora i due periodi ordinari conservando entrambi i requisiti sui forti. La finestra breve è sempre gennaio 2022 – novembre 2023. Le etichette tecniche ord22 e ord47 identificano finestre di calendario con il filtro di ciascuna composizione.

[Contributi delle scelte](sintesi/contributi.csv) · [Conteggi](sintesi/conteggi.csv) · [Vincoli per catalogo](sintesi/vincoli.csv)

## Supplemento dopo la diagnosi

Il [protocollo supplementare](PASSIVO.md) è stato registrato dopo la lettura dei segnali del 2022. U sposta fino a 25 punti dall'indice alla cassa quando l'indice scende su 21 sedute. V privilegia la parte attiva se batte l'indice in calo. W richiede anche il recupero settimanale per aumentarla. X riduce la parte attiva se scendono sia I sia H, senza recupero o segnale forte. Y combina W e X. E seleziona tra Z e queste cinque regole con il criterio di P.

U migliora i 22 mesi di 1,20 punti ma peggiora i 44 di 1,03 punti. Conserva il 100,56% del fattore dei 13 forti. Tre episodi rendono leggermente meno di Z. A settembre 2022 limita la perdita da −5,67% a −3,64%, poi a ottobre recupera +3,86% contro +5,54%. Togliendo settembre il vantaggio sui mesi restanti diventa −0,87 punti. Solo 2 delle 30 metà TR migliorano i 22, nessuna migliora i 44. Con due sedute di ritardo U scende a −2,41% contro +0,04% di Z nei 22 mesi. Anche negli stress s1 e s2 perde il vantaggio. E rientra in tutti gli otto criteri solo sul catalogo EU.

[Supplemento TR](passivo/catalogo_TR.csv) · [Rimozione del mese migliore](passivo/dipendenza.csv) · [Risultati completi](sintesi/confronto.csv)

## Metodo, controlli e punto di ripresa

- Validazione cronologica annidata sui tre cataloghi e 15 coppie di metà per ciascuno, con calendari locali. I piani a monte sono quelli congelati di F13 e delle prove precedenti. Si ricalcolano gli specialisti e tutti i passaggi successivi. La prima apertura settimanale h usa dati fino ad h−1. Si osservano esiti da h+1 a h+22, ammessi da h+27. Dopo 26 etichette si stimano quattro memorie, uniforme, emivita di 26 settimane, somiglianza tra stati e combinata. Le ultime due usano quattro osservazioni equivalenti di regolarizzazione. Almeno 13 previsioni interne già mature, ultime 52, per scegliere quella con errore minore. In avvio resta uniforme. Prima delle previsioni gli specialisti principali restano su Z.
- A ogni inizio mese P confronta Z, J, K, A, C, S, D, B, R, M e L nell'ordine indicato. Almeno 12 mesi maturi e due forti con cinque sedute ulteriori di margine. Metà peso uniforme e metà a emivita di 12 mesi. Nei mesi ordinari penalità di metà della perdita e un punto logaritmico se lo stallo dura almeno 63 sedute. Nei forti doppia penalità per il deficit rispetto al migliore di Z e H. Esclusione sotto il 99% del fattore forte storico di Z. I piani vengono trasmessi a conti continui con i loro costi, senza travaso dei saldi.
- Su TR ed EU 10.000 € iniziali, USA 10.000 dollari. Quantità intere, obiettivo al 95% del capitale di riferimento, disponibilità prima delle vendite e limite d'acquisto del 2% sopra la chiusura precedente. Volume limitato da mediana passata e volume effettivo simulato. Una o due sedute di ritardo, fisso 1 e 15 punti base più 10 sugli stop in c1 e c2, tetto 10%. Negli stress s1 e s2 tetto 1%, 30 più 50 punti base. I segnali restano c1. Le ripartenze del 2024 azzerano il conto mantenendo l'apprendimento. Il motore gestisce esecuzioni parziali, indice e residui che possono portare oltre due posizioni. Le quotazioni USA ed EU sono rettificate, quelle TR nominali con distribuzioni accantonate.
- Otto requisiti rispetto a Z, miglioramento nelle due finestre ordinarie, conservazione del fattore e del numero di forti sopra soglia, CAGR e calo massimo almeno pari, durata massima della pausa e numero di sedute di stallo prima del 2024 non superiori. Positività dei 22 separata. Incertezza al 95% su differenze logaritmiche medie mensili con 10.000 ricampionamenti circolari sincronizzati e massimo standardizzato per famiglia, scenario e finestra. Per 6 mesi di blocco nei 22 ordinari TR, P meno Z va da −0,612 a +0,400 punti logaritmici mensili. B da −0,090 a +0,121, U da −0,233 a +0,347. Nessuna evidenza affidabile di un guadagno. Controlli anche a 3 e 12 mesi. I panieri condividono titoli. Le bande non correggono tutta la ricerca delle serie precedenti.
- Verificati 31.899 aggiornamenti settimanali, 29.016 con previsione e 116.064 scelte di memoria. Margine minimo osservato di cinque sedute. Controllati i prefissi a 36, 48 e 72 mesi, le graduatorie e la trasmissione giornaliera. Riconciliati 6.528 conti simulati, 11.112.220 saldi e 7.268.340 movimenti, errore massimo inferiore a 0,000000001 unità monetarie. Ripetendo le analisi sui conti congelati gli esiti coincidono. La verifica riguarda i dati disponibili nell'archivio. Rimangono aperte la disponibilità effettiva presso il broker, la datazione delle correzioni a monte e la conferma su periodi nuovi.

**Prossima verifica utile.** Separare la previsione del ribasso dalla stima della sua durata. Misurare il costo di ogni allarme mancato e di ogni uscita prematura, con probabilità calibrate su dati maturi. Prima di un cambio chiedere vantaggio su entrambi i periodi, stabilità senza il singolo mese migliore, tenuta dei grandi rialzi e riscontro su date nuove e archivi datati.

[Verifica delle stime](revisione/README.md) · [Conto](verifica_conto/README.md) · [Supplemento](verifica_conto/passivo/totali.csv) · [Trasmissione](audit/trasmissione.csv) · [Impronte](privati.sha256)
