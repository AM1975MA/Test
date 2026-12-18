# ET154 A–E · Le opportunità perse · 19 dicembre 2026

[Protocollo](https://github.com/AM1975MA/Test/blob/6f1eef66590722fc7cab4494b1449ddef0348a23/docs/perseo/esperimenti/2026-12-19_ET154ABCDE_v1.md) · [Blocco prima dei conti](https://github.com/AM1975MA/Test/blob/5746409eb790083e4fa3f2e2a6f2a9d1a3e66e04/research/perseo_20261124/et/et154/locked.sha256) · [Perseo_ET154.html](https://chatgpt.com/library?file_id=libfile_fde3_f-2368b8d075cc8191aff482a0cbba30f2_549d1bce98388191a0aeb13709c4eff9&account_id=personal)

UNICA resta il riferimento. Storico già usato, 34 piani gennaio 2024–ottobre 2026. Nessun altro layer modificato. Walk forward cumulativo dal 2022, esiti maturi strettamente prima della decisione.

A–C. Tutti i 58.030 ETF-piano idonei P01 dal 2022. Nel test 37.519 previsioni, 438 esiti mancanti esclusi. Le quattro classi contano 568 / 13.916 / 21.075 / 1.522 esiti. La protezione del quarto superiore per probabilità di rialzo ≥8% intercetta 859 grandi rialzi fra 9.335 protetti. AUC USA/EU/TR da 0,717/0,582/0,745 a 0,639/0,550/0,552 sulle scelte UNICA. Copre 123 delle 191 posizioni con previsione, inclusi 24 grandi rialzi su 34. Altre 10 posizioni senza corrispondenza mantenute. Errore assoluto di C superiore alla media storica ovunque.

D–E. 690 controfattuali isolati. Sette veti protetti, cinque dannosi. Nessun grande rialzo penalizzato, contro tre con 26 interventi senza protezione. Punti di costo isolato e benefici hanno per base il singolo piano, non si compongono. Controlli con stessa riduzione di peso per gruppi compatibili, 128 estrazioni per mercato e variante ponderate ex post per esposizione effettiva media, con calendari diversi.

|Mercato|CAGR UNICA / protetto / caso %|DD UNICA / protetto / caso %|Costo protetto / caso (pt)|Beneficio protetto / caso (pt)|
|---|---|---|---|---|
|USA|67,57 / 67,34 / 66,91|−24,84 / −24,84 / −24,79|1,38 / 3,01|0,80 / 1,67|
|EU|28,08 / 27,83 / 28,08|−18,83 / −18,83 / −18,70|0,61 / 0,45|0 / 0,43|
|TR|65,43 / 62,76 / 63,16|−26,31 / −26,31 / −26,16|4,89 / 6,20|0 / 1,41|

TR senza protezione supera il proprio caso per CAGR (63,41% contro 59,48%) ma resta sotto UNICA e peggiora il drawdown rispetto al caso. Verificare su nuovi piani il costo in capitale dei rialzi moderati con pesi elevati.

Replica con bash et154/replica.sh dalla directory et nel workspace di ricerca completo con input privati ET152–153 e motore D2. L’archivio ET154 contiene anche panel.csv.gz e universe.csv richiesti dai controlli hash. Per il solo rapporto bastano Python, pandas e i CSV ET154 con python et154/report.py.