# Perseo ETF · TC10 · Anticipare i rialzi senza perdere i mesi migliori

**1 gennaio 2027 · Ricerca su dati già osservati.** La regola più interessante per TR individua alcuni mesi in cui conviene cambiare i due ETF. La capacità di prevedere i grandi rialzi resta incerta. In USA la previsione più precisa non rende conveniente il cambio. In EU funziona meglio la sostituzione del secondo ETF. Nessun aggiornamento operativo. Z resta il riferimento e I150 il confronto prioritario in TR.

## 1. Tre ipotesi e un controllo esplorativo

Conti netti simulati da 10.000 € dal 2 aprile 2024 al 2 novembre 2026, c1. Ogni mese va dalla prima apertura alla prima del successivo, con aprile 2024 parziale negli USA. Il gruppo forte è fissato sui rendimenti mensili di Z c1 in euro almeno pari al +10% per area e avvio. Tutti gli altri mesi, perdite incluse, sono ordinari. I composti dei gruppi si moltiplicano, non si sommano.

| Regola | TR | USA | EU |
|---|---:|---:|---:|
| Z originale | 35.029 € | 39.130 € | 14.780 € |
| I150 con quota indice maggiorata | 36.232 € | 36.995 € | 14.649 € |
| PC di TC09, entrambi i nomi | 21.283 € | 10.036 € | 14.062 € |
| A · secondo ETF | 30.796 € | 32.641 € | 15.117 € |
| B · conservare il detenuto | 34.422 € | 36.293 € | 14.960 € |
| C · previsione completa, poi Z o PC | 26.112 € | 26.258 € | 14.380 € |
| F · frequenza recente, poi Z o PC | 44.092 € | 23.544 € | 13.309 € |

- **A.** Ogni 21 sedute, mantenere il primo ETF di Z, scegliere per il secondo il più continuo fra i candidati di TC09 escludendo il primo. Se manca il segnale conservare Z. EU supera entrambi i riferimenti in 21 calendari su 21 in ciascuno dei quattro scenari. Nei tre mesi migliori +29,98% contro +27,95%. Nei cinque mesi oltre il 5% di Z, +46,08% contro +43,46%. In due di questi mesi A rende meno. Il vantaggio relativo totale scende a −2,41% togliendo i tre contributi relativi migliori. Nessun mese EU recente di Z al +10%. In TR gli ordinari migliorano da −13,96% a −13,27% e i picchi scendono da +307,10% a +255,08%. In USA peggiorano entrambi.
- **B.** Al cambio di nome trattenere l'uscente fino a cinque sedute se è in portafoglio, ha continuità positiva e supera l'entrante. Confronti ammessi rispettivamente 4 su 51, 23 su 33, 6 su 39. Rinvii 3, 9 e 4. La copertura richiede due segnali idonei X6B. D rinvia ogni cambio ammissibile. B batte D nei tre casi c1, ma in TR e USA è inferiore a Z. In USA B porta gli ordinari da +20,14% a +21,82% e i forti da +225,70% a +197,91%. Il tempo sotto il massimo raddoppia da 74 a 148 sedute.
- **C.** Lasciare Z nei mesi segnalati e usare PC negli altri. Migliora il risultato di PC in tutte e tre le aree, perdendo rispetto a Z. In TR gli ordinari arrivano a −9,67% e i forti a +189,09%. In USA −2,82% e +170,19%. CA e CB applicano il filtro ad A e B. CF usa solo la forza, CR il solo rischio. C20 e C60 spostano la soglia dal percentile 40 al 20 o 60. C5 e C10 anticipano il calcolo di 5 o 10 sedute. CFA e CFB usano la forza per proteggere Z rispetto ad A o B. In USA CFB porta il saldo a 39.572 € e gli ordinari a +21,55%, con forti a +225,55% contro +225,70%. Soltanto tre rinvii e vantaggio relativo −1,58% senza i tre contributi migliori.
- **F.** Approfondimento successivo alla lettura degli indicatori, distinto dalla prova principale C. La sigla F è locale a TC10. V usa volatilità a 5 sedute almeno pari a quella a 21. VF conserva Z se almeno uno fra V e F è positivo. FA, VA e VFA consentono di cambiare il solo secondo ETF. La variante FsuI150 mantiene la ripartizione I150. Non scegliere una regola per mercato come se fosse stata definita in anticipo.

## 2. Che cosa era visibile prima dei rialzi

Il modello completo guarda alla forza dei due strumenti nel piano Z, del conto e del mercato, alla diffusione dei rialzi, alla volatilità e all'esposizione. La variabile da stimare è un rialzo di almeno il 10% su 21 sedute. Modello logistico L2, C pari a 0,05, indicatrici di area, standardizzazione solo sui dati passati con valori limitati a ±4 deviazioni standard. Origini ogni cinque sedute dal 2020, rendimento fra apertura successiva e apertura 21 sedute dopo. L'etichetta deve essere conclusa da almeno cinque sedute alla data più precoce fra le tre aree. Stima a fine mese, applicazione dalla prima decisione disponibile, soglia fissata al 40° percentile dei punteggi di addestramento dell'area. Negli USA aprile 2024 è valutato dal 2, segnale fermo al 28 marzo. Le classificazioni ex post di H e dei mesi migliori servono solo per il rendiconto.

| Area e segnale | Centri | Falsi | Precisione | AUC | Brier | Brier frequenza storica |
|---|---:|---:|---:|---:|---:|---:|
| TR completo | 6/9 | 17 | 26,1% | 0,449 | 0,245 | 0,231 |
| TR sola forza | 7/9 | 11 | 38,9% | 0,515 | 0,249 | 0,231 |
| USA completo | 6/7 | 17 | 26,1% | 0,762 | 0,153 | 0,183 |
| USA sola forza | 7/7 | 13 | 35,0% | 0,839 | 0,169 | 0,183 |
| EU completo | 0 eventi | 21 | 0% | n.d. | 0,007 | 0,003 |

L'AUC valuta la capacità di ordinare i mesi, con 0,5 come riferimento casuale. Il Brier misura l'errore quadratico delle probabilità, più basso è meglio. In TR il modello completo segnala anche i ribassi almeno del 5% con AUC 0,685, in USA 0,806. La sola forza USA scende a 5/7 con cinque sedute di anticipo, AUC 0,655. Pur centrando 7/7 alla vigilia, CF chiude a 33.141 €, con +4,73% nei mesi ordinari e +216,44% nei picchi. Il patrimonio e gli ordini precedenti influenzano il mese successivo. Il modello EU dedicato al +5% registra 2 centri su 5 e 17 falsi. Il rapporto delle volatilità USA a 5 e 21 sedute ha AUC 0,899 sul recente e 0,400 nei 47 mesi precedenti con due soli eventi. Tra 21 fattori e due versi, nelle traslazioni circolari per area, il massimo raggiunge un valore almeno altrettanto estremo in 3 casi su 31. Controllo descrittivo, senza correzione per l'intera storia della ricerca.

## 3. TR · Separare il segnale dalla decisione

Ogni vigilia del mese si osservano i due nomi pianificati da Z. Per ciascuno si fa la media di +1, 0 e −1 secondo il segno del rendimento delle ultime 21 sedute, con almeno 16 rendimenti disponibili. Si pesano le due medie con i pesi relativi di Z, assegnando contributo nullo in assenza della misura. Se la somma è positiva, mantenere Z. Altrimenti usare PC con i pesi di Z. Il calendario di selezione PC continua a scorrere ogni 21 sedute, anche nei mesi in cui prevale Z. PC usa la continuità lunga sui 231 rendimenti fino a 21 sedute prima nel quinto ad alta probabilità di movimento estremo relativo. Segnali X6, X6B e TC09 con ADV21 almeno un milione e tre candidati nel quinto. In assenza di segnale PC lascia il piano originale. L'avviso F serve a decidere se cambiare. Non è una probabilità calibrata.

| TR, c1 | Mesi | F | Z |
|---|---:|---:|---:|
| Rialzi segnalati | 8 | +245,12% | +245,65% |
| Rialzo mancato, aprile 2026 | 1 | +31,06% | +17,78% |
| Falsi allarmi | 13 | −11,33% | −10,75% |
| Ordinari senza allarme | 9 | +9,93% | −3,59% |
| Tutti gli ordinari | 22 | −2,52% | −13,96% |
| Tutti i forti | 9 | +352,32% | +307,10% |

**Il vantaggio nei mesi forti deriva dal rialzo mancato.** F mantiene i nove mesi sopra il 10% ma ne supera solo cinque, con scarto peggiore −0,75 punti. Sui tre migliori +108,02% contro +87,84%. Calo massimo −19,97% contro −23,60%, stallo 169 contro 175 sedute. I 21 allarmi su 31 mesi danno una precisione del 38,1% contro una frequenza base del 29,0%. Nei precedenti 47 mesi utilizzabili, la stessa regola semplice riconosce 1 evento su 4, con 23 falsi. Quella verifica riguarda il segnale, PC non è stato esteso a ritroso.

| Scenario TR | Saldo F | Saldo Z | Ordinari F / Z | Forti F / Z | Fasi che preservano il composto forte |
|---|---:|---:|---:|---:|---:|
| c1 | 44.092 € | 35.029 € | −2,52% / −13,96% | +352,32% / +307,10% | 15/21 |
| c2 | 31.625 € | 26.654 € | −0,28% / −19,13% | +217,12% / +229,59% | 0/21 |
| s1 | 36.948 € | 28.876 € | −10,55% / −25,85% | +313,04% / +289,45% | 13/21 |
| s2 | 26.342 € | 22.310 € | −7,40% / −25,32% | +184,48% / +198,74% | 0/21 |

Su 84 combinazioni di scenario e fase, F batte Z e I150 nel saldo e migliora gli ordinari rispetto a Z in tutte. In c1, minimo 40.699 €, mediana 45.934 €, massimo 50.844 €. Nessuna fase conserva ciascuno dei nove rialzi. Le 30 traslazioni dell'avviso F danno saldi inferiori nel caso TR c1, con calendario fisso di PC. Su TR il segnale anticipato di una seduta è identico, a cinque sedute intercetta 7/9, chiude a 37.970 € con forti +304,99%. A dieci sedute 37.985 € con forti +304,48%. Aumentare l'anticipo e ritardare gli ordini sono verifiche distinte.

Se si conserva Z ad aprile 2026 il conto F termina a 39.955 €. Evitando anche il cambio di ottobre 2026 passa a 37.724 €. Senza il terzo intervento più utile, novembre 2025, rimangono 36.346 €, appena 114 € più di I150. Omissioni a posteriori con percorso interamente ricalcolato. I risultati non si sommano. Nel confronto F con Z c1 il vantaggio medio giornaliero è 3,50 punti base logaritmici. Intervalli simultanei al 95% da −1,79 a +8,80 e da −0,82 a +7,83 con blocchi di 42 e 126 sedute. Bootstrap circolare di 4.999 repliche, stesso campione per le alternative, simultaneità per area e famiglia. Le fasi non costituiscono campioni indipendenti.

Con avvio dal 2020, in TR c1 F arriva a 130.382 €, Z 96.850 €, I150 109.090 €. F segue Z sino all'attivazione in aprile 2024. Sui 69 mesi fuori dai 13 di H, F +29,51%, Z +7,23% e I150 +22,80%. Sui 13 di H +906,77%, +803,19%, +788,37%. I risultati antecedenti all'attivazione non dimostrano l'efficacia di F. I 22 ordinari recenti sono diversi dai 22 storici del 2022–23.

## 4. Riproduzione e limiti

Conti continui con quote intere, motore E/J di X3 e stop sugli strumenti effettivi. In c1 e c2, esecuzione dopo una o due sedute, 15 punti base per lato più 1 in valuta locale per eseguito, altri 10 sugli stop, limite del 10% sul minimo tra mediana passata e volume giornaliero. In s1 e s2, 30 punti base per lato, 50 sugli stop e limite dell'1%. USA in euro con cambio storico TC09, senza imposte, spese di cambio e liquidazione finale. Cataloghi e rettifiche storiche, volumi giornalieri e prezzi ricostruiti non attestano la reale capienza in asta.

Nel pacchetto privato sono inclusi gli input derivati di TC09. Estrarre in una cartella vuota e richiamare gli archivi già elencati in tc09/ingressi.sha256. I dieci file sono verificati, sei sono estratti dalla replica TC10. Python 3.12 con numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0, pyarrow 25.0.1 e unzip. La verifica TradingCalc usa le risposte conservate, con rinnovo facoltativo via verifica.mjs in Work. Per il rapporto usare rapporto.py e test.cjs con Node. Il test Node verifica dati e logica in 336 configurazioni e incorpora la vista iniziale.

```bash
bash tc10/replica.sh /percorso/archivi
```

- **Conti e mesi.** 552 percorsi principali, 31.188 righe mensili. Valori composti, cali e quote di crescita nelle tabelle economiche sono percentuali. Gli scarti vsZ e vsI sono euro. Gli NPZ privati contengono valori in valuta nativa, cambi, eseguiti e registri. Le tabelle fasi e placebo ruotano rispettivamente la selezione degli ETF e gli avvisi.
- **Previsioni.** Probabilità, frequenze, AUC e rendimenti in diagnosi, previsioni e segnali semplici sono frazioni. Calendario riporta i rendimenti in percentuale e i due indicatori grezzi. La colonna rialzi contiene la media ponderata dei segni, non una percentuale di successo. I rapporti nel calendario sono ricostruiti prima della prima apertura del mese. Il controllo USA ha corretto il primo mese parziale senza cambiare stime, classificazioni o Brier.
- **Verifiche.** 72 confronti di percorsi e ordini con Z, I150 e PC di TC09. Confermati 96 indicatori su 24 percorsi con TradingCalc, scarto massimo inferiore a 3×10⁻¹⁵. Tutti i 18 CSV sono stati rigenerati dagli input nella seconda cartella. Corretto il prerequisito della cartella tc/results nella procedura di avvio. La replica è tecnica sullo stesso campione.
- **Prossima prova.** Registrare prima delle aperture il segnale F e la scelta alternativa su TR, A su EU e la sola forza su USA. Misurare separatamente il rendimento netto del cambio rispetto a lasciare Z e la quota di picchi preservata, con controllo I150 e ritardo di due sedute. Non cambiare soglie dopo l'osservazione. Mantenere Z e I150 fino a nuove date indipendenti.

Fonti locali di ricerca in questa cartella. [Piano](PIANO.md) · [Estensione](ESTENSIONE.md) · [Conti](out/conti.csv) · [Previsioni](out/previsioni.csv) · [Calendario](out/calendario.csv) · [Robustezza](out/robustezza_F.csv) · [Verifiche](out/verifiche.csv) · [Replica](replica.txt).
