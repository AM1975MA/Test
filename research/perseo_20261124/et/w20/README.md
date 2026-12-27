# W20 · Come combinare le proposte dei 13 modelli

27 dicembre 2026 · Chat ETF «Ok procedi con W20». Studio storico esplorativo su dati già studiati in W19. [Piano iniziale](https://github.com/AM1975MA/Test/blob/2fb98eec612d1b27c88ac2d837862a5389ac0e6b/research/perseo_20261124/et/w20/PIANO.md) · [W20B](https://github.com/AM1975MA/Test/blob/a5fb9faf953d4e5b42129fa47c5d1c33a4b3916f/research/perseo_20261124/et/w20/SUPPLEMENTO.md) · [W20C](https://github.com/AM1975MA/Test/blob/012f4e6ee401b3055a2b791c8c2a00ad2caa23f6/research/perseo_20261124/et/w20/RISCHIO.md) · [Rettifica](https://github.com/AM1975MA/Test/blob/f3357c442597dff40bf84d198f77a47f2d59d261/research/perseo_20261124/et/w20/RETTIFICA.md) · [Parità](https://github.com/AM1975MA/Test/blob/a3c8c906000a60ace1f063cd110f3f068144611d/research/perseo_20261124/et/w20/PARITA.md) · [Stress delle 16 celle](https://github.com/AM1975MA/Test/blob/ac300ddfca98feb0c2d00610608b608e1f5c8c7a/research/perseo_20261124/et/w20/ROBUSTEZZA.md). Ogni supplemento parte dai risultati già visti e fissa il controllo prima di eseguirlo. I risultati qui pubblicati sostituiscono le versioni provvisorie.

**Decisione.** Tenere Ridge 0,1 + UNICA come riferimento. Evitare la scelta mensile di un vincitore. Congelare per una verifica su date nuove il voto per coppia diversa e la variante a rischio controllato per TR. Usare anche il controllo più semplice, stessi ETF e stessa quota di capitale di Ridge divisa in parti uguali. Nessuna modifica operativa. La graduatoria degli ETF e la ripartizione tra i primi due vanno valutate separatamente.

## 1. Perché la scelta era spesso sbagliata?

G, il selettore W11, premia il capitale accumulato dal 2022 e penalizza le perdite dal massimo che superano quelle di Ridge. Bastano pochi mesi molto buoni per essere primi a lungo. Il punteggio ha mostrato una relazione quasi nulla con la graduatoria del mese da investire. Correlazione media dei ranghi −0,007 su TR, +0,022 USA e −0,001 EU. Posizione media del favorito su 13 rispettivamente 6,97, 6,68 e 7,09. Usando solo il capitale o il semestre recente la correlazione TR resta −0,008 o +0,010. I 1.020 mesi per area derivano da 30 conti sulle stesse 34 date. [Diagnosi](diagnosi.csv).

Per ogni cambio ho ripetuto il singolo mese con il modello precedente, a parità di posizioni, cassa e operazioni già effettuate. Ciascun modello continua ad aggiornare i propri ETF. Nei panieri TR 74 cambi hanno aiutato, 91 hanno danneggiato il conto, 10 sono stati ininfluenti. Media −1,37 punti nel mese, mediana −0,07. Anche con un margine storico sopra la mediana dei cambi, 32 esiti favorevoli contro 49 contrari e 6 pari. Il rango è misurato sui conti dei singoli modelli, il guadagno del cambio sul conto effettivamente simulato. I due numeri possono divergere.

**Il caso del −2,18%.** T123 toglie solo su TR tre vincitori identificati a posteriori. USA ed EU restano invariati. In [sei cambi su nove](T123.csv) conveniva aspettare. A gennaio 2026 il conto cambia da Ridge a storico e perde 7,03% anziché guadagnare 12,04%. A giugno perde 11,76% contro 9,50% di perdita mantenendo il precedente. A luglio il cambio salva 10,83 punti. Anche restare può costare, come in ottobre 2026. Gli effetti locali non si sommano. Nel conto continuo rinviare la scelta di un mese porta il rendimento annuo da −2,18% a +1,14%, contro +14,70% di Ridge, +27,89% di D e +25,70% di XD101. Nei 30 panieri TR il rinvio passa invece da 20,96% a 20,75% di mediana. T123 resta separato da ogni valutazione generale. [Riscontro dei conti](revisore.txt).

## 2. Come combinare le proposte?

Nove varianti derivano da tre tarature Ridge, ognuna con tre gestioni. Le altre quattro derivano dalla linea storica, inclusa S11. Nelle formazioni mensili TR i 13 producono in media 3,06 coppie. La ripetizione può far sembrare forte un consenso dovuto alla costruzione della prova. [Formazione](formazione.csv).

| Regola | TR | USA | EU | Vittorie su Ridge TR / USA / EU |
|---|---:|---:|---:|---:|
| R · Ridge 0,1 + UNICA | 17,25% | 8,66% | 15,99% | — |
| G · Selezione mensile | 20,96% | 22,54% | 11,23% | 18 / 23 / 6 |
| C · Voci uguali | 26,47% | 23,54% | 13,94% | 21 / 29 / 9 |
| F · Metà Ridge e metà storici | 25,92% | 29,75% | 12,87% | 21 / 29 / 12 |
| D · Voci uguali per coppia diversa | 33,69% | 24,78% | 14,04% | 26 / 26 / 8 |
| B · Pesi ed esposizione tarati su D | 32,87% | 25,30% | 13,96% | 25 / 27 / 10 |
| D101 · Quote relative di D, budget standard | 40,10% | 26,63% | 14,82% | 26 / 29 / 12 |
| XD101 · Come D101 con limite di volatilità | 31,84% | 22,12% | 12,44% | 24 / 26 / 6 |
| K · Nomi Ridge, consenso solo sui pesi e stop dinamico | 24,31% | 15,51% | 16,46% | 27 / 25 / 23 |
| R010 · Nomi Ridge, 50/50 e protezioni originali | 19,21% | 10,71% | 15,91% | 21 / 16 / 19 |

Mediane del rendimento composto annualizzato di 30 panieri per area. Le vittorie confrontano lo stesso paniere con la stessa simulazione di costo. Il confronto appaiato mediano si calcola sottraendo i due rendimenti in ogni paniere prima di ordinare i risultati. In EU il 50/50 vince in 19 casi pur avendo una mediana assoluta inferiore. [Risultati completi](risultati.csv) · [Rischio e sintesi W20C](rischio.csv).

| Catalogo intero | Ridge | Selezione G | Coppie D | Rischio controllato XD101 |
|---|---:|---:|---:|---:|
| TR | 28,33% | 79,25% | 54,52% | 49,16% |
| USA | 9,56% | 87,74% | 46,56% | 42,28% |
| EU | 21,87% | 22,93% | 27,23% | 25,39% |

G ottiene ottimi risultati sui cataloghi completi TR e USA. Su TR intero cambia solo tre volte. Può beneficiare di pochi grandi vincitori pur classificando male i modelli mese per mese. Sul catalogo TR i 10.000 € simulati diventano 20.274 € con Ridge e 31.049 € con XD101. [Cataloghi e T123](cataloghi.csv) · [Liquidità](liquidita.csv).

## 3. Quali decisioni spettano ai layer?

| Layer originali | Compito e regole da verificare |
|---|---|
| L01–02 · disponibilità e famiglie | Conservare il catalogo ammesso per ciascun test. Controllare le informazioni disponibili alla data della decisione e la dipendenza fra strumenti. |
| L03–07 · ampiezza, segno, entità, incertezza e graduatoria | Mantenere i segnali comuni ereditati. Produrre le proposte delle tre tarature Ridge e della linea storica. Nessun premio per la performance passata del modello. |
| L08–09 · rosa e sostituzioni | Per D, raggruppare le coppie grezze senza riguardo all'ordine prima delle uscite. Dividere un voto fra le varianti con la stessa coppia. Ogni giorno sommare per ETF la quota obiettivo ancora attiva di ciascuna variante moltiplicata per il suo voto. Tenere i due ETF con maggiore sostegno positivo. |
| L10–11 · costi e dipendenza | Contabilizzare le operazioni, conservare i vincoli e le modalità comuni. In XD101 stimare mensilmente quanto ridurre l'esposizione dalla volatilità storica del conto. |
| L12 · capitale e pesi | La proporzione tra i due sostegni determina la ripartizione. D conserva l'investito medio ponderato di tutti i nomi. D101 parte da 100% del budget con due ETF, 50% con uno, zero con nessuno. XD101 lo moltiplica per il minore fra uno e il rapporto delle volatilità di R e D101 negli ultimi 12 mesi disponibili. Nessuna leva. |
| L13–15 · uscita, rientro, esecuzione | Le uscite delle singole proposte sono già incorporate nel loro sostegno. Sul conto unico si applicano stop, rientri, tetti e costi. Per C, F e D la modalità, il freno e lo shock si decidono a maggioranza sulle 13 regole, con tetto mediano. Il freno comune è dinamico nel campione. |

**Quanto valgono i nomi?** A parità di pesi, esposizione, stop e modalità esterna di rientro, DCOM contro RCOM dà −0,37 punti annui mediani su TR, +8,38 USA e −6,97 EU. Le uscite interne rimangono quelle della fonte, quindi è un confronto tra insiemi già filtrati. Sulle proposte di D, cambiare soltanto il 50/50 in pesi relativi vale +5,38 punti su TR. Cambiare soltanto lo stop fisso al 5,5% in dinamico vale +5,86. Gli effetti dipendono dal resto della configurazione e non si sommano. [Passaggi](passaggi.csv) · [Medie sulle altre configurazioni](fattoriale.csv) · [Esposizione](esposizione.csv).

**Servono tutti i 13?** Tenendo le difese comuni di D ma usando solo i quattro storici per le proposte, TR arriva al 40,82% mediano e a un calo massimo mediano di −26,40%. Con i nove Ridge arriva al 21,70%. Questi controlli condividono ancora le protezioni. In K si conservano nomi e capitale di Ridge, metà della quota in parti uguali e metà in base al sostegno di D sui soli nomi Ridge prima del taglio, stop dinamico. Contro lo stesso conto 50/50 con identiche protezioni R011, l'effetto specifico dei 13 è +0,51 punti TR, +0,43 USA e +0,08 EU. In tutti i casi l'intervallo include zero. K ha un calo massimo mediano TR di −26,64%.

## 4. Quanto aiuta la taratura annidata?

- V13, V2 e VD votano solo sulla presenza dei nomi alla seconda seduta mensile, rispettivamente come C, F e D, poi ricostruiscono UNICA sulla coppia. Su TR VD rende 15,05% mediano. L parte da V2 e cerca una famiglia diversa per il secondo ETF. Scende a 10,02%. Le varianti PARI, NORES, TRAIL, FRENO e DIFESE verificano separatamente ripartizione, riserva e protezioni.
- A regola su L il sovrappeso rispetto al 50/50 e la penalità per la quota di voto esclusa. Le celle Pij combinano 0, 0,5 e 1 con 0, 0,25 e 0,5. Su TR A ottiene 9,74%. B usa invece i nomi filtrati di D e interpola sia i pesi sia l'esposizione fra standard e originali. Le celle Qij usano 0, 0,5 e 1 su entrambi gli assi. B batte D in 11 panieri TR su 30 con −0,73 punti mediani. In USA ed EU vince 20 e 22 volte. [Tarature](tarature.csv).
- Ogni mese si mediano le coordinate delle nove celle con pesi proporzionali a exp(4 × utilità interna), dove l'utilità è la crescita logaritmica meno l'eccesso di calo logaritmico rispetto a R. Si aggiornano due numeri, senza delegare a un supervisore. La scala di B era dimezzata in una prima esecuzione. Corretti B, XB e gli intervalli, rieseguiti i motori e verificati i coefficienti con una formula separata. In XB la volatilità di B è approssimata con la cella centrale Q11, come previsto in W20C.
- In Rabc e Dabc le tre cifre indicano rispettivamente pesi relativi, capitale proprio e stop dinamico se valgono uno, pesi uguali, capitale standard e stop fisso se valgono zero. R110 coincide con R, D111 con D e R010 con R_PARI. Su 16 configurazioni solo R010 migliora in tutte le aree entrambe le mediane appaiate nel caso base. Il calo massimo mediano assoluto su TR ed EU peggiora leggermente. Con una seduta di ritardo gli scarti annui appaiati di rendimento sono +1,84, +0,04 e +0,54 punti. Sotto stress severo +1,65, −0,12 e +0,61. Tutte le fasce congiunte di questo [controllo successivo](robustezza.csv) comprendono zero.

## Limiti e verifiche

- TR, USA ed EU, cataloghi interi separati da 15 divisioni in metà complementari per area. Dal 2 gennaio 2024 all'apertura del 2 novembre 2026. 34 mesi di decisioni fino a ottobre 2026, 3.162 finestre principali più 34 diagnostiche. Da aprile 2022 alla prima apertura del mese precedente, ordini al taglio esclusi, almeno 18 sedute di distanza dalla scelta esterna. Ridge espansivo su almeno 12 gruppi, rendimenti a 21 sedute maturati da almeno 5, minimo effettivo 17. S11 trimestrale sui soli esiti maturi della medesima partizione nelle tre aree. Le regole fisse riusano le stesse previsioni temporali. Nessuna taratura sulle date esterne del mese.
- [Tempi](prefissi.txt), [ricalcolo dei pesi](verificaD.txt) e [contabilità](controlli.txt). Verificati 7.520 prefissi, riprodotte 3.196 scelte, controllate le coordinate e i moltiplicatori, ripetuti i confronti con il futuro oscurato nei punti indicati. Nessun anticipo rilevato nei calcoli riverificati. Resta aperta la provenienza completa dei segnali comuni e di U109, F7 e U76. Cataloghi e ipotesi sono retrospettivi.
- 10.000 € per TR ed EU, 10.000 $ per USA. Quote intere sul 95%, ticket di un'unità monetaria, 15 punti base per lato e 10 aggiuntivi sugli stop, prima delle imposte. TR usa prezzi nominali e dividendi separati. Dimensionamento ed esecuzione simulati alla stessa apertura. Ritardo di una seduta e scenario severo con ritardo, 30 punti base per lato, 50 aggiuntivi sugli stop e acquisti limitati all'1% del volume mediano delle 20 sedute precedenti. In XD101 TR completo 2 acquisti su 152 superano l'intero volume della giornata sul listino di riferimento. Gli eseguiti reali del broker restano da verificare.
- La volatilità mediana TR passa da 21,66% in R a 28,46% in D101 e 21,96% in XD101. In XD101 il calo massimo mediano è −19,72% contro −22,84% di R. Su 30 panieri migliora rendimento e calo massimo insieme in 20 TR, 17 USA e 5 EU. Il vantaggio TR appaiato di +12,43 punti scende a +2,12 ritardando un giorno e +0,90 togliendo i rendimenti del 2026. [Periodi](periodi.csv) usa la durata effettiva residua, [anni](anni.csv) una frazione per numero di mesi. Nessuna ristima dopo la rimozione.
- In 5.758 sedute-conto su 66.650 la soglia per il secondo ETF di D è in parità entro 1e−12. L'originale usa il massimo numerico e il primo indice in caso di identità esatta. [Entrambi gli spareggi](parita.csv) ripetono i conti scegliendo l'indice minore o maggiore entro tolleranza. XD101 TR dà 30,42% e 31,42% contro 31,84% originario. D dà 32,69% e 35,24% contro 33,69%.
- 10.000 ricampionamenti sincronizzati di blocchi circolari di sei mesi senza ristima. Intervalli descrittivi simultanei al 95% con massimo standardizzato per famiglia, [60 e 36 confronti](intervalli.csv), [48 sul rischio](intervalli_rischio.csv) e separatamente 270 per il completamento degli stress. I panieri condividono mesi e strumenti. L'intervallo TR di XD101 contro R è da −22,18 a +47,03 punti. Nessuna superiorità dimostrata sul riferimento. Solo A contro P11 sui panieri USA risulta sotto zero nella propria famiglia.

## Replica e materiali

Dalla directory superiore a W20, nel pacchetto privato eseguire `sha256sum -c W20/esiti.sha256`, `sha256sum -c W20/privati.sha256` e `sha256sum -c W20/privato/matrici.sha256`. Per rigenerare il rapporto dai CSV privati basta `python -B W20/rapporto.py`. I file senza prefisso sono W20, B_ indica W20B, X_ W20C, T_ le parità e S_ le sedici configurazioni sotto stress. I file in privato/prima sono superati e servono solo alla verifica della rettifica.

Per ricalcolare, copiare il solo codice W20 con le impronte in una directory nuova, senza privato o PDF. Lanciare `bash W20/replica.sh /percorso/archivi` con i quindici ZIP autorizzati di [input](input.sha256) in una cartella separata. In alternativa, dalla radice di una replica completa W19 già ricostruita, eseguire `bash W20/replica.sh --w19-ricostruito`. Il solo archivio W19 non include le dipendenze dei quattordici precedenti. Linux, Bash, unzip, g++ con C++17, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8, ReportLab 4.4.10 e dipendenze W19. Il numero di processi è regolabile con JOBS. La riproduzione byte per byte dei CSV dipende dall'ambiente. Il repository contiene il codice, le impronte e i riepiloghi. Le matrici dei conti e le serie individuali restano nel pacchetto privato.

La seconda esecuzione in una directory pulita a partire dalla replica completa W19 ha riprodotto esattamente i 21 file di esiti e controlli, i 13 CSV privati, i 469 archivi NPZ definitivi e il PDF. I dati a monte sono gli stessi nelle due esecuzioni.
