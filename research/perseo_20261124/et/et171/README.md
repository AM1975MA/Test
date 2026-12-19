# Perseo · ET171 A–E · 19 dicembre 2026

**Decisione.** UNICA invariata. Il vincolo assoluto risolve la concentrazione in BIL e SHV ma scompare il vantaggio direzionale USA. Il veto peggiora il rendimento medio in tutti i panieri.

[Protocollo](https://github.com/AM1975MA/Test/blob/1930c95ace51a856925a1114bfde51b41431c95a/docs/perseo/esperimenti/2026-12-19_ET171ABCDE_v1.md) · [Codice e impronte prima del punteggio](https://github.com/AM1975MA/Test/commit/ae5591cd47f4fa160cf65780cf1c28bd8643d98c)

Mandato della chat ETF dopo ET170. Tutti gli 84.278 abbinamenti ETF e piano P01 dal 2022, senza coppie. 102 aggiornamenti mensili con tutte le quinte chiusure mature prima del piano. Gennaio 2024–piani di ottobre 2026, 1.054.935 esiti validi su 1.163.740 previsioni. Storico riutilizzato, finestre sovrapposte, strumenti correlati. Mancano 0 / 601 / 7.343 esiti fra gli allarmi principali. Possibile selezione per scambi mancanti e fine serie. Ordine USA / EU / TR.

## A · Definizione e sensibilità

Rendimento semplice dall'apertura alla quinta chiusura in valore assoluto almeno 3%. In aggiunta, modulo del log rendimento almeno 1,5 volte σ60√5 e almeno il 70% della somma dei moduli dei cinque incrementi log dalla prima apertura. Volatilità giornaliera campionaria sulle precedenti 60 sedute, almeno 48 osservazioni. Ridge 0,01 con standardizzazione e imputazione storica, variabili di volatilità ET168 e insieme completo ET169 con PCA, gruppo, shock e moto. Modelli separati per soglia e paniere. Primo 10% giornaliero a punteggio più alto prima di osservare gli esiti, arrotondato in alto, parità in ordine originale. Percentuali di eventi osservati nel paniere e fra segnalati.

|Soglia|USA base → allarmi|EU base → allarmi|TR base → allarmi|
|---|---:|---:|---:|
|1%|7,51 → 9,79%|7,58 → 8,99%|7,28 → 9,16%|
|2%|6,96 → 9,95%|6,94 → 8,74%|6,35 → 8,79%|
|3%|5,92 → 8,71%|5,13 → 7,65%|4,82 → 8,39%|
|5%|2,87 → 7,10%|1,64 → 4,13%|2,17 → 7,16%|

## B · Rischio comparabile

|Paniere|Eventi su validi|Centrati su allarmi|Richiamo|Precisione sola volatilità|Casuale per giorno e decile σ60|
|---|---:|---:|---:|---:|---:|
|USA|3.195 / 53.960|495 / 5.680|15,49%|9,07%|7,41%|
|EU|5.281 / 102.889|805 / 10.522|15,24%|8,07%|7,12%|
|TR|43.331 / 898.086|7.833 / 93.310|18,08%|8,43%|7,69%|

Controllo come attesa casuale sugli esiti disponibili a pari numero di segnalazioni per giorno e decile ordinato (σ mancante in coda). Riduzione relativa Brier del completo contro volatilità −0,31%, −0,12%, +0,03%. Intervalli tutti comprendenti zero. Brier su punteggi limitati a [0,1].

## C · Direzione

Accuratezza bilanciata dello specialista addestrato sui soli eventi maturi al 3%, con soglia pari alla frequenza di rialzo di quegli eventi. Esclusi i pareggi. Intervalli nominali simultanei 95% della misura primaria con 2.000 campioni bootstrap circolari a blocchi di tre rinnovi, Bonferroni sui tre panieri. Altri confronti esplorativi.

|Paniere|Tutti gli allarmi|Solo allarmi corretti ex post|Allarmi distanziati di cinque sedute per ETF|
|---|---:|---:|---:|
|USA|50,00% [47,32–52,42]|50,90%|51,18%|
|EU|48,91% [46,12–51,80]|49,28%|49,88%|
|TR|50,98% [49,06–52,89]|51,27%|50,83%|

Due modelli separati per eventi positivi e negativi. Fra gli allarmi rialzisti sono saliti con tutti i requisiti 291 / 5.680, 424 / 10.595 e 4.298 / 92.199. Fra quelli ribassisti sono scesi con tutti i requisiti 225 / 5.680, 297 / 10.422 e 3.459 / 92.473. Nella stessa lista ribassista si contano 237, 454 e 3.880 eventi rialzisti. Le due liste condividono 1.495, 3.197 e 51.280 osservazioni valide. La selezione coglie soprattutto il rischio di movimento.

## D · Concentrazione e generalizzazione

BIL e SHV non contribuiscono agli allarmi USA con segno valutabile. I primi tre contributori ai successi sono UNG, XSD e SLV con 96 / 495, in EU 90 / 805 e in TR 229 / 7.833. Esclusi i primi tre a posteriori senza riempire i posti, accuratezza 50,10 / 49,01 / 50,99%. Confronto diagnostico.

Per ogni paniere, i tre ticker con più eventi maturi prima di gennaio 2024 sono stati esclusi uno alla volta dalle statistiche supervisionate e dalla normalizzazione del modello. Graduatorie ricalcolate su tutti, componenti di gruppo congelate. Sul resto degli allarmi accuratezza 49,31–50,05% USA, 48,89–49,04% EU, 50,94–50,97% TR. Sugli esclusi 45,39–53,96%, 47,35–48,14%, 51,11–52,89%, con soli 4–24 eventi intercettati per singolo titolo. Nessuna evidenza di trasferibilità robusta.

## E · Aperture UNICA D2

Sulle 199 aperture manca un esito EU. Rimosso l'intero rinnovo EU j50 nel confronto. Veto quando scatta l’allarme congiunto e lo specialista è sotto la frequenza storica. Liquidità a zero, cinque sedute, pesi originali. 1.000 permutazioni dei titolari fino allo stesso peso escluso, ultima quota frazionabile. USD USA, EUR EU e TR. Differenziali in punti base medi per rinnovo completo.

|Paniere|Rinnovi|Centrati su eventi|Veti|Rialzi persi / cali evitati ±3%|Δ contro UNICA|Δ con risparmio 30 pb sul peso escluso|Δ casuale senza risparmio|
|---|---:|---:|---:|---:|---:|---:|---:|
|USA|34|2/6|8|3 / 1|−51,82|−48,73|−48,42|
|EU|33|4/9|15|3 / 1|−24,61|−18,77|−27,88|
|TR|34|5/13|18|6 / 3|−53,13|−46,66|−51,17|

I 41 veti eliminano quattro eventi con tutti i requisiti, tutti positivi. I conteggi per paniere possono includere strumenti comuni. Il costo opportunità è in buona parte comune ai controlli con identica esposizione. Solo 8 / 11 / 15 rinnovi con variabilità dei controlli. Nessun CAGR o cambio operativo.

## Ripresa e replica

ET172 proposto come verifica prima di ulteriori modelli. Misurare separatamente il contributo incrementale di informazioni comuni di mercato, gruppo e singolo ETF al segno, a parità di rischio e data, con un riferimento semplice e nuovi piani P01 per conferma. Nessuna promozione.

Da et con gli input privati et168/inputs.sha256, ref.sha256 ed et170.sha256 eseguire bash et171/replica.sh. NumPy 2.3.5 e pandas 2.2.3. File pred con le prime dodici colonne di ET170, poi sei obiettivi 1/2/3/5%, positivo, negativo ripetuti per frequenza, volatilità, completo. Seguono frequenza e punteggio dello specialista e tre blocchi per esclusione (punteggio evento, frequenza segno, punteggio segno). File paths in decimali. CSV in frazioni salvo gain_pct e intervalli percentuali in brier e colonne da unica_bp a random0 in pb. check verifica corrispondenza con ET170, incremento dei campioni e allarmi distanziati. Ignorare la metrica ba sui sottogruppi definiti dal veto stesso. Replica interna, nessuna revisione esterna.
