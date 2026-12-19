# Perseo · ET163 A–E · 19 dicembre 2026

**La dinamica comune è particolarmente importante in TR. L’attribuzione a settori economici resta aperta.** Il gruppo statistico può riflettere settore, area, valuta, stile, duration o materia prima. Il residuo contiene anche rumore e fattori omessi. Nessuna promozione o modifica a UNICA.

[Protocollo depositato](https://github.com/AM1975MA/Test/blob/62b2745a8e861495f020bcb67d6172285bc52155/docs/perseo/esperimenti/2026-12-19_ET163ABCDE_v1.md) · 3 gennaio 2022 – 2 novembre 2026 · 58 rinnovi per paniere · USD in USA ed EUR in EU e TR · simulazioni lorde di imposte con costi. Per le tre colonne l’ordine è sempre USA, EU, TR.

## A e B · Che cosa ha generato la crescita

Sul campione completo di 84.278 osservazioni ETF-piano idonee (4.408, 8.265 e 71.605), 76, 157 e 1.748 strumenti distinti nei rispettivi panieri. I numeri sono punti logaritmici annui. Sommandoli prima dell’arrotondamento si ottiene 100 × log(1 + CAGR in frazione).

|Componente|USA|EU|TR|
|---|---:|---:|---:|
|Movimento del paniere a beta unitario|8,90|5,99|6,07|
|Effetto del beta rispetto a uno|2,66|0,76|5,32|
|Movimento comune aggiuntivo del gruppo statistico|14,05|7,57|24,86|
|Residuo del fondo|21,09|10,34|10,23|
|Scarto di esecuzione stop rispetto alla prossima apertura|−1,61|0,58|−5,29|
|Costi|−4,67|−3,44|−5,40|
|Intervallo iniziale ereditato prima del primo piano|0,32|0,00|0,45|
|Totale netto|40,75|21,80|36,25|

Il controllo previsto dal protocollo usa i 58.030 rappresentanti P01 come ET161. Mercato incluso beta 11,38 / 5,65 / 11,37, gruppo 14,17 / 7,74 / 25,72 e residuo 21,16 / 11,27 / 9,40. L’estensione a tutti gli idonei include anche repliche che possono sovrappesare certi temi. Sedici posizioni-piano di UNICA idonee non sono rappresentanti, ma sono sempre conservate nel conto.

I rendimenti tra aperture delle posizioni dopo il ribilanciamento e prima degli stop, più esecuzioni e costi, riproducono il NAV di Q D2 con errore giornaliero inferiore a 6 × 10⁻¹⁶. Per concatenare ogni contributo giornaliero si moltiplica per log(1+r)/r. La liquidità ha rendimento nullo. La media equiponderata del paniere esclude la famiglia dello strumento. Non è un indice azionario puro.

Ogni rinnovo usa tutte le aperture anteriori disponibili, minimo 60 osservazioni, senza scartare storia. Nessun nuovo modello di selezione. Il gruppo comprende fino a cinque idonei esterni alla famiglia con correlazione positiva più elevata sui rendimenti depurati. Si stima il beta del gruppo insieme al mercato e si sottrae al gruppo la sua esposizione al mercato. Coefficienti fermi fino al rinnovo. I movimenti futuri entrano solo nella contabilità. La storia dei componenti correnti può precedere il loro ingresso nel paniere. Non è una verifica indipendente dell’idoneità storica.

**Settori documentati.** Controllo separato usando solo il campo gruppo già presente in U91 e aggregazioni esplicite in categories.py. Nessuna inferenza dai nomi. Almeno due altri fondi, anche di famiglie coincidenti tra loro nel campione esteso. Il catalogo statico non certifica i pesi settoriali a ogni data. In TR 29 etichette compilate su 1.848, incluse voci non settoriali. Copertura capitale-tempo sul totale idonei 28,54% / 39,86% / 0,47%. Contributi settoriali osservabili +1,67 / +1,77 / +0,11. Residui sulle sole quote coperte +10,73 / +6,96 / +0,13. Restano indivisi +22,75 / +9,18 / +34,86. Gli zeri di archivio a copertura nulla indicano assenza di misura. Per chiudere servono composizioni o indici documentati alla data, con trattamento delle valute e delle classi coperte. Prezzi D2 e correzioni Q invariati, dividendi, cambi e disponibilità storica non certificati indipendentemente.

## Analisi aggiuntiva retrospettiva · Separata dal walk forward

Classi economiche e temi ricavati dai ticker USA e dai nomi e indici TR del catalogo Q, oltre ai gruppi U91 EU. La mappa retro/tags è statica, non verificata alla data. Le materie prime USA sono famiglie di attività, non settori azionari. Sono necessarie due alternative esterne alla famiglia per l’attribuzione e una per il sorteggio a pari rischio. A parità di mercato e costi, le ultime tre righe di attribuzione sostituiscono gruppo e residuo statistici.

|Tutti gli idonei|USA|EU|TR|
|---|---:|---:|---:|
|Copertura capitale-tempo %|59,89|39,86|63,81|
|Settore, tema o attività, punti log annui|10,10|1,77|15,44|
|Residuo dei soli fondi coperti|12,75|6,96|13,96|
|Resto non separabile dopo il mercato|12,29|9,18|5,69|
|CAGR mediano controlli di categoria %|42,12|16,11|28,72|
|Copertura controlli %|29,95|57,12|59,04|

In TR la componente comune dei minerari vale +13,93 punti log annui, blockchain +5,02 ed energia pulita −4,40. In USA petrolio +5,39 e metalli +2,50. I soli semiconduttori XSD in USA e due ETF in TR pesano +7,41 e +6,59 punti log residui rispetto alla tecnologia ampia. Una classificazione più fine potrebbe riattribuirne una parte al sottosettore. Nessuno di questi contributi identifica capacità predittiva autonoma. File retro/sectors per classe, days e covered espressi in percentuale del capitale-tempo, legs per piano.

Correzione di qualità. Le prime tabelle settoriali anteriori al riallineamento per identificativo sono superate. Verificata la corrispondenza tra ogni ticker e la propria classe in tutte le versioni. Serie giornaliere non settoriali identiche prima e dopo la correzione. Usare solo questa versione e il pacchetto aggiornato.

## C · Gestione dopo l’ingresso

|Conto|USA CAGR / DD %|EU CAGR / DD %|TR CAGR / DD %|
|---|---:|---:|---:|
|UNICA D2|50,30 / −24,84|24,36 / −18,83|43,69 / −26,31|
|Detenzione fino al rinnovo|49,53 / −42,22|23,18 / −20,27|30,75 / −38,13|

Stessi pesi effettivi iniziali di UNICA, poi quote ferme, 15 punti base e un’unità monetaria per ordine sul turnover. Il confronto comprende uscite, rientri, ribilanciamenti e cambi intermedi, inclusi quelli di TR. Lo scarto diretto degli stop nella tabella A misura solo il prezzo di vendita rispetto all’apertura successiva. In TR l’intero pacchetto di gestione aggiunge 12,93 punti di CAGR sullo storico, con intervallo descrittivo del differenziale log annuo che comprende zero. In USA la differenza maggiore è nel calo massimo. DD misurati tra aperture.

## D · Concentrazione

I tre mesi solari migliori pesano 31,59% / 30,87% / 45,14% della crescita log. Azzerando quei rendimenti a calendario invariato i CAGR scendono a 32,15% / 16,27% / 22,00%. In TR, quando il paniere aveva guadagnato nelle 63 sedute anteriori, il gruppo ha contribuito +125,55 punti log cumulati in 867 intervalli contro −5,47 in 364 intervalli negli altri regimi classificati. Durate diverse. In USA il solo 2025 produce 56,44 dei 101,87 punti log residui cumulati. In EU il residuo è negativo nel 2024. Vedere periods.csv per anno, regime e concentrazione.

## E · Controlli casuali condizionati

1.000 percorsi per paniere e variante. Mediane dei CAGR e dei drawdown, calcolate separatamente. Dati di tutti gli idonei.

|Controllo|USA CAGR / DD %|EU CAGR / DD %|TR CAGR / DD %|
|---|---:|---:|---:|
|Rischio|23,66 / −27,51|8,67 / −25,22|13,22 / −32,25|
|Rischio e gruppo statistico|33,10 / −25,14|14,90 / −17,28|34,99 / −29,07|
|Copertura rischio / gruppo %|84,3 / 60,1|100 / 91,5|97,9 / 83,1|
|Gruppo con detenzione fino al rinnovo|34,27 / −43,54|13,97 / −21,11|28,04 / −38,48|

Il controllo per rischio e gruppo sui soli rappresentanti dà CAGR 32,33 / 12,91 / 35,06% con copertura 61,3 / 93,0 / 85,6%. Soglia dell’80% mancata negli USA. Il controllo settoriale documentato non raggiunge la soglia in alcun paniere. Una sola alternativa può essere ripetuta. Estratti per singola posizione, possibili coincidenze. Beta entro 0,25 e volatilità tra 80 e 125% dell’originale, senza equivalenza garantita della covarianza complessiva. Differenze medie assolute di beta per il gruppo 0,089 / 0,093 / 0,113 e di volatilità relativa 10,7 / 8,8 / 8,4%.

Le simulazioni condizionali sostituiscono il rendimento del fondo conservando i pesi giornalieri, lo scarto stop e i costi originali. Se manca un’alternativa resta l’originale. Questi percorsi ereditano decisioni legate ai titoli di UNICA e non sono strategie autonome negoziabili. Nessuno dei mille supera UNICA nei due controlli principali, dato che non equivale a significatività statistica. Sensibilità aggiunta dopo il primo calcolo con pesi iniziali e stessi costi della detenzione, senza uscite intermedie. In TR il confronto coerente passa a 30,75% contro 28,04%, 89 controlli su 1.000 raggiungono o superano il riferimento. Intervallo descrittivo 95% della differenza log annua da −3,20 a +8,02 punti. In EU 23,18% contro 13,97%. Bootstrap circolare dei differenziali medi per piano, 2.000 campioni a blocchi di tre rinnovi, senza correzione per prove multiple. Storico ampiamente riutilizzato.

## Decisione e replica

Prima verificare gruppi economici su dati disponibili alla data, poi separare rotazione di gruppo e selezione interna su date nuove, con difese ricalcolate autonomamente sui controlli. Priorità TR per rotazione e gestione, EU per residuo, USA per copertura e concentrazione. ET164 non avviato.

Dal percorso et del ramo di ricerca usare bash et163/replica.sh con Python, NumPy 2.3.5 e pandas 2.2.3, P01 et119/out/forecast e archivio privato private/ETF/Perseo_Q_Ricerca_20261213.zip. Verificare inputs.sha256. I file nella radice di et163 usano i rappresentanti, quelli in all tutti gli idonei. daily contiene frazioni giornaliere, legs espone beta, volatilità e supporto, paths i percorsi sintetizzati, summary le mediane, beat la frequenza di superamento del riferimento pertinente, attribution i punti log annui, periods i punti log cumulati. Non sommare catalog e group, due attribuzioni alternative. Registro delle operazioni originarie e quotazioni restano nel pacchetto Q privato. Verifica automatica tramite check.py. Nessuna revisione esterna indipendente.
