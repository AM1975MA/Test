# Perseo ET126 · Quale componente risponde meglio a ciascuna domanda?

17 dicembre 2026 · [Protocollo registrato](../../../../docs/perseo/esperimenti/2026-12-17_ET126_v1.md) · [Classifica consultabile da scaricare](Perseo_ET126.html) · [Tabella completa](Perseo_ET126_classifiche.csv) · [Controverifica](audit.md)

**Due vantaggi predittivi stabili nei tre panieri.** Sul catalogo ET90 stima la probabilità di uno scostamento estremo meglio della frequenza storica. I quantili adattati alla volatilità migliorano la fascia prevista all’80% rispetto ai quantili fissi. Ciascuna prova ha un solo termine di confronto. Un estremo è uno scarto di almeno cinque punti percentuali in valore assoluto dalla mediana dei rappresentanti. L’ETF può avere un rendimento positivo anche in presenza di un forte ribasso relativo.

| Risultato sui 55 mesi comuni | USA | EU | TR |
|---|---:|---:|---:|
| ET90, Brier dell’estremo | 0,13694 | 0,07461 | 0,09152 |
| Frequenza storica, Brier | 0,16090 | 0,08140 | 0,10380 |
| Riduzione dell’errore | 14,9% | 8,3% | 11,8% |
| Fascia adattata, perdita media in punti percentuali | 16,05 | 10,07 | 11,87 |
| Fascia fissa, stessa perdita | 18,37 | 10,94 | 13,41 |
| Esiti interni alla fascia adattata | 81,6% | 82,7% | 81,6% |

Il Brier è l’errore quadratico medio delle probabilità. La perdita della fascia penalizza sia l’ampiezza sia gli esiti esterni. Per entrambe le misure è preferibile un valore basso. Il campione dell’estremo comprende 4.180, 7.839 e 65.953 previsioni con esito. Ciascun paniere ha lo stesso peso.

## Primi per compito sul campione principale

Le celle indicano il primo posto osservato, inclusi i pareggi. Solo i due vantaggi sopra superano il criterio di stabilità in tutti i panieri. Ciascuno dei 15 livelli può avere più verifiche. La tabella completa comprende 46 confronti e 223 combinazioni di candidato e compito sul campione principale. Le altre 388 righe ripetono i confronti disponibili cambiando campione.

| Livello e domanda | USA | EU | TR | Interpretazione |
|---|---|---|---|---|
| 1 · Quante linee con esito copre il filtro? | Pari | ET87 | ET87 | Controllare anche la presenza dell’ultima chiusura. |
| 2 · Quale linea rappresenta la famiglia? | Pari | Alfabetico | P01 | Con due linee la distanza dalla mediana coincide. |
| 3 · Quanto è probabile un estremo? | ET90 | ET90 | ET90 | Sui soli titolari prevale ET99 nei tre panieri. |
| 4 · A rischio simile quale estremo sarà positivo? | ET122 | ET122 | Volatilità | Nessuna superiorità direzionale stabile sul caso. |
| 5 · Quanto è grande lo scarto nelle code? | Scala di volatilità | Media storica | Scala di volatilità | Stabilità solo sui rialzi USA e TR. |
| 6 · Dove cadrà l’80% degli scarti? | Quantili adattati | Quantili adattati | Quantili adattati | Sul catalogo. HF03B sui titolari ha un campione diverso. |
| 7 · Chi ordina meglio i forti rialzi tra i rappresentanti? | ET90 esteso | Volatilità | ET90 esteso | Parità per rango medio tra i due criteri. |
| 8 · Quale rosa di dieci cattura più rialzi fra 11 criteri? | ET90 esteso | ORIG e Lasso | Volatilità | 26 mesi. La Lasso replica lo spareggio ORIG. |
| 9 · Quanto guadagna lo sfidante sul titolare? | ET111 | Frequenza per ruolo | ET99 | Sette modelli sulle stesse proposte. ET99 è quinto in USA. |
| 10 · Quanto costa il trasferimento all’apertura? | ET96 | ET96 | ET96 | Distacco stabile in USA ed EU, fino al rinnovo solo in EU. |
| 11 · Quale finestra stima la covarianza? | 126 sedute | 63 sedute | 63 sedute | Dal 2024 il primo per rango medio passa a 126. |
| 12 · Quali pesi riducono la volatilità? | Minima varianza | Minima varianza | Minima varianza | 63 sedute, capitale investito costante. |
| 13 · Uscire conviene a cinque sedute? | F9 | Mantenere | F9 | Eliminando i tre migliori eventi il saldo di F9 diventa negativo ovunque. |
| 14 · Quando rientrare dopo la stessa vendita? | SHOCK_DEPTH | LOCK1 | LOCK1 | SHOCK_DEPTH primo per rango medio. Dal 2024 prevale LOCK1. |
| 15 · Il simulatore raggiunge i pesi dopo i vincoli? | 102 su 102 | 102 su 102 | 102 su 102 | Controllo tecnico all’apertura prevista, senza eseguiti reali. |

## Cosa recuperare dalle strategie accantonate

- **ET99 per i titolari.** La correzione per ruolo riduce il Brier del forte rialzo rispetto a ET90 da 0,2251 a 0,2110 negli USA, da 0,1917 a 0,1779 in EU e da 0,2464 a 0,2106 in TR. È prima fra sei criteri, con distacchi ancora incerti. Per lo scambio tra titolare e sfidante il primo cambia a seconda del paniere e del campione.
- **[ET96 per il preventivo](costi/README.md).** La strategia di rinforzo era stata respinta. Il suo preventivo tiene conto degli ordini già previsti. L’errore medio sull’apertura è 0,0172 / 0,0074 / 0,0082 punti base di capitale, contro 0,7183 / 0,6820 / 0,7567 stimando zero. Le commissioni sono simulate.
- **ET40 per l’allocazione.** Con la perdita originale sono primi H, KX e S rispettivamente. S è primo in media tra undici regole, KX dal 2024. Per il solo rischio realizzato la minima varianza porta la volatilità giornaliera di UNICA da 177,8 / 129,1 / 164,6 a 141,0 / 123,7 / 143,9 punti base. Questa prova non misura il rendimento.
- **[ET09 per uscita e rientro](exit/README.md).** Confrontare separatamente il valore dell’uscita rispetto al mantenimento e il valore del rientro rispetto alla cassa. I due vantaggi non sono sommabili. Gli eventi sono appaiati per regola entro paniere, anche quando il calendario differisce fra mercati.

## Dove si perde il vantaggio?

Il [confronto delle nove combinazioni](../et121b/README.md) separa il filtro che crea la rosa dal selettore dei due posti. Nei 50 mesi comuni il saldo è la quota di forti rialzi meno quella di forti ribassi sui 100 posti per paniere. Sono punti percentuali di frequenza.

| Rosa → selettore | USA | EU | TR |
|---|---:|---:|---:|
| ORIG → ORIG | 13 | 14 | 11 |
| ET90 → ORIG | 6 | 6 | 19 |
| ET90 → ET90 | −1 | −1 | 0 |
| Volatilità → ORIG | 2 | 11 | 19 |

In TR, a rosa ET90 invariata, sostituire il selettore ORIG con ET90 annulla il saldo di 19 punti. Applicare ET90 in entrambi i passaggi avrebbe nascosto il merito dello stesso filtro accoppiato a ORIG. È una differenza descrittiva. La rosa a tre criteri di ET124 su 49 mesi premia ET90 in tutti i mercati, dal 2024 il primo medio diventa ET122. Cambiando il campione cambiano anche le occasioni osservate.

## Quanto sappiamo del segno?

Tra linee di famiglie distinte, con rapporto delle volatilità fino a 1,05 e probabilità di estremo distanti al massimo un punto percentuale, l’AUC di ET122 è 0,531 / 0,584 / 0,516. La volatilità ottiene 0,472 / 0,506 / 0,524 e il riferimento neutro vale 0,500. I 25 mesi comuni sono un sottoinsieme dei 43 / 32 / 55 mesi locali. Per gli importi condizionati sui soli titolari restano appena 7 mesi comuni con rialzi e uno con ribassi. Conservare l’ipotesi europea senza imporre un filtro direzionale comune.

## Metodo, limiti e replica

Gennaio 2022 – ottobre 2026. USA in USD, EU e Trade Republic in EUR. Ogni mese pesa una volta. All’interno di ciascuna prova si usano le date osservabili da tutti i candidati nei tre panieri, anche non consecutive. Il rango generale è la media dei tre ranghi locali con rango medio per le parità. Si conservano anche i mesi disponibili per singolo mercato e la sensibilità dal 2024. Le misure tecniche, aggregate o su eventi hanno copertura propria.

Le bande simultanee al 95% coprono i confronti a coppie e i tre panieri della singola prova. Sono stati usati 12.000 ricampionamenti circolari con blocchi di 6 osservazioni, ripetuti con 3 e 12. Un primo stabile deve prevalere su ciascun rivale per tutte le lunghezze. Sotto 24 mesi i risultati sono descrittivi. Nessuna correzione globale fra tutte le ricerche. Lo storico è già stato esaminato. I prezzi e le date di ammissione non certificano la disponibilità reale o il rendimento totale. Il riesame include i componenti confrontabili del [censimento storico](../et118/RIESAME.md). Restano fuori classifica le varianti prive di risposte o controlli omogenei.

[Registrazione](https://github.com/AM1975MA/Test/commit/ee7bb40532474622b1965496f714856911c19c63) · [Congelamento](https://github.com/AM1975MA/Test/commit/6ae2cc756c59f909567ef645bde792b3c221f29b) · [Misure](https://github.com/AM1975MA/Test/commit/de9eb748d5793731cea0ce7ceac0246c5690d2d6). Le prove [ET122–125](../et122/README.md) hanno protocollo autonomo. Le quattro tabelle local, paired, swaps e top sono state integrate a fini retrospettivi dopo la registrazione ET126. Non costituiscono una replica indipendente.

Dalla cartella `research/perseo_20261124/et/` ripristinare nella sottocartella `inputs/ETF/` gli archivi privati Q e M5 secondo [impronte generali](inputs.sha256) e [impronte dei costi](costi/inputs.sha256), oltre ai pacchetti Perseo_ET05_Ricerca.zip, Perseo_ET08_Ricerca.zip e Perseo_ET09_Ricerca.zip verificati da [compare.py](exit/compare.py). Le serie private restano nella raccolta ETF. Con le versioni indicate in [environment.txt](environment.txt) eseguire

```bash
bash et126/replica.sh full
python3 et126/report.py
```

[Copertura](out/support.csv) · [Risultati per mese](out/monthly.csv.gz) · [Bande](out/bands.csv.gz) · [Ranghi](out/table.csv) · [Verifiche dei costi](costi/intervals.csv) · [Eventi](exit/scores.csv). Le misure provenienti da altri archivi sono ricostruite direttamente da rank.py. Il conto con tutti i primi di classe combinati resta da provare separatamente. UNICA rimane invariata.
