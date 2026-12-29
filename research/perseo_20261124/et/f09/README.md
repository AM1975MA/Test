# F09 · Come accorciare l'attesa senza perdere i mesi migliori

29 dicembre 2026 · Chat ETF «Procedi con F09 su tutti e 5 i punti in walk forward annidato su TR, USA, EU e 90 panieri. Cerca di ridurre la stagnazione senza perdere i rendimenti eccezionali».

**Esito parziale.** Su TR il selettore F09 migliora il capitale finale e il calo massimo. Sia F09 sia l'estensione F09B sacrificano rendimento dal 2024 e nei mesi migliori di EJ. Mantengo EJ come riferimento e L di F07 come confronto. Z e W restano esperimenti. Nessun aggiornamento operativo.

- [Piano iniziale](PIANO.md) registrato nella revisione e87b4391baa460762ea16dfc3d5eec31a763a2b4. Prima del test erano già noti i risultati di F07 e F08.
- [Estensione F09B](PIANO_B.md) registrata in 67aa38758069bfb92459a002905a98c94953bc2e dopo aver visto i risultati di TR per F09. [Diagnosi successiva](DIAGNOSI.md) registrata in 64a919ca14d8761355593ef5ec23f19cb9ecb82d dopo la lettura delle prove. Separare le tre fasi nell'interpretazione.
- [Replica](REPLICA.md) con [archivi di origine](archivi.sha256), [impronte dei conti](privati.sha256) e [ripetizioni mensili](diagnosi.sha256).

## 1 · Che cosa vede il titolare del conto TR

10.000 € iniziali. Conto continuo da gennaio 2020 a ottobre 2026, 82 mesi, saldo finale all'apertura del 2 novembre. Scenario centrale c1 con una seduta di ritardo, costi simulati e imposte escluse. Rendimenti annualizzati, calo misurato sulle aperture giornaliere. La pausa indica giorni di calendario dal massimo al primo recupero, includendo il tratto finale se aperto.

| Regola | 2020–22 | Dal 2024 | CAGR intero | Calo max | Pausa | Saldo finale |
|---|---:|---:|---:|---:|---:|---:|
| EJ originale · H | 2,33% | 63,66% | 32,55% | −25,13% | 602 | 68.600 € |
| Mercato passivo · I | 7,84% | 17,45% | 13,43% | −30,84% | 349 | 23.655 € |
| F07 · L | 8,75% | 53,25% | 33,12% | −23,08% | 592 | 70.649 € |
| F09 · Z | 8,75% | 57,00% | 34,46% | −24,12% | 592 | 75.649 € |
| F09B · T, sola conferma | 7,28% | 58,60% | 34,24% | −24,76% | 592 | 74.810 € |
| F09B · W, stallo relativo | 5,82% | 58,51% | 33,97% | −24,85% | 496 | 73.769 € |

Il 1° dicembre 2023, prima del forte rialzo di quel mese, EJ vale 11.739 €, Z 14.528 € e W 13.788 €. A fine 2023 i valori salgono rispettivamente a 16.984 €, 21.072 € e 19.996 €. Il vantaggio iniziale di Z coincide con L. Ripartendo da 10.000 € a gennaio 2024, con le informazioni già apprese, il CAGR è 62,98% per EJ, 56,32% per Z e 57,20% per W.

[Conti TR](risultati/catalogo_TR.csv) · [Saldi](risultati/saldi_TR.csv) · [Anni](risultati/anni.csv) · [Criteri](risultati/criteri.csv).

## 2 · Il primo recupero può durare poco

Il 21 aprile 2022 EJ raggiunge 13.078 €, Z 14.906 € e W 13.743 €. Il valore da recuperare è diverso per ciascun conto. Il 30 agosto 2023 W supera il proprio massimo dello 0,60% e lo mantiene solo per sei sedute. Se si prendono a posteriori 21 aperture consecutive almeno al livello del 21 aprile 2022, la sequenza di W comincia il 29 novembre 2023. Quella di Z comincia il 4 dicembre e quella di EJ il 14 dicembre. **Il vantaggio di W su EJ scende da 106 a 15 giorni** con questo controllo di durata. Sono date di inizio delle sequenze, conoscibili come tali solo una volta completate.

Z trascorre 532 sedute in cui non ha recuperato il massimo da almeno 63 sedute. W ne trascorre 561 ed EJ 751. Questi conteggi riguardano tutti gli episodi dell'intero periodo. In c2, con due sedute di ritardo, la pausa maggiore è di 599 giorni per EJ e di 592 per Z e W.

[Recuperi e stabilità](risultati/recuperi.csv) · [Scelte mensili TR](risultati/decisioni_TR.csv).

## 3 · Riscontro sui cinque punti

1. **Memoria permanente.** R riapprende ogni mese su tutti gli esempi disponibili. La verifica separata ricostruisce le stime Ridge di F08 per le 93 composizioni. Nove indicatori fino alla vigilia della seconda seduta, rendimento relativo a 21 sedute, almeno dodici date mature, cinque sedute aggiuntive di attesa. Le date iniziali senza stima restano nel conto.
2. **Memoria veloce.** D dimezza il peso ogni dodici mesi. Su TR, nei 66 confronti con esiti disponibili per tutti i modelli di F09 la coppia di R rende in media il 3,26% lordo a 21 sedute, quella di D l'1,84%, la miscela fissa M il 3,19%. F08 considerava 62 confronti perché richiedeva anche gli esiti di altri modelli. Il confronto nella nuova tabella avviene solo sulle stesse date. Sul conto con sostituzione limitata, HD rende il 27,39% annuo contro il 32,35% di HR. HM arriva al 30,64%.
3. **Affidabilità.** La stima utilizza solo i percorsi interni R, D, HR e HD già maturati e comprensivi degli attriti. Ogni composizione ha la propria storia. Su TR il primo confronto libero fra le memorie avviene il 4 ottobre 2021. D riceve un peso positivo solo a luglio e settembre 2026, al massimo 1,66%. Sui tre cataloghi interi accade in 10 revisioni su 206.
4. **Correzione progressiva.** Il peso veloce di B si muove al massimo di 10 punti al mese, con limite del 50%. Un coefficiente che cambierebbe segno rispetto a R viene fermato a zero. La coppia ordinata di B coincide sempre con R nei tre cataloghi. Anche U, che rimuove insieme progressione e limite sul segno, sceglie sempre la stessa coppia di R sui cataloghi. Sulle 6.386 revisioni complessive le coppie ordinate diverse sono 162 per B, 164 per U e 2.638 per M. Le inversioni del solo ordine non cambiano una coppia al 50/50. In TR B conserva i due rialzi lordi del 45,56% e 50,38% di novembre 2024 e aprile 2026 nella prova di graduatoria. Il conto finale Z ha una diversa esposizione. Per proteggere il primo ETF, nelle 19 combinazioni seduta e sottopaniere TR in cui pesa meno del secondo gli interventi di F09 conservano entrambi, a differenza della convenzione HR di F08.
5. **Obiettivo economico.** La funzione premia la crescita logaritmica netta degli attriti, penalizza le perdite, lo stallo prolungato e la parte di rialzo persa nei mesi in cui EJ guadagna almeno il 10%. Alla prima apertura del mese il confronto interno usa solo i mesi già conclusi da almeno cinque sedute. Dopo i primi 13 mesi obbligati su L restano 69 scelte libere per composizione. Il portafoglio esterno mantiene cassa e posizioni proprie e simula gli ordini. In TR Z seleziona 64 volte L e 18 EJ. Non seleziona mai P o Q. Rispetto a L cambiano gli obiettivi in cinque mesi. Togliendo P dalla scelta finale (X) o usando solo la crescita in quell'ultima scelta (Y), i piani TR non cambiano. In USA ed EU Z sceglie invece P in 49 e 22 mesi. L'effetto specifico delle penalità nell'ultima scelta su TR è nullo. Y conserva la stessa regola di affidabilità a monte.

[Controllo dei coefficienti](VERIFICA_MEMORIE.md) · [Coppie](risultati/graduatorie.csv) · [Stime TR](risultati/apprendimento_TR.csv) · [Frequenze](risultati/selettore.csv) · [Piani diversi](risultati/differenze_TR.csv).

## 4 · Perché si perdono alcuni mesi eccezionali

Z confronta H, L, P e Q. L usa metà del piano sul mercato se questo sale a 63 sedute e i candidati non lo superano. P può sostituire il secondo ETF con quello proposto da B durante lo stallo. Q aggiunge a L la possibilità di lasciare metà liquida durante lo stallo con mercato debole. F09B valuta anche la durata dello stallo del rapporto fra EJ e il mercato. T conserva EJ finché il rapporto non resta sotto il suo massimo per almeno 63 sedute. W parte da T e assegna metà al mercato in caso di stallo contemporaneo assoluto e relativo con mercato positivo.

Nei 13 mesi identificati a posteriori in cui EJ guadagna almeno il 10%, il prodotto dei fattori di crescita trasforma 100 € in 910,65 € con EJ, 731,55 € con L, 831,81 € con Z e 863,56 € con W. Si isolano gli stessi mesi per tutte le regole. Questa è una misura diagnostica. Non si può selezionare in anticipo il sottoinsieme dei mesi futuri.

| Episodio | EJ | Z | W | Z senza quota di mercato nel mese | W senza quota di mercato nel mese |
|---|---:|---:|---:|---:|---:|
| Settembre 2024 | 17,10% | 9,36% | 9,28% | 18,17% | 18,17% |
| Novembre 2024 | 15,73% | 11,51% | 15,84% | 15,93% | quota già assente |
| Aprile 2026 | 17,80% | 17,79% | 17,81% | quota già assente | quota già assente |

**La quota di mercato aiuta spesso, ma può costare molto in un singolo rimbalzo.** Tolta una sola volta per ciascun mese di attivazione, mantenendo identico il passato e ricalcolando gli ordini, su TR la quota risulta utile in 19 dei 24 mesi di Z e in 19 dei 27 di W. A settembre 2024 l'allocazione frena W di 8,89 punti, circa 2.137 € su 24.037 € a inizio mese. Il controfattuale usa il medesimo conto di W, perciò non deve coincidere con il conto indipendente EJ. Nel medesimo mese la vigilia segnalava 73 sedute di stallo di EJ e 119 del rapporto con l'indice. Entrambi i segnali sono lenti a riconoscere una ripartenza. L'analisi non dimostra che la ripartenza fosse prevedibile. I controfattuali mensili non sono componibili.

[Mesi forti](risultati/mesi_forti.csv) · [Effetto per mese](risultati/attribuzione_TR.csv) · [Verifiche per composizione](risultati/controlli_quota_TR.csv).

## 5 · Robustezza, limiti e decisione

| Catalogo | CAGR EJ | CAGR Z | CAGR W | Pausa EJ / Z / W in giorni | Metà con CAGR migliore e pausa minore, Z / W |
|---|---:|---:|---:|---:|---:|
| TR | 32,55% | 34,46% | 33,97% | 602 / 592 / 496 | 19 / 25 su 30 |
| USA | 45,25% | 44,83% | 41,00% | 421 / 396 / 595 | 5 / 7 su 30 |
| EU | 14,61% | 15,36% | 13,24% | 342 / 321 / 342 | 7 / 12 su 30 |

Nessuna delle 30 metà TR conserva tutta la crescita nei mesi forti di EJ con Z o W. Entrambe soddisfano quattro dei sei criteri sul catalogo TR. Z supera tutti e sei sul catalogo EU, ma solo in una metà EU su 30. Le 30 metà di ciascuna area si sovrappongono. Sui 90 sottopanieri Z soddisfa tutti i criteri una volta e W nessuna.

Su TR con due sedute di ritardo il CAGR scende al 29,04% con EJ, 30,59% con Z e 30,58% con W. Con costi e volumi sotto stress e due sedute di ritardo i valori scendono al 18,65%, 20,54% e 20,42%. Togliendo il miglior mese relativo di Z contro EJ, il vantaggio annualizzato stimato resta di 1,32 punti. La banda simultanea al 95% della crescita logaritmica annualizzata di Z meno EJ, famiglia primaria a 66 confronti, va da −5,97 a +8,83 punti sul catalogo TR. Per W meno EJ, famiglia estesa a 102 confronti, va da −6,37 a +8,50. Entrambe includono zero. Sono stati usati 10.000 ricampionamenti mensili comuni in blocchi circolari di 6 mesi, anche 3 e 12 per sensibilità, separatamente per scenario. Le bande non correggono tutta la ricerca storica di Perseo. Per il rischio legato alle scelte ripetute sullo stesso campione si veda [Bailey e altri](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).

**Verifiche.** Su 93 composizioni controllati i tempi di maturazione, i prefissi a 36, 48 e 72 mesi e le selezioni, con ricostruzione distinta dei punteggi e dei voti. Per i conti centrali completi verificati anche i tagli di ordini e saldi. I controlli separati sui 4.224 conti nuovi coprono 7.190.260 saldi e 4.368.845 movimenti simulati, con scarto contabile massimo inferiore a 0,000000001 in valuta locale. Alle simulazioni complete si aggiungono 5.141 confronti mensili su prefissi identici, 1.898 TR, 1.683 USA e 1.560 EU. Questi conteggi non sono osservazioni indipendenti.

La verifica usa i dati storici del progetto. Restano aperti disponibilità e composizione storica effettiva del catalogo, book, spread e quantità realmente negoziabili. Le richieste ineseguite non sono ricostruite integralmente dal verificatore separato. Gli ordini pendenti e le uscite differite possono produrre più di due posizioni transitorie. I saldi alle aperture non misurano il minimo intragiornaliero. Le prove sono in valuta locale. Le regole dei conti sono nel [piano](PIANO.md). I conti interni centrali generano gli stessi segnali per tutti gli scenari, variando soltanto l'esecuzione.

**Condizione di riesame.** Congelare i controlli attuali. Su date nuove verificare se una ripresa osservabile degli ETF detenuti giustifica ridurre gradualmente la quota di mercato prima del successivo aggiornamento mensile. Misurare il costo dei falsi rientri, il recupero mantenuto e il guadagno perso nei mesi forti. Evitare di selezionare una soglia su settembre 2024.

[USA](risultati/catalogo_USA.csv) · [EU](risultati/catalogo_EU.csv) · [Confronti](risultati/confronti_c1.csv) · [Sensibilità](risultati/dipendenza.csv) · [Bande primarie](risultati/bande_piano_c1.csv) · [Bande estese](risultati/bande_completo_c1.csv) · [Verifica conti](verifica_conto/README.md) · [Verifica estensione](verifica_relativo/README.md).
