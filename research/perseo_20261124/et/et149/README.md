# ET149 A–E · Riduzione dei falsi positivi e rendimento successivo

18 dicembre 2026 · [Protocollo registrato](https://github.com/AM1975MA/Test/blob/7d38394af044e9d3abdcc13c3e3677f7c69f035a/docs/perseo/esperimenti/2026-12-18_ET149ABCDE_v1.md) · [Blocco prima delle metriche](https://github.com/AM1975MA/Test/blob/c009f450e3ecd8aa29f092c3735315c5d8d0924d/research/perseo_20261124/et/et149/lock.csv)

**Decisione.** Conservare per conferma il classificatore completo, le sequenze e il controllo delle ripetizioni. Il miglioramento della precisione è accompagnato da minore copertura degli episodi distinti. Le forti variazioni del prezzo dopo l'allarme restano difficili da prevedere nella direzione giusta. Nessuna modifica di R, layer, costi, pesi, conto o ordini. Nessuna automazione.

## Campione e conteggi

Tutti gli idonei P01 di [ET148](../et148/README.md), una linea per famiglia dell'ultimo piano disponibile. 1.084.498 ETF-giorno validi dal 2022, di cui 703.151 nella valutazione gennaio 2024–ottobre 2026. Chiusure e aperture Q corrette, USA in USD, EU e Trade Republic (TR) in EUR. Disponibilità storica dei titoli e rendimenti totali da verificare. Test giornaliero a 5 sedute. Gli altri orizzonti restano archiviati in ET148. Le sedute 6–10 misurano il trasferimento dello stesso allarme a una finestra successiva.

Allarme = un ETF, un tag e una data. È corretto se il tag inattivo oggi e ieri inizia nelle prossime cinque sedute osservabili. Un falso positivo è un allarme valutabile senza quell'inizio. Percorsi incompleti esclusi, mai convertiti in falsi. La precisione divide i veri positivi per gli allarmi valutabili. La copertura divide gli episodi distinti anticipati per i 166.672 inizi verificabili con almeno un'occasione valida. Più allarmi possono anticipare lo stesso evento e un allarme può coprire più inizi. Aggregati descrittivi sui tre mercati dominati da TR, esposizioni e finestre sovrapposte.

## A · Fase del movimento

Conservati i 13 tag con soglie ET148, identificativo e storia. Fase 0 per origine incerta, 1 per prima rilevazione verificata, 2 per seconda seduta attiva, 3 dalla terza. Una pausa di una seduta senza tag è ammessa ma non incrementa l'età attiva. Dopo due assenze il segnale successivo è un nuovo episodio. Una lacuna interrompe l'osservazione. I conteggi per fase sono stati verificati sui 275.399 record del registro, di cui 7.077 incerti. Per la fase avanzata si contano sedute, quindi un episodio lungo può contribuire più volte.

**Crollo D4.** Frequenza di un'ulteriore perdita di almeno il 4% dall'apertura seguente alla quinta chiusura.

| Fase | USA | EU | TR |
|---|---:|---:|---:|
| Prima rilevazione | 6,6% | 9,6% | 18,6% |
| Seconda seduta attiva | 4,0% | 2,3% | 9,0% |
| Avanzata | 1,7% | 3,0% | 5,2% |

Per R4 USA la frequenza di un ulteriore +4% è 6,3%, 9,4%, 15,5%. Il rendimento medio nella fase avanzata è circa −0,01%. L'aumento della frequenza di una coda da solo non determina il rendimento medio.

## B · Prezzo successivo

Rendimento lordo dalla prima apertura dopo l'allarme alla chiusura della quinta seduta. Verifica separata per salita o discesa, +4% per R4, −4% per D4, saldo entro ±1% per S1–3. Quest'ultimo controllo non misura il percorso intermedio. Successo congiunto = tag atteso e condizione sul prezzo.

| USA, primo decile del modello completo | Tag corretto | Condizione sul prezzo | Entrambi | Tag nelle sedute 6–10 |
|---|---:|---:|---:|---:|
| R1 rimbalzo | 26,4% | 54,0% | 21,1% | 14,9% |
| R4 crescita esplosiva | 14,3% | 8,9% | 4,5% | 6,6% |
| D4 crollo | 11,3% | 6,5% | 3,1% | 5,2% |

Per R1 USA il prezzo aumenta nel 57,0% di tutti i candidati. Dopo un allarme D4 USA i rialzi di almeno 4% sono il 9,7%, contro il 6,5% di perdite analoghe. Il controllo suggerisce di distinguere intensità e verso del movimento. I tag sono configurazioni di prezzo, non indicazioni di acquisto o vendita.

## C e D · Modelli e contributi

Precisione media delle 13 categorie con uguale peso per tag, su tutto il periodo valutato. Primo decile giornaliero per mercato e tag, arrotondato in alto, pari per ordine archivio. Ciascun metodo emette 66.096 allarmi USA, 90.546 EU e 704.445 TR. I dati mancanti successivi possono modificare i denominatori valutabili.

| Modello | USA | EU | TR |
|---|---:|---:|---:|
| ET148 Bayes empirico | 21,48% | 20,22% | 22,25% |
| KNN su contesti | 21,83% | 20,23% | 21,85% |
| Bayes ingenuo | 20,71% | 19,49% | 20,98% |
| Alberi incrementali | 21,15% | 19,67% | 21,19% |
| Logistica SGD | 21,46% | 19,98% | 21,60% |
| + jerk | 21,61% | 19,96% | 21,63% |
| + velocità angolare | 21,59% | 20,00% | 21,66% |
| + variazione volatilità | 22,01% | 20,58% | 22,01% |
| + sequenza | 23,42% | 21,44% | 23,49% |
| Completo | 23,89% | 21,85% | 23,78% |

Le aggiunte singole partono dalla stessa logistica di base. La sequenza usa rendimenti logaritmici normalizzati a 3 e 10 giorni e da 8 a 3 giorni prima. Volatilità relativa 10/63 in log. Jerk e rotazione con assi ET146. Aggiunte continue limitate a ±3, mancanti a zero. La quota di consolidamenti S2 correttamente segnalati scende in tutti i panieri, ad esempio dal 29,4 al 24,9% USA.

Il confronto primario usa medie mensili appaiate. Incremento di precisione completo meno ET148 in punti percentuali con bande simultanee più larghe sulle tre durate.

| Misura | USA | EU | TR |
|---|---:|---:|---:|
| Media 13 tag | +2,44 [1,76 a 3,11] | +1,68 [1,20 a 2,16] | +1,51 [1,13 a 1,90] |
| Media congiunta tag e prezzo | +1,61 [0,99 a 2,23] | +1,34 [0,93 a 1,75] | +1,16 [0,85 a 1,48] |

R1 e D4 migliorano contro ET148 in tutti i mercati, R4 supera i controlli in USA e TR. Famiglia di 21 confronti per mercato, max-t 95%, bootstrap circolare sincronizzato a 3, 6 e 12 mesi, 12.000 repliche per durata, nessuna omessa. Almeno 24 mesi e stesso verso a tutte le durate. Resto descrittivo. Nessuna correzione fra cicli di ricerca sullo stesso storico. Precisione media per tag superiore al riferimento anche in ciascuno dei nove segmenti mercato-anno, 2026 parziale.

## E · Falsi positivi e copertura

Risultati sommando i conteggi, con peso maggiore ai panieri più numerosi. Selezione per tag e seduta. La regola di astensione predefinita richiede primo decile, probabilità stimata almeno 30% e cinque sedute senza nuovo allarme sullo stesso ETF e tag dopo ogni avviso.

| Regola | Valutabili | Falsi | Precisione | Episodi anticipati | Copertura |
|---|---:|---:|---:|---:|---:|
| ET148 10% | 837.142 | 660.460 | 21,1% | 94.847 | 56,9% |
| Completo 10% | 837.524 | 647.564 | 22,7% | 89.878 | 53,9% |
| ET148 5% | 425.586 | 323.452 | 24,0% | 64.241 | 38,5% |
| Completo 5% | 426.103 | 314.893 | 26,1% | 60.729 | 36,4% |
| ET148 2% | 179.051 | 130.294 | 27,2% | 35.316 | 21,2% |
| Completo 2% | 179.360 | 125.988 | 29,8% | 33.448 | 20,1% |
| Astensione | 137.608 | 81.794 | 40,6% | 57.150 | 34,3% |

A parità di 861.087 allarmi emessi al 10%, il completo evita 12.896 falsi ma intercetta 4.969 episodi distinti in meno. Avvisi utili successivi al primo per episodio da 85.393 a 104.002. L'astensione riduce i falsi soprattutto riducendo gli avvisi. Sui soli R4 USA lascia 295 allarmi e anticipa 110 episodi su 443, con anticipo mediano di una seduta.

**Controllo esplorativo dopo il confronto primario.** Imporre due sedute di pausa al completo senza soglia e senza sostituire i nomi riduce i falsi da 647.564 a 365.437. Copertura dal 53,9 al 52,7%, precisione dal 22,7 al 22,1%. Riduce il volume di ripetizioni. La stessa pausa su ET148 dà 430.787 falsi e 55,7% di copertura. La soglia del 30% senza pausa sul completo dà 42,5% di precisione e 38,2% di copertura. Da verificare su date nuove, senza scelta retrospettiva di una soglia ottimale.

## Memoria e replica

Prima di ogni previsione si incorporano esclusivamente le etichette con finestra terminata entro la seduta precedente. Memoria completa ET148 mantenuta. KNN usa i 32 contesti discreti occupati più vicini, stesse sei coordinate di ET148, distanze euclidee, frequenze cumulate, regolarizzazione di 100 osservazioni. Bayes categorico con Laplace e 16 alberi binari di profondità 6 a partizioni casuali fisse con aggiornamento incrementale delle foglie. Logistica multietichetta su indicatori binari delle categorie e aggiunte continue, gradiente giornaliero medio per tag, AdaGrad 0,12. Lo stato comprende pesi, accumulatori e conteggi. Un archivio completo non impedisce variazioni delle prestazioni nel tempo.

Verificati tutti gli allarmi del riferimento contro ET148, conteggi cumulativi e ricostruzione delle foglie e frequenze marginali. Ripresa dal salvataggio 2025 con riproduzione esatta dei punteggi 2026 in float32 e stato finale. Controllo dell'intervallo di astensione e seconda esecuzione integrale delle metriche con SHA-256. Autocontrollo dello stesso autore.

Dalla directory research/perseo_20261124/et del ramo impostare PERSEO_Q al percorso assoluto dell'archivio privato originale ET148, ripristinare ET148 e usare bash et149/replica.sh. Ambiente Python 3.12, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17. Per consultare una data dal pacchetto estratto, dalla cartella contenente et149 usare python et149/query.py USA 2026-10-02. Ricostruzione dai dati derivati e stati annuali. Le grandi matrici temporanee dei punteggi si rigenerano con online.py. Le etichette storiche complete degli episodi restano nell'archivio ET148. Nessuna automazione.

[Per categoria](results.csv) · [Per anno](annual.csv) · [Fasi](stages.csv) · [Prezzi](price.csv) · [Copertura](distinct.csv) · [Ripetizioni](cooldown.csv) · [Bande](bands.csv) · [Controlli](audit.csv). In results flags indica avvisi emessi, alerts quelli valutabili, tp e fp successi e falsi sul tag, price_rate il solo esito successivo, both la quota con entrambi gli esiti, late la quota di tag nelle sedute 6–10. La colonna coverage in results riguarda i candidati segnalati, event_recall in distinct riguarda gli episodi.