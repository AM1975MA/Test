# Perseo · L’anticipo degli assi e i segnali fra ETF

**15 dicembre 2026 · ET26, ET27 ed ET27B conclusi.** Si archiviano entrambe le configurazioni. Il ritardo apparente ricompare con segni casuali e l’aggiunta congiunta dei quattro differenziali peggiora la previsione su tutti gli orizzonti verificati. UNICA invariata. [phase1](../../../../docs/perseo/phase1.md) sospesa a ET23D. Nessun aggiornamento dei portafogli o dei filtri.

[Schede antecedenti ai risultati](https://github.com/AM1975MA/Test/commit/3f8bd8ca4530bf43a9a327139d49520eb3997acf) · [Diagnosi successiva](../../../../docs/perseo/esperimenti/ET27B_20261215_v1.md) · [Sintesi](risultati/sintesi.csv) · [Bande](risultati/bande.csv) · [Previsioni mensili](risultati/previsioni) · [Risultati per strumento](risultati/strumenti21.csv.gz)

## ET26 A · La costruzione matematica produce gli stessi picchi

Su 2.083 serie di archivio, 1.839 hanno almeno 252 origini comuni con storia sufficiente e 21 barre successive. I ritardi sono misurati in barre valide. V è la pendenza delle ultime 21 log chiusure, R lo squilibrio dei quadrati dei residui con segno e A la variazione della pendenza in cinque barre, normalizzati come in ET24. Sulle stesse date si moltiplicano gli incrementi logaritmici per un segno casuale condiviso da tutti gli strumenti. La sequenza delle ampiezze e i prodotti fra strumenti nella stessa data restano invariati. Ogni replica ricalcola da capo la storia dei tre assi. Le celle mostrano le correlazioni medie fra strumenti nei dati reali e nella media di 499 repliche.

| Paniere | Serie | A → V a 5 barre | R → V a 7 barre | R → A a 2 barre |
|---|---:|---:|---:|---:|
| USA | 76 | 0,616 / 0,622 | 0,576 / 0,571 | 0,802 / 0,813 |
| Europa | 157 | 0,643 / 0,617 | 0,579 / 0,560 | 0,798 / 0,803 |
| TR | 1.606 | 0,636 / 0,621 | 0,575 / 0,569 | 0,795 / 0,804 |

Nei tre panieri il massimo assoluto per queste tre relazioni cade allo stesso ritardo sui dati reali e sulle curve medie simulate. Fra tutti i sei incroci tra assi e le tre relazioni con il rendimento logaritmico futuro da chiusura a chiusura, nessuno dei 567 punti supera il confronto simultaneo al 5%. Il più piccolo valore p corretto è 0,612. Per il massimo standardizzato si sono usati congiuntamente le 500 versioni, i tre mercati, le nove relazioni e i 21 ritardi. Le repliche non riproducono l’asimmetria dei segni, la deriva o tutti gli effetti di leva. Non si può dedurre equivalenza statistica o causalità.

[Curve](risultati/nulli.csv) · [Picchi](risultati/picchi.csv) · [Serie incluse ed escluse](risultati/copertura.csv) · [Picchi individuali descrittivi](risultati/strumenti_nulli.csv.gz). Il p grezzo per ticker riguarda il massimo assoluto entro la singola curva e non autorizza selezione.

## ET26 B ed ET27 · Previsione del rendimento tra aperture

Archivio D2 fino all’apertura del 2 novembre 2026. Segnali alla vigilia, origini gennaio 2022–ottobre 2026. Per ciascun ETF, aggiornamento trimestrale della ridge da 252 esiti maturi in poi, penalità 1 sulle variabili standardizzate in stima. Le differenze sono sui medesimi record entro ciascun confronto. Ogni mese pesa ugualmente, ogni serie ha uguale peso nel mese dopo la media delle sue origini. Il Brier misura l’errore della probabilità di rialzo e il MSE quello del rendimento semplice, entrambi quadratici. **I valori positivi indicano una riduzione dell’errore in percentuale del controllo osservato.** Le parentesi riportano le bande simultanee al 95% espresse nella stessa scala.

| Prova | Paniere | Esiti a 21 | Brier | MSE |
|---|---|---:|---:|---:|
| Assi | USA | 90.592 | −0,068 [−0,232 / +0,095] | +0,160 [−0,633 / +0,953] |
| Assi | Europa | 160.094 | −0,405 [−0,858 / +0,047] | −0,639 [−1,226 / −0,052] |
| Assi | TR | 1.152.836 | −0,851 [−1,310 / −0,392] | −1,436 [−2,228 / −0,644] |
| Esterni | USA | 90.440 | −0,263 [−0,844 / +0,319] | −0,613 [−1,065 / −0,161] |
| Esterni | Europa | 159.453 | −0,414 [−1,049 / +0,220] | −0,909 [−2,478 / +0,660] |
| Esterni | TR | 1.151.581 | −0,417 [−1,129 / +0,294] | −0,671 [−1,579 / +0,238] |

Per ogni prova, 12.000 bootstrap circolari di mesi interi in blocchi da sei, date sincronizzate e massimo assoluto standardizzato sui sei contrasti. Nessun limite inferiore positivo, anche con blocchi di tre e dodici mesi. Delle 1.134 linee con almeno 36 mesi, 63 migliorano su entrambi gli errori in ET26 e 100 in ET27, senza inferenza individuale. Le origini si sovrappongono su appena 58 mesi e le esposizioni possono ripetersi. I prezzi, la sopravvivenza e la disponibilità originaria delle serie non sono certificati. Lo storico è già stato esaminato in studi precedenti. Nessuna conferma prospettica, nessuna conversione degli errori in rendimento di conto.

### Assi · L rispetto a P

P usa solo i sei rendimenti passati standardizzati, la log volatilità e la distanza dal massimo. L è la base ET25 con i tre assi alla vigilia e tre e sei barre prima. Le regole di regressione misurano il contributo incrementale dei ritardi alla previsione fuori campione. Non si applica un test F alle serie filtrate. L’unico vantaggio medio a 21, il MSE statunitense, passa da +0,160% a −0,077% eliminando febbraio 2026. Gli altri quattro orizzonti danno tutti risultati sfavorevoli nei tre mercati su entrambi gli errori.

### Segnali fra strumenti · X rispetto a M

Ristima dal 2019 sul campione comune. L ha le stesse colonne di ET26 e una storia di stima diversa. M aggiunge il movimento di SPY a 1 e 5 barre salvo sullo stesso SPY. X aggiunge alle stesse scadenze le variazioni logaritmiche dei rapporti XSD/XLK, TLT/SHY, IWM/SPY e IE00B66F4759/IE00B3F81R35. Il credito è misurato con due ETF societari in euro, con possibile influenza di durata e liquidità. Il rapporto TLT/SHY misura il rendimento relativo di fondi con diversa durata. Ogni coppia usa sedute comuni, strettamente anteriori alla data locale di apertura e con ultima osservazione vecchia al massimo cinque giorni civili. Una fonte è esclusa dal proprio differenziale se coincide per codice con il bersaglio. Le esposizioni simili e le quotazioni incrociate possono rimanere. Sono stati usati i codici di D2.

- Peggiorano i 30 confronti descrittivi su tre panieri, due errori e cinque orizzonti (1, 5, 10, 21 sedute, mese fra le prime aperture con la previsione a 21). Questi esiti sono dipendenti. Anche ritardando le fonti di un’altra barra il MSE a 21 aumenta dello 0,553%, 0,910% e 0,596%.
- [Correlazione di rango](risultati/ranking.csv) a 21 sedute fra previsione ed esito, media giornaliera per mese. Da 0,0739 a 0,0670 negli USA, da 0,0710 a 0,0640 in Europa e da 0,0648 a 0,0600 in TR. Scende anche nelle restanti dodici verifiche di mercato e orizzonte.
- [Coppie predefinite](risultati/coppie.csv). A 21 sedute XSD su XLK peggiora il MSE dello 0,086%, la durata su XLF e XLU dell’1,264% e dello 0,601%. Per SPY il credito migliora il MSE dello 0,464%, ma dal 2024 lo peggiora dello 0,322%. Nessuna coppia migliora entrambi gli errori.

### ET27B · Sarebbe bastato abbassare il peso?

Controllo aggiunto dopo aver visto ET26 e ET27. Se d è la correzione alla base B ed e l’errore con segno esito meno B, la riduzione di errore con peso w è w T − w² Q, con T = 2 media(e d) e Q = media(d²). Nel confronto X con M il termine T è negativo per entrambe le metriche e per i tre mercati sull’intero campione. Nessun peso fisso positivo fra 0 e 1 avrebbe migliorato queste medie a 21 sedute. Questo risultato non vale automaticamente per nuovi periodi o modelli diversi.

Il solo credito contro M riduce il MSE medio a 21 dello 0,072%, 0,254% e 0,258%. Nel 2022–23 le riduzioni sono 0,280%, 0,576% e 0,751%. Nel 2024–26 diventano −0,129%, −0,166% e −0,164%. In questa seconda epoca il contributo lineare è negativo in tutti e tre i panieri e anche il ranking peggiora. Nessuna ottimizzazione. [Termini per anno](risultati/diagnosi.csv) · [Ranking per periodo](risultati/diagnosi_ranghi.csv).

## Replica e controlli

Riprodotti due volte i 25 file numerici privati e le 19 tabelle di risultato, incluse le due diagnostiche. Stessa maschera e previsioni L coincidenti con ET25 entro 1,2 × 10⁻¹⁰ in ET26. Verifica delle correlazioni con le formule Python originarie su 78 combinazioni di serie e repliche (errore massimo 3,5 × 10⁻¹³). Su 368 stime selezionate, 5.520 valori verificati anche con minimi quadrati aumentati e scarto massimo 3 × 10⁻¹⁴. Nessun revisore esterno. [Date delle fonti](risultati/date.csv.gz) · [Controlli](risultati/controlli.csv) · [Numerosità](risultati/conteggi.csv) · [Errori mensili](risultati/mensili.csv).

Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, g++ 14 su Linux. Tenere le cartelle sorelle et21, et24 ed et25. RADICE contiene et20/dati. PRIV24 e PRIV25 sono le directory private ricostruite dalle repliche ET24 ed ET25, con verifica delle impronte. DEST è una directory di lavoro nuova. Dalla cartella et26 eseguire

~~~sh
bash replica.sh "$RADICE" "$PRIV24" "$PRIV25" "$DEST"
python3 codice/estratto.py "$RADICE" "$PRIV24" "$PRIV25" "$DEST"
sha256sum --quiet -c ESTRATTO.sha256
python3 codice/controllo_mensile.py
python3 codice/rapporto.py "$RADICE" "$PRIV24" "$PRIV25" "$DEST"
node codice/controllo.js "$(dirname "$DEST")/Perseo_ET26_ET27.html"
python3 codice/archivio.py "$RADICE" "$PRIV24" "$PRIV25" "$DEST"
~~~

L’estratto contiene 81.403 righe comprese quelle senza stime o esito, divise per anno e per quadrimestre in TR. Le colonne p e r sono probabilità di rialzo e rendimento semplice previsto. I due campi ultimo indicano le ultime scadenze note in stima. La verifica ricostruisce 36 errori medi mensili usando solo i CSV. Il controllo JS usa un DOM simulato. Il rapporto HTML e gli archivi privati completi vengono scritti nella directory superiore a DEST. [Impronte delle consegne](CONSEGNE.sha256). Le sorgenti giornaliere estese rimangono private.
