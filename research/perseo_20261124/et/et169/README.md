# Perseo · ET169 A–E · 19 dicembre 2026

**Decisione.** UNICA invariata. Il modello individua soprattutto il recupero della volatilità dopo un periodo calmo. L'asimmetria ribassista osservata quando il raddoppio avviene è diluita dai falsi allarmi. Non usare il segnale per vendere o escludere.

[Protocollo](https://github.com/AM1975MA/Test/blob/843bab06dbfbdbcf8bbb4d00d22ab7e5995c1dc5/docs/perseo/esperimenti/2026-12-19_ET169ABCDE_v1.md) · [Codice e impronte prima del punteggio](https://github.com/AM1975MA/Test/commit/fb1754bf0bd1a4863a5d54f1229b1ef0ce178d34)

Mandato della chat ETF dopo ET168. Tutti gli 84.278 abbinamenti ETF e piano P01 dal 2022. Nessuna coppia. Valutazione giornaliera gennaio 2024–piani di ottobre 2026. Riutilizzo dello storico, esiti sovrapposti, 34 rinnovi per paniere. Su 1.163.740 previsioni, 1.049.543 esiti validi. Rispetto a ET168 mancano altri 30.470 rapporti per storia insufficiente, denominatore nullo o dati non disponibili. Sul 10% segnalato restano fuori 0 / 373 / 11.060 esiti in USA / EU / TR. Possibili effetti di liquidità, prezzi fermi e fine serie.

## A · Volatilità relativa

Rapporto R tra deviazione standard campionaria dei cinque log rendimenti futuri chiusura-chiusura e quella delle precedenti 20 sedute (almeno 16, positiva oltre 1e−10). Si richiede esito ET168 valido. Primo rendimento incluso il salto notturno, segno economico dall'apertura alla quinta chiusura. Volatilità elevata può derivare da movimenti alternati.

102 aggiornamenti con tutte le etichette mature prima dell'apertura di ciascun piano, dal 2022. Ridge 0,01, imputazione media e standardizzazione cumulativa, addestramento separato per paniere. Riferimenti frequenza storica e sei caratteristiche di volatilità ET168 a 5, 20, 60 sedute. Completo con dinamica PCA, gruppo, rapporti fra volatilità, shock, moto standardizzato e quota di rendimenti nulli. Graduatorie grezze, troncamento [0,1] per Brier. Ogni giorno primo 10% arrotondato in alto per ciascun obiettivo prima di conoscere gli esiti. Parità in ordine originale. Ordine dei risultati sempre USA / EU / TR.

|Evento|Frequenza generale|Frequenza fra segnalati|
|---|---|---|
|Compressione R ≤ 0,5|11,28 / 14,25 / 14,44%|18,93 / 20,96 / 23,05%|
|Espansione R ≥ 1,5|12,83 / 14,26 / 14,49%|22,87 / 24,94 / 26,73%|
|Esplosione R ≥ 2|4,31 / 4,45 / 5,08%|8,47 / 8,88 / 10,65%|

## B · Stagnazione anomala

R ≤ 0,5 insieme a rendimento finale entro ±0,30%. Sopra la mediana giornaliera di volatilità passata il tasso passa da 1,35 / 2,01 / 2,32% a 1,58 / 3,12 / 7,59% tra i segnalati, ma solo 2,19 / 2,24 / 3,36% delle pause in questa metà vengono intercettate. Nella metà meno volatile il richiamo è 50,80 / 47,22 / 43,41%. La graduatoria generale favorisce strumenti già tranquilli.

## C · Anticipo

|Paniere|Esplosioni su validi|Allarmi corretti su validi segnalati|Richiamo|Precisione sola volatilità|Controllo per decili σ20|
|---|---:|---:|---:|---:|---:|
|USA|2.326 / 53.960|481 / 5.680|20,68%|7,48%|5,30%|
|EU|4.571 / 102.686|955 / 10.750|20,89%|9,89%|6,31%|
|TR|45.352 / 892.897|9.546 / 89.593|21,05%|11,00%|6,65%|

Controllo casuale con identico numero di segnalazioni per giorno e decile, attesa sui validi. Riduzione relativa Brier del completo rispetto alla volatilità +0,41% [−0,30%, +1,13%], +0,34% [−1,15%, +2,16%], +0,69% [−0,45%, +1,93%]. Bootstrap circolare 2.000 campioni, blocchi di tre rinnovi, intervalli simultanei nominali 95% con Bonferroni sui tre panieri. Nessun vantaggio robusto.

Fra le previsioni corrette, in 295 / 612 / 6.048 casi il primo movimento assoluto di almeno due σ20 avviene dalla seconda alla quinta seduta. Con σ5 passata inferiore a 1,5 σ20 precisione 8,88 / 8,85 / 10,61%. Sensibilità della precisione al numero di allarmi, 9,33 / 9,83 / 12,33% al 5% e 7,01 / 7,50 / 9,07% al 20%. Con soglia R ≥ 2,5 e filtro 10% la precisione è 3,17 / 2,88 / 4,50%. Verifica aggiuntiva distanziando gli allarmi sul singolo ticker di almeno cinque sedute, 187 su 2.257, 332 su 4.309, 3.146 su 31.722.

**Controllo del denominatore.** Rapporto mediano σ20/σ60 negli allarmi 0,824 / 0,813 / 0,772 contro 0,992 / 0,996 / 0,997 fuori. Mantenendo gli stessi allarmi ma richiedendo il raddoppio rispetto a 60 sedute, precisione 3,19 / 2,76 / 3,59% contro frequenza generale 3,35 / 3,74 / 4,07% sui casi valutabili. Nessun nuovo addestramento per questa verifica. Sullo stesso campione i rendimenti finali almeno ±3% in valore assoluto sono meno frequenti negli allarmi (13,10 / 7,76 / 6,12%) che altrove (18,22 / 11,92 / 12,78%). Il modello intercetta un ritorno verso livelli abituali più facilmente di un movimento eccezionale.

## D · Direzione

Tra gli allarmi corretti il rendimento è negativo nel 60,50 / 66,49 / 57,07% dei casi, inclusi i pareggi nel denominatore. Rialzi ≥3% contro ribassi ≤−3% rispettivamente 46 contro 92, 38 contro 124, 440 contro 781. Su tutti gli allarmi i ribassi di qualunque entità sono invece 42,41 / 45,66 / 43,03%. Sapere quali allarmi si avverano richiederebbe i prezzi futuri.

Accuratezza bilanciata con soglia pari alla frequenza storica di rialzo nel rispettivo addestramento, esclusi i pareggi. Su tutti gli allarmi il modello addestrato sui soli raddoppi maturi ottiene 49,68 / 49,85 / 49,11%, quello generalista 51,87 / 50,61 / 51,69%. Gli intervalli includono il 50%. Fra i soli allarmi corretti il generalista USA raggiunge 58,30% [48,63%, 67,22%], risultato condizionato e incerto. Nessuna inversione a posteriori.

## E · Aperture UNICA D2

Sulle 199 aperture manca un esito EU. Per confronti omogenei escluso l'intero rinnovo EU j50. Liquidità a rendimento zero quando scatta l'allarme e il punteggio rialzista condizionale è inferiore a 0,5. Soglia assoluta per il veto, distinta dalla soglia bilanciata di D. Pesi originali, cinque sedute, USD USA ed EUR EU e TR. Controlli con 1.000 permutazioni dei titolari fino allo stesso peso escluso, ultima quota frazionabile.

|Paniere|Rinnovi|Esplosioni intercettate|Veti|Rialzi persi / ribassi evitati a ±3%|Differenza media vs UNICA in pb|Con 30 pb risparmiati sul peso escluso|Casuale medio senza risparmi|
|---|---:|---:|---:|---:|---:|---:|---:|
|USA|34|0/4|4|2 / 0|−16,47|−15,07|−20,00|
|EU|33|2/6|4|1 / 1|+14,14|+15,66|+15,11|
|TR|34|1/5|4|0 / 1|+8,40|+9,58|−3,54|

Solo 4 / 4 / 3 rinnovi con effettiva variabilità dei controlli. Risultato esplorativo, nessun CAGR o cambio operativo. ET170 proposto per addestrare direttamente su movimenti ampi rispetto a 60 sedute e distinguere salto notturno, movimento sfruttabile dall'apertura e oscillazione senza direzione. Servono nuovi piani P01.

## Replica

Da et con gli input privati indicati in et168/inputs.sha256 e ref.sha256 eseguire bash et169/replica.sh. NumPy 2.3.5 e pandas 2.2.3. Finestre del tutto mancanti generano avvisi e vengono imputate per i predittori. File pred, colonne piano, seduta, ticker, peso, rendimento, R, σ20, σ5 passata/σ20, σ5 futura/σ60, primo shock (valido solo sugli esiti disponibili), poi quattro obiettivi compressione, espansione, esplosione, stagnazione ripetuti per frequenza, volatilità, completo. Ultime quattro colonne frequenza e punteggio direzionale su tutto e sulle esplosioni. File paths in decimali sui rinnovi completi. CSV in frazioni salvo gain_pct con intervalli percentuali e colonne da unica_bp a random0 in pb. Controlli interni e replica sullo stesso ambiente, nessuna revisione esterna.
