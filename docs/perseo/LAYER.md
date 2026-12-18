# Perseo · Una domanda per componente

**Decisione metodologica del 17 dicembre 2026.** Il verdetto sul conto vale per la combinazione provata. Una previsione può meritare di essere conservata anche se la strategia che la utilizza viene respinta. Vale anche l’inverso. Un conto migliore non convalida da solo una previsione.

**18 dicembre 2026 · [ET130, schede dei 15 layer](https://github.com/AM1975MA/Test/blob/6780e51ac35045037bd461ef4269eb9b26ef2db2/research/perseo_20261124/et/et130/README.md).** Usare la [tabella per mercato](https://github.com/AM1975MA/Test/blob/6780e51ac35045037bd461ef4269eb9b26ef2db2/research/perseo_20261124/et/et130/Perseo_ET130_layer.csv) per recuperare domanda, metrica, riferimento, alternativa, campione e decisione. La correzione della probabilità di estremo merita una prova su nuove scadenze. Il calcolo giornaliero del budget e la correzione dello scarto dei pesi richiedono una verifica dei costi prima di un uso operativo.

**18 dicembre 2026 · [L04, segno dell’estremo](https://github.com/AM1975MA/Test/blob/8a660281a885e20fed0194f2206ce54b73f5f39c/research/perseo_20261124/et/et131/README.md).** Per misurare quanto il modello distingue i due segni a rischio simile, formare le coppie prima della scadenza e verificare l’ordine fra estremi opposti. Per valutare la probabilità assegnata al singolo ETF, contare ogni estremo con un vicino idoneo una volta, indipendentemente dal successivo segno del vicino. In TR la prima misura migliora di 6,29 punti, ma il Brier individuale passa soltanto da 0,23908 a 0,23888. [ET131B](https://github.com/AM1975MA/Test/blob/8a660281a885e20fed0194f2206ce54b73f5f39c/research/perseo_20261124/et/et131/b/verifica.md) mostra che una correzione comune lascia intatto l’ordine. Le due misure descrivono aspetti diversi della stessa domanda.

**[ET132, ET133 e ET133B](https://github.com/AM1975MA/Test/blob/aeb87057ccddc65ec068924af6e75bfb87c0512e/research/perseo_20261124/et/et132/README.md) · 18 dicembre 2026 · L07, quali ETF mettere in testa?** Su 32 mesi USA, 30 EU e 28 TR dal 2024, la NDCG@10 di L07 è 0,3083 / 0,3196 / 0,3898. ET90 ottiene 0,3499 / 0,2864 / 0,3898. Il candidato M, media dei punteggi per coppie e per lista, si ferma a 0,3369 / 0,3006 / 0,4191. Il controllo R riordina i primi venti ET90 per prodotto intero crescente dei ranghi ET90 e ORIG, a parità prevale ET90. R ottiene 0,3610 / 0,3306 / 0,4338. Rispetto a L07, nei dieci R aggiunge 16, 6 e 14 rialzi forti e varia i ribassi di −1, +4 e −3. In EU peggiora il contributo dei primi due. Le bande simultanee a sei mesi includono zero. Senza i tre mesi più favorevoli, il vantaggio su L07 scompare in EU e TR. Storico già visto. Nessuna promozione. Conservare R per date nuove e verificare separatamente il calendario EU. Gli altri 14 layer sono rimasti fissi. [Controllo dello spareggio](https://github.com/AM1975MA/Test/blob/aeb87057ccddc65ec068924af6e75bfb87c0512e/research/perseo_20261124/et/et132/b/revisione.md).

**[ET134 e ET134B](https://github.com/AM1975MA/Test/blob/9a5b1e56f6c5c7ff8bce802da7d7f1a775b19347/research/perseo_20261124/et/et134/README.md) · 18 dicembre 2026 · L07, i primi due posti.** In USA, EU e TR sui 33, 34 e 28 mesi con le prime dieci posizioni osservate dal 2024, H riordina i dieci di R penalizzando i ribassi. Rispetto a R perde 2, 1 e 5 rialzi forti e varia i ribassi di −6, −3 e +2 nei primi due. NDCG@10 scende ovunque. Nessun avanzamento. ORIG ha il miglior saldo ponderato T2. Nella verifica successiva I applica ORIG ai soli dieci di R. I migliora il saldo medio rispetto a R di +0,1281, +0,0408 e +0,0219. In TR, 42 dei 56 posti di testa di ORIG sono fuori dai venti ET90. Con quattro mesi aggiuntivi il vantaggio di accesso agli esclusi scende da +0,1176 a +0,0283. Nessuna banda fra ORIG, I e R esclude zero. Su date nuove confrontare I con R e ORIG, contando separatamente rialzi e ribassi. Storico riutilizzato. Altri 14 layer invariati. [Replica H](https://github.com/AM1975MA/Test/blob/9a5b1e56f6c5c7ff8bce802da7d7f1a775b19347/research/perseo_20261124/et/et134/revisione.md) · [Replica I](https://github.com/AM1975MA/Test/blob/9a5b1e56f6c5c7ff8bce802da7d7f1a775b19347/research/perseo_20261124/et/et134/b/revisione.md).

**[ET135 e ET135B](https://github.com/AM1975MA/Test/blob/f0f2fe36cb6c0093225219ab4b491a1fb25673d9/research/perseo_20261124/et/et135/README.md) · 18 dicembre 2026 · L07, quanti ETF considerare?** D sceglie la profondità in base alla concentrazione delle probabilità ET90. Sui 33 mesi USA, 34 EU e 28 TR dal 2024 le mediane sono 18, 27 e 182,5. Rispetto ai venti candidati di R, la NDCG@10 sui 32, 30 e 28 mesi informativi varia di +0,00737, −0,00049 e −0,01015. Tutta la differenza viene dai posti 3–10. In TR, D evita due ribassi nei primi due ma perde cinque vincitori nei dieci. Includendo i cinque mesi con dati mancanti, lo scarto TR rimane tra −0,01667 e −0,01051 a etichette fisse. Nessun vantaggio robusto su R. Recupero dei primi due ORIG e fusione per reciproci hanno effetti diversi per mercato. Conservare R per i dieci e ORIG come confronto nei primi due. Studiare separatamente l’ordine interno a dieci nomi invariati, con conferma su date nuove. Storico riutilizzato. Altri 14 layer invariati. [Replica](https://github.com/AM1975MA/Test/blob/f0f2fe36cb6c0093225219ab4b491a1fb25673d9/research/perseo_20261124/et/et135/revisione.md) · [Esiti mancanti](https://github.com/AM1975MA/Test/blob/f0f2fe36cb6c0093225219ab4b491a1fb25673d9/research/perseo_20261124/et/et135/b/revisione.md).

**[ET136 e ET136B](https://github.com/AM1975MA/Test/blob/aace4092baa372fde4ccaeb821a5d9467bd96f8d/research/perseo_20261124/et/et136/README.md) · 18 dicembre 2026 · L07, ordine futuro nei dieci di R.** Con gli stessi dieci nomi per data, il metodo adattivo A ottiene una correlazione di rango media di +0,0039 in USA (33 mesi), −0,0114 in EU (34) e +0,0314 in TR (32). I, cioè ORIG nei dieci di R, ottiene +0,0762, +0,0021 e +0,0652. A non batte stabilmente I, il caso o i pesi uniformi. Nei primi due previsti da R in USA, 20 su 66 finiscono ai primi due posti ma 17 agli ultimi due. Nessun metodo separa stabilmente i due estremi interni dal caso sul saldo. A respinto. Conservare R e I come confronti. Isolare la qualità della composizione confrontando i dieci con gruppi a rischio analogo e misurare a parte l’ordine. Servono date nuove per confermare. Storico riutilizzato. Altri 14 layer invariati. [Replica](https://github.com/AM1975MA/Test/blob/aace4092baa372fde4ccaeb821a5d9467bd96f8d/research/perseo_20261124/et/et136/revisione.md) · [Estremi](https://github.com/AM1975MA/Test/blob/aace4092baa372fde4ccaeb821a5d9467bd96f8d/research/perseo_20261124/et/et136/b/revisione.md).

## Le domande

| Modulo | Unica domanda | Misura primaria o verifica |
|---|---|---|
| Disponibilità | Quali strumenti potevo davvero considerare a quella data? | Copertura, cronologia ed esclusioni improprie |
| Famiglie | Quale linea rappresenta una data esposizione? | Copertura di famiglie distinte, scostamento dal sottostante |
| Ampiezza | Quanto è probabile un movimento estremo in entrambe le direzioni? | Brier contro volatilità |
| Segno | Dato un estremo, quanto è probabile che sia positivo? | Brier condizionato e AUC del segno |
| Magnitudine | Quanto vale in media il movimento nello scenario indicato? | Errore di stima per scenario e verifica delle code |
| Incertezza | Entro quale fascia ricade il rendimento? | Punteggio d’intervallo e copertura |
| Graduatoria | Quale ordine assegno ai candidati per il bersaglio stabilito? | Correlazione di rango o AUC secondo il bersaglio |
| Rosa | A parità di posti, quante opportunità restano accessibili? | Richiamo e precisione, ribassi aggiunti |
| Sostituzione | Quanto rende in più lo sfidante rispetto a chi uscirebbe? | MSE del differenziale contro zero e stima precedente |
| Costi | Quanto capitale assorbe la modifica? | Errore del preventivo contro attrito osservato |
| Dipendenza | Quanto rischio condividono le esposizioni? | Errore della covarianza prevista |
| Dimensionamento | Quale quota rispetta il budget di rischio assegnato? | Scostamento dal rischio obiettivo, concentrazione |
| Uscita | Quanto si evita uscendo ora? | Perdita evitata meno ripresa sacrificata a rientro fisso |
| Rientro | Quanto si recupera rientrando ora? | Differenziale netto a uscita e orizzonte fissi |
| Esecuzione | Quanto del piano è stato realizzato? | Scostamento di quantità, prezzi e tempi |

La tabella definisce i ruoli di ricerca. Solo una parte è già implementata in modo separato. Il numero di ETF è una decisione della strategia in funzione delle opportunità e dei vincoli. Due posti sono un controllo sperimentale.

## La strategia compone le risposte

Ogni risposta riporta data di disponibilità, identità degli strumenti, valuta, orizzonte, unità, riferimento, versione e condizioni di validità. Mancante, neutra e negativa sono condizioni differenti. Si può calcolare la probabilità di forte rialzo moltiplicando la probabilità di estremo per il segno condizionato sullo stesso evento. Per il rendimento atteso servono anche gli importi dei movimenti, incluso lo scenario centrale. Non sommare due volte volatilità, rischio o commissioni. Non scambiare la probabilità di forte rialzo con il vantaggio sul titolare.

Il coordinatore confronta mantenimento, sostituzione, variazione del peso e liquidità tra le azioni ammissibili. Per ogni azione espone beneficio atteso rispetto al mantenimento, costo, esposizione al rischio e incertezza. Applica la funzione obiettivo e i limiti concordati prima della prova. Registra quale risposta ha cambiato l’azione, quali alternative ha respinto e per quale motivo. Una scelta ottima dipende dall’obiettivo e dalle informazioni accessibili. Resta esposta all’errore di previsione.

## Regola per ogni nuova prova

1. Dichiarare domanda, risposta, campione, metrica locale, confronto semplice, soglia minima e incertezza prima degli esiti. Congelare anche le astensioni.
2. Misurare il componente su tutti i casi osservabili pertinenti, inclusi quelli poi scartati. Conservare il verdetto locale, anche se il conto sarà negativo. Se manca una misura locale registrare «non misurato».
3. Provare vecchio e nuovo componente con la stessa regola a valle, poi entrambi con la regola adattata. Calibrare separatamente sui soli dati precedenti maturi, con uguale budget e medesima procedura. Se si ottimizzano parametri usare finestre temporali interne e una successiva verifica esterna. Congelare i quattro abbinamenti prima degli esiti esterni.
4. Misurare l’interazione come variazione del vantaggio del nuovo sul vecchio tra le due regole. Separare azioni cambiate, capitale, costo degli errori e rinunce. Controllare anche attività e rischio comparabili. Senza disaccordi registrare «decisione invariata». Con incertezza elevata registrare «interazione inconclusiva».
5. Solo per la combinazione completa misurare patrimonio netto, CAGR, calo massimo, turnover, tempi di recupero, costi e stabilità. Ripetere stress e omissioni previste dalla scheda. Nessuna promozione senza verifica indipendente su dati nuovi.

## Cosa recuperare

| Evidenza | Decisione sul componente | Decisione sulla combinazione |
|---|---|---|
| HF03B | Conservare per stimare fasce sui titolari EU. Punteggio d’intervallo migliorato del 3,17%, stabile nei tre blocchi esaminati. | Nessun mandato di cambiare l’esposizione. |
| HF04 e F9 | Conservare come ipotesi di stima. In HF04 piccolo vantaggio incerto e 0 decisioni cambiate su 156. | La regola provata non sfrutta la modifica. |
| ET55 | Conservare il risultato di ordinamento EU. | I 15 cambi bloccati perdevano in media. Evitare di eliminare automaticamente il filtro. |
| ET108 ed ET111 | Beneficio locale USA da verificare. In EU e TR ET111 è peggiore nella stima puntuale. | Non promuovere gli abbinamenti. Nessuna interazione di soglia provata. |
| [ET122–125](https://github.com/AM1975MA/Test/blob/bbe105066a3a801734581f0fcaee5e98efb15061/research/perseo_20261124/et/et122/README.md) | Conservare persistenza e accelerazione EU come ipotesi, oltre alle fasce scalate nei tre panieri. | Segno incerto sul caso. Nessun vantaggio uniforme nei pesi, nessuna promozione. |
| ET119–121B | Conservare il risultato di graduatoria TR contro ORIG. Vantaggio incerto rispetto alla volatilità. | Nessuna prova di un miglior selettore finale o di un conto migliore. |

Prossima priorità di ricerca per l’orchestrazione. Verificare su dati nuovi la qualità delle fasce di rischio dei titolari, a previsione centrale fissa. Misurare separatamente se la fascia aiuta a dimensionare l’esposizione. Non cambiare le raccolte già registrate.
