# ETF-RD-G6 · Quando conviene lasciare il primo 25% sugli ETF attivi

Perseo ETF · 31 dicembre 2026 · Chat «Dai enfasi a questo risultato in smart wiki». Seguito di [G5](../g5/README.md) in cinque verifiche su date già esaminate.

**Decisione di ricerca.** Mantenere F13 Z come riferimento. Tenere in evidenza I150 per la regolarità mostrata nelle metà TR e B come confronto sul catalogo intero. B è una modifica del peso dell’indice in un solo caso. Recupera i 13 mesi eccezionali su TR c1, ma il recupero è molto concentrato. Nessuna variante risolve la stagnazione secondo i criteri fissati. Nessun aggiornamento al portafoglio o alle regole operative.

## 1. Risultato economico

F13 Z propone pesi dell’indice di 0, 25, 50 o 75 punti. I150 li porta a 0, 37,5, 75 o 100, limitati alla massa disponibile. **B usa 0, 0, 75 e 100**. Quando Z indica il 25%, B affida la quota al piano attivo. Gli ETF e i loro pesi interni rimangono quelli di F13. La quota effettiva dipende da frazioni investibili, cassa, disponibilità e stop. L’indice ha rischio di mercato.

TR intero, 10.000 € iniziali, dal 2 gennaio 2020 al 2 novembre 2026. Casi base a una e due sedute. Rendimenti composti netti dei costi simulati e prima delle imposte.

| Ritardo e piano | Saldo € | CAGR | Calo massimo | 2022–24 | 22 ordinari | 13 forti | Altri 69 | Stallo | Ordini |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| c1 Z | 96.850 | 39,41% | −23,80% | +145,90% | −5,25% | +803,19% | +7,23% | 319 | 1.082 |
| c1 I150 | 109.090 | 41,86% | −23,23% | +142,21% | −4,65% | +788,37% | +22,80% | 290 | 890 |
| c1 B | 114.529 | 42,87% | −23,19% | +151,51% | −4,54% | +818,22% | +24,73% | 298 | 852 |
| c2 Z | 76.884 | 34,78% | −26,57% | +140,30% | +0,04% | +595,15% | +10,60% | 355 | 1.055 |
| c2 I150 | 85.181 | 36,82% | −26,60% | +137,33% | +0,48% | +560,29% | +29,01% | 355 | 861 |
| c2 B | 92.211 | 38,41% | −26,70% | +152,51% | +1,09% | +591,53% | +33,34% | 355 | 823 |

Nei 48 mesi prima del 2024 in c1 si passa da +131,97% con Z a +152,93% con I150 e +154,06% con B. Il triennio contiene mesi eccezionali. I 22 ordinari sono gennaio 2022 – novembre 2023 escluso luglio 2022. I 13 forti sono i mesi del controllo storico H c1 TR con almeno +10%. I 22 sono inclusi nei 69. Sono diagnosi a posteriori, mai ingressi della nuova previsione. Lo stallo conta le sedute del triennio dalla 63ª sotto il massimo storico.

| Saldo finale di B rispetto a Z | c1 | c2 | s1 | s2 |
|---|---:|---:|---:|---:|
| TR | +18,25% | +19,93% | +4,28% | +6,50% |
| USA | +1,90% | +5,69% | +2,06% | +5,67% |
| EU | +11,28% | +9,68% | +7,97% | +8,27% |

B supera Z nei 12 casi e I150 in 11. Le date sono condivise. In TR contro I150 gli scarti sono +4,99%, +8,25%, −0,74% e +0,35%. Il segno in stress è instabile. Nei 13 forti B conserva il 101,66% e il 99,48% del fattore composto di Z in c1 e c2, circa il 93% e il 92% negli stress. Le spese assolute TR c1 sono 8.339, 8.496 e 8.626 € lungo i tre conti Z, I150 e B. Meno ordini possono costare di più su un capitale maggiore.

[Conti](contiB.csv) · [Anni](anniB.csv) · [Panieri](panieriB.csv) · [Bande](bandeB.csv)

## 2. G6 · Cosa ha imparato il modello

[Piano](PIANO.md) depositato prima della stima. Ogni cinque sedute o al cambiamento della ripartizione sono state provate due azioni dallo stesso stato di I150. Trasferire fino a 25 punti verso l’indice (U) o rientrare sugli attivi (R). La modifica dura fino al riesame, al massimo cinque sedute. Si valuta la differenza di patrimonio a dieci sedute, costi e ripristino inclusi. La continuazione invariata coincide con I150 a ogni ripresa. Per l’apprendimento si usa la media dei due ritardi base. Le simulazioni continue conservano la storia dei propri ordini.

D stima i due valori con Ridge separate. Ogni previsione attende che siano noti entrambi i risultati più cinque sedute. Validazione interna progressiva, stima crescente distinta per paniere, almeno 16 esempi e 8 errori interni maturi, penalità 0,1 / 1 / 10. Si interviene solo se il vantaggio stimato supera 10 punti base. M usa la media, V il rischio e J un modello unico col segno invertito. U e R isolano le azioni di D. D0 porta la soglia a zero. Il taglio dello storico a cinque date per area conferma la stabilità delle decisioni già emesse.

- TR ha 347 occasioni, 221 valutazioni confrontabili per uscita e 103 per rientro. Rispetto alla media D riduce l’errore quadratico dello 0,35% sul primo compito e lo aumenta del 2,83% sul secondo. Nelle metà, sommando gli errori, D peggiora in tutte le sei coppie area e verso. Non trasforma la misura di rischio in previsione affidabile della direzione.
- D cambia I150 soltanto due volte in TR, mai nei cataloghi USA ed EU interi. In c1 arriva a 109.373 € e −4,78% nei 22, in c2 a 85.661 € e +0,22%. Nei due stress perde rispetto a I150. Nei 22 non esistono tre interventi favorevoli da rimuovere. Si riportano solo esclusioni effettivamente possibili.
- Per D in c1 le due differenze locali sommano −11,04 pb log e il conto continuo segna +25,90 pb rispetto a I150. Gli esiti locali non includono tutti gli effetti successivi sul patrimonio. I test con quote fisse B e O1 sono sviluppi esplorativi separati, non risultati attribuibili all’addestramento.

[Esiti locali](locale.csv) · [Numerosità](numeri.csv) · [Errori](errori.csv) · [Errori nelle metà](errori_meta.csv) · [Scelte](scelte.csv) · [Conti D](contiD.csv) · [Esclusioni](esclusioniD.csv)

## 3. G6B e C · Perché il saldo sale e dove il risultato cede

Il rientro locale quando Z indica il 25% vale in media +36,09 pb su TR (9 casi), +12,18 su USA (31) e +11,25 su EU (32). Nelle metà dei rispettivi mercati solo 1, 3 e 0 panieri su 30 presentano media positiva. Dopo questa lettura è stato depositato il [piano B](LIVELLO.md). A elimina il primo gradino da Z. L6 lo lascia al 25% aumentando gli altri due. P e T lo eliminano da I150 solo arrivando dal basso e dall’alto. B combina P e T.

In c1 B batte I150 in 7/30 metà TR, 19/30 USA e 20/30 EU. Contro Z sono 25, 11 e 23. In TR c2 B prevale su I150 in 9/30. Nelle 30 metà TR c1 batte I150 nei forti in 24, negli altri 69 solo in 4. In TR il catalogo intero presenta sette episodi al 25%, per 39 sedute. Le metà presentano in media 179 sedute, solo 12 sovrapposte alle 39. Solo una metà ripete esattamente il quarto episodio. Le finestre di intervento dipendono dall’universo.

**Concentrazione.** Il quarto episodio TR, iniziato a settembre 2024, da solo spiega circa il 62% del vantaggio logaritmico rispetto a I150 in entrambi i casi base. Il contributo è misurato ricalcolando il conto senza quella sola modifica. In c1 sono +174 pb durante le 15 sedute, +112 nelle dieci successive e +15 più avanti. In c2 sono +143, +423 e −70. Le posizioni continuano a divergere a parità di obiettivo. Le esclusioni singole possono interagire. Eliminando insieme i tre episodi migliori per il saldo restano +0,91% e +0,27% sul saldo di I150. Eliminando quelli favorevoli ai 22, il differenziale dei 22 si inverte a −0,11 e −0,01 punti. Nei due casi base solo due episodi hanno effetto positivo sui 22.

**Capienza.** [G6C](CODA.md) incrocia tre attriti. In TR, dal caso base allo stress, il differenziale B meno I150 cala di 561 e 758 pb log. L’attribuzione simmetrica al limite di volume è −521 e −820 pb. Tariffa e scarto sugli stop sommano rispettivamente −40 e +63 pb. I tre contributi includono le conseguenze sul percorso. Sono sensibilità del simulatore, non misure di liquidità effettiva in apertura.

**Nei 22 mesi ordinari TR c1**, B registra +4,88 punti log dagli strumenti, −2,58 per gli scarti di esecuzione e −6,94 per le commissioni. Il totale di −4,64 punti log equivale a −4,54% composto. Anche ricalcolando tutto senza commissioni, ma con gli altri vincoli, il risultato è solo +2,14%, contro +2,24% di I150 e +2,84% di Z. Eliminare le sole commissioni non raggiungerebbe l’obiettivo. I due calcoli rispondono a domande diverse perché i saldi e gli ordini successivi cambiano.

[Gradini](gradini.csv) · [Metà](gradini_meta.csv) · [Episodio 4](quarto.csv) · [Esclusioni](esclusioniB.csv) · [Incrocio](incrocio.csv) · [Attriti](attriti.csv) · [Attribuzione](attribuzioneB.csv) · [Senza commissioni](senza_costiB.csv)

## 4. G6D e G6E · Due verifiche della spiegazione

[Origine](ORIGINE.md). In TR intero 22 delle 39 sedute al primo livello sono ereditate dal piano X, 17 derivano dall’incremento di F13. Nelle metà le sedute aggiunte da F13 sono 4.064 su 5.364. La rimozione dell’incremento confermato anche da Y è il contributo medio più sfavorevole nelle metà TR c1, −583 pb log. O1 elimina solo il 25% ereditato. In TR c1 raggiunge 112.697 €, +818,34% nei forti, +22,72% negli altri 69 e −4,77% nei 22. Batte Z in 30/30 metà TR c1 e I150 in 12/30. In EU resta sotto Z in tutti gli scenari. Conservare la provenienza del segnale come variabile diagnostica. Non scegliere retrospettivamente regole diverse per paese.

[Ripartenze](RIPARTENZE.md). Conti vuoti da 10.000 con primo piano nel 2021, 2022, 2023, 2024, 2025 o 2026, mantenendo lo storico dei piani. B batte Z a saldo su TR 6 volte su 6 in c1 e c2, supera I150 5 volte e pareggia una. Con partenza 2022 c1, B registra +144,44% nel triennio ma −4,79% nei 22, contro −4,68% di I150 e −6,46% di Z. Lo stallo di B passa a 329 sedute, 11 più di Z. B ripartito senza posizioni con i propri 16.483 € già accumulati nel 2022 registra −5,18% nei 22. A parità di data iniziale il capitale conta, come lo stato degli ordini. I confronti sono sovrapposti.

[Conti per origine](contiO.csv) · [Contributi nelle metà](origini_meta.csv) · [Ripartenze](ripartenze.csv) · [Diffusione](partenze.csv)

## 5. Condizioni di riesame e replica

In TR c1 e c2 B migliora i 22 ordinari di 0,71 e 1,04 punti su Z, sotto i 10 richiesti. Risparmia 21 e zero sedute di stallo invece delle 40 richieste. Togliendo i tre mesi più favorevoli nei 22 perde 2,69 e 2,92 punti su Z. Le bande simultanee al 95% della media mensile B meno Z sono da −1,04 a +41,93 e da −3,76 a +48,09 pb log. Ricampionamento circolare appaiato di 4.999 serie, blocchi di sei mesi con sensibilità tre e dodici. Correzione interna per area e famiglia, senza coprire tutte le esplorazioni del progetto. Né le metà complementari né gli stessi mesi riutilizzati costituiscono conferma indipendente.

**Prossima verifica.** Registrare prima degli ordini simulati, per ogni nuovo episodio, la provenienza X/Y/Z, il patrimonio investibile e la capacità stimata allora per uscire e rientrare. Confrontare Z, I150, B e O1 congelati, seguendo il vantaggio dell’intero episodio e le dieci sedute successive. Richiedere i piani e i dati di esecuzione coevi. L’evidenza cambierebbe con un miglioramento sui mesi deboli replicabile su date nuove anche sotto vincoli di capienza, rispettando le soglie G3. Il presente studio termina il 2 novembre 2026.

- USA in USD, EU e TR in EUR. c1/c2 con fisso 1 più 15 pb per lato, limite giornaliero 10%, scarto sugli stop 10 pb. s1/s2 con 1 più 30 pb, 1%, 50 pb. Quote intere, dividendi secondo la base, cassa non remunerata. Il volume consuntivo serve a limitare le esecuzioni. Non prova la disponibilità in apertura. Cataloghi e copertura storica ereditati. Nessuna operazione reale.
- [Collaudo](collaudo.csv) sui percorsi principali incluse ripetizioni dei riferimenti e ripartenze. 11.172 conti, 18.311.608 valorizzazioni, 10.162.195 scritture. Doppio motore su 732 percorsi dei cataloghi interi, scritture identiche, tolleranza assoluta sui saldi 0,00000002. Ricostruzione contabile dagli ordini e rilettura separata delle misure dai file. Verifiche interne, senza revisore esterno. Le prove aggiuntive per esclusioni, costi nulli, fattoriale e rami locali sono fuori da questo conteggio.
- Replica da una directory contenente solo g6, su Linux, Python 3.12, NumPy, pandas, SciPy, matplotlib, g++ C++17, GNU tar, unzip, zstd. Tenere separati gli undici [archivi di origine](ingressi.sha256). Eseguire `bash g6/run.sh /percorso/archivi`. [Impronte delle 42 tabelle](tabelle.sha256). I file privati comprendono i conti, le stime e le esclusioni in Perseo_G6_archivio.zip. Dopo l’estrazione usare `tar --zstd -xf g6priv/percorsi.tar.zst` e `sha256sum --quiet -c g6priv/percorsi.sha256`. SHA-256 del tar compresso `26c68aa75f213f09594e1b3da236d03c078fa8674132cc2325cbcc27bcb7c1e8`. Gli undici ingressi originali restano separati. Prezzi, posizioni, singoli ordini e piani privati restano fuori da GitHub.
- In una nuova directory sono stati verificati gli undici ingressi e ricostruiti i sei file principali TR FULL (rami, stime, conti D, B, origine e ripartenze). Tutti i 788 array coincidono elemento per elemento. Questa replica aggiuntiva riguarda il catalogo TR intero.
