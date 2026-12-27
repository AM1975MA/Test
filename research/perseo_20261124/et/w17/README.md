# W17 · Quanto dipende W11 dal catalogo di ETF?

27 dicembre 2026 · Ricerca Perseo ETF · Chat «Riepilogo test ETF» · 34 mesi da gennaio 2024 a ottobre 2026

**Su TR il vantaggio storico è frequente, ma il 79,25% annuo dipende molto dal catalogo completo.** Nei 30 panieri con metà delle famiglie disponibili, W11 graduale vince 23 volte contro il benchmark. Vince in entrambe le metà di 9 divisioni su 15. Il suo CAGR mediano è 20,96%, con un calo massimo mediano del 30,15%. Escludendo il 2024 dal calcolo dei rendimenti, le vittorie scendono a 11 su 30. Non ricavare una previsione di rendimento da queste mediane.

[Piano iniziale](https://github.com/AM1975MA/Test/blob/f0584d95c2f139a03a1d90f09a5a94e7c51d4f17/research/perseo_20261124/et/w17/PIANO.md) · [Integrazione approvata sui gruppi](https://github.com/AM1975MA/Test/blob/2db901d484a4a2fad5ce1b9e5d59b0f53abf51f0/research/perseo_20261124/et/w17/GRUPPI.md) · [Diagnosi supplementare](DIAGNOSI.md) · [W16](../w16/README.md)

## 1. Esistono ETF indipendenti in numero sufficiente?

**Verifica aperta.** Nelle fonti controllate nessun paniere nuovo ha insieme identificazione, ammissioni storiche complete e tutti gli ingressi richiesti. Su 2.142 strumenti ammessi da OLC108, 282 hanno ISIN assente dai tre cataloghi U91 e simbolo assente dai pannelli. Tutti erano già censiti dal progetto OLC108, 40 anche dal registro U64. Nessuno dispone della catena completa per assegnare i segnali W11 senza riutilizzare i nomi storici. Le sole quotazioni di altri ETF non risolvono questo limite. Alcune fonti di prezzi esterne erano inoltre prive di accesso allo storico. 

I pannelli TR, USA ed EU comprendono 1.848, 76 e 159 linee. Tra TR ed EU ci sono 139 ISIN comuni. Per 72 righe USA l'ISIN manca nel catalogo. Non si può escludere ogni sovrapposizione economica da denominazioni e codici. Mancano la ricostruzione esaustiva di cessazioni, rimozioni e ammissioni e le composizioni storiche degli indici. [Fonti](candidati.csv) · [Copertura](copertura.csv).

## 2. Hanno contribuito gli ETF arrivati durante il periodo?

Su TR 289 strumenti hanno la prima chiusura del pannello dal 2024. Per 56 la prima quotazione Xetra è precedente. Dei 289, 80 hanno una famiglia locale già visibile entro il 2023, 209 ricadono in 186 famiglie apparse più tardi secondo le etichette normalizzate. Fra i 233 effettivamente quotati su Xetra dal 2024, tutti risultano eleggibili almeno una volta in U76, 17 entrano nei primi dieci e 5 nei primi due.

* Sul catalogo completo, G e L non acquistano nessuno dei 233. Il benchmark ne acquista due. Lasciando in cassa i loro pesi, M passa dal 35,22% al 31,56%, G e L restano invariati. Ciò riguarda gli acquisti diretti. La loro presenza può influire sulle classifiche.
* G acquista due dei 56 titoli già quotati prima. Il contributo monetario congiunto è −1.679,68 € sul percorso effettivo. Lasciando in cassa i pesi di tutti i 289 ingressi G passa all'81,33%. Il ricalcolo modifica i capitali successivi, quindi differisce dalla semplice sottrazione del contributo.
* Sulle 30 metà TR, G acquista complessivamente 21 strumenti diversi dei 233, in 29 panieri. L ne acquista 20, in 30 panieri. In EU 14 ETF hanno la prima chiusura dal 2024. Sul catalogo EU completo, senza i loro pesi G scende dal 22,93% al 17,48%. Negli USA nessun ingresso di questo tipo.

[Coorti](coorti.csv) · [Profitti netti per coorte](contributi.csv) · [Acquisti nei sottogruppi](ingressi.csv). I ricalcoli con pesi in cassa conservano le decisioni della strategia. Stop, importi e patrimonio evolvono con le posizioni rimaste.

## 3. Esistono mesi nuovi?

Al 27 dicembre 2026 non è trascorso un mese intero dal congelamento. Il 2 novembre valorizza ottobre. U109 ha già considerato un'estensione all'ultima data comune dell'archivio, il 12 novembre. Il primo mese intero prospettico è gennaio 2027, a condizione di registrare gli ingressi e le decisioni prima dei rispettivi esiti. Nessun aggiornamento automatico e nessun ordine reale.

## 4. Il vantaggio resiste nei gruppi separati?

G è W11 graduale con penalità sul calo. L è la W11 semplificata che sceglie in base al solo capitale interno. M prende i due migliori ETF del semestre precedente e mantiene il metodo di gestione di G. La graduatoria M resta mensile anche in caso di revisioni. Tutte le differenze sono calcolate prima sul singolo paniere, poi sintetizzate con la mediana. Sottrarre le mediane delle due serie può dare un valore diverso.

| Area | CAGR mediano G / L / M | Calo mediano G / L / M | G supera M | L supera M | Entrambe le metà G / L sopra M |
|---|---|---|---|---|---|
| TR | 20,96 / 21,17 / 9,38% | −30,15 / −29,80 / −31,99% | 23/30 | 23/30 | 9/15 e 8/15 |
| USA | 22,54 / 27,14 / −0,23% | −26,75 / −26,57 / −41,15% | 27/30 | 27/30 | 12/15 e 12/15 |
| EU | 11,23 / 10,97 / 5,39% | −18,72 / −20,27 / −15,43% | 24/30 | 24/30 | 10/15 e 10/15 |

| Area | G − M in punti, intervallo 95% | L − M in punti, intervallo 95% | G − L in punti |
|---|---|---|---|
| TR | +13,78 (−9,40 a +28,63) | +15,42 (−3,83 a +29,22) | +1,21 |
| USA | +22,35 (+3,96 a +45,74) | +24,91 (+7,70 a +47,82) | −1,51 |
| EU | +7,53 (−4,76 a +17,88) | +7,44 (−4,59 a +20,02) | −0,56 |

Su TR il CAGR di G varia dall'1,22% al 65,87% e il peggiore calo raggiunge il 47,76%. Su 10.000 € il saldo mediano è 17.148 € per G, 17.234 € per L e 12.892 € per M. Solo negli USA l'intervallo descrittivo del vantaggio di entrambe le W11 su M esclude zero. Per G contro L nessuna area distingue chiaramente le versioni.

| Periodo TR | G − M mediano | Vittorie G | L − M mediano | Vittorie L |
|---|---:|---:|---:|---:|
| 2024 | +36,12 punti | 30/30 | +33,95 punti | 29/30 |
| 2025 | +14,72 punti | 20/30 | +13,20 punti | 20/30 |
| Gennaio–ottobre 2026 | −30,20 punti | 10/30 | −24,74 punti | 9/30 |
| Gennaio 2025–ottobre 2026, annualizzato | −10,40 punti | 11/30 | −3,35 punti | 14/30 |

Gli anni singoli usano i rendimenti del periodo. Il taglio da gennaio 2025 conserva posizioni, capitale e stime già formate. Annualizzazione per giorni effettivi. Sul catalogo TR intero nello stesso tratto G resta avanti di 36,42 punti annui. Il segno cambia tra il catalogo intero e la mediana delle metà. [Confronti](confronti.csv) · [Rischio](rischio.csv) · [Conti](conti.csv) · [Dal 2025](dal_2025.csv) · [Mesi](mesi.csv) · [Esclusione di un anno, scala mensile](senza_anno.csv).

## 5. Che cosa cambia quando si dimezza il catalogo?

**Diagnosi successiva all'esame dei gruppi.** Ripetendo le scelte mensili del modello effettuate sul catalogo intero e ricalcolando i titoli nei gruppi, la mediana TR di G è 41,76%. Quando ogni metà sceglie anche il proprio modello scende a 20,96%. In 28 panieri su 30 il selettore locale fa peggio. L passa dal 41,49% al 21,17% e peggiora in 27 panieri. Questa diagnosi impiega informazione esterna alle metà. Misura la dipendenza dalla scelta del modello e non identifica una regola migliore da adottare.

Sul catalogo completo G sceglie il ramo storico H_E0414 per 30 mesi su 34. Nei gruppi TR lo sceglie per 74 decisioni su 1.020. Il cambio di universo modifica sia le opportunità disponibili sia il percorso che il selettore premia. [Attribuzione](diagnosi.csv) · [Scelte individuali per gruppo](attribuzione.csv) · [Frequenze](frequenze.csv).

## Metodo, controlli e ripresa

Quindici divisioni complementari A/B per area, con 919–929 strumenti su TR, 38 negli USA e 78–81 in EU. Le 1.296 componenti connesse usano identità note di indice normalizzato, simbolo o ISIN. Le due metà di ciascuna divisione sono disgiunte rispetto a queste chiavi. Le divisioni diverse riutilizzano strumenti e mesi. [Impronte](divisioni.csv).

Per ogni metà il processo ricalcola Ridge, graduatorie ammissibili, correlazioni, sostituzioni di ET182, pesi, regressioni trimestrali S11 su esiti maturi e 13 conti interni da aprile 2022. La scelta mensile si ferma alla prima apertura del mese precedente. Restano comuni la priorità storica U109/F7, U76, fonti e segnali di mercato a monte. La selezione è annidata a valle e condizionata a questi ingressi. I segnali a monte possono riflettere strumenti dell'altra metà. Anche il catalogo è retrospettivo.

I conti partono da 10.000 in valuta locale, con quote intere sul 95%, ticket di un'unità e 15 punti base per lato, più 10 sugli stop. Prezzi nominali e dividendi separati per TR, serie rettificate per USA ed EU. Quantità e prezzo alla medesima apertura simulata. Calo rispetto al picco alle aperture, Sharpe giornaliero a tasso zero annualizzato con √252. Prima delle imposte. Fattibilità degli ordini su Trade Republic separata.

Intervalli descrittivi supplementari con 10.000 ricampionamenti circolari di blocchi di sei mesi, stessi indici temporali per tutte le metà e modelli. Nessuna correzione per la ricerca passata. I 90 panieri non sono prove indipendenti. La selezione interna non viene ristimata nel ricampionamento.

Replica delle dieci impronte W16. I nove conti di controllo riproducono tutti i saldi e movimenti W16. Verificate 6.324 selezioni mensili inclusi i controlli, 43.403 movimenti nei 270 conti principali, arrotondamenti e appartenenza ai gruppi. Errore massimo sul patrimonio inferiore a 3 × 10⁻¹¹. Una seconda esecuzione dei gruppi 01A e 01B, a dati di base invariati, ha riprodotto tutti i relativi file. Autocontrollo. [Verifiche](verifiche.log) · [Contabilità](audit.csv).

Per replicare, predisporre W17 nella cartella di lavoro e raccogliere i dodici file di [input.sha256](input.sha256) in una cartella separata. Eseguire `bash W17/replica.sh /percorso/archivi`. Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, g++ e unzip. [Impronte dei 21 CSV](esiti.sha256). Piani, previsioni, ordini e dettagli strumento per strumento restano nell'archivio privato Perseo_W17.zip.

**Decisione.** Conservare entrambe le W11 in ricerca, senza attribuire al 79% valore prospettico. Ridge 0,1 + UNICA resta il riferimento del progetto. Per riaprire la conferma servono ingressi riproducibili per famiglie estranee alla ricerca e decisioni archiviate prima degli esiti su date nuove.
