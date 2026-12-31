# ETF-RD-G1 · I gruppi anticipano le rotazioni?

31 dicembre 2026. Mandato della chat ETF di approfondire le dieci famiglie di [ETF-RD-G](../README.md). Protocollo storico esplorativo scritto prima dei nuovi esiti. Il campione è stato visto in altre ricerche. [ETF-RD-01](https://github.com/AM1975MA/Test/blob/8d75b192f3e58870857e906fb8baa32e33deb33c/docs/perseo/DIREZIONE_ETF_20261231.md) resta il riferimento economico. Nessuna modifica alle strategie, agli ordini o all’osservazione futura di F26 B. Le regressioni qui servono a misurare informazione incrementale, non a scegliere una nuova strategia da promuovere.

## A · Riconciliazione prima del confronto economico

Prendere T di F11, F di F12 e Z di F13 con i piani congelati. Verificare su TR i cambi di nome, peso e quota attiva, dagli ordini ai saldi giornalieri e al conto finale con il simulatore, partendo da 10.000 euro su c1, c2, s1, s2. Registrare eventuali prime differenze. Confrontare con l’indice di archivio a quote intere. Quantificare esposizione, vincoli e concentrazione dei risultati forti. Ove possibile separare variazione comune al gruppo e componente specifica del nome dagli effetti di esecuzione. La disponibilità degli strumenti presso il broker, i dati di prima pubblicazione e la profondità del book non si possono certificare con il solo archivio. Questa verifica subordinata alla ricerca sui gruppi non chiude l’audit sui dati anteriori ai piani.

## B · Campione, bersagli e gruppi

- TR primario, USA ed EU separati. Ripetere la costruzione, la stima e la verifica dentro ognuna delle 30 metà W17 per area. Nessuno scambio di informazioni tra metà, a parte l’indice locale. Non usare il numero delle metà come gradi di libertà.
- Su calendario F08 dal 2 gennaio 2020 al 2 novembre 2026 campionare ogni cinque sedute partendo dal primo giorno con 66 aperture storiche. Al piano h conoscere solo le barre fino a h−1. Escludere la famiglia dell’indice. Servono aperture valide, variazione storica e controvalore medio positivo. Una linea per famiglia W17 scelta per controvalore passato. Usare l’apertura per volume come proxy. Rendimenti logaritmici per le caratteristiche, rendimenti semplici per gli esiti con distribuzioni disponibili. Verificare le lacune e riportare la copertura. Nessun riempimento con osservazioni future.
- Formare gruppi disgiunti sulle prime 60 variazioni, prima delle ultime cinque. K-means sferico deterministico sui profili di rendimento centrati e normalizzati, da 3 a 12 gruppi in base al numero di famiglie, riaggregazione dei gruppi con meno di tre famiglie. Mantenere separati famiglia, gruppo statistico e settore. Ogni data ricomincia da zero. I legami non richiedono etichette persistenti.
- Bersaglio primario, ordinamento dei rendimenti equiponderati dei gruppi da apertura h+1 a h+6. Secondari, ritardo di due sedute per cinque e orizzonte di 21 a una seduta. Il rendimento relativo fra due gruppi è la differenza dei loro rendimenti. La partecipazione degli ETF alle etichette e l’incidenza dei dati mancanti vanno esplicitate. Non imputare una performance positiva ai mancanti.

## C · Dieci fonti di informazione

Controllo B con rendimenti propri a 1, 5, 21 e 60 sedute, volatilità, beta, liquidità, attività propria e costo indicativo. Le informazioni comuni alla data entrano solo attraverso interazioni, poiché da sole non ordinano i gruppi.

1. Correlazioni fra gruppi al netto dell’indice. Segnale degli altri gruppi e variazione dei legami.
2. Relazioni ritardate in ingresso a uno e cinque giorni tra gruppi distinti.
3. Attività del gruppo rispetto agli altri e spostamento relativo della quota di scambi.
4. Anticorrelazioni residue nelle due metà storiche e movimento dei gruppi opposti.
5. Partecipazione dei componenti e sincronizzazione.
6. Rango effettivo da entropia e concentrazione del primo autovalore della matrice di correlazione, interagiti con la forza relativa.
7. Asimmetria dei ritardi in ingresso rispetto ai ritardi in uscita.
8. Velocità residua e accelerazione della forza relativa.
9. Persistenza fra sottofinestre della rete e dei contributi ritardati.
10. Divergenza fra prezzo e attività, conferma delle famiglie con scambi in crescita.

Aggiungere ciascun blocco a B, stimare l’insieme G e togliere ciascun blocco da G uno alla volta. Controlli negativi con verso invertito e riallocazione deterministica fra nodi del segnale ritardato. Un anticipo statistico non identifica causalità o spostamenti di capitale.

## D · Stima e inferenza

Regressione Ridge su caratteristiche standardizzate fra gruppi a ogni data e bersaglio relativo standardizzato. Peso uguale alle date. Addestramento crescente e verifica cronologica esterna in blocchi da 13 origini. Per ogni specifica scegliere tra penalità 0,1, 1 e 10 sul solo errore quadratico delle convalide cronologiche interne già mature. Prime 26 origini per la stima interna, almeno altre 26 prima della valutazione esterna. Scartare dal passato gli esiti che non siano terminati prima del blocco con ulteriori cinque sedute di separazione. Ripetere la scelta a ogni blocco. Verificare che troncare il futuro non cambi le previsioni emesse.

Misura primaria, variazione media della correlazione di rango per data di G rispetto a B sul TR a cinque sedute. Corroborare con variazione dell’errore quadratico e frazione di date favorevoli. Per 10 aggiunte, 10 rimozioni e il confronto congiunto, intervalli simultanei al 95% da ricampionamento a blocchi circolari di 13 origini, 4.999 repliche. Sensibilità con blocchi di 6 e 26 origini per il confronto congiunto, esclusione delle tre date migliori e anni singoli. Separare 2022–24, i 22 ordinari TR fissati su H, i mesi forti di H, prima del 2024 e periodo successivo. Sottoperiodi e controlli secondari descrittivi. Nessun cambio del criterio dopo i risultati.

## E · Impatto pratico e arresto

Su tutte le origini valutabili confrontare le scelte di gruppo con mantenimento, costo, volatilità e momentum a 60 sedute con permanenza. A parità di titolare iniziale usare un rappresentante liquido per gruppo scelto prima degli esiti. Misurare separatamente il vantaggio su cinque sedute dell’eventuale cambio per un capitale di 10.000, costo fisso 1 e 15 pb per lato, stress 30 pb, quantità intere, capienza e ritardi 1/2. Si tratta di occasioni isolate, non capitalizzabili. Nessun nuovo conto Perseo costruito a posteriori. In parallelo verificare sui rami F26 già simulati se l’accordo dei gruppi distingue le sostituzioni utili.

Richiedere per avanzare insieme un vantaggio primario con limite simultaneo inferiore positivo, errore minore, segno mantenuto al ritardo di due aperture, supporto nella maggioranza delle metà TR e vantaggio netto coerente sui due ritardi rispetto ai controlli senza sacrificio nei mesi forti. In caso contrario fermare l’ipotesi nella forma provata, distinguendo esito inconcludente da effetto avverso. Pubblicare anche i risultati negativi. I dati del 2020–26 non costituiscono una conferma indipendente.
