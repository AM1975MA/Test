# ET146 A–E · O4 e primi 20 USA

18 dicembre 2026 · [Protocollo registrato](https://github.com/AM1975MA/Test/blob/1f96c7c4ff263e7d79b5f06f004deb823ec6ccc6/docs/perseo/esperimenti/2026-12-18_ET146ABCDE_v1.md) · [Previsioni bloccate](https://github.com/AM1975MA/Test/blob/2d71c1843b2577467219820f48db7f8d8c23bbaa/research/perseo_20261124/et/et146/lock.csv)

**Decisione.** Nessun cambiamento a R o agli altri layer. O4 su TR distingue le code opposte meglio del caso sullo storico, ma la sua utilità aggiuntiva rispetto a D resta da dimostrare. Nei primi 20 USA la velocità angolare migliora il confronto fra estremi di 7,2 punti sul campione già studiato. Il guadagno scompare quando si includono i movimenti ordinari. Nessun aggiornamento del conto, degli ordini o dei pesi.

## Cosa misuriamo

Stesso pannello di ET145, 58.030 ETF-mese idonei dal 2022, una linea per famiglia. Stima crescente con esiti conclusi prima di ciascun piano. Tutti ricevono un punteggio. Gennaio 2024–ottobre 2026, 37.519 previsioni, 35.957 esiti validi, 4.455 estremi. Valori mancanti senza reintegro, prezzi locali Q tra aperture, USD per USA ed EUR per EU e Trade Republic (TR). Le due code ET119 si trovano almeno 5 punti percentuali sopra o sotto la mediana dei rappresentanti. Le coppie primarie comprendono un membro per coda e probabilità q di movimento estremo distanti al massimo 5 punti. La concordanza indica se la coda superiore riceve il punteggio maggiore, parità a metà. Medie a pari peso per mese con confronti. Gli ETF ricorrono in più coppie e il numero di coppie non misura il numero di prove indipendenti.

| Universo | Validi | ETF-mese confrontati | Coppie | Mesi | D | P | sign | D con velocità angolare |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 2.343 | 296 | 469 | 29 | 59,0% | 58,4% | 60,7% | 63,2% |
| USA 20 | 660 | 161 | 184 | 26 | 67,3% | 50,6% | 57,7% | 74,5% |
| EU | 3.545 | 213 | 461 | 22 | 52,6% | 50,2% | 51,8% | 52,4% |
| EU 20 | 680 | 104 | 130 | 18 | 54,7% | 56,4% | 47,5% | 54,7% |
| TR | 30.069 | 3.457 | 34.824 | 33 | 57,0% | 58,2% | 54,4% | 57,1% |
| TR 20 | 653 | 245 | 485 | 23 | 48,7% | 63,7% | 61,1% | 48,9% |

## A · Rimozione e nuova stima

Per ogni colonna e gruppo è stato riaddestrato il modello senza la variabile. Nei primi 20 USA D meno la versione ridotta, in punti percentuali, vale +10,37 per i sei indicatori di base, +4,20 per accelerazione e jerk insieme, +2,35 per gli ottanti con passaggio 7→8, +0,75 per V,S,U e −1,99 per la fase. Fra le singole variabili emergono jerk +5,87, P +2,88, passaggio 7→8 +2,83, O3 +2,40 e squilibrio firmato +2,38. O4 da solo vale −0,89 nei primi 20 USA e −0,72 su TR intero. Gli indicatori si sovrappongono, quindi le differenze non si sommano. Nessuna rimozione supera tutti i controlli simultanei. Tutte le 24 colonne e i cinque gruppi si trovano in [bands.csv](bands.csv), famiglia A.

## B · Quarto ottante

O4 combina pendenza positiva su 21 log chiusure, prevalenza degli scarti quadratici negativi rispetto al trend della vigilia sulle ultime 10 sedute e accelerazione negativa a cinque sedute. Può indicare un rialzo in rallentamento. Si assegna la preferenza a O4 quando solo uno dei due ETF è in O4 e gli stati di entrambi sono definiti.

| Universo | O4 validi | Coppie | Mesi | O4 | D sulle stesse coppie | P sulle stesse coppie |
|---|---:|---:|---:|---:|---:|---:|
| USA | 504 | 146 | 21 | 62,2% | 63,5% | 60,0% |
| USA 20 | 124 | 63 | 16 | 67,4% | 74,4% | 55,9% |
| EU | 808 | 120 | 13 | 44,3% | 54,6% | 61,4% |
| EU 20 | 128 | 24 | 9 | 66,7% | 65,7% | 60,2% |
| TR | 6.271 | 11.244 | 32 | 69,1% | 64,8% | 64,2% |
| TR 20 | 156 | 144 | 11 | 59,2% | 52,2% | 64,0% |

**TR intero.** Banda simultanea più ampia 59,8–78,4% contro 50%. Ingresso in O4 da un altro stato 69,2% su 29 mesi, anch'esso superiore al caso nelle tre durate. Permanenza ai due estremi della finestra di tre sedute 61,5% su 30 mesi, uscita 55,3% su 31. Sono gruppi con concorrenti e mesi diversi. O4 contro O8 direttamente 68,0% su 1.017 coppie in 28 mesi. Escludendo gli assi entro ±0,15, O4 contro gli altri stati raggiunge 73,5% su 30 mesi. Togliendo una famiglia alla volta dal punteggio, 68,3–69,7%. Il segnale scende dal 75,9% nel 2024 al 73,0% nel 2025 e al 55,6% nel 2026 parziale. Sul complesso delle osservazioni TR in O4 il percentile futuro medio mensile è 51,95 su 100 e le frequenze medie delle due code sono 9,83% e 4,39%. Il 69,1% non rappresenta una probabilità di guadagno per un ETF qualsiasi in O4.

**USA 20.** Ingresso 75,3% su 9 mesi, permanenza 63,6% su 11 e uscita 42,9% su 7. Aggiungere i tre segnali O4 a D dà 63,2%, quelli O8 59,2%, la matrice completa 67,7%. Su TR intero gli stessi modelli danno 57,1%, 55,8% e 55,3%. Nessun miglioramento incrementale robusto. Le 64 transizioni per ciascun perimetro e soglia sono in [moves.csv](moves.csv), gli otto stati in [states.csv](states.csv) e i sette confronti diretti di O4 in [opponents.csv](opponents.csv).

## C e D · Geometria e specializzazione

Sul piano V,S la velocità angolare è l'angolo orientato principale fra i vettori di oggi e tre sedute prima diviso tre. L'accelerazione usa la differenza di due velocità consecutive su tre sedute. La curvatura firmata di Menger usa tre punti distanziati di tre sedute. La velocità radiale usa la variazione del raggio in tre sedute. Nessun dato successivo alla vigilia del piano.

| Variante | USA 20 | EU 20 | TR 20 |
|---|---:|---:|---:|
| D globale | 67,3% | 54,7% | 48,7% |
| + velocità angolare | 74,5% | 54,7% | 48,9% |
| + accelerazione angolare | 66,0% | 64,3% | 48,0% |
| + curvatura | 67,5% | 57,0% | 48,2% |
| + velocità radiale | 67,5% | 60,3% | 48,0% |
| + tutte e quattro | 63,7% | 65,2% | 41,6% |
| Specialista per graduatoria | 67,0% | 51,7% | 49,6% |
| Specialista per rischio | 61,7% | 59,4% | 48,9% |

Gli specialisti usano il modello globale sulle coppie miste. Nei primi 20 USA, 184 coppie su 184 per lo specialista di graduatoria e 183 per rischio. Sull'intero paniere l'addestramento per fascia di graduatoria dà 64,4 / 52,4 / 55,3% in USA / EU / TR, quello per rischio 59,5 / 50,5 / 57,7%. Il peggioramento dello specialista per graduatoria su TR intero supera tutti i controlli. Nei primi 20 USA la banda più ampia dell'incremento angolare va da −5,2 a +19,6 punti.

## E · Quanto regge il risultato USA?

| Periodo | Mesi | Coppie estreme | D | D con velocità angolare | P |
|---|---:|---:|---:|---:|---:|
| 2024 | 10 | 65 | 77,3% | 84,0% | 58,4% |
| 2025 | 8 | 60 | 56,3% | 76,4% | 30,9% |
| 2026 parziale | 8 | 59 | 65,9% | 60,9% | 60,7% |

Nei primi 20 USA D scende dal 73,1 al 60,6% tra le due metà del calendario. La banda simultanea più ampia è 49,2–85,4%, con una famiglia di confronti diversa da ET145. Restringendo la distanza di q a 2 punti si ottiene 62,9% su 82 coppie, eliminando il vincolo 66,3% su 505. Togliendo un mese alla volta D varia dal 66,0 al 70,0%. Togliendo una famiglia alla volta solo in valutazione, 65,0–70,2%. Ripetendo anche la stima e la proiezione senza ciascuna delle 71 famiglie USA, 57,9–71,1%. I minimi si osservano escludendo XLP, ITA e CORN rispettivamente. XLP non partecipa alle 184 coppie di test, quindi la variazione deriva dalla stima.

| Coppie nei primi 20 USA | Coppie | Mesi | D | D con velocità angolare | P |
|---|---:|---:|---:|---:|---:|
| Estremi opposti a rischio simile | 184 | 26 | 67,3% | 74,5% | 50,6% |
| Tutti gli esiti a rischio simile | 2.623 | 33 | 56,1% | 56,1% | 55,1% |
| Nessuno dei due estremo, rischio simile | 1.104 | 33 | 52,6% | 51,9% | 58,3% |
| Tutte le coppie senza vincoli | 6.270 | 33 | 57,0% | 56,9% | 54,0% |

Per tutti i primi 20 USA la correlazione media di Spearman tra punteggio e rendimento è 0,192 per D, 0,188 con velocità angolare e 0,097 per P. Il confronto aggiuntivo della variante angolare sui movimenti ordinari e per anno è successivo alle misure principali. Vedi [sensitivity.csv](sensitivity.csv). Un modello che distingue gli estremi già avvenuti deve ancora dimostrare di riconoscerli prima del piano.

## Verifiche e replica

12.000 bootstrap circolari sincronizzati per blocchi di 3, 6 e 12 mesi, 34 date di calendario con lacune, nessuna replica omessa. Bande al 95% simultanee per mercato e famiglia A–E sui due perimetri. Minimo 24 mesi e variabilità positiva. Evidenza richiesta a tutte e tre le durate. Lo storico ha già suggerito O4 e i primi 20 USA in ET145, quindi le bande non correggono la selezione fra cicli. Servono date nuove. Disponibilità originaria dei titoli e rendimenti totali da verificare.

Dalla directory research/perseo_20261124/et del ramo usare bash et146/replica.sh con PERSEO_Q assoluta e ambiente e dipendenze ET145 ripristinati. Eseguire anche python3 et146/extra.py per il controllo aggiuntivo. Senza intercetta la perdita logistica sulle differenze orientate equivale alla versione simmetrica ET145D. Differenza massima logit 0,00000347 e zero inversioni osservate nelle coppie primarie e nelle fasce. Replica completa delle misure principali con impronte SHA-256 e autocontrollo separato su 102 piani, 612 sottogruppi, 204 verifiche O4 e 71 famiglie.

[Riepilogo](results.csv) · [Mesi](monthly.csv) · [Famiglie](families.csv) · [Nuove stime USA](refit.csv) · [Periodi](periods.csv). k=0 indica tutti, zone=1 soglia 0,15. Le righe di families comprendono le sole esclusioni con confronti interessati. In results i conteggi sono somme e i punteggi medie mensili. allpairs è calcolato solo per k=20, gli zeri negli altri perimetri indicano assenza del calcolo. Nei file di previsione privati le colonne omega, alpha, curve e radial sono i punteggi dei modelli estesi. Le impronte sono in locked.sha256.