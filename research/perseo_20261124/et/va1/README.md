# Perseo ETF · VA1 · Il vantaggio è riconoscibile alla vigilia?

1 gennaio 2027 · Chat ETF, «Verifica se Perseo riesce a riconoscere causalmente quando ha un vantaggio predittivo, quanto è grande e come sfruttarlo al netto dei costi». [Parere UNI-01](https://github.com/AM1975MA/Test/blob/34c32448b9547848501276e0b17f04096d86d8af/docs/perseo/decisioni/ETF-UNI-01.md), [piano prima dei risultati](https://github.com/AM1975MA/Test/blob/8ab8bfd52a0b78234a2f12d80c7a2be27fe7e825/research/perseo_20261124/et/va1/PIANO.md) e [appendice esplorativa](https://github.com/AM1975MA/Test/blob/aed94c57f420f3de6c82437afff3a642a68c7406/research/perseo_20261124/et/va1/ESTENSIONE.md). Lo storico era già stato utilizzato nelle ricerche precedenti. Nessuna negoziazione reale.

**Esito.** Terrei Z come riferimento. Il margine medio storico di Z è favorevole in ciascun catalogo. Stimare quando rinunciarvi è molto più difficile. L’ipotesi più interessante riguarda l’intensità, ma in USA ed EU si inverte nel secondo periodo. Un ridimensionamento proporzionale alla stima sacrifica molto più rendimento di quanto riesca a risparmiare in costi. Nessuna nuova regola permanente.

## Cosa viene misurato

Su 93 universi, dalla stessa situazione di Z a inizio mese, sostituire solo la componente attiva con l’ETF indice del motore (B), mantenendo difese e quota passiva. Alternativa K, modificare soltanto la numerosità con la procedura A di OP3, lasciando gli aggiornamenti di Z durante il mese. Le posizioni successive al cambio possono persistere. Includere il ritorno fino alla terza apertura del mese successivo. Il vantaggio è 10.000 × log(patrimonio Z / patrimonio alternativo) in punti base logaritmici, mediato tra prima e seconda apertura. Un valore positivo favorisce Z. Include differenze di rischio e di esecuzione. Il confronto non è un alfa corretto per il rischio né un rendimento mensile da concatenare. Il lordo risimula le quantità senza commissioni e scarti a partire dallo stesso stato.

[A · Motore](core.py) e [riconciliazione](out/base.csv). I patrimoni giornalieri e gli ordini corrispondono agli originali in 372 casi Z e 372 ZK condizionato allo stallo. Su 14.446 mesi/scenario la ripartenza di Z da stato conservato è identica. Altri 60 cambi sono stati replicati dall’origine. I 5.301 confronti mensili chiusi dal 2022 sono 57 per universo, non 5.301 periodi indipendenti. Ottobre 2026 resta nel conto continuo senza etichetta su un rientro incompleto.

[B · Stima](stima.py). Stessa procedura per area e paniere. Si osservano alla vigilia rendimento e volatilità recenti di Z, distanza dal massimo, indice, continuità dei titoli in piano e dispersione e correlazione del bacino. Per K si aggiungono numero e costo atteso, per R la dispersione dei punteggi. Minimo 12 mesi maturati, media oppure regressione ridge, intensità selezionata con errori delle sole previsioni pregresse già chiuse. Sono esclusi il mese corrente e il precedente. A tre tagli storici le stime restano identiche troncando la serie e alterando le etichette ancora aperte. Le verifiche riguardano il nuovo livello sugli archivi congelati. Non certificano disponibilità storica degli ETF né una causa economica.

## Quanto vale il margine?

[Stime ed errori](out/verifica.csv) · [Condizioni](out/condizioni.csv) · [Trasferimento](out/trasporto.csv). Medie in punti base logaritmici. La variazione di precisione è 1 meno il rapporto tra errore quadratico medio del modello e della media storica disponibile. La probabilità è valutata con lo stesso confronto sull’errore di Brier rispetto alla frequenza passata.

| Area | Stima Z−B | Esito Z−B | Lordo | Errore tipico | Precisione del margine | Precisione del segno | Vittorie Z |
|---|---:|---:|---:|---:|---:|---:|---:|
| TR | +169 | +293 | +286 | 697 | +4,39% | −1,86% | 32/57 |
| USA | +233 | +331 | +320 | 738 | +3,50% | −5,51% | 40/57 |
| EU | +72 | +111 | +102 | 365 | −7,67% | −2,36% | 35/57 |

Rispetto a B, i costi favoriscono in media Z di 6,4, 10,9 e 9,8 pb. Entrambi pagano le spese. Gli intervalli simultanei a sei mesi del vantaggio medio approssimano [−11, +597], [+10, +653] e [−33, +256] pb. Negli USA anche il limite inferiore scende sotto zero con blocchi di dodici mesi. In tutti i cataloghi le bande della riduzione dell’errore includono zero. Si batte la media in 21/90 metà, 23/90 usando solo la storia delle altre due aree contro la media delle sorgenti. Il trasferimento usa le due metà opposte della medesima divisione W17. Le famiglie dei candidati sono disgiunte fra i due lati, ma indice, esposizioni e calendario possono sovrapporsi.

Il modello segnala uno svantaggio di Z in 3, 7 e 4 mesi. In questi mesi Z realizza in media −210, −44 e **+232** pb, contro −47, −352 e −158 stimati. L’indice prevale su entrambe le aperture in 1, 2 e 0 casi. La previsione di Z contro K sui mesi a numerosità modificabile ha precisione relativa −1,70%, 0% e −4,24%. Nel caso USA il criterio resta la media. Con K pari a due il risultato è zero per costruzione.

[Graduatoria R di OP2](out/graduatoria.csv). Sui 58 mesi la correlazione media di rango è 0,057, 0,084 e 0,076. Diventa 0,057, 0,088 e 0,070 considerando solo gli acquisti con uscita coperta. Questa esclusione è a posteriori, mai operativa. La graduatoria completa tratta i mancati ingressi come cassa e valorizza a prezzo teorico anche uscite troppo grandi. Nelle righe ETF-mese anche ripetute fra metà, 44.896 uscite teoriche su 528.208 prove in TR, 5.184 su 77.184 in EU e nessuna su 67.536 negli USA eccedono i limiti o mancano della conferma. Il margine aritmetico dei primi K sul bacino è +31, +19 e +22 pb, con bande che includono zero. Sui 45 mesi di previsione della qualità di R l’errore sulla correlazione peggiora del 6,43%, 1,08% e 2,57%. Questa diagnostica è distinta dalla selezione Z.

## Il capitale a fine prova

[C · Conti](conti.py) · [Saldi](out/saldi.csv) · [Fasi](out/fasi.csv). Se la stima netta Z−B è negativa si assegna a B la componente attiva per quel mese. Negli altri casi si conserva Z. Per ogni regola si trasmettono posizione, capitale e ordini residui lungo l’intera simulazione. 10.000 euro equivalenti nel gennaio 2020, interventi da gennaio 2022 fino alla valorizzazione del 2 novembre 2026. La tabella mostra differenze percentuali relative sul patrimonio finale, non punti di rendimento. c1 e c2 sono prima e seconda apertura, s1 e s2 gli stessi ritardi sotto stress.

| Area | c1 | c2 | s1 | s2 | Differenza € c1 / c2 | Senza i 3 mesi migliori c1 / c2 |
|---|---:|---:|---:|---:|---:|---:|
| TR | +3,64% | +8,83% | +5,58% | +7,42% | +3.523 / +6.792 | −1,71% / −0,07% |
| USA | −6,39% | +6,98% | −4,61% | +8,41% | −6.550 / +5.770 | −15,51% / −8,57% |
| EU | −3,71% | −9,09% | −3,76% | −5,70% | −943 / −2.579 | −7,79% / −11,45% |

Dal 2022 in c1 i costi espliciti del cambio rispetto a Z variano di +153, −570 e −217 euro. Gli ordini scendono di 30, 41 e 75. Il riferimento a sola media non cambia mai nei tre cataloghi. La protezione con probabilità sotto il 50% perde negli USA e in EU a entrambi i ritardi standard. La sola numerosità perde su TR ed EU e non interviene negli USA. Anche la decisione a tre alternative non è uniforme. Gli otto confronti oltre Z, i quattro scenari e i 93 universi generano 3.348 combinazioni. Ulteriori 372 riguardano l’estensione. Le regole identiche condividono la stessa simulazione.

### Mesi ordinari e rialzi eccezionali

Nel 2022–24 la differenza di rendimento composto sui mesi ordinari rispetto a Z è +1,57, −9,30 e −4,03 punti in c1 e −0,84, +10,13 e −9,35 punti in c2. Nei soli 22 ordinari TR del 2022–23 si passa da −5,25 a −4,13% in c1 e da +0,04 a −0,84% in c2. Nei 17, 13 e 12 stalli riconoscibili alla vigilia del 2022–24 la differenza c1 è −0,08, −12,37 e −4,45 punti. Lo stallo sussiste quando l’attesa dal massimo di Z c1 supera la media passata delle attese positive.

Picchi dal 2022 definiti dal rendimento di Z c1 ≥10%, a posteriori. In c1 calano 1/11 su TR, 4/8 negli USA e 2/2 in EU. In c2 calano 2/11, 3/8 e 1/2 nelle stesse date. Il cambio non cade direttamente in alcun picco, ma i saldi ereditati, le quote intere e le spese possono alterare i rendimenti successivi. La verifica conta anche scarti minimi. Il capitale finale e il prodotto sui soli mesi selezionati rispondono a domande diverse.

## Robustezza e controlli

[D · Metodo](robusta.py) · [Panieri](out/panieri.csv) · [Calendari](out/calendari.csv) · [Bande](out/bande.csv). 28/90 metà migliorano a entrambe le aperture standard (3 TR, 8 USA, 17 EU), 14/90 preservano anche ogni picco, 5/90 restano migliori togliendo i tre contributi relativi maggiori di ciascuna serie. Soltanto due coppie su 45 migliorano da entrambi i lati ai due ritardi. Le divisioni condividono mesi e prodotti. In TR 12 e 2 dei 57 spostamenti non nulli del calendario fanno almeno altrettanto bene, negli USA 20 e 5, in EU 37 e 43. Gli spostamenti sono controlli retrospettivi, non regole utilizzabili.

Bande al 95% da 4.999 ricampionamenti circolari sincronizzati a blocchi di sei mesi con sensibilità tre e dodici. Quantile del massimo assoluto standardizzato per famiglia. Quella dei conti include 96 confronti contro Z, quella degli errori 12, quella delle graduatorie 9 e quella dei vantaggi 12. Il cambio principale include zero in tutte le aree e i quattro scenari a sei mesi. Le bande condizionano alle serie già prodotte, senza ripetere l’intera ricerca storica.

[T · TradingCalc](rischio.py) · [Riscontro](out/riscontro.csv). Nove serie anonime c1 con 252 periodi annui, soglia e riferimento di Sharpe nulli. Rendimento composto, volatilità, ribasso massimo e Sharpe semplice concordano entro 2,45 × 10⁻¹⁵. In c1 il ribasso massimo in valore assoluto scende dal 23,80 al 22,50%, dal 21,43 al 19,94% e dal 19,82 al 18,68%. Lo Sharpe migliora solo su TR. Il riscontro è aritmetico.

## Estensione decisa dopo i primi risultati

[E · Intensità](intensita.py) · [Periodi](out/intensita.csv) · [Metà](out/intensita_meta.csv) · [Bande](out/intensita_bande.csv). L’ipotesi esplorativa distingue previsioni almeno pari alla media storica e inferiori. Margini realizzati nei due gruppi in pb, TR +505 e +102, USA +409 e +251, EU +124 e +93. Il divario si ripete a entrambi i ritardi in 59/88 metà confrontabili, due metà senza entrambi i gruppi. Le bande simultanee a blocchi di sei mesi sui divari medi includono zero. Nel 2025–26 il segno si inverte negli USA (cinque mesi bassi) e in EU (due mesi bassi).

[Dosaggio](out/graduale.csv) · [Metà](out/graduale_meta.csv). Ridurre la quota Z in proporzione al margine previsto sotto la media, senza leva, perde rispettivamente 8,86%, 29,85% e 15,46% di capitale rispetto a Z in c1 pur risparmiando 323, 1.418 e 403 euro di costi espliciti. In c2 perde 13,43%, 18,78% e 12,53%. Solo 27/90 metà migliori a entrambi i ritardi, 4 senza i tre contributi migliori. Nei mesi di vantaggio debole il margine di Z resta in media positivo. La riduzione ha spesso rinunciato a un vantaggio che ancora c’era.

**Decisione di ricerca.** Mantenere Z come riferimento. Registrare in parallelo su date nuove, senza cambiare esposizione, stima, probabilità, scarto dalla media, due costi di esecuzione e risultati appena maturi. Confrontare prima l’errore e il segno sui singoli periodi, poi il capitale e i picchi. Evitare nuova selezione delle soglie sugli stessi mesi.

## Riproduzione

- Nella replica privata eseguire dalla radice `sha256sum --quiet -c CONTENUTI.sha256`, quindi `python3 va/report.py` e `node va/test.js`. Il rapporto legge solo gli esiti allegati. Il test Node controlla i dati e i comandi su 24 configurazioni con due larghezze e 1.392 selezioni mensili. Non è un’ispezione grafica in un browser reale.
- Per ripetere le simulazioni usare una copia pulita, i [dieci archivi](fonti.sha256) originali nella stessa cartella esterna e `bash va/run.sh /percorso/archivi`. Linux, unzip, g++, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, PyArrow 25.0.1. OP3_WORKERS regola il parallelismo. L’esecuzione di riferimento ha usato sei o sette processi secondo il modulo. Versioni diverse possono cambiare le impronte.
- Seconda esecuzione dai dieci archivi in directory separata coincidente su [236 impronte](risultati.sha256), 16 tabelle e 220 file privati. Il controllo riutilizza le risposte di TradingCalc archiviate e rigenera richieste e scarti. Nella replica, pv/stime.parquet contiene dati di vigilia, margini, previsioni, media, regolarizzazione fissa e date di maturazione. pv/conti.parquet, pv/mensili.parquet e pv/graduale.parquet contengono i risultati per universo. pv/paths e pv/mix contengono curve e ordini simulati. Il campo alias associa regole coincidenti. pv/ingressi contiene i percorsi isolati degli interi. pv/riscontro conserva le verifiche esterne prive di strumenti.
- Archivi W17 ricostruiti, disponibilità storica e volumi esatti di apertura non certificati. Quote intere e stati E/J OP3. Capienza 10%, costo fisso di un’unità monetaria locale più 15 pb per lato, 10 pb di scarto stop. Stress 1%, 30 pb più quota fissa e 50 pb di scarto. Conversione USA TC09, senza imposte, costo di cambio specifico o interessi sulla cassa. Nessuna certificazione di realizzabilità futura.
