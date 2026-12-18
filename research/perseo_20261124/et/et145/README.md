# ET145 A–E · Quale dei due ETF salirà di più?

18 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/c7cc1d8ef08dc6787d50731ad0339bac698b18d0/docs/perseo/esperimenti/2026-12-18_ET145ABCDE_v1.md) · [Blocco prima delle misure](https://github.com/AM1975MA/Test/blob/3d3df59efcd3e5dfadd31b8f0320559aba65d517/research/perseo_20261124/et/et145/lock.csv)

**Decisione.** Conservare per verifica prospettica D nei primi 20 USA. Sul paniere TR intero D supera il caso, ma P resta numericamente migliore e D perde il vantaggio tra i primi 50. Nessuna estensione dimostra un miglioramento robusto sul controllo già disponibile. Nessun aggiornamento di R, degli altri layer, del conto o degli ordini. D in questa pagina indica ET145D, distinto dalla regola storica di phase1.

## A · Campione e confronto

Tutti i 58.030 ETF-mese idonei ET144 dal 2022, una linea per famiglia P01. Stima crescente separata con esiti chiusi prima del piano. Da gennaio 2024 a ottobre 2026, 37.519 previsioni e 35.957 esiti validi, inclusi 4.455 estremi. Esiti mancanti senza rimpiazzo. A ciascun piano si confrontano gli ETF almeno 5 punti percentuali sopra e sotto la mediana ET119 dei rappresentanti validi. L'esito riguarda quindi la forza relativa, anche in un mese in cui entrambi guadagnano o perdono. USA in USD, EU e TR in EUR.

La distanza massima scelta prima della misura è 5 punti di probabilità su q = p + down ET119. Nessuna coppia di code opposte a probabilità esattamente uguale. Tutti ricevono un punteggio prima di osservare gli esiti. La concordanza misura quante volte il punteggio più alto appartiene alla coda positiva, metà credito alle parità, poi media semplice fra i mesi con confronti. I nomi sono contati una volta per mese, le coppie possono condividere nomi. Il 50% è il riferimento casuale. Queste percentuali non misurano il successo di acquisti reali.

| Mercato | Validi / previsti | Estremi | ETF-mese in coppia | Coppie | Mesi | P ET131 | sign | B ET144 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 2.343 / 2.414 | 438 | 296 | 469 | 29 | 58,4% | 60,7% | 45,9% |
| EU | 3.545 / 3.548 | 295 | 213 | 461 | 22 | 50,2% | 51,8% | 49,5% |
| TR | 30.069 / 31.557 | 3.722 | 3.457 | 34.824 | 33 | 58,2% | 54,4% | 50,4% |

## B e C · Quanto aggiunge ogni gruppo

B grezzo usa P, sign, p, down, pvol e rango relativo di volatilità. B residuo elimina in stima la proiezione su costante, log volatilità a 63 sedute e suo quadrato. Scarto massimo di ortogonalità ponderata prima del taglio inferiore a 8×10⁻¹⁵. Ciò elimina solo le relazioni specificate. Ogni riga C aggiunge il gruppo indicato a B residuo con la stessa proiezione. Scarti in punti percentuali rispetto a B residuo.

| Variante | USA | EU | TR |
|---|---:|---:|---:|
| B grezzo | 44,7% | 46,9% | 50,7% |
| B residuo | 44,5% | 54,2% | 51,7% |
| C moto e squilibrio firmato | +13,6 | −15,2 | +4,8 |
| C moto e ampiezza residua | +4,1 | −16,6 | +2,2 |
| C accelerazione | +5,8 | −8,2 | +2,8 |
| C jerk | +9,7 | −4,1 | +4,0 |
| C fase e rotazione | +11,9 | −17,5 | +1,7 |
| C ottanti e passaggio | +12,5 | −6,2 | +0,6 |
| C insieme | +10,5 | −2,2 | +3,2 |

Nessun incremento robusto. In USA la variante firmata arriva al 58,1%, sotto il 60,7% del solo sign. Le differenze rispetto a B residuo non sono guadagni rispetto al miglior segnale esistente.

## Piano e ottanti di phase1

[Assi ET21](../et21/codice/assi.py) sulle chiusure precedenti al piano. V è la pendenza su 21 log chiusure. S, chiamato R in phase1, è lo squilibrio dei quadrati degli scarti positivi e negativi dal trend della vigilia sulle ultime 10 sedute. U misura invece il rapporto tra ampiezza quadratica residua a 10 sedute e quella a 63 della vigilia, meno uno. Accelerazione e jerk usano differenze a cinque sedute. La fase è l'angolo del piano V,S e si confronta con tre sedute prima. Ottanti definiti dai segni V,S,accelerazione. Assegnabili 2.414 / 3.354 / 28.306 previsioni in USA / EU / TR. Il piano V,U è disponibile in 2.414 / 2.940 / 23.998 casi. Imputazione centrale sui dati di stima per i continui mancanti. Stato zero fuori dalle statistiche degli ottanti.

**Concordanza quando solo uno dei due ETF appartiene allo stato**, con mesi confrontabili fra parentesi. Avere lo stato vale come previsione di coda positiva. I mesi possono differire tra righe.

| Stato | Segni | USA | EU | TR |
|---|---|---:|---:|---:|
| 1 | +++ | 36,3 (21) | 60,8 (13) | 51,2 (33) |
| 2 | ++− | 33,3 (6) | 33,3 (3) | 47,5 (22) |
| 3 | +−+ | 58,2 (15) | 61,3 (6) | 51,4 (29) |
| 4 | +−− | 62,2 (21) | 44,3 (13) | 69,1 (32) |
| 5 | −−− | 46,9 (19) | 18,3 (11) | 53,9 (31) |
| 6 | −−+ | 50,0 (6) | 75,0 (4) | 50,0 (14) |
| 7 | −+− | 69,5 (10) | 22,2 (9) | 44,0 (22) |
| 8 | −++ | 40,9 (13) | 71,6 (6) | 35,8 (30) |
| 7→8 | tre sedute | 0,0 (3) | 75,0 (4) | 45,6 (20) |

Con fascia ±0,15 O8 dà 44,5 / 79,9 / 30,9% su 10 / 3 / 28 mesi. Nessuna coppia utile per 7→8 con fascia in USA ed EU, 45,1% su 15 mesi in TR. La banda simultanea di O8 TR comprende 50%. O4 TR emerge da un confronto descrittivo fra otto stati, senza test confermativo dedicato. ET23D considerava i titolari durante il periodo, qui si osserva tutto il paniere alla vigilia del piano. La prova prospettica originaria di phase1 rimane separata.

## D ed E · Confronto diretto e trasferimento

Logistica sulle differenze nelle coppie storiche, con orientamenti simmetrici. D ridotto raggiunge 48,7 / 46,3 / 52,5%. D completo usa tutte le variabili e fornisce i risultati seguenti in percentuale con mesi tra parentesi. Entrambi i membri devono rientrare nella selezione congelata di R.

| Gruppo | USA | EU | TR |
|---|---:|---:|---:|
| Tutti | 59,0 (29) | 52,6 (22) | 57,0 (33) |
| Primi 50 | 59,1 (29) | 54,7 (21) | 49,4 (28) |
| Primi 20 | 67,3 (26) | 54,7 (18) | 48,7 (23) |
| Primi 10 | 75,5 (14) | 54,9 (14) | 43,1 (12) |
| Primi 5 | 75,0 (4) | 61,9 (7) | 100 (1) |
| Primi 2 | — (0) | 0 (2) | 100 (1) |

A distanza massima 2 punti, D sul paniere vale 59,5 / 52,5 / 57,2% su 208 / 184 / 14.828 coppie. Senza vincolo vale 61,8 / 49,7 / 59,9%. Nei primi 20 USA senza vincolo vale 66,3% in 28 mesi. Controllo aggiuntivo successivo alle misure, abbinamento di massima cardinalità e minima distanza senza riuso nello stesso piano. D vale 62,8 / 51,6 / 56,1% su 103 / 75 / 1.054 coppie disgiunte. Nei primi 20 USA vale 71,5% su 54 coppie. La dipendenza temporale resta.

Bande simultanee max-t 95% per mercato e famiglia con almeno 24 mesi, 12.000 repliche circolari sincronizzate per durata, blocchi 3, 6 e 12, nessuna replica omessa. Unica differenza robusta nelle famiglie registrate, D contro caso su TR intero (intervallo più largo 51,4–62,5%). Nei primi 20 USA l'intervallo più largo è 49,8–84,9% e quello per D meno P è −5,7 a +39,2 punti. Gli estremi storici sono già stati studiati in altre prove. Conferma su date nuove necessaria, disponibilità storica e rendimenti totali da verificare.

## Replica e lettura

Dalla directory research/perseo_20261124/et del ramo impostare PERSEO_Q al percorso assoluto dell'archivio privato originale ET144. Ripristinare gli input ET119–144 e generare pred.csv.gz di ET144 tramite il suo fit.py se assente. Eseguire bash et145/replica.sh nell'ambiente ET144. Le chiusure includono le rettifiche locali Q anche solo_prezzo. Il cache.pkl di lavoro è rigenerato localmente. Replica integrale SHA-256 superata con seconda implementazione per 102 blocchi di previsioni, 612 sottogruppi e 918 verifiche di stato, eseguita dallo stesso autore.

[Confronti](results.csv) · [Mensili](monthly.csv) · [Ottanti](octants.csv) · [Stati mensili](states.csv) · [Copertura](coverage.csv) · [Bande](bands.csv) · [Coppie disgiunte](disjoint.csv). k=0 indica tutti, lim=1 senza limite effettivo, zone=1 fascia 0,15, state=9 passaggio 7→8. In octants N è il totale valido dello stato, up e dn sono conteggi, i tassi, il rendimento semplice e il percentile sono medie mensili. I punteggi logistici in pred.csv.gz sono logit per ordinamento. Il file è nell'archivio privato dei risultati, con impronta in locked.sha256.