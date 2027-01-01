# Perseo ETF · Quando un rialzo si interrompe

**KR31–40 · 1 gennaio 2027 · Decisione di ricerca.** Mantenere Z. La protezione per inversione con continuità debole (IF) su TR interviene in sei mesi positivi su sette tra il 2022 e il 2024. Peggiora gli ordinari in tutte e sei le esecuzioni. Due idee emerse in seguito migliorano alcuni risultati, ma con due sedute di ritardo perdono parte dei rialzi e non accorciano più lo stallo. Nessun aggiornamento operativo.

## Il confronto che decide

Prima apertura utile, rendimenti composti netti dei costi simulati dal primo giorno di borsa del 2022 al primo del 2025. I picchi sono i mesi in cui Z c1 dello stesso portafoglio guadagna almeno il 10%. Le date sono fissate prima del confronto e usate solo per misurare gli esiti. Stallo indica le sedute del triennio in cui sono passate almeno 63 sedute dall'ultimo massimo, anche se raggiunto prima del 2022.

| Area e regola | Ordinari | Picchi | Picchi inferiori | Stallo | Triennio |
|---|---:|---:|---:|---:|---:|
| TR · Z | +16,35% | +111,34% | — | 319 | +145,90% |
| TR · IF | +10,67% | +111,11% | 3 su 4 | 392 | +133,65% |
| TR · Divergenza, esplorativa | +18,46% | +111,47% | 1 su 4 | 316 | +150,52% |
| USA · Z | +28,82% | +29,11% | — | 292 | +66,32% |
| USA · IF | +25,40% | +29,22% | 0 su 2 | 296 | +62,04% |
| USA · Conferma, esplorativa | +34,00% | +29,14% | 0 su 2 | 280 | +73,04% |
| EU · Z | +8,27% | +26,62% | — | 287 | +37,09% |
| EU · IF | +8,59% | +26,47% | 2 su 2 | 261 | +37,33% |

Gli ordinari comprendono 32 mesi su TR e 34 sugli altri mercati. Il triennio si ottiene moltiplicando i due fattori di crescita. Il numero di picchi inferiori include anche differenze piccolissime dovute agli ordini successivi. In TR nessuno dei tre cali di IF su singoli picchi supera 0,10 punti. Anche in assenza di taglio diretto nei mesi eccezionali, cassa e quantità intere possono modificare la partecipazione. [Conti](out/conti_c1.csv) · [Picchi](out/picchi.csv) · [Esplorazione](out/picchiX.csv)

### Perché il saldo finale inganna

Con 10.000 € il 2 gennaio 2020, TR Z c1 termina il 2 novembre 2026 a 96.850 € e IF a 98.035 €. Il ribasso massimo dell'intero conto si riduce da 23,80% a 21,62%. Tuttavia IF perde 1,23 punti nel 2022, 2,83 nel 2023 e 3,24 nel 2024. Recupera 5,10 nel 2025 e 5,23 nel 2026 parziale. Se si interviene solo nel triennio, il conto termina a 92.333 € (−4,66% rispetto a Z). Attivando da gennaio 2025 termina invece a 103.206 € (+6,56%). Sono scenari di attribuzione con lo stesso capitale iniziale. Il test recente KR27 partiva ad aprile 2024 con un capitale distinto.

A parità di situazione precedente, un intervento TR isolato nel triennio migliora il mese in 1 caso su 7 con la prima apertura e in 0 su 7 con la seconda. I sette mesi segnalati rendono mediamente +2,45% in Z. Dopo le prime cinque sedute restano in media +1,99%. A novembre 2022 e marzo 2023 i primi cinque intervalli perdono rispettivamente 1,61% e 0,71%, seguiti da +3,12% e +5,21%. Il taglio isolato peggiore cade in ottobre 2024 (−2,04 punti). Nei quattro interventi del 2025–26 avviene l'opposto, tutti utili. Su USA tutti e quattro i mesi segnalati del triennio sono positivi. Su EU quattro su sei sono negativi, poi nessuno dei quattro recenti in c1. I campioni sono piccoli. [Stati](out/stati.csv) · [Episodi](out/isolati.csv) · [Avvio](out/avvio.csv) · [Fine](out/fine.csv) · [Anni](out/anni.csv)

### Ipotesi emerse dall'analisi

- **TR, Divergenza.** Mercato non positivo e continuità ancora positiva. Ridurre per il mese migliora gli ordinari di 2,11 punti in c1 e 2,46 in c2. In c1 settembre 2024 cede 0,0028 punti. In c2 tre picchi peggiorano e il loro cumulato cede 0,16 punti, con zero sedute di stallo risparmiate. La mediana dei 30 panieri TR c1 è −0,48 punti sugli ordinari. Solo 11 migliorano. Escludendo i tre contributi migliori nel catalogo intero rimane −1,31 punti.
- **USA, Conferma.** Si attende che anche la continuità degli ETF ceda e si rientra appena recupera. In c1 il vantaggio sugli ordinari è 5,18 punti e si salvano entrambi i rialzi. In c2 rimangono 3,36 punti sugli ordinari, ma i due picchi perdono insieme 0,13 punti, lo stallo non diminuisce e il saldo complessivo cede l'1,14%. Togliendo i tre contributi migliori c1 il differenziale ordinario scende a −1,28 punti. La variante di cinque sedute in USA migliora gli ordinari di 3,08 e 3,56 punti ma perde anch'essa i due picchi in c2.
- **EU, IF.** In c1 migliora gli ordinari di 0,32 punti e risparmia 26 sedute. In c2 perde 1,50 punti e aggiunge 20 sedute. Entrambi i picchi risultano inferiori in ambedue le esecuzioni. Saldo a novembre 2026 inferiore del 4,50% già in c1.

[Protocollo originale](PIANO.md) · [Seconda ipotesi dichiarata dopo KR37](DIVERGENZA.md) · [Scenari iniziali](out/scenari.csv) · [Scenari ulteriori](out/scenariX.csv)

## Robustezza

| IF, esecuzione c1 | Ordinari migliori su 30 | Differenza mediana | Meno stallo su 30 | Con almeno un picco | Criterio congiunto | Criterio severo | Severo sia c1 sia c2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| TR | 3 | −1,38 punti | 7 | 29 | 1 | 0 | 0 |
| USA | 12 | −0,09 punti | 8 | 17 | 0 | 0 | 0 |
| EU | 26 | +2,23 punti | 21 | 13 | 4 | 4 | 2 |

Il criterio congiunto richiede ordinari superiori, picchi cumulati almeno invariati, stallo inferiore e saldo finale almeno pari. Il criterio severo richiede in più ogni picco almeno invariato. Solo 59 delle 90 metà hanno un picco valutabile. I due successi su entrambe le esecuzioni non costituiscono una coppia complementare completa. In EU il mercato comune, calcolato sul catalogo intero, migliora gli ordinari in 24/30 e il risultato mediano di 1,87 punti. Le metà sono correlate e ripetono lo stesso calendario. [90 panieri](out/panieri.csv) · [Ritardi](out/ritardo.csv) · [Varianti aggiuntive](out/panieriX.csv) · [Ritardi aggiuntivi](out/ritardoX.csv)

**Finestre storiche G9.** I 22 ordinari comuni sono il 2022–23 esclusi luglio 2022 e dicembre 2023, secondo H TR. I 13 forti coprono 82 mesi. TR IF passa dal −5,25% di Z a −8,11% nei 22 e da +803,19% a +802,54% nei 13. Divergenza arriva rispettivamente a −3,70% e +788,84%. Il taglio quando sono deboli sia il mercato sia gli ETF porta i 22 a −2,96%, ma i 13 scendono a +757,73%. Nessuna regola raggiunge la soglia G9. I risultati sui 36 mesi e sulle finestre H rispondono a domande diverse.

**Incertezza.** 4.999 ricampionamenti circolari a blocchi degli scarti logaritmici mensili appaiati. Fasce simultanee al 95% con massimo assoluto standardizzato per 144 confronti iniziali e 198 dopo l'estensione. Nel 2022–24 i blocchi di tre e sei mesi non danno alcuna banda interamente positiva o negativa. A dodici mesi si trovano due bande positive e cinque negative, instabili al cambio di blocco. Per TR IF c1 la prima famiglia dà −14,20 pb logaritmici al mese, intervallo da −32,98 a +4,59. La famiglia estesa per TR Divergenza dà +5,17 da −11,52 a +21,87 e per USA Conferma +11,00 da −14,92 a +36,93. Stesse date già osservate e scelte esplorative, nessuna validazione prospettica. [Bande](out/bande.csv) · [Bande estese](out/bande2.csv) · [Sensibilità](out/famiglia2.csv)

## Dati e controllo

Ricalcolo mensile di due segnali meccanici. La griglia ogni cinque sedute parte dalla prima di giugno 2024 ed è prolungata a ritroso. Il campione liquido viene ricostruito senza richiedere la storia di addestramento X6. La continuità TC10 usa almeno 16 osservazioni a 21 sedute, contributo mancante posto a zero, segni pesati del piano alla chiusura. Si usano solo le informazioni disponibili alla decisione. Coincidono 65 delle 66 decisioni recenti di KR27. In EU gennaio 2025 si aggiunge una riduzione. Mancano segnali per gennaio–marzo 2024 EU, si mantiene Z. Non sono state simulate previsioni Kronos mancanti. Questa prova misura l'efficacia dei due segnali emersi dal confronto con Kronos.

Per ogni area 15 divisioni W17 bilanciate, metà A/B con legami identificativi mantenuti. I segnali sono distinti per metà, salvo il controllo Comune. Sono stati ricostruiti 558 conti base F13 contro G9, quindi valutate 7.254 combinazioni inclusi Z, undici regole e il controllo Comune, sei esecuzioni. Simulatore E/J con quote intere e vincoli di negoziazione. Errore massimo nella riconciliazione del conto sotto 0,000001 unità, nessuna cassa negativa. Costo per lato di una unità più 15 pb, scarto stop di 10 pb, volume massimo 10% in c e 1% in v. In s si applicano 30 e 50 pb e il limite 1%. Valuta locale, nessuna conversione USA in euro, imposte escluse. TradingCalc conferma rendimento annualizzato, volatilità, Sharpe semplice e massimo ribasso di 12 conti c1 con normalizzazione a 252 sedute. Le verifiche numeriche non dimostrano capacità predittiva. Nessun esito del rientro di novembre 2026 osservabile. Limiti di selezione storica dei cataloghi e liquidità ricostruita. [Controlli](out/controlli.csv) · [Copertura](out/copertura.csv) · [TradingCalc](out/tradingcalc.csv)

**Prossima verifica.** Conservare la regola di conferma USA e la divergenza TR come ipotesi da riesaminare solo su date nuove, con entrambe le latenze e con i costi effettivi. Per EU verificare la copertura e la persistenza sui panieri con picchi. Nessuna modifica al portafoglio o esecuzione reale.

## Riproduzione

- Ambiente Linux, Python 3.12, pacchetti in requirements.txt, unzip e sha256sum. Per limitare il parallelismo impostare WORKERS. La replica completa ricostruisce anche i dati di mercato estratti dagli archivi. Il registro origini.sha256 elenca nomi e impronte degli undici archivi originali privati della cartella ETF. Il deposito di ricerca contiene metodi, tabelle aggregate e verifiche. Le evidenze di conto rimangono private.
- Nella copia privata estratta, eseguire `sha256sum -c MANIFEST.sha256` prima di ogni modifica. Con `bash run.sh replay` si rigenerano confronti, statistica, controlli delle risposte TradingCalc archiviate e rapporto interattivo dai percorsi contenuti. Per rigenerare anche segnali, movimenti e saldi, usare `bash run.sh full /percorso/archivi` in una copia con gli undici archivi accessibili nella cartella indicata. Le risposte storiche TradingCalc sono in private/risposte.json. Senza di esse il programma crea le richieste da rendimenti anonimi e la verifica delle tabelle richiede il ripristino delle risposte. Lo script verifica_html.py usa Chromium con Playwright. CHROMIUM_BIN può indicare il relativo eseguibile.
- I file privati *_nav.npz e *_aggiunta.npz contengono le curve giornaliere. *_ordini.npz ed *_extraord.npz contengono gli eseguiti. Per le varianti con azioni identiche fare riferimento alla colonna calcolo. Le righe di private/deltaX.csv coprono i 6.696 confronti con Z e private/mesiX.csv le osservazioni mensili dei tre universi interi senza il controllo duplicato Comune. I rendimenti sono in percentuale, le differenze in punti percentuali tranne saldo_pct, che è relativo. Le colonne persi contano i singoli rialzi ridotti, persi_01 quelli ridotti di oltre 0,10 punti. Insieme e severo applicano i criteri sopra dichiarati.

## KR40 · Esito della replica

Ripetuto il calcolo in una directory separata dagli undici archivi originali, comprese le selezioni, le due serie di simulazioni, le diagnosi e i controlli sulle risposte già archiviate. Impronte identiche per 34 tabelle e 707 file di calcolo e controllo, inclusi gli input ripristinati. Stesso esito nella modalità di rilettura dell'archivio privato e HTML identico. Il controllo separato sui saldi identifica EU 01B e 15A come uniche metà IF con entrambi i ritardi conformi al criterio severo. Il test di interfaccia su smartphone e desktop ha verificato l'esistenza dei 6.696 confronti e un campione di schermate. Il pacchetto contiene i due moduli necessari anche per la rilettura senza dati di mercato. [Impronte delle tabelle](tabelle.sha256) · [Controllo dei criteri](verifica_esiti.py) · [Repertorio Smart Wiki](https://chatgpt.com/space/page_15bf2392bf7c8191813f92d0c43c376f)
