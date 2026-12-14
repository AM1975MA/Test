# Perseo · ET20 · Fase relativa e direzione

Aprire il rapporto di sette pagine e la tabella delle 48 occasioni di previsione comune. Le 48 righe sono osservazioni per mercato. Non sono necessariamente mesi distinti e gli ETF possono essere correlati. I file sono per ricerca privata. Nessuna comunicazione esterna o esecuzione di ordini. La decisione ufficiale del progetto resta invariata.

## Risultato e cronologia

Il segnale D di ET19 dipende dal riferimento temporale. Le statistiche I e B eliminano una rotazione fissa per frequenza ma non garantiscono l'invarianza a diversa dinamica o a un filtro non lineare. La prova principale non supera il criterio di ET20. Gli intervalli al 95% della famiglia principale comprendono tutti zero. L'ipotesi sui due titolari è emersa alla lettura della prima verifica. Richiede dati nuovi. Non è lecito stimare un rendimento atteso dal solo numero di previsioni corrette.

Protocollo.md documenta le prove A–D. Precisazioni.md fissa i pesi e il controllo ET19. Estensione_E, F, G e H riportano il motivo e la sequenza dei controlli successivi. Le impronte in BLOCCO sono registrazioni locali, senza validazione temporale di terzi. Il rapporto e gli esempi si riferiscono agli archivi inclusi.

## Riproduzione

Estrarre in una directory nuova. Dalla cartella et20, su Linux x86-64 con Python 3.12.16, g++ con C++17, OpenMP e sha256sum eseguire i comandi seguenti. La replica riscrive risultati e rapporto nella copia. La directory cache è temporanea e viene creata al primo avvio. Il file compilato cubo.so si rigenera dal sorgente.

~~~sh
sha256sum --quiet -c SHA256SUMS
python3 -m pip install -r requirements.txt
sh replica.sh
~~~

Con dipendenze disponibili il calcolo è interamente locale. PDF=0 sh replica.sh salta solo il rapporto. Il PDF impiega Inter oppure DejaVu Sans. Versioni diverse delle librerie e dei caratteri possono variare decimali o impaginazione. Le 47 tabelle nella cartella risultati sono state riprodotte su una seconda copia. Sono inclusi i riscontri su conteggi ET19, barre troncate, esiti sugli ordini ipotetici e una seconda implementazione delle 12 differenze principali. La replica non è una validazione indipendente del segnale.

## Dati e unità

Q, F29 e rettifiche D2 degli archivi privati, fino al 2 novembre 2026 incluso. Lo script estrai.py documenta la derivazione iniziale e il raffronto con ET19. Non è necessario alla replica. La sequenza T00 usa i piani già disponibili, senza ricalcolare la selezione. Le ultime quattro rose europee usano un recupero di archivio in T00. Gli esiti realizzati sono precedenti a imposte e costi salvo la simulazione marginale esplicita. Le rose e i prezzi rettificati non certificano la disponibilità in tempo reale. Prezzi e volumi non validi non sono interpolati.

Le metriche delle tabelle di ricerca sono in frazione. Moltiplicare per 100 per ottenere punti percentuali, per 10.000 per ottenere punti base. Il file dei 48 casi è già in percentuale e usa la virgola decimale. Il mese di apertura è mo. M significa piano successivo per T00 e prima apertura del mese successivo sul pannello. Mezzo sposta entrambe le estremità di dieci sedute. L'orizzonte 21 è in sedute locali. Il pannello parte da 16.564 righe con storia completa USA, 12.830 in Europa e 30.564 su Trade Republic. Queste numerosità precedono i filtri di segnale, direzione e disponibilità del risultato.

## Come leggere i risultati

| Tabelle | Contenuto |
|---|---|
| griglia, copertura, misure | Tutte le osservazioni, incluse lacune, posizioni, trend e misure dei fasori per mercato. D è la parte reale del cambiamento oltre le otto repliche, Im quella immaginaria, Dc compensa il ritardo nominale. Su serie incomplete Dc non ha la medesima interpretazione. |
| piani, annuale, inclinazione, episodi | Coppia, controlli per anno e per periodo. ET19 usa i soli mesi comuni. Prima indica il 2020–21. Dopo indica dal 2022. Tutte indica i piani disponibili localmente. La simulazione usa solo i casi in cui i due segni previsti differiscono, con zero differenziale negli altri. |
| pannello, mensile, epoche, anni | Frequenze di prosecuzione, frenata e inversione. Selezionare sample=base, metric=cont, h=M e i quattro segnali D, I, B, S per le 12 verifiche principali. simlo6 e simhi6 sono i limiti con correzione di Bonferroni. ind indica limiti puntuali. Stretto incrocia anche fascia di intensità e verso a tre sedute. Esterno elimina gli strumenti in rosa nel mese. |
| toni, fase_verifica, impulsi | Errori angolari in gradi, stress di fase costante e variabile, shock su rendimenti t con 5 gradi di libertà. |
| scambio, dettaglio_E, attribuzione, accordo, rischio | Due calendari. B_21 indica componente a 21 stimata insieme agli altri due toni, R21 e V21 le due componenti individuali nella stessa base, X21 l'interazione. Il gruppo discordi confronta solo i casi in cui B_21 e R21 hanno segni diversi. match 0, 1, 2 aggiunge controlli progressivi. Per volup e loss i valori negativi indicano minore frequenza di aumento della volatilità o di una perdita oltre il 5% rispetto al prezzo iniziale a una qualunque apertura. In rischio si aggiunge la classe del rapporto tra volatilità a 21 e 63 sedute, con peso uguale alle classi disponibili per mese. |
| coppia, coppia_dettaglio, previsioni_comuni, trasferimento, coppie_estese | Esito sui titolari e sulle coppie artificiali. Per la lettura proposta richiedere segnali diversi e trend opposti. La previsione comune indica il verso del rendimento medio dei titolari. Non seleziona il migliore dei due. I confronti entro mese richiedono entrambi i gruppi, impossibili con una sola coppia. |
| margine, rotazione, tolleranza, registro | Sensibilità angolare sulla stessa coppia e verifica storica del calcolo a dati troncati. L'angolo di tolleranza non è un intervallo di confidenza. |
| replica, verifica19, verifiche_intervalli, prefissi, conti, incrocio | Riscontri aritmetici, controlli temporali e degli intervalli. |

Gli score B e S hanno periodi 10,5, 21 e 42. Il suffisso 10 in B_10 indica 10,5. Il peso di ciascun tono è il prodotto della concentrazione circolare dei nove fasori ottenuti eliminando un blocco e delle due quantità |z|/√(|z|²+ν²). Il termine ν² è la somma dei quadrati residui per la traccia del blocco inverso di Gram della frequenza, divisa per n−8. Non è una misura calibrata di probabilità. I punteggi non definiti sono omessi. Quando il cambiamento è nullo entro 10⁻¹², il confronto di segno si astiene. Le soglie 0,8, l'accordo fra scale e i periodi alternativi sono controlli diagnostici. Il riferimento di volatilità intragiornaliera è [Rogers e Satchell](https://doi.org/10.1214/aoap/1177005835). Le basi sono documentate in [Higham](https://nhigham.com/2020/07/28/what-is-the-polar-decomposition/).

## Registro prospettico

Il calcolo è separato dagli esiti ed è stato provato su 246 coppie storiche. Dopo la compilazione descritta sopra si può verificare l'esempio locale seguente.

~~~sh
python3 -B codice/osserva.py esempio/barre.csv 2024-03-04 prova_locale.json
~~~

La lettura di riferimento è esempio/lettura.json. Il programma rifiuta una destinazione esistente e barre successive o coincidenti con la data di decisione. Occorrono esattamente le colonne dell'esempio. Usare le ultime 87 date del calendario del mercato, tenere righe vuote sui prezzi mancanti, includere i due slot A e B selezionati prima della decisione e verificare che la data finale sia quella della vigilia di borsa. Il programma controlla l'allineamento ma non possiede un calendario aggiornato autonomamente. Impronte dei dati e dei sorgenti sono incluse nel JSON. Non esiste un collegamento attivo ai mercati.

Ipotesi prospettica, D invariato e nessuna ottimizzazione. Registrare il segno della coppia equiponderata solo con due trend opposti e due D opposti, dichiarando anche tutte le astensioni. Valutare i successivi 24 nuovi piani per mercato una volta sola a esiti maturi. Confrontare con sempre su e la direzione cumulata a tre giorni sugli stessi casi. Tenere traccia di copertura, falsi allarmi, cali mancati, risultati nei due versi e ampiezze. Con pochi episodi il giudizio rimane aperto. Questa è una proposta di ricerca e non attiva automazioni.
