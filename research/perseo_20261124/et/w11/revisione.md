# W11 · Revisione indipendente dei calcoli

Il vantaggio osservato su TR viene soprattutto dalla possibilità di scegliere E0414 nei 14 mesi in cui il vincolo rigido escludeva tutti e quattro i percorsi storici. Anche il selettore che ignora il drawdown sceglie E0414 per ciascuno di quei mesi. La prova distingue quindi il costo del veto dal beneficio della penalità.

## 1 · Scelte e controllo contabile

Eseguire `python -B W11/revisione.py` dalla radice dopo avere ripristinato gli input e generato gli esiti. La verifica parte dai saldi interni di W10 e dal giornale degli ordini di W11. Usa solo NumPy e pandas. Non importa il selettore o il simulatore del progetto.

Per ogni scadenza ho moltiplicato il capitale interno per il minore tra 1 e (1−D)/(1−D₀), elevato alla potenza della penalità. Per la sensibilità annualizzata l'esponente equivale agli anni trascorsi. Il metodo conferma tutte le 1.224 scelte dei dodici selettori. Il limite di osservazione corrisponde alla prima apertura del mese precedente. Anche i movimenti del riferimento e dei due selettori rigidi coincidono con W10 nei sette scenari.

| Area | Scelte | Conti | Movimenti | Stop | Mesi con veto su tutti gli storici |
|---|---:|---:|---:|---:|---:|
| TR | 408 | 105 | 23.622 | 3.132 | 14 |
| USA | 408 | 91 | 17.342 | 2.566 | 9 |
| EU | 408 | 91 | 11.624 | 416 | 34 |

Ho ricostruito la cassa dalle compravendite e dalle spese, le consistenze dalle variazioni di quantità e il patrimonio a ogni apertura includendo su TR i dividendi lordi separati. Verificati anche disponibilità di cassa, quantità intere, date, prezzi, soglie e attivazione degli stop, tetto agli acquisti negli scenari previsti, CAGR e massimo calo. Lo scarto assoluto massimo sul patrimonio è inferiore a 3 × 10⁻¹¹ in valuta locale. La verifica parte dagli ordini generati e dalle serie archiviate. Restano da provare l'eseguibilità degli ordini e la disponibilità originaria dell'universo e dei dati.

## 2 · Beneficio incrementale e incertezza

Su TR i selettori estesi graduale e libero differiscono solo in cinque scelte su 34. La penalità riduce il massimo calo dal 27,70% al 26,12% nella base. Produce un CAGR inferiore al libero in tutti e sette gli scenari. Con il tetto di volume e nello stress combinato peggiora anche il massimo calo. Negli USA e in EU il graduale peggiora il calo rispetto al rigido e a Ridge nella base. La preferenza di ricerca prevista nel piano è quindi circoscritta a TR rispetto ai due riferimenti, senza prova di superiorità sul libero.

Ho ricalcolato i rendimenti mensili dai patrimoni e i ricampionamenti tramite frequenze dei mesi estratti. Il quantile simultaneo al 95% è 3,04687 su 16 confronti con variabilità positiva. Gli altri due sono identità sul campione. Nessuna delle 18 bande è interamente positiva. Su TR la differenza annua tra esteso graduale e rigido è +48,78 punti, con banda da −52,69 a +150,24. Contro il libero il risultato è −0,35 punti, da −10,47 a +9,78.

I 34 mesi consentono solo cinque blocchi interi disgiunti da sei mesi. Le bande descrivono i percorsi osservati condizionatamente alla selezione e alle strategie predisposte. Non incorporano l'intera ricerca pregressa o la ripetizione della selezione dentro ogni campione. Le varianti sui 14 mesi identificati in W10 sono diagnostiche. Usarle come regola futura richiederebbe un criterio osservabile prima della decisione.

## 3 · Vincolo operativo

Nel conto esteso graduale TR di base, il 2 luglio 2026 l'acquisto è pari a 2.079 quote su 360 scambiate. Il 4 agosto la vendita è di 2.079 su 1.873. Il 30 ottobre lo stop vende 6.745 su 4.365. Nello stress combinato il massimo scende al 26,42% del volume giornaliero. Questi confronti riguardano il mercato di riferimento e non misurano il denaro e la lettera raggiungibili sul broker. Il tetto limita gli acquisti e lascia integrali le uscite. L'esecuzione simultanea all'apertura resta un'ipotesi.
