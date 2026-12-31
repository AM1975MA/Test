# ETF-RD-G1 · Rischio e rotazioni fra gruppi di ETF

31 dicembre 2026 · [Piano antecedente alle misure](https://github.com/AM1975MA/Test/blob/03470e1350391caa411ef2771b5709adc40de111/research/perseo_20261124/et/etf_rd_gruppi/g1/PIANO.md) · [Regole economiche](https://github.com/AM1975MA/Test/blob/2f52b3ea4ffa419c459fb08a4aa576048c4a048d/research/perseo_20261124/et/etf_rd_gruppi/g1/ECONOMIA.md) · [Diagnosi successive](https://github.com/AM1975MA/Test/blob/0701193bb63d0dad2420c1b5132340f8fc19437b/research/perseo_20261124/et/etf_rd_gruppi/g1/DIAGNOSI.md) · [Precedente G](../README.md) · [Riesame di progetto](../../../../../docs/perseo/riesame_totale/README.md)

**Decisione.** Tenere la covarianza per misurare il rischio al livello degli strumenti effettivamente scelti. Fermare questa specifica di sostituzione. Le relazioni dinamiche migliorano alcune graduatorie locali, ma il vantaggio aggiuntivo complessivo è incerto e il cambio medio è negativo su TR. Nessun aggiornamento di F13 Z, F26 B od O. Il campione è già stato utilizzato in altre ricerche.

## 1 · Che cosa si è riusciti a riprodurre

Le serie TR dal 2 gennaio 2020 al 2 novembre 2026 sono state rigenerate dalle stime salvate e dai piani precedenti, iniziando con F09 e F10 e passando da T di F11 a F di F12 e Z di F13. Corrispondenza esatta dei piani, di tutti i 20.904 saldi e di 18.018 movimenti simulati sui quattro scenari. Anche la ricostruzione delle scritture con un verificatore distinto ha errore inferiore a 0,0000001 €. Nessuna divergenza dai piani archiviati. Le differenze **fra** piani T–F e F–Z riguardano rispettivamente 84 e 126 giorni di ripartizione tra parte attiva e indice. Le liste attive e i pesi nominali coincidono. [Piani](piani.csv) · [Conti](replica.csv)

| TR c1, 10.000 € | Saldo finale | CAGR | Calo massimo | Volatilità annua | 22 ordinari | 13 forti | Altri 69 |
|---|---:|---:|---:|---:|---:|---:|---:|
| F11 T | 93.899 € | 38,78% | −23,76% | 23,17% | −5,27% | +803,64% | +3,91% |
| F12 F | 94.923 € | 39,00% | −23,64% | 23,08% | −5,24% | +802,52% | +5,17% |
| F13 Z | 96.850 € | 39,41% | −23,80% | 23,07% | −5,25% | +803,19% | +7,23% |
| Indice di archivio | 24.095 € | 13,73% | −31,78% | 17,62% | −8,89% | +62,88% | +47,93% |

Costi simulati, prima delle imposte. Indice acquistato una volta a quote intere e con la stessa tariffa. Diverso grado di rischio. I 22 ordinari, da gennaio 2022 a novembre 2023 escluso luglio 2022, sono un sottoinsieme dei 69. Sono esclusi i mesi con guadagno almeno del 10% nel riferimento storico H. I fattori si moltiplicano. Il 2022–24 di Z rende +145,90%, con 319 sedute di stallo contate dal 63º giorno sotto il massimo. Il triennio incorpora già il recupero del 2024. Il saldo finale di Z scende a 76.884 € in c2, 50.808 € in s1 e 38.226 € in s2. Sensibilità elevata alle ipotesi di esecuzione. La colonna vincoli di replica.csv conta le sedute con oltre due linee e non rappresenta errori.

**Perché i 22 ordinari sono importanti.** In c1 Z esegue 320 movimenti. Il controvalore movimentato medio per mese, somma di acquisti e vendite, è il 184,1% del capitale di inizio mese. Il costo fisso è di 320 €, la componente proporzionale è 913,86 €. A quantità, prezzi e saldo iniziale di ciascun mese invariati si ottiene −3,19% eliminando il solo fisso, −2,29% dimezzando la sola parte variabile e +2,95% riaccreditando entrambe. Il pareggio a fisso invariato è circa 1,86 punti base per lato contro 15 ipotizzati. Lo scarto fra prezzo di stop e apertura comprende movimenti di mercato e resta distinto dalle commissioni. Non è una promessa di pareggio con un altro intermediario. [Costi e sensibilità](attriti.csv)

**Dove si forma il rendimento.** Il gruppo viene misurato escludendo la famiglia del detenuto e richiedendo almeno due pari validi. L’attribuzione usa le quantità di fine seduta applicate alla variazione fra aperture, con stacchi. Lo scarto dal prezzo di apertura, inclusi gli stop, e le commissioni sono voci separate. Ogni contributo giornaliero è moltiplicato per log(1+r)/r per sommare esattamente sul periodo. Numeri in punti logaritmici, diversi dai rendimenti percentuali composti.

| F13 Z c1 | Indice | Gruppo | Specifico rispetto ai pari | Senza mappa | Esecuzione | Commissioni | Totale log |
|---|---:|---:|---:|---:|---:|---:|---:|
| 82 mesi | +19,70 | +109,08 | +168,77 | −9,86 | −31,86 | −28,76 | +227,06 |
| 22 ordinari | −2,25 | −3,34 | +11,91 | 0 | −3,43 | −8,28 | −5,39 |
| 13 forti | +3,59 | +77,19 | +149,94 | 0 | −5,65 | −4,99 | +220,08 |

Il componente specifico comprende anche differenze di leva, valuta, natura dell’esposizione, dati e rischio. Non lo si può attribuire integralmente alla bravura nella scelta. Il 97,94% dell’esposizione investita fuori dall’indice ha una mappa. Il confronto non certifica la storia precedente alle stime, la composizione originariamente disponibile su Trade Republic, il book, la prima pubblicazione dei dati o la replicabilità dal vivo. [Attribuzione](attribuzione.csv) · [Concentrazione ed estremi](estremi.csv)

## 2 · Il segnale che si perde passando agli ETF

Le prove usano 278 date TR a cinque sedute, dal 14 maggio 2021 al 19 ottobre 2026. Si osservano 94 date nei 22 ordinari e 46 in 11 dei 13 mesi forti. Due mesi forti cadono fuori dalla verifica predittiva. Il conto storico comprende tutti gli 82 mesi. I confronti G1 ripartono da una posizione comune per data. Non costituiscono un conto continuo.

| TR, ritardo 1 | Intero | 2022–24 | 22 ordinari | Date nei forti |
|---|---:|---:|---:|---:|
| Date | 278 | 153 | 94 | 46 |
| Gruppo prescelto meno gruppo del titolare | +18,28 | +39,24 | +69,42 | +3,85 |
| Effetto del passaggio alle due linee | −27,72 | −44,48 | −52,49 | −10,33 |
| Vincoli e mancati cambi | +7,53 | +7,85 | −3,37 | −5,35 |
| Quantità e cassa | −0,04 | −1,44 | −0,08 | −3,51 |
| Spese | −18,91 | −16,69 | −14,35 | −22,90 |
| **Netto G meno mantenimento** | **−20,85** | **−15,51** | **−0,86** | **−38,24** |
| Netto con due sedute di ritardo | −27,42 | −14,42 | +6,09 | −73,11 |

Punti base medi sul capitale di 10.000 per occasione, inclusi gli zeri, con arrotondamenti. Il titolare iniziale proviene dal gruppo con momentum a 60 sedute più alto alla precedente origine. Non coincide necessariamente con la posizione di Perseo. Si usano ETF singoli scelti per liquidità nei 20 giorni precedenti gli ultimi cinque. Vendita e acquisto sono ipotizzati simultanei con ricavato disponibile, senza gli stop del conto originale. Gli scenari c1 e c2 mantengono le proposte del segnale a una seduta per isolare il ritardo. I vincoli possono avere segno positivo se impediscono cambi altrimenti perdenti.

**Diagnosi nei 22 mesi.** Dei +69,42 punti base teorici, +23,40 derivano dal gruppo scelto rispetto alla media e +46,02 dalla debolezza del gruppo di partenza rispetto alla media. La sola base B ottiene già +62,97. La differenza fra G e B, +6,46, ha una banda esplorativa da −22,98 a +35,89. Il rappresentante scelto rende 26,52 punti base meno del suo gruppo e il titolare 25,98 in più del proprio. Restano +16,93 prima di capienza, quantità e costi. Togliendo le tre date più favorevoli del confronto tra strumenti il dato passa a −21,73. Restringendo alle 68 finestre tutte nello stesso mese il netto G diventa +9,57, ancora incerto. Nessuna promozione. [Passaggi](ponte.csv) · [Rappresentanti](rappresentante.csv) · [Sensibilità](sensibilita.csv)

**Economia complessiva.** In TR c1, G propone 221 cambi, ne esegue 175 e produce −1,95 punti base lordi e −20,85 netti contro mantenimento. Banda simultanea al 95% da −61,49 a +19,78 sui cinque confronti. In c2 da −76,66 a +21,81. Rispetto al mantenimento il minimo costo stimato C vale −6,83, la volatilità minima V −32,10, il momentum con permanenza M −3,39 e la base B −18,18 in c1. In s1 e s2 G vale −22,26 e −36,37. Le metà TR favorevoli contro mantenimento sono 3/30, 7/30, 1/30 e 0/30 rispettivamente in c1, c2, s1 e s2. In USA G vale +11,19 e +25,26 in c1 e c2, in EU +6,83 e −12,97. Tutte le bande dei cataloghi contro il mantenimento in c1 e c2 includono zero. [Tutti i confronti](cambi.csv) · [Bande](bande_cambi.csv) · [Panieri](verdetti.csv)

**Riscontro sui rami originali.** Dei 40 eventi F26 TR, 39 sono abbinabili alla più recente mappa già disponibile con esiti validi. In 17 la stima G a 21 sedute favorisce il cambio B di F26 rispetto a O. Solo 5 finiscono positivi in c1 e 7 in c2. Fra le 11 date con stima negativa, 6 e 7 sono positive. Altre 11 non distinguono i gruppi. Le date sono selezionate e possono sovrapporsi. Non invertire il segnale ex post. EU non offre rami equivalenti. [Riscontro](rami.csv)

## 3 · Le dieci famiglie informative

IC indica la correlazione di rango per data fra previsione ed esito, mediata sulle date. Il modello diagnostico B comprende rendimento relativo a 1, 5, 21, 60 sedute, volatilità, beta, controvalore, attività propria e costo indicativo. G aggiunge tutti i blocchi. B e G sono sigle interne a questa prova. Ogni riga sottostante mette a confronto una stima con il blocco e una senza. Valori positivi favoriscono la presenza del blocco. Le metà concordi richiedono anche un errore minore in entrambi i confronti.

| TR a 5 sedute, c1 | ΔIC su B | ΔIC di G rispetto a G senza il blocco | Metà concordi |
|---|---:|---:|---:|
| 1 · Correlazioni residue e variazione | −0,00691 | −0,00260 | 5/30 |
| 2 · Anticipi a 1 e 5 sedute | +0,00501 | −0,00165 | 3/30 |
| 3 · Attività e quota di scambi | +0,00225 | +0,01281 | 0/30 |
| 4 · Anticorrelazione persistente | −0,00497 | −0,00066 | 3/30 |
| 5 · Partecipazione e sincronizzazione | +0,00063 | −0,00211 | 1/30 |
| 6 · Entropia e prima componente | +0,00084 | −0,00098 | 1/30 |
| 7 · Asimmetria dei ritardi | +0,00935 | −0,00206 | 4/30 |
| 8 · Velocità e accelerazione | −0,01139 | −0,00803 | 0/30 |
| 9 · Stabilità della rete | +0,00832 | +0,00260 | 1/30 |
| 10 · Divergenza fra prezzo e scambi | −0,00594 | +0,00748 | 1/30 |

Nessuna delle dieci aggiunte supera la banda corretta nel test primario. L’asimmetria non conserva il suo contributo nel modello completo. Con ritardo due, l’aggiunta del blocco 10 è persino negativa, −0,01697, p corretto entro quell’orizzonte 0,031. Questa è una prova secondaria. Il controllo con ritardo invertito e quello permutato danno −0,00116 e −0,00030 rispetto a B in TR c1. Sull’intero TR nessuno degli 11 ritardi giornalieri del segnale diretto supera la correzione. Il controvalore di Borsa approssima l’attività, non misura trasferimenti fra fondi o ordini firmati. [Blocchi e bande](blocchi.csv) · [Concordanza](famiglie.csv) · [Ritardi](ritardi.csv)

| Catalogo | Date | IC base | IC completo | ΔIC | Riduzione errore quadratico | Migliorano entrambi |
|---|---:|---:|---:|---:|---:|---:|
| TR, 5 sedute | 278 | 0,08057 | 0,08489 | +0,00431 | −0,010% | 4/30 |
| TR, 5 sedute con ritardo 2 | 278 | 0,07027 | 0,07965 | +0,00939 | +0,249% | 9/30 |
| TR, 21 sedute | 269 | 0,11651 | 0,09105 | −0,02545 | −0,564% | 0/30 |
| USA, 5 sedute | 260 | 0,03159 | 0,01742 | −0,01418 | −0,061% | 8/30 |
| EU, 5 sedute | 256 | 0,05232 | 0,08820 | +0,03588 | +0,085% | 9/30 |

Su TR a cinque sedute la banda simultanea al 95% della variazione di IC è da −0,02993 a +0,03856. Senza le tre migliori date la differenza diventa −0,00348. Nel 2022–24 ΔIC +0,01392 e riduzione errore +0,507%. Per anno ΔIC +0,05115 nel 2022, −0,02882 nel 2023, +0,01942 nel 2024. Nei 22 ordinari ΔIC +0,01750, nelle date dei mesi forti −0,04095. Le etichette informative c2 sono ristimate per c2. Gli esiti economici c2 invece mantengono le proposte c1. Negli USA il confronto economico usa 259 origini, una in meno del test informativo, per avere lo stesso calendario ai due ritardi. [Periodi e anni](periodi.csv) · [Origini](origine.csv) · [Bande di sensibilità](bande.csv)

## 4 · La relazione più ripetibile riguarda il rischio

Analisi aggiunta dopo la prima lettura. Su ogni data, per tutte le coppie di gruppi in parti uguali, ordinare la varianza futura a 21 sedute con le informazioni dei primi 60 giorni. Usare le volatilità da sole, poi una correlazione comune a tutte le coppie, infine la correlazione storica propria di ciascuna coppia. Misura di esito, correlazione di rango media delle varianze previste e osservate. Nessuna ricerca del portafoglio più redditizio.

| Mercato | Solo volatilità | Correlazione comune | Specifica della coppia | Metà migliori rispetto alla comune |
|---|---:|---:|---:|---:|
| TR | 0,86953 | 0,87527 | 0,89165 | 30/30 |
| USA | 0,67403 | 0,67690 | 0,66679 | 10/30 |
| EU | 0,71280 | 0,72102 | 0,78624 | 21/30 |

Il guadagno medio TR sulla correlazione comune è +0,01638 con banda esplorativa simultanea da +0,00868 a +0,02409. È positivo nelle cinque fasi con origini distanziate di 25 sedute. Nei 22 ordinari passa a +0,02870. Fra 2.235 coppie-data TR con correlazione residua negativa su entrambe le metà e sull’intera stima, 1.261 (56,4%) rimangono negative sulle 21 sedute future contro il 28,6% di tutte le coppie-data. Soltanto 821 di quelle 2.235 (36,7%) hanno anche correlazione grezza futura negativa. Le coppie non sono indipendenti. La rimozione dell’indice non garantisce una copertura dalle perdite comuni.

**Prova decisiva al livello delle linee.** Per due ETF rappresentanti, la graduatoria del rischio TR a 21 sedute passa da 0,89538 con le sole volatilità a 0,89870 con correlazione comune e 0,90595 con correlazione diretta fra ETF. Tenendo fisse le loro volatilità e sostituendo la correlazione diretta con quella fra gruppi si scende a 0,90378, differenza −0,00217 con banda da −0,00522 a +0,00088. Il confronto migliora su una sola metà TR su 30. Usando direttamente la varianza prevista dei gruppi per rappresentare quella degli ETF si scende a 0,65249. La correlazione misurata sul livello effettivamente detenuto resta il controllo da battere. [Rischio](rischio.csv) · [Confronti alle due scale](rischio_panieri.csv) · [Fasi disgiunte](disgiunti.csv)

## 5 · Metodo, verifiche e limiti

- Dati F08 e famiglie W17. Le informazioni provengono dallo stesso storico. Non si dimostra che l’elenco, le revisioni e i raggruppamenti fossero già disponibili nelle singole date. Manca una prova indipendente su nuove date. Le ipotesi sono motivate anche dai lavori di progetto S07, S10, S13 e S16. Reti economiche, notizie e flussi effettivi non sono stati aggiunti. Per la distinzione tra scambi e flussi si vedano [ICI](https://www.ici.org/system/files/attachments/pdf/20_rpt_covid2.pdf#page=18) e, su altri bersagli, [Beber, Brandt e Kavajecz](https://www.nber.org/papers/w16534).
- Una famiglia valida richiede 66 aperture continue, variazione storica e controvalore medio positivo sui 20 giorni anteriori agli ultimi cinque. La linea più liquida rappresenta ciascuna famiglia. L’indice e la sua famiglia sono esclusi. Gruppi disgiunti sulle prime 60 variazioni con k-means sferico, k iniziale pari alla parte intera della radice quadrata della metà del numero di famiglie, limitato a 3–12. Dieci iterazioni massime e fusione dei gruppi sotto tre famiglie. Si omettono le date con meno di tre gruppi. Al piano h l’ultima apertura nota è h−1. I rendimenti sono apertura-apertura con distribuzioni disponibili, logaritmici per la rete, semplici per gli esiti. Il rendimento mancante vale zero a peso invariato. In TR 5c1, 44 su 277.396 esiti di famiglia sono mancanti. [Copertura](copertura.csv)
- Gli stessi dati alimentano tutte le varianti. Per i legami si rimuove l’indice con una regressione per gruppo. I ritardi misurano il legame dei rendimenti giornalieri distanti una o cinque sedute, applicato allo shock di uno o cinque giorni. L’entropia e il primo autovalore entrano in interazione con la forza relativa. Il segnale diretto permutato ruota fra nodi e l’inverso scambia mittente e destinatario.
- Stime Ridge con rinnovo ogni 13 origini. Penalità 0,1, 1 e 10, selezionate sui soli esiti interni maturi con separazione di cinque sedute dall’ultimo esito utilizzato. Finestre crescenti, 26 date per il primo apprendimento e almeno 26 predizioni interne prima della valutazione. Stesso peso per data. Standardizzazione trasversale. Il ricampionamento circolare con 4.999 repliche e blocchi di 13 origini produce bande basate sul massimo scarto standardizzato. Famiglia principale di 21 confronti. Famiglie separate per ciascun mercato, orizzonte e controllo diagnostico. Non è una correzione per tutte le ricerche storiche del progetto. [Penalità](penalita.csv)
- Le 30 metà per area sono 15 coppie complementari e dipendenti, non 30 osservazioni indipendenti. Le date a 21 sedute si sovrappongono. Nei sottoinsiemi il blocco scorre sulle origini selezionate. La ricostruzione delle date con serie troncate e lo shock sui dati futuri non hanno cambiato le stime anteriori. Il controllo con minimi quadrati aumentati e ranghi indipendenti ha superato 54 riscontri. La catena da una cartella vuota con gli archivi congelati ha riprodotto i 23 CSV byte per byte.
- **Replica.** Dalla radice contenente solo questa cartella rinominata g1, eseguire `bash g1/run.sh /percorso/archivi` con i file privati indicati in [ingressi originali](files.sha256) e [F26](f26.sha256). Servono Linux, g++ con C++17, unzip, Python 3.12, NumPy 2.3.5, pandas 2.2.3 e SciPy. Controllare con `sha256sum -c g1/risultati.sha256`. Differenze di arrotondamento tra ambienti possono modificare le impronte. I prezzi, i piani e le matrici individuali rimangono privati.
- **Prossima decisione.** Prima di riaprire la selezione, ricostruire gli input originari di T e provare la disponibilità per data e quantità delle esposizioni determinanti, con confronto a rischio comparabile. In qualunque nuova prova distinguere la convenienza di uscire dalla qualità della destinazione e richiedere un vantaggio sul titolare dopo i costi. Conservare il rischio diretto tra ETF come misura di confronto. Non usare classificazioni ex post per filtrare i mesi forti.
