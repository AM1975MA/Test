# Perseo · La scelta del numero di ETF

**15 dicembre 2026 · D01-K ed ET28–31.** UNICA rimane il riferimento ufficiale. La versione E14 su due posizioni rimane la candidata di ricerca. L'ipotesi che il numero di ETF debba essere due è rimossa dalla ricerca. Nessun aggiornamento del conto o avvio di V01. Nessun ordine reale.

## Decisione

Concentrarsi sul favorito ha aumentato la crescita ma anche la profondità delle perdite. La scelta adattiva orientata alla crescita ha preferito quasi sempre una o due posizioni, mentre il criterio di minima varianza ne ha usate in media da 7,21 a 8,53. Il dato più utile per valutare la scelta del numero è il confronto a rischio stimato comparabile. In due mercati il vantaggio si riduce e in TR si inverte. Resta aperto se il momento in cui allargare la coppia sia prevedibile. La gestione dei rischi richiede una preferenza sulle perdite accettabili.

[Protocollo iniziale](Protocollo.md) depositato in [d5ccf8d](https://github.com/AM1975MA/Test/commit/d5ccf8d0cb6695a9791de696dec381a324343ddb) prima dei nuovi confronti. Le tre [prove a rischio comparabile](Estensione.md), [pesi liberi e attribuzione](Pesi.md) e [perturbazioni del favorito](Sensibilita.md) sono estensioni esplorative successive alla lettura. I risultati storici di E14 erano già conosciuti.

### 58 mesi · 3 gennaio 2022 – apertura del 2 novembre 2026

CAGR e, dopo la barra, massimo calo dal picco alle aperture, in percentuale. Stato del conto dal 2020, costi base 15 pb per lato più 1 per ordine, prima delle imposte. Conti separati di 10.000 USD per gli USA e di 10.000 EUR per gli altri due. Liquidità infruttifera. Nessun accorpamento del capitale. [Tutte le scelte e i pesi uguali](out/frontiera.csv) · [Anni](out/annuali.csv) · [Stress](out/costi_fissi.csv).

| ETF pianificati | USA | Europa | TR |
|---|---:|---:|---:|
| 1 | 66,28 / −27,92 | 29,57 / −19,77 | 58,13 / −30,37 |
| 2 · E14 | 56,87 / −20,98 | 25,16 / −17,33 | 54,44 / −26,25 |
| 3 | 30,50 / −20,38 | 20,44 / −21,60 | 38,77 / −25,68 |
| 5 | 18,69 / −19,29 | 9,89 / −26,27 | 23,47 / −26,57 |
| 10 | 10,48 / −21,09 | 2,24 / −25,12 | 13,31 / −33,11 |

Una posizione aumenta il CAGR di 9,41, 4,41 e 3,68 punti. Il MaxDD peggiora di 6,94, 2,44 e 4,13 punti. Le [bande simultanee](out/concentrazione.csv) al 95% della differenza log annualizzata includono zero sui tre mercati. L'effetto TR diventa negativo senza i tre mesi più favorevoli. A dieci linee il numero di esposizioni equivalenti 1/(wᵀ R w) è 3,10, 2,08 e 2,04. È un indicatore costruito con la correlazione regolarizzata e i pesi del piano. Le esposizioni effettivamente detenute dopo gli stop sono misurate a parte. Aumentare il numero di strumenti riduce la volatilità più regolarmente del drawdown.

### Il modello sa quando diversificare?

Il modello Ridge usa i precedenti scarti di log rendimento dei conti a K fisso rispetto al due. Stima congiunta sui tre panieri, intercetta, penalità pari alla numerosità, standardizzazione solo sul passato. Ogni mese esclude anche il precedente per la maturazione, passando da 23 a 56 mesi di stima. Le sette variabili su 63 sedute sono differenziale tra i due titolari, differenziale coppia contro rosa, volatilità media dei due, correlazione della coppia, correlazione media della rosa, quota con andamento positivo e dispersione dei rendimenti cumulati. Il modello Media usa solo le medie storiche degli stessi scarti. Varianza minimizza la varianza stimata dei pesi di piano tra le scelte annidate. La convenienza è calcolata sui conti autonomi con tutti gli scambi, anche tra K diversi.

[Conti dal 2024](out/adattive.csv) · [Previsioni](out/previsioni.csv) · [Mesi](out/mesi.csv) · [Rotazioni](out/rotazioni.csv) · [Bande](out/intervalli.csv) · [Errore](out/errore.csv).

| CAGR sul periodo di verifica gennaio 2024 – ottobre 2026 | USA | Europa | TR |
|---|---:|---:|---:|
| E14 | 76,99% | 29,39% | 81,01% |
| Sempre il favorito dal 2024 | 101,93% | 36,28% | 92,51% |
| Media storica | 92,88% | 33,34% | 86,03% |
| Ridge | 95,59% | 33,06% | 94,36% |
| Minima varianza | 24,27% | 14,65% | 40,88% |
| Ridge con limite di rischio della coppia | 79,62% | 30,28% | 76,79% |
| Solo favorito con medesimo limite | 79,57% | 32,36% | 77,97% |

Le righe partono dalla stessa E14 fino al primo piano del 2024. Dal 2024 Ridge sceglie 1/2/3 ETF in 24/10/0 mesi USA, 24/10/0 EU, 20/13/1 TR. L'unico 3 è gennaio 2024 TR. Con la stessa sequenza ruotata di 1–33 mesi, il calendario effettivo supera 18, 7 e 30 rotazioni in CAGR. Questi placebo riutilizzano le decisioni e non sono investibili. Sul controllo di minima varianza la volatilità è più bassa di 33, 30 e 33 rotazioni.

Ridge migliora sul due in base e nei tre stress. Perde contro la media storica europea e contro un ETF in USA e in Europa. Il calo massimo supera di oltre un punto quello di E14 in USA e in Europa. Le bande sulle differenze log annualizzate dei sei confronti principali includono zero. Anche le riduzioni dell'errore quadratico medio sui nove differenziali non banali (+0,65%, +11,27%, +0,93%) hanno intervalli comprendenti zero. Bootstrap circolare con 12.000 campioni, stessi mesi per i tre conti, massimo degli scarti assoluti standardizzati, blocchi 6 con sensibilità 3 e 12. Le finestre sono di ricerca retrospettiva. Le 102 decisioni non sono 102 mesi indipendenti.

### Prove successive alla lettura

* [Rischio](out/rischio.csv). Alla formazione ridurre l'investito moltiplicandolo per il minimo fra uno e il rapporto delle volatilità stimate della coppia e della scelta. Il limite vale per i pesi proposti prima delle difese. Nessuna garanzia sui risultati realizzati. In TR la volatilità di Ridge così ridimensionata è 29,16%, E14 28,16%. Un'altra versione usa la mediana delle 24 stime di piano precedenti come riferimento.
* [Pesi liberi](out/liberi.csv). Stima dei rendimenti dei ruoli mensili lordi ridotti verso la media come nella scheda, ottimizzazione lineare con vincolo quadratico sul rischio. Il modello con dieci ruoli possibili usa in media 2,06, 2,50 e 2,42 linee per revisione e ottiene CAGR del 16,72%, 16,45% e 40,56%. In tutti i casi resta sotto il medesimo ottimizzatore limitato a due ruoli e sotto E14. Una mancata convergenza con ripiego E14 sul piano TR del 2 aprile 2026. Non si può attribuire tutta la differenza rispetto a E14 al numero, perché cambiano anche i pesi.
* [Attribuzione](out/attribuzione.csv). Senza difese, su TR il confronto solo favorito contro coppia dà 19,17% contro 28,18% a calendario mensile. Aggiungendo le 20 revisioni native diventa 48,35% contro 45,79%. Con le difese e senza stop si passa a 48,39% contro 46,37%. L'effetto finale dipende dal calendario. [Rendimenti lordi dei due ETF](out/favorito.csv).
* [Sensibilità](out/solo_perturbazioni.csv). Applicando gli stessi 128 vettori di parametri di E14 anche al solo favorito, il CAGR è superiore e il drawdown peggiora di oltre un punto in tutti i 384 confronti. Il peggior 5% delle sedute peggiora sempre. Le 128 combinazioni per paniere condividono prezzi ed episodi. Il controllo di parità ha individuato nella prima implementazione supplementare una partenza anticipata di una seduta in USA e TR, corretta per partire dal primo piano del 4 gennaio 2022 prima di usare i risultati.

## ET28–31 · verifica separata della coppia E14

**ET28.** [128 combinazioni comuni](out/perturbazioni.csv) variazioni congiunte dei sette parametri indicati nel protocollo. Soglia bassa variata anche nei giorni in allerta, finestra con minimo proporzionale a 50/63, coefficienti di Freno bloccati. Superano UNICA per CAGR 127/128, 95/128 e 128/128 rispettivamente. Le mediane dei vantaggi sono +4,30, +0,38 e +6,41 punti. Soltanto 47/128 raggiungono +0,50 punti di crescita nei tre mercati insieme.

**ET29.** [Scenari](out/esecuzione.csv) · [Stop](out/stop.csv). E14 supera UNICA su ciascuno degli otto scenari. Restano 13 stop E14 con attraversamento in apertura su 60, quattro dopo acquisti o incrementi nella stessa apertura. Su UNICA sono otto acquisti o incrementi a soglia violata su tutte le linee secondo il registro degli eseguiti. Le nuove posizioni senza stop nella prima seduta, gli stop con 50 pb di slittamento e il costo variabile sono stress, non esecuzioni osservate. Il costo variabile in frazione è 0,1 volte la volatilità giornaliera, limitato a 15–90 pb. Lo scenario a unità intere arrotonda per difetto sui prezzi economici rettificati e lascia la differenza liquida.

Riscontro parziale sulle barre di un minuto Massive alle 9.30 di New York. BNO 4 agosto 2026 e XSD 23 giugno 2026 confermano l'apertura di riferimento. Per PPLT del 29 dicembre 2025 il dato non rettificato è dieci volte quello della griglia, coerente con il [frazionamento 10 a 1](https://www.sec.gov/Archives/edgar/data/1459862/000199937126008750/ex99-1.htm). Questi tre casi riguardano il controllo UNICA. I dati accessibili non coprono UNG del 14 giugno 2022 né i bid e ask storici necessari. Longbridge non ha quota storica disponibile. Nessun riscontro completo su sedi europee e TR. [Trade Republic](https://support.traderepublic.com/it-it/3208-Come-faccio-a-negoziare-le-azioni-frazionate) indica che sulle frazioni sono ammessi gli ordini di mercato. Le sole barre non attestano la successione di due eseguiti. La negoziabilità resta aperta.

**ET30.** [Risultati](out/trasferimento.csv). Archivio prezzi precedente, stesso universo ricostruito, ranking sostitutivo a 126 sedute. Nessun piano F7 anteriore al 2020 nei pacchetti usati. A parità di pesi e stop adattivo il CAGR per K=1,2,5 vale 6,52%, 5,40%, 2,00% negli USA e 2,68%, 2,74%, 4,82% in Europa. La revisione europea di novembre 2017 non ha dieci candidati sufficienti e conserva il piano precedente. Solo quattro mesi TR dal settembre 2019. Il confronto a due con stop fisso 5,5% dà 5,45% negli USA e 3,02% in Europa. Nelle righe excluded si tolgono ex post i titoli delle rose mensili T00 dal 2022. Nessuna prova autonoma di E14 né conferma di un numero universale.

**ET31.** [Dati mensili](out/potenza_input.csv) · [Potenza](out/potenza.csv). In 58 mesi sono discordanti 31, 4 e 12 mesi per differenze nei bersagli o negli eseguiti identificati per giorno, titolo, tipo, verso e prezzo, senza contare la sola deriva del capitale. Si centra il vantaggio a +1 punto di CAGR sui mesi discordanti. Ricampionamento esterno con tre conti appaiati per mercato inclusi F7 e UNICA, interno sui tre confronti E14 contro UNICA. Limiti inferiori simultanei col massimo assoluto standardizzato e sensibilità unilaterale. Blocchi sincronizzati di 6 mesi, 2.000 campioni esterni per ognuna di 9 durate, 12.000 interni. Nessuna replica supera simultaneamente +0,50 punti sui tre limiti, anche a 120 mesi. A ogni durata 0/2.000 equivale a un limite superiore binomiale unilaterale al 95% circa 0,15% sull'errore di simulazione condizionato al disegno. La stima nulla non indica impossibilità o assenza di profitto. L'alternativa specificata e l'archivio limitato rendono inefficace la prova prevista. Lasciare V01 ferma.

## Riproduzione

Usare come cartella di lavoro una directory privata e porre qui la cartella et28. Estrarre accanto ad essa, mantenendo i percorsi interni, i tre ZIP del progetto identificati dai seguenti SHA-256. I prezzi originali rimangono privati.

| Archivio | SHA-256 |
|---|---|
| Perseo_ET12_ET14_Ricerca.zip | 342486d033db7b8f13ff9d778e309d7fe69d55b94378f210e258caf0907b9360 |
| Perseo_ET20_Ricerca.zip | ce6ea8e7b1e499c3fb60fbbb1357279d69f63ecbdc217dca982468ab808d6a58 |
| Perseo_Q_Ricerca_20261213.zip | 471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424 |

Python 3.12, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0, g++ con OpenMP. Eseguire `bash et28/replica.sh` e poi `python et28/report.py`. Il primo comando rigenera le tabelle, il secondo costruisce il rapporto HTML. Il test di potenza usa sequenze SplitMix64 separate per durata e replica. I 34 CSV originali sono identici fra due esecuzioni. Verifiche sui 192 file dei due manifesti ET, parità con 16.992 eseguiti in 36 percorsi inclusi i periodi iniziali e le ripetizioni, parità del motore a dieci linee quando ne usa due, ricalcolo NAV dalle quantità firmate, ritaglio temporale dei fit e controllo della capitalizzazione.

**Confini dei dati.** Ai due titolari F7, ordinati per peso, si aggiungono i primi nomi ORIG non duplicati per famiglia nei dieci, fino a dieci in tutto. I due titolari possono essere esterni alla rosa ORIG. Le revisioni intermedie TR usano gli ultimi sfidanti mensili e aggiornano i titolari. Il test cluster esclude anche sfidanti nello stesso gruppo quando noto. Resta invariato il filtro di riserva della coppia. Le nuove linee usano i medesimi coefficienti Freno mensili, verificati sui vecchi titoli. Le osservazioni mancanti nella covarianza sono sostituite da zero, i momenti descrittivi ignorano i mancanti, i prezzi mancanti bloccano le operazioni ove necessario. [Copertura](out/copertura.csv). Agosto–ottobre 2026 in Europa usano rose con ripiego d'archivio. Un ramo TR a dieci linee ha 57 giornate con valorizzazioni precedenti e 5 blocchi di ribilanciamento. Il confronto non certifica la composizione storica, il momento esatto in cui ogni dato era disponibile o la disponibilità degli strumenti presso il broker. I tre panieri possono condividere esposizioni. I risultati non sono rendimenti attesi.
