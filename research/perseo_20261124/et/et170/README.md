# Perseo · ET170 A–E · 19 dicembre 2026

**Decisione.** Mantenere UNICA invariata. Il 60,97% direzionale USA sugli allarmi dipende in gran parte da due ETF con piccoli movimenti. Nessuno dei 29 eventi ampi e lineari sulle aperture UNICA dei rinnovi completi è stato intercettato.

[Protocollo](https://github.com/AM1975MA/Test/blob/237a2dc88c897d89709a76b83805b8eea8dd3504/docs/perseo/esperimenti/2026-12-19_ET170ABCDE_v1.md) · [Codice e impronte prima del punteggio](https://github.com/AM1975MA/Test/commit/d124f5fbca3ce4f3ba05bcdfd8486241e78db2ec)

Mandato della chat ETF dopo ET169, integrale ET159 adattato a cinque sedute. Tutti gli 84.278 abbinamenti ETF e piano P01 dal 2022. Nessuna coppia. Gennaio 2024–piani di ottobre 2026, 1.054.935 esiti validi su 1.163.740 previsioni, 53.960 USA, 102.889 EU e 898.086 TR. Storico riutilizzato, finestre sovrapposte, strumenti correlati. Mancano 0 / 598 / 14.987 esiti fra gli allarmi congiunti. Prezzi fermi, scambi mancanti e fine serie possono condizionare il confronto. Risultati nell’ordine USA / EU / TR.

## A e B · Ampiezza e continuità

Da apertura a quinta chiusura, cinque incrementi logaritmici, il primo intraday e gli altri fra chiusure. Ampiezza A uguale al modulo della somma diviso per la deviazione standard campionaria dei 60 rendimenti giornalieri precedenti per √5, almeno 48 osservazioni e deviazione positiva. Efficienza E uguale al modulo della somma diviso per la somma dei moduli, zero se immobile. Questo indicatore misura la linearità alle chiusure, non quella intraday.

102 aggiornamenti mensili con tutte le quinte chiusure mature prima del piano, memoria cumulativa dal 2022. Ridge 0,01 con standardizzazione e imputazione storica, variabili di volatilità ET168 e insieme completo ET169 con PCA, gruppo, shock e moto. Per ogni obiettivo si segnala il 10% giornaliero a punteggio più alto, arrotondato in alto, prima di osservare gli esiti. Stessa posizione originale per sciogliere parità. Brier su punteggi limitati a [0,1].

|Evento|Frequenza generale|Frequenza fra segnalati|
|---|---|---|
|A ≥ 1,5|13,13 / 11,69 / 11,63%|31,23 / 13,34 / 16,26%|
|E ≥ 0,7|24,44 / 24,28 / 23,38%|40,02 / 24,68 / 23,63%|
|Entrambi|10,21 / 8,17 / 8,18%|27,48 / 9,17 / 10,42%|
|A ≥ 2 ed E ≥ 0,8|4,22 / 2,66 / 2,90%|15,85 / 3,10 / 4,14%|

## C · Evento congiunto

|Paniere|Centrati su allarmi valutabili|Richiamo|Precisione sola volatilità|Casuale per giorno e decile σ60|
|---|---:|---:|---:|---:|
|USA|1.561 / 5.680|28,33%|27,50%|23,49%|
|EU|965 / 10.525|11,49%|8,35%|8,69%|
|TR|8.923 / 85.666|12,15%|9,56%|9,05%|

Controllo come attesa casuale sugli esiti disponibili. Riduzione relativa del Brier contro volatilità +0,22%, −0,07%, +0,07%. Intervalli tutti comprendenti zero. La soglia più severa usa un modello dedicato e non garantisce rilevanza in euro.

## D · Direzione e integrale

Accuratezza bilanciata su tutti gli allarmi congiunti, senza sapere se l’evento si verificherà. Pareggi esclusi. La soglia dei classificatori è la frequenza di rialzo nel rispettivo storico di addestramento. Quella delle due regressioni è zero. Target continui normalizzati per σ60√5 e limitati a ±5 in addestramento. L’integrale è la media dei cinque rendimenti semplici cumulati rispetto all’apertura. Non si sommano le variazioni giornaliere.

|Modello|USA|EU|TR|
|---|---:|---:|---:|
|Segno su tutti gli esiti|56,14%|52,41%|53,34%|
|Specialista su eventi congiunti maturi|60,97%|50,41%|51,89%|
|Rendimento log finale|51,90%|52,16%|51,49%|
|Integrale|52,49%|50,45%|51,86%|

Intervalli simultanei nominali 95% della misura primaria dello specialista, bootstrap circolare di 2.000 campioni, blocchi di tre rinnovi, Bonferroni sui tre panieri. USA 56,02–66,09%, EU 48,06–52,47%, TR 49,84–53,94%. Gli altri confronti sono esplorativi. L’integrale non domina la previsione del segno.

**Controlli aggiuntivi dopo il punteggio.** BIL e SHV contribuiscono 621 e 576 eventi corretti negli USA, insieme il 76,68% dei 1.561. Rimuovendoli solo dalla valutazione, senza riaddestrare né riempire i posti, restano 364 eventi su 4.252 allarmi con segno e l’accuratezza scende al 51,72%. Negli USA sotto σ60 giornaliera di 0,10% il movimento assoluto medio degli allarmi con segno è 0,097%. Sopra o alla soglia l’accuratezza è 51,14%. Distanziando di cinque sedute gli allarmi per ticker, senza escludere titoli, lo specialista ottiene 60,79 / 50,42 / 51,89%. Su movimenti effettivi almeno ±3% ottiene 52,28 / 47,34 / 48,62% su 207 / 824 / 5.166 casi. Quest’ultima selezione è conoscibile solo a posteriori.

**Salti notturni.** Media in punti base logaritmici sugli allarmi con tutti i prezzi di apertura disponibili. Il primo salto è già avvenuto quando si entra ed è escluso dal rendimento. Gli altri quattro e le cinque sedute sommano al risultato dall’apertura. La suddivisione per segno è descrittiva.

|Esito|Salto iniziale|Quattro notti|Cinque sedute|
|---|---|---|---|
|Positivo|+1,3 / +3,2 / −1,2|+22,8 / +51,9 / +38,0|+23,5 / +67,4 / +32,1|
|Negativo|+2,6 / +6,7 / +10,3|−25,6 / −19,6 / −24,6|−47,8 / −82,5 / −62,8|

## E · Aperture UNICA D2

Sulle 199 aperture manca un esito EU. Rimosso l'intero rinnovo EU j50 nel confronto. Veto quando scatta l’allarme congiunto e lo specialista è sotto la frequenza storica. Liquidità a zero, cinque sedute, pesi originali. 1.000 permutazioni dei titolari fino allo stesso peso escluso, ultima quota frazionabile. USD USA, EUR EU e TR. Differenziali in punti base medi per rinnovo completo.

|Paniere|Rinnovi|Allarmi|Centrati su eventi|Veti|Rialzi persi / cali evitati ±3%|Δ contro UNICA|Δ con risparmio 30 pb sul peso escluso|Δ casuale senza risparmio|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|USA|34|4|0/6|4|2 / 1|−17,01|−15,54|−14,99|
|EU|33|5|0/10|3|0 / 1|+6,83|+8,27|+4,97|
|TR|34|5|0/13|2|1 / 0|−0,30|+0,51|−0,25|

Soltanto 4 / 3 / 2 rinnovi con variabilità dei controlli. Nessun CAGR o cambiamento operativo. ET171 proposto per richiedere insieme una soglia economica assoluta e una relativa al rischio, mantenere tutti gli idonei, confrontare entro fasce di volatilità e verificare la concentrazione per singolo ETF. Servono nuovi piani P01 per conferma.

## Replica

Da et con gli input privati et168/inputs.sha256 e ref.sha256 eseguire bash et170/replica.sh. NumPy 2.3.5 e pandas 2.2.3. Finestre del tutto mancanti generano avvisi ed entrano con imputazione per i predittori. File pred con piano, seduta, indice ticker, peso, rendimento, A, E, salto iniziale, notti, intraday, area, σ60, poi obiettivi ampiezza, efficienza, entrambi, severo ripetuti per frequenza, volatilità, completo. Seguono frequenza e punteggio per generalista e specialista, medie storiche e previsioni per finale e area. File paths in decimali. CSV in frazioni salvo gain_pct e intervalli percentuali in brier e colonne da unica_bp a random0 in pb. audit esclude i pareggi. Controlli interni, nessuna revisione esterna.
