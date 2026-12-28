# W24 · Origini delle proposte storiche

Per le quattro proposte storiche che entrano nel voto comune, la selezione con filtro di cluster alimenta H_UNICA, H_E0013 e H_E0414. Quella senza filtro alimenta H_S11. Nei file W19 queste selezioni sono chiamate D e NO_CLUSTER. La prima va distinta dal portafoglio aggregato D di W20–W24. Le nove proposte Ridge ricalcolano la graduatoria direttamente sulle barre del gruppo.

## Come arrivano i segnali al voto

- **U109.** Abbiamo ricostruito i piani da M5, selezione regionale, scambi archiviati e barre di F29. Il confronto con le coppie iniziali in ET12 e le date di disponibilità coincide per 194 decisioni da gennaio 2022 a ottobre 2026, 78 su TR e 58 su ciascuno degli altri due mercati. Su TR sono comprese 20 decisioni aggiuntive rispetto alle 58 mensili. La verifica ricostruisce i pesi di origine e riscontra gli scambi registrati. I nomi di partenza rimangono quelli forniti da M5. La catena di selezione a monte richiederebbe fra l'altro i portafogli U90 e le proposte U94.
- **F7.** Dalle previsioni M6 già calcolate abbiamo rigenerato le proposte DD0, il confronto con U109, la calibrazione e i controlli di ammissione. Il ricalcolo separato della correzione media e della frequenza di successo esclude tutti gli esiti con data finale nel mese della decisione o successiva. Le quattro sostituzioni F7 coincidono con ET12, tutte su TR, due nel 2022–23 e due nel 2024–26. La calibrazione originaria usa sia l'area sia il campione comune. Un cambio accettato sul catalogo può essere successivamente bloccato nel gruppo. [Piani e passaggi](origini.csv)
- **U76.** Abbiamo controllato la data della seduta e quella del punteggio rispetto alla prima decisione di ciascun mese, anche quando il piano viene poi riutilizzato. Per le 7.952 righe EU che conservavano la sola seduta locale, il riepilogo di calendario F29 fornisce la data mensile del punteggio. Nessuna violazione nelle 92.434 righe ammesse, contate una volta per strumento e mese. A parità di ammissibilità, l'ordinamento dei punteggi U40 riporta senza differenze 74.539 ranghi su TR e 7.952 in EU. Le 9.943 righe restanti includono tutte le 4.292 USA, 5.189 TR e 462 EU. Per queste abbiamo controllato le date e la coerenza con l'ordine archiviato. [Copertura dei ranghi](ranghi.csv)

La verifica sui campi data non certifica l'orario originale di ricezione, la formazione dei punteggi U40 o delle previsioni M6, né il catalogo storico disponibile a quella data.

## Quanto dipende dalle priorità esterne?

Per ciascuna delle 30 metà per area abbiamo confrontato la ricostruzione delle due selezioni storiche con le matrici W19, inclusi i pesi e lo stato giornaliero. Le identità finali appartengono al gruppo. La tabella riporta le sole decisioni dal 2024 a ottobre 2026. Si conta una formazione per piano e gruppo, compresi gli aggiornamenti inframensili di TR.

| Area | Formazioni | Almeno una priorità U109 esterna | Entrambe esterne | Coppia diversa senza priorità, con filtro di cluster | Coppia diversa senza priorità, senza filtro |
|---|---:|---:|---:|---:|---:|
| TR | 1.290 | 958 | 332 | 703 | 716 |
| USA | 1.020 | 737 | 283 | 409 | 428 |
| EU | 1.020 | 797 | 223 | 466 | 473 |

1. **Ammissibilità.** Per il criterio di copertura ET119 ricalcoliamo le giornate valide sulle sole linee del gruppo con posizione positiva nella lista archiviata, applicando la soglia originaria di dieci quotazioni. Una linea richiede almeno 42 rendimenti validi su 63 e 14 su 21. Su TR cambia almeno un giorno in 105 formazioni e la lista degli ammessi in 11. Nessuna variazione di coppia, peso o riserva. Zero variazioni in USA ed EU e nessuna astensione. Questo controllo mantiene la definizione archiviata delle posizioni positive.
2. **Priorità e sostituzioni.** In un controllo separato togliamo entrambe le priorità U109 e il possibile scambio F7. Entrambi i posti vengono riempiti con la regola di ripiego W19 sul gruppo, ordinando per rango U76 e usando, in subordine, il controvalore e l'indice. Restano fermi calendario, ammissibilità originale, vincolo di famiglia e variante di cluster. Una coppia semplicemente invertita conta come identica. Su TR il 54,5% delle formazioni con filtro cambia coppia. Questo misura la sensibilità alla rimozione dell'intero segnale, incluse le priorità interne. Non quantifica l'effetto esclusivo dei titoli esterni. Sulle 60 occasioni F7 in TR, pari a due date per 30 gruppi, la sostituzione è stata recepita in cinque piani per variante e nei restanti 55 almeno una delle identità richieste era esterna.
3. **Perimetro.** Questi conteggi riguardano le proposte storiche prima dell'aggregazione. I due tipi di piano si sovrappongono e le metà non rappresentano campioni indipendenti. Nessun rendimento viene attribuito alle due modifiche diagnostiche. Per stabilire l'indipendenza completa occorre rigenerare anche le priorità M5 e le previsioni M6 senza titoli complementari, ricontrollare le ammissioni, gli allarmi comuni e gli orari delle fonti. [Dettaglio, anche 2022–23 e cataloghi](meta.csv)

## Replica

Dalla radice di replica dopo la preparazione W21 eseguire `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B W24/origini.py`. Il programma genera i tre CSV accanto allo script. Usa la copia F29 inclusa negli input per importare soltanto le funzioni storiche richieste. Richiede gli archivi privati del progetto e non esporta prezzi o identità dei titoli.
