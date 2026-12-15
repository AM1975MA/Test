# Perseo · ET40–45 · Squilibrio nell'apprendimento e segnali di contesto

15 dicembre 2026. **Restano invariati UNICA, E14 e V01.** Risultati di ricerca su D2 già osservato. Cambia soltanto la stima del peso del secondo ETF della coppia F7, prima delle difese. Nessuno strumento aggiunto alla selezione o al conto. Il protocollo richiede evidenza congiunta su USA, EU e Trade Republic (TR).

[Protocollo ET40–44](Protocollo.md) depositato in [f6c6cdb](https://github.com/AM1975MA/Test/commit/f6c6cdb28ccab579ebbaa28bc704e2badc9a8885) · [Controllo ET43B](ET43B.md) definito dopo la verifica delle disponibilità · [ET44B](ET44B.md) dopo le prime stime · [ET45](ET45.md) dopo i primi risultati · [ET35–39](../et35/README.md).

## Risposta

Ogni paniere apporta un terzo degli esempi. In media sulle 58 stime, la quota della somma di D² è invece 57,31% USA, 13,19% EU e 29,49% TR. Sono le dimensioni dei valori da prevedere, non coefficienti o quote di capitale. I due ETF europei scelti in ET39 erano in media più correlati e meno distanti negli esiti. Ad amplificare la differenza contribuisce la scelta del quadrato per dare priorità agli errori di allocazione più costosi. Il segno e l'influenza specifica dipendono anche dai regressori. Un dato USA può diminuire il peso previsto per EU anche se su quella coppia americana diversificare ha funzionato.

D misura il vantaggio logaritmico netto del 50/50 sul 100/0, con metà del miglioramento del minimo log dal piano. C stima A e B, i quadrati medi condizionali delle parti positiva e negativa di D, e imposta w = 0,5 A/(A+B) dopo il taglio a zero delle stime negative. Ripiego E14 sul denominatore nullo. Perdita sul piano originale = max(D,0)²(1−2w)² + min(D,0)²(2w)². A parità di errore di peso, moltiplicare il valore assoluto di D per cinque moltiplica la penalità per 25. Questa funzione privilegia le conseguenze degli errori. Le previsioni del saldo e dell'evento a 90/10 contro 100/0 sono stime separate con gli stessi regressori.

## ET40–44 · Conti dal 2022

Valori in percentuale, CAGR netto dei costi simulati e calo massimo tra aperture, prima delle imposte. Ultima colonna = 100 × (1 − perdita EU / perdita di C). Numeri positivi indicano una perdita inferiore. Le regole fisse e i riferimenti sono confronti economici. Le tabelle complete riportano anche i confronti con H.

| Regola | USA CAGR / calo | EU CAGR / calo | TR CAGR / calo | Riduzione EU |
|---|---:|---:|---:|---:|
| UNICA | 50,30 / −24,84 | 24,36 / −18,83 | 43,69 / −26,31 | — |
| E14 | 56,87 / −20,98 | 25,16 / −17,33 | 54,44 / −26,25 | — |
| 100/0 | 66,41 / −27,92 | 28,43 / −22,87 | 58,22 / −30,37 | — |
| 90/10 | 63,35 / −25,67 | 27,13 / −20,65 | 57,79 / −28,77 | — |
| C · continuo ET37 | 61,61 / −25,37 | 24,71 / −20,02 | 58,01 / −26,95 | 0,00 |
| H · storico senza segnali | 57,65 / −22,51 | 25,14 / −17,44 | 53,75 / −27,22 | +20,96 |
| N · normalizzazione | 59,21 / −24,90 | 24,85 / −18,97 | 56,96 / −26,96 | +10,22 |
| R · Huber | 58,19 / −23,62 | 25,12 / −18,61 | 56,01 / −27,29 | +18,76 |
| G · coefficienti locali regolarizzati | 64,85 / −27,91 | 24,92 / −18,31 | 55,70 / −27,29 | +8,17 |
| K · N, R e G | 59,45 / −25,13 | 24,14 / −17,21 | 55,07 / −27,42 | +0,01 |
| X · C con contesto | 62,36 / −24,46 | 24,27 / −19,90 | 59,63 / −27,09 | −10,01 |
| KX · K con contesto | 61,88 / −25,17 | 25,78 / −16,70 | 51,52 / −27,42 | +28,56 |
| L · ulteriori coppie meno correlate | 60,64 / −25,31 | 25,49 / −20,15 | 56,48 / −28,10 | +21,97 |
| S · ulteriori coppie più correlate | 62,04 / −25,31 | 25,16 / −20,22 | 60,10 / −27,24 | +8,92 |
| XO · C con segnali dell'altro calendario | 62,00 / −24,81 | 24,06 / −20,02 | 57,32 / −27,01 | −11,19 |

[Conti](out/accounts.csv) · [Annuali](out/yearly.csv) · [Sintesi](out/summary.csv) · [Fasi](out/phases.csv) · [Percorsi](out/nav.csv) · [Eseguiti simulati](out/orders.csv) · [Mesi](out/monthly.csv) · [Previsioni](out/forecasts.csv).

D2 dal 2 gennaio 2020 all'apertura del 2 novembre 2026. 82 cicli totali, 24 iniziali comuni alle varianti e a E14, 58 dal 2022. Il 2026 copre dieci mesi. Il campo year dei conti indica l'anno di partenza della misura senza riavvio del modello o del conto, capital il saldo finale dal 2020. In phases, cut3 significa senza gli ultimi tre mesi. Aperture, capitale 10.000 USD USA e 10.000 EUR per ciascun altro, liquidità infruttifera, frazioni, 15 pb per lato più 1 per ordine. Riserva, stop e rientri ereditati. Mantenuta la sorveglianza anche con un peso nullo. Per le varianti con un superstite si conserva il limite di metà prima della riserva. Stima espansiva con ultimo mese escluso e soli esiti maturi. Nessuna osservazione finale usata anticipatamente.

### ET40–42 · Correzioni

N riporta a un terzo la quota quadratica di ogni mercato. R riduce l'influenza dei residui grandi, senza eliminare singoli mesi. G lascia scostamenti penalizzati di intercetta e pendenza per ogni mercato. R porta il moltiplicatore medio dell'esempio USA di gennaio 2022 (HDV/UNG) al 6,44% del peso unitario nelle stime in cui è disponibile. Nel luglio 2024 il secondo europeo EXSA.DE passa da 0% in C a 19,85% in R e 31,51% in KX. In K è già 32,14%. Togliendo quell'esempio USA dalla sola stima, i CAGR EU variano di +0,453, +0,040 e +0,016 punti per C, R e KX. L'esempio rimane nei risultati. La riduzione della perdita con R è positiva nei tre panieri contro C, ma in EU la perdita resta del 2,79% superiore a H.

### ET43 · Più informazioni

[Contesto](out/context.csv). Otto variazioni logaritmiche a 21 sedute sui dodici strumenti elencati nel protocollo. Controllo dell'ultima chiusura strettamente precedente al piano e riporto massimo di tre sedute. Alcuni identificativi coincidono con i titolari in 31 piani EU e 10 USA su 82. X su C peggiora la perdita EU del 10,01%. KX su K la riduce del 28,55%. In EU KX ha una perdita del 9,61% inferiore a H, mentre rispetto a C peggiorano lo scarto quadratico del saldo a 90/10 dello 0,026% e il Brier dell'evento dell'11,88%. Migliora il dimensionamento in alcuni casi importanti. Non emerge un miglioramento generale della previsione dei rendimenti o della probabilità di successo.

### ET44 · Più esempi

[Candidati](out/candidates.csv) · [Esempi](out/examples.csv) · [Controllo duplicati](out/duplicate.csv) · [Controllo qualità](out/clean.csv). Selezione a correlazione minima o massima fra alternative ammissibili per ciascuna revisione, compresi gli aggiornamenti TR. Medie EU 0,25 e 0,73. Ogni variante ricostruisce 171 casi aggiuntivi, con 55 EU e 58 per ciascun altro mercato. I mesi EU agosto–ottobre 2026 privi della rosa originale restano nella valutazione dei titolari. La simulazione di 171 casi originali e 342 ausiliari, con tre ripartizioni ciascuno, replica D e il saldo originali entro 1e-13. Per i casi alternativi si conserva la conferma del favorito originario. Il vincolo sull'informazione passata permette di usare al più 167 casi aggiuntivi in ciascuna ultima stima, da 240 a 407 righe, sempre 240 unità di peso. La duplicazione a peso dimezzato lascia i pesi invariati entro 1e-10.

La perdita di L rispetto a S scende del 14,33% in EU e sale dell'1,67% USA e del 12,24% TR. Togliendo i tre contributi più favorevoli alla riduzione di perdita EU, resta il 3,02%. Quattro blocchi di ribilanciamento su due mesi ausiliari TR in L. Eliminando dal solo addestramento ausiliario gli esempi con blocchi o valorizzazioni precedenti in qualsiasi alternativa, rimangono 58 casi USA, 54 EU e 44 TR disponibili prima del vincolo temporale. Direzioni dei confronti confermate. Le coppie simulate sullo stesso mese non aumentano la storia indipendente.

## ET45 · Diagnosi esplorativa

[Contributi degli indicatori](out/indicators.csv) · [Previsioni per piano](out/indicators_monthly.csv) · [Rotazioni](out/calendars.csv) · [Concentrazione aggiuntiva](out/diagnosi45.csv). In indicators le righe con il nome di una colonna corrispondono alla sua esclusione dopo ristima. Un delta_from_KX positivo significa CAGR più elevato senza quella colonna. USonly ed EUonly conservano i dieci regressori originari e rispettivamente sette segnali USA o uno EU.

* L'Europa con KX supera 48 rotazioni su 57 per CAGR e 55 per perdita, contro 12 e 20 di TR. La quota media europea del 29,95% applicata costantemente produce il 24,70%, contro il 25,78% dei pesi variabili. Rotazioni e media sfruttano il futuro e sono controlli diagnostici.
* In EU K più le sette colonne USA arriva al 25,89%, K con la sola colonna europea al 24,02%. Senza XLY/XLP, KX scende al 24,97% EU e risale al 53,66% TR. Le colonne sono correlate e in numero diseguale. Non sommare questi contributi o scegliere la versione più favorevole.
* La perdita KX rispetto a C aumenta dell'11,85% nel 2022–23 e scende del 51,55% dal 2024. Migliora in 29 piani su 58. Luglio e dicembre 2024 e aprile 2025 spiegano il 94,80% della riduzione netta. Escludendoli contabilmente resta il 2,18%. Sul conto KX supera C in 26 mesi. Il confronto KX contro K isola l'aggiunta del contesto, conserva il 16,70% di riduzione dopo aver escluso i suoi tre piani migliori e ha una banda compatibile con zero.
* Rispetto a E14 lo scarto log cumulato EU di +2,38 punti diventa −1,75 senza i suoi tre migliori contributi di conto (febbraio 2026, dicembre 2025 e aprile 2025). È un taglio contabile senza ristima. Nelle cinque prove di esecuzione il vantaggio minimo EU su E14 è +0,57 punti di CAGR. Mettendo IBCJ.DE in cassa e ricalcolando le operazioni, KX supera E14 di 0,79 punti ma scende sotto C di 0,91. La conclusione dipende dal controllo.

## Statistica e decisione

[Bande](out/bands.csv) · [Sensibilità](out/sensitivity.csv) · [Costi, ritardo, esclusioni](out/stress.csv). Due famiglie di 27 contrasti ciascuna con massimo assoluto standardizzato e 12.000 ricampionamenti circolari di mesi sincronizzati. Blocchi 6, sensibilità 3 e 12. Denominatore della riduzione di perdita fissato alla media campionaria del riferimento. La misura economica è il differenziale log annualizzato. Le 54 bande simultanee al 95% includono zero a tutte le lunghezze. Per KX contro K in EU la riduzione di perdita va da −9,73% a +66,83% con blocco 6. Il confronto KX contro C è descrittivo. Confronti ripetuti sull'archivio D2, senza prova su dati indipendenti. Non si può certificare l'universo storicamente negoziabile, le rettifiche, i prezzi eseguibili o la sequenza intragiornaliera. Dal 2022 sui conti base C, KX ed E14 risultano zero blocchi ma una valorizzazione precedente in EU e nove in TR per conto.

Nessuna variante supera i criteri del protocollo. Conservare C, K, KX, R, H e le due varianti di esempi come confronti congelati sui mesi nuovi. Non selezionare la versione per paniere in base a questi risultati.

## Replica

Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, Linux. Seguire la [preparazione ET35](../et35/README.md) con gli stessi tre archivi privati descritti in [ET28](../et28/README.md). Conservare la struttura di directory con et12, et20, et28, et35 e relativi input e uscite. Eseguire dalla directory et40

```bash
bash replica.sh
sha256sum -c SHA256SUMS
```

[Controlli](out/checks.csv) · [Impronte](SHA256SUMS). 348 simulazioni di conto principali, ognuna letta su tre periodi. Replicati sei conti di confronto e la normalizzazione di ET39C. Verifiche su prefissi, maturazione, convergenza di Huber, minimi quadrati aumentati e riconciliazione dei saldi. Due esecuzioni identiche su 20 CSV, poi doppio calcolo identico della tabella di concentrazione supplementare di ET45. Verifica interna. Per rigenerare il rapporto con ReportLab 4.4.10 e i font Inter usare `python rapporto.py`. Il documento riproduce e commenta questo campione.
