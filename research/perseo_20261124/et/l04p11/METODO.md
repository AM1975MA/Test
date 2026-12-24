# L04P11 · Metodo e replica

[Piano registrato](https://github.com/AM1975MA/Test/blob/f1866ee3bffecaba605a3ea76c7170cc666e49a7/research/perseo_20261124/et/l04p11/PIANO.md) · [Base L04P10](https://github.com/AM1975MA/Test/blob/71ea407486a3cc3470668f7398d042a44768529f/research/perseo_20261124/et/l04p10/METODO.md)

## Domanda e dati

Si verifica se una rete distingue il segno del rendimento di un ETF rispetto al proprio gruppo e se questa informazione aiuta a prevedere la direzione degli estremi assoluti. Il rendimento semplice va dall’apertura alla ventesima chiusura. Un estremo assoluto ha rendimento almeno +3% o al massimo −3%. Si richiedono prezzi validi alle estremità e venti volumi positivi. Si mantengono le date, il catalogo e gli allarmi congelati di L04P10.

Si procede separatamente su TR, USA ed EU. Il modello di ciascuna area è condiviso fra i suoi ETF. Ogni ticker disponibile riceve una previsione. Solo gli esiti osservabili entrano nelle metriche. Il catalogo precedente ad aprile 2022 è ricostruito dalle serie disponibili, con almeno uno scambio valido nelle 20 sedute precedenti. È possibile una distorsione da sopravvivenza. Dal primo rinnovo P01 si conserva il gruppo dell’ultimo rinnovo osservato. Lo storico è già stato studiato.

## Definizione del residuo

Per un ETF che rende +4% mentre il resto del mercato rende +1% e il suo gruppo +5%, il contributo di mercato è +1 punto, quello del gruppo rispetto al mercato è +4 punti e il residuo è −1 punto. Il titolo ha guadagnato, ma ha fatto peggio del gruppo. Questo esempio spiega perché un buon segno relativo può non bastare per il segno assoluto.

1. Per ogni ETF si calcola la correlazione di Pearson con gli altri sui rendimenti logaritmici giornalieri limitati a ±0,35, fino alla chiusura precedente al rinnovo. Si usano al massimo 120 sedute e almeno 60 osservazioni valide comuni. Gruppi locali sovrapponibili, fino a otto vicini con correlazione da 0,30 incluso a 0,98 escluso. Il limite superiore riduce l’influenza di strumenti quasi identici senza garantire che tutti i duplicati siano esclusi. La scelta avviene a ogni rinnovo P01 e ogni 21 sedute nel tratto precedente. È una misura di affinità storica, indipendente dalle etichette settoriali.
2. Il mercato M è la media aritmetica equiponderata degli altri ETF della stessa area. G è la media degli altri ETF selezionati per quel titolo. Il contributo del gruppo è C = G − M. Il residuo R è il rendimento del titolo meno G. Il ticker è escluso da entrambe le medie. La scomposizione è additiva e non stima beta o coperture negoziabili.
3. Per misurare gli esiti si considerano gli altri titoli con rendimento osservabile. Con meno di tre vicini validi G coincide con M e C è nullo. Si ripete la misura sul sottoinsieme con gruppo locale valido. Questa disponibilità futura serve soltanto per ricostruire gli esiti. Per gli ingressi si usano esclusivamente i componenti attivi alla data della previsione. I valori assoluti delle componenti fino a 10⁻¹² non hanno un segno valutabile.

## Modelli neurali

Le sintesi del contesto usano gli ultimi cinque rendimenti normalizzati e le otto statistiche di rendimento e volatilità a 5, 20, 60 e 120 sedute derivate da L04P9. Un primo blocco di 13 valori media gli altri ETF attivi. Il secondo misura lo scarto del gruppo da questa media. Completa il contesto il numero di vicini attivi diviso per otto.

| Codice | Variabile prevista | Ingressi |
|---|---|---|
| M | Segno del mercato escluso il titolo | Primo blocco, 12 neuroni tanh e due uscite |
| C | Segno del contributo del gruppo | Intero contesto, 12 neuroni tanh e due uscite |
| D | Segno residuo | Sola storia e identità del ticker |
| L | Segno residuo | Storia, identità e contesto, senza messaggi tra nodi |
| R | Segno residuo | Come L, con attenzione appresa e tre canali di correlazione su tutta l’area |
| P | Controllo di R | Stessa rete, segni residui mescolati tra titoli validi dello stesso giorno |

Per il residuo si impiega la struttura di L04P10 con 25 rendimenti, 25 indicatori di osservazione, otto statistiche, quattro parametri di identità e, salvo D, 27 variabili di contesto. Strati tanh da 16 e 12 neuroni e due uscite. R e P ricevono messaggi da tutti gli altri nodi, anche fuori dal gruppo locale. I tre canali di correlazione hanno ritardi 0, 1 e 5. Ogni esperimento ha due inizializzazioni, 147 e 347, mediate in probabilità. I confronti riguardano il contributo predittivo di queste configurazioni. Non identificano causalità economica.

## Validazione temporale

Per una previsione all’apertura d gli ingressi si fermano a d−1 e l’ultima apertura di training è d−20. All’indice 10 si eseguono otto epoche. Si conserva lo stato AdamW con un’epoca sull’intera storia crescente a ogni rinnovo successivo, 19 cumulative al primo test esterno e 52 all’ultimo. Tassi 0,003, 0,0015 e 0,00075 rispettivamente fino alla ottava, alla ventiquattresima e poi. Gradiente limitato a 1 e decadimento 0,01. Una data pesa uno nel proprio batch, ripartito fra esiti validi del compito. Batch da 48 date per M e C e fino a 10, 144 e 88 per gli altri modelli su TR, USA ed EU.

Le origini interne partono dall’indice 10. Alle 34 origini esterne da gennaio 2024 a ottobre 2026 si usano solo previsioni precedenti con esito chiuso. Le origini esterne passate entrano nella validazione successiva quando mature. La temperatura 1, 0,75 o 1,5 è scelta per minima perdita logaritmica interna binaria per ciascuna componente. Le stime esterne e le scelte vengono congelate prima dei punteggi.

La prova di trasferimento mantiene la decisione di allarme o centro P10. Si combinano i logit grezzi delle previsioni interne per stimare il segno degli estremi assoluti. Regressione logistica con intercetta libera, log loss a pari peso per mese e penalità 0,01 per la somma dei quadrati delle pendenze. Si stima su precedenti previsioni con estremi maturati. Sullo stesso campione interno si fissa la soglia per BA binaria fra 0,35 e 0,65 a passi di 0,05, preferendo 0,5 in parità. La misura decisiva è sulle date esterne. B usa soltanto il segnale di P10 ricalibrato, MC aggiunge mercato e gruppo, MCR anche il residuo. P10 è la previsione originale congelata. La differenza fra MCR e MC isola l’aggiunta di R alla combinazione.

## Metriche e limiti

- AUC calcolata per mese con entrambi i segni e poi mediata. Brier binario medio degli errori quadratici delle probabilità, ogni mese valido pesa uno. La probabilità fissa di 0,5 dà Brier 0,25. Per il segno assoluto si valutano tutti gli estremi reali, compresi quelli non segnalati.
- Per le decisioni si ripartisce il peso di ciascun mese sugli esiti disponibili. Richiamo con segno = estremi corretti su tutti gli estremi. Precisione con segno = estremi corretti sugli allarmi. Opposti e persi hanno per denominatore tutti gli estremi. Gli allarmi su esiti centrali e gli estremi persi rimangono identici per costruzione. I conteggi per singolo ETF sono grezzi.
- Le bande del piano usano gli stessi mesi per ogni confronto e mantengono i ticker riuniti. Otto contrasti per area e lunghezza, bootstrap circolare di 10.000 campioni, correzione Bonferroni. I panieri riutilizzano i segnali fissi e non costituiscono repliche indipendenti. La verifica con date distanziate conserva la prima e poi la prima distante almeno 20 sedute dall’ultima ammessa. Le soglie aggiuntive di scarto residuo dell’1% e del 3% sono diagnostiche e non cambiano la selezione.
- I gruppi e le finestre giornaliere si sovrappongono. La precisione statistica dipende soprattutto dal numero di date. La diagnosi locale è condizionata alla disponibilità futura degli esiti e non è una regola di selezione operativa.

## Come riprodurre

Estrarre l’archivio privato e lanciare dalla radice `bash p11/replica.sh`. Ricrea gli ingressi giornalieri, verifica i gruppi, ripete selezione interna e calcolo delle metriche usando le previsioni grezze salvate. In una seconda cartella `bash p11/replica.sh fit` ripete anche gli addestramenti. Dal solo repository occorre estrarre la base privata P10 indicata nel piano e affiancare p11, poi usare la modalità fit. Per rigenerare il rapporto usare `python -B p11/report11.py`. Le versioni sono in ambiente.txt. Le impronte verificano i byte nell’ambiente originale. Altre piattaforme possono introdurre scarti numerici. Autocontrolli tecnici sullo stesso storico.