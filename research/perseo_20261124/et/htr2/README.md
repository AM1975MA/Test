# Perseo ETF · HTR2

**Quanto resta da vendere con un limite agli acquisti?** Sul catalogo TR, dopo cinque aperture il valore delle quote invendute scende da 20.753 a 2.778 €. Il patrimonio simulato prima della vendita scende però di 4.393 €. Mantenere F13 Z come riferimento di ricerca e I150 come confronto sulla quota indice. Conservare il limite P tra le ipotesi da studiare per la liquidità. Nessuna modifica operativa.

1 gennaio 2027 · Verifica richiesta dopo [HTR1](../htr1/README.md). [Piano iniziale](PIANO.md) e [controllo aggiuntivo dell’avvio](SUPPLEMENTO.md). Dati già esaminati. Gli importi sono simulazioni storiche dopo i costi ipotizzati e prima delle imposte. Restano da verificare la disponibilità delle fonti all’epoca e l’esecuzione effettiva presso Trade Republic.

## Il confronto a parità di partenza

Due conti iniziano con 10.000 € il 2 gennaio 2020 e seguono la stessa regola per 60 sedute. Dalla 61ª un conto continua come prima, l’altro limita solo i nuovi acquisti in base alle quantità che stima di poter rivendere in cinque sedute. Si rivaluta l’intero percorso fino al 2 novembre 2026. **P** indica questo limite. **G7** è la simulazione di riferimento. Il limite lascia in cassa la parte inutilizzata e non impone vendite.

| Z su TR | Saldo G7 | Saldo con P | Variazione | Uscite incomplete su 82, G7 → P |
|:--|--:|--:|--:|--:|
| Base, 1 seduta | 96.850,35 € | 92.457,54 € | −4,54% | 7 → 4 |
| Base, 2 sedute | 76.884,38 € | 76.026,34 € | −1,12% | 7 → 3 |
| Stress, 1 seduta | 50.808,29 € | 45.400,85 € | −10,64% | 33 → 12 |
| Stress, 2 sedute | 38.226,23 € | 35.226,35 € | −7,85% | 32 → 11 |

Nel caso base a una seduta il residuo ponderato passa dal **3,64% all’1,03%** e l’esposizione media dall’84,06% all’82,47%. La flessione massima cambia poco, dal 23,80% al 23,72%. Con lo stress a una seduta sale dal 26,20% al 27,62%. La misura di liquidità migliora anche quando il rischio di perdita peggiora.

**Quanto è diffuso l’effetto?** Nelle 30 metà del catalogo TR il residuo ponderato cala 30 volte su 30. Il patrimonio finale supera il controllo zero volte su 30, con variazione mediana del −15,12%. Queste metà si sovrappongono. Sull’intero catalogo USA lo stesso confronto lascia invariati i 101.527,65 USD e le zero uscite incomplete. Sull’intero EU il saldo passa da 25.424,33 a 24.498,38 €, con uscite incomplete da quattro a due. Su TR I150 passa da 109.090,21 a 99.686,97 € e da sette a quattro uscite incomplete. [Confronti a parità di avvio](out/pari.csv), righe P e inizio_libero.

## Quanta cassa è disponibile

Dal portafoglio effettivamente ottenuto dal simulatore si tenta di vendere tutto, a partire dall’apertura del 2 novembre 2026. Sono nove le aperture disponibili fino al 12 novembre. Il valore delle quote ancora detenute oscilla con i prezzi. I diritti ai dividendi sono separati dalla cassa.

| Z su TR, base a una seduta | Cassa | Diritti | Quote residue | Patrimonio totale |
|:--|--:|--:|--:|--:|
| G7 · 6 novembre | 73.147,84 € | 690,77 € | 20.753,20 € | 94.591,81 € |
| P · 6 novembre | 88.517,17 € | 484,65 € | 2.778,36 € | 91.780,19 € |
| G7 · 12 novembre | 85.967,35 € | 690,77 € | 9.340,65 € | 95.998,77 € |
| P · 12 novembre | 91.357,93 € | 484,65 € | 0,00 € | 91.842,59 € |

Il 6 novembre P rende disponibili **15.369,34 € in più di cassa** ma il suo patrimonio totale vale 2.811,62 € in meno. La differenza fra i residui misura esposizione ancora da vendere. Non equivale a una perdita evitata. Con P l’ultima vendita simulata arriva alla settima apertura, il 10 novembre. Per G7 la data di chiusura resta ignota. Gli arrotondamenti avvengono sui totali non arrotondati. [Controllo G7](out/liquidazione.csv) e [vendite a parità di partenza](out/uscita_pari.csv).

Le 82 prove mensili sono distinte da questa vendita finale. Per ogni finestra si prende la posizione prima delle ultime cinque aperture, si simula l’uscita e si valorizzano le quantità rimaste alla quinta. Il residuo ponderato è la somma di questi valori divisa per la somma dei patrimoni iniziali delle finestre. Ogni prova riparte dal conto che la strategia avrebbe realmente avuto nel simulatore.

## Perché il primo risultato cambiava segno

Il piano iniziale imponeva 60 giorni di storia per acquistare con P. Il primo conto con P sembrava migliore, con 107.729,86 € contro 96.850,35 €. Durante l’avvio era però rimasto interamente liquido per 60 sedute. Il confronto aggiuntivo rende identico l’avvio delle due strategie.

| Prime 60 sedute di entrambi | Senza P | Con P | Effetto di P |
|:--|--:|--:|--:|
| Operatività G7 | 96.850,35 € | 92.457,54 € | −4,54% |
| Attesa in cassa | 114.790,60 € | 107.729,86 € | −6,15% |

Il vantaggio iniziale dipendeva dal diverso ingresso sul mercato. Su USA sparisce del tutto. Anche sulla combinazione QD a parità di avvio, aggiungere P porta Z TR da 95.349,79 € a 87.608,73 € nel caso base a una seduta. Nello stress a una seduta l’effetto su QD è invece positivo (+4,93%), con flessione massima che peggiora dal 24,46% al 28,12%.

## Origini di H e qualità delle prove TR

- **Catena storica.** HTR1 ha verificato la coincidenza dei piani di H sui 93 universi. Per il raccordo TR tra U75, ponderazione U90 e copie W09, HTR2 ritrova 82 formazioni, 63 coppie e 60 confronti utilizzabili a 63 sedute con almeno 50 osservazioni abbinate. Nessuna differenza di direzione rispetto a W07. Il 1° settembre e il 1° ottobre 2026 le due componenti hanno ordine invertito nelle fonti W08. Ricollegando i pesi per identificativo, il titolo favorito resta lo stesso. Nessuno scarto nei due [registri di movimenti](out/raccordo.csv).
- **Quando era disponibile il dato?** Tutti i 120 termini di stima sono maturi al taglio e i 75 casi con stima superano il controllo delle date interne. Per le 126 componenti delle coppie, zero copie OLC108 esaminate sono anteriori alla rispettiva decisione. La raccolta è di novembre 2026 e il catalogo TR controllato è successivo. Non si può dimostrare la disponibilità delle stesse versioni alle date originarie. [Riepilogo delle fonti](out/fonti.csv).
- **Rettifica HTR1.** Su Z TR coincidono i 1.174 riferimenti di prezzo e le 3.182.256 mediane successive alla finestra iniziale. Tre eseguiti usano una chiusura di due sedute prima. Tra 6 e 29 gennaio 2020 il ricalcolo F08 senza la storia del 2019 bloccava 36 intenzioni di acquisto su due strumenti. Le 36 mediane EQ17 verificate danno capienza teorica positiva. L’esecuzione resta da accertare. La prova separata W usa la storia precedente per le prime 20 sedute e porta il saldo a 92.431,08 €. W e P sono prove diverse. [Controllo dell’avvio](out/avvio.csv).
- **Causalità limitata.** In 192 verifiche su Z e I150, cambiare apertura, minimo e volume del giorno lascia invariate 425 intenzioni preparate a segnali fissati. La verifica riguarda il dimensionamento prima dell’apertura. La selezione a monte resta quella congelata. [Controllo temporale](out/prefissi.csv).

## Come sono stati simulati gli eseguiti

I cataloghi TR, USA ed EU e 30 metà per ciascuno usano la stessa logica e capitali di 10.000 in valuta locale. Quote intere, dividendi distinti e calendari locali. I casi c1 e c2 prevedono una e due sedute di ritardo, il 10% del volume, 1 unità fissa per eseguito e 15 punti base per lato, più 10 punti base sulle uscite urgenti. In s1 e s2 i rispettivi parametri sono 1%, 1 unità, 30 e 50 punti base. Qui lo stress cambia insieme volumi e costi. I 60.372 € di HTR1 riguardavano il solo taglio dei volumi.

Il limite di esecuzione usa il minore tra la mediana delle 20 sedute precedenti e il volume finale della seduta. Quest’ultimo è noto solo a posteriori. Attribuire quantità al prezzo di apertura o di stop resta una convenzione di simulazione. La profondità disponibile sul mercato in quell’istante è sconosciuta.

- **Q** usa il primo quartile dei 20 volumi. Da solo porta Z TR c1 a 98.474,58 € e le uscite incomplete a 11.
- **D** sposta lo stop alla prima apertura utile successiva, conservando la priorità di vendita del residuo. Da solo porta Z TR c1 a 94.020,89 €. Nel controllo si attivano 32 stop, tre non chiudono subito tutta la posizione e uno resta aperto alla fine.
- **P** calcola la capacità storica nelle precedenti 60 sedute, somma le quantità in 56 finestre mobili di cinque giorni e usa il decimo percentile inferiore osservato. Fissa così un tetto alla consistenza dopo l’acquisto. La vendita entro cinque aperture resta incerta.
- **Costi.** Altri dieci punti base per lato abbassano il saldo G7 TR Z c1 a 84.920,77 €. La combinazione iniziale QDP, con avvio differente, vale 100.870,96 € in c1 e 64.892,18 € in c2.

Il controllo riproduce 744 conti, 1.290.096 valorizzazioni e 764.179 eseguiti simulati. Le otto combinazioni comprendono 5.952 percorsi, cui si aggiungono 24 sensibilità e 2.976 percorsi per i due controlli di avvio. [Replica G7](out/controlli.csv) · [Otto combinazioni](out/cataloghi.csv) · [Metà sovrapposte](out/meta.csv).

Dodici chiamate a TradingCalc su 1.741 rendimenti per serie verificano 48 misure entro uno scarto assoluto massimo di 3,11 × 10⁻¹⁵ rispetto a Python. Z TR c1 con partenza uguale passa dal 38,91% al 37,98% geometrico annualizzato a 252 sedute e da 1,53 a 1,51 di Sharpe ordinario. La verifica è aritmetica. Versione del formato tradingcalc-mcp-v1, versione di calcolo non indicata. [Prime otto serie](out/tradingcalc.csv) · [Altre quattro serie](out/tradingcalc_pari.csv).

## Prossimo passo

Il [registro locale TR](Registro_TR_HTR2.html) parte vuoto. Le prove con dati fittizi a 390 e 1.280 pixel hanno verificato sequenza temporale, vincoli sulle quantità, distinzione fra dato mancante e zero, importazione e duplicati. Nessun ordine né monitoraggio automatico. Per continuare una sessione serve il file JSON esportato.

1. Congelare prima del segnale la versione dei dati, la regola e le quantità desiderate. Raccogliere data, ora, fuso, strumento, idoneità, modalità, sede, prezzo e quantità visibile. Salvare la prova originale separatamente. Una quantità sconosciuta resta vuota.
2. Seguire ogni uscita fino alla chiusura o all’ultimo dato disponibile. Distinguere simulazione, quotazione e documento del broker. Trade Republic descrive le [modalità di esecuzione](https://support.traderepublic.com/it-it/925) e il carattere indicativo del [prezzo mostrato per gli ordini di mercato](https://support.traderepublic.com/it-it/901).
3. Misurare il costo incrementale di uscita per ordine, compresi attesa e residuo. Confrontare il ricavo netto con il valore alla decisione, a parità di quantità e orizzonte. Riportare copertura per controvalore e cassa disponibile. Definire le condizioni di una nuova prova prima degli esiti. RD-01 resta invariata. Nessun nuovo modello è stato avviato.

## Replica e riferimenti

In una cartella nuova predisporre ht2 con gli script, [impronte di ingresso](ingressi.sha256), [impronte di uscita](risultati.sha256) e le 12 risposte archiviate sotto privati/tc. Disporre separatamente i 14 archivi privati in verify come indicato dalle impronte. Da ht2 avviare `bash replica.sh`. L’ambiente verificato usa Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e g++ 14.2.0. Il collaudo facoltativo del registro richiede Playwright e Chromium, con variabile BROWSER_BIN per un percorso alternativo.

HTR2R1 ha identificato una sovrascrittura locale delle copie delle otto richieste iniziali durante il supplemento. La generazione ora separa i due gruppi. Le otto richieste rigenerate hanno le impronte originali. Nel raccordo U90 la copia estratta da F7 coincide con il file usato inizialmente. HTR2R ha riprodotto i 12 CSV aggregati e i 14 privati in cartella nuova, verificato gli array numerici e riconciliato tutte le richieste con le risposte conservate. La replica non contatta il servizio. Le transazioni, le serie e le risposte sono conservate solo in privato.
