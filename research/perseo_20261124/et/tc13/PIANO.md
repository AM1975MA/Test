# TC13 · Rientrare in Z senza dipendere da una singola seduta

1 gennaio 2027 · Perseo ETF. Seguito di TC12R, revisione 442dff00b1cdd8bd808a3d224ed249cadc083579. Piano per TR, USA ed EU prima dei calcoli TC13. Storico già esplorato. Z e I150 restano invariati. Obiettivo richiesto, tutelare ogni picco anche con due sedute di ritardo senza peggiorare gli ordinari.

## Riferimenti e criterio

Replica del conto continuo TC11 e TC12 da 10.000 € il 2 aprile 2024 al 2 novembre 2026. Decisioni per i 22 mesi da gennaio 2025 a ottobre 2026. Stessi sette archivi e motore TC09, quote intere, commissione 1 locale e 15 pb per lato, limite ai volumi 10%, scarto stop 10 pb in c1/c2, rispettivamente una e due sedute. In s1/s2 30 pb, 1%, 50 pb. Euro prima di imposte, conversioni a pagamento e liquidazione. A ogni chiusura solo informazioni disponibili. Ritorno al piano Z corrente senza azzerare il conto.

Picco se il mese di Z c1 rende almeno +10% in euro. Confronto con Z del medesimo scenario. Richiedere saldo e composto degli ordinari superiori a Z, composto dei picchi e ciascun singolo evento almeno pari. Soglia puramente numerica 1e-10 log. Richiedere anche che gli ordinari non peggiorino rispetto a F8M con identico ingresso. Distinguere il confronto con F8M originale TR e con i riferimenti locali. Mostrare anche quanti singoli ordinari arretrano. Valutare c2 e s2 assieme, poi tutti e quattro. Senza eventi il test resta indeterminato. Controlli su calendario proprio, unione degli eventi, soglia +5% e peggior scarto. Le etichette servono solo alla verifica.

## Regole

Applicare nei tre mercati F_PC di TC12 (PC se la continuità ponderata di Z a 21 sedute, F, è non positiva), SoloP_A (secondo ETF senza allarme TC10) e T_A (secondo ETF se disponibile). Includere il controllo F_A. Priorità a F_PC, già promettente in TR e EU. Confronti F7M, F8M e F9M alla prima F positiva da 7, 8 o 9 segnali, e ritorno non oltre due segnali prima di fine mese per tutte le regole.

- TC13A. Dalla prima chiusura successiva usare conferma di F positiva in due delle ultime tre chiusure oppure due voti tra F positiva, rendimento a 5 sedute di Z positivo e vantaggio a 5 su alternativa. Provare anche persistenza, unanimità e recupero rapido a 3 sedute. Nessun minimo di otto.
- TC13B. Ripristino graduale della selezione Z in tre quote tra 6, 8 e 10 segnali alla prima F positiva, oppure senza data centrale seguendo conferme successive del recupero. Ulteriore controllo con ripristino del primo ETF prima del secondo. Simulare un solo conto con ordini realizzabili, nessuna media dei rendimenti. Spostare l'intera finestra di un segnale in ciascun senso.
- TC13C. Limitare i cambi se Z è già in ripresa a 5 sedute o se la coppia alternativa non conferma maggiore continuità alla vigilia. Distinguere effetto del filtro e della data di rientro. Escludere come successi le semplici repliche di Z.

## Diagnosi e controlli

Confrontare dispersione del composto e peggior evento spostando il rientro di un segnale, effetti di trascinamento degli ordini, 21 età della rosa, anni distinti, omissioni, stallo e calo massimo. Controlli primari su F_PC e rientri per conferma, voti e scaglioni. Distinguere ogni estensione scelta dopo i risultati. Per l'incertezza usare blocchi di 42 e 126 sedute. Controllare cassa, costi, capienza, replica TC12, andamento dei segnali a prefisso troncato e indicatori TradingCalc su rendimenti anonimi. Conservare codice e sintesi in Test, dati, movimenti e dettagli di replica in privato. Nessuna validazione indipendente o modifica operativa.
