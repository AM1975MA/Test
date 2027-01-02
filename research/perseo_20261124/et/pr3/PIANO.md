# ETF-PR3 · G6B come base di sviluppo

2 gennaio 2027 · chat ETF, mandato «Ok procedi con G6B come base di sviluppo». Revisione iniziale fe1c676819c0a8412377e6d00acfcde74016d785. Il mandato sostituisce la preferenza di sviluppo di PR2. F13 Z resta il controllo storico. Nessun aggiornamento di produzione o ordine. RD-01 resta separata.

1. Portare sopra zero il rendimento composto dei 22 mesi difficili. Esporre anche quanti sono positivi e il cambiamento rispetto a G6B.
2. Battere G6B sui 47 rimanenti. Si misura anche la tenuta togliendo a entrambe le curve i tre mesi di maggior vantaggio relativo in ciascun gruppo.
3. Accettare una piccola perdita sui 13 solo se ampiamente compensata. Ipotesi della prova, non soglia impartita dall’utente. Il rapporto tra i fattori composti candidato/G6B sui 13 deve essere almeno 0,98. Se inferiore a uno, il guadagno logaritmico sui 69 deve coprire almeno tre volte la perdita logaritmica sui 13. Saldo complessivo superiore. Mostrare anche 1%, 3% e 5%, peggior differenza mensile e calo massimo. Tutte le condizioni principali insieme su TR FULL sia c1 sia c2. Segnalare anche eventuali arretramenti a 22 già positivi e sui rischi.

## Congelamento

Dal 2 gennaio 2020 all’apertura del 2 novembre 2026. Stessi 82 mesi di PR2. I 13 con H TR c1 almeno al 10%, i 22 da gennaio 2022 a novembre 2023 escluso luglio 2022, gli altri 47. Etichette retrospettive solo per misurare. 10.000 unità, intere, oneri prima delle imposte. Prima o seconda apertura, limite 10% su mediana storica e volume, 1 per eseguito più 15 punti base, scarto sulle uscite protette 10 punti base. Anche limite 1% con oneri invariati (v) o 30 e 50 punti base (s). Stessi vincoli, dati e motore di PR2, originali G8 e G9. Una sola regola per TR, USA ed EU, separati. Per area un catalogo completo e 30 sottoinsiemi sovrapposti, 15 coppie complementari. Nessuna inferenza da 90 repliche indipendenti.

## Sequenza

A. Riprodurre G6B di PR2 e su Z le attese già congelate di G8-RQ e G9-F. Riscontro C++ e Python sui cataloghi completi, conti storici ed eseguiti. Verificare che il rinvio valga solo per esposizioni esistenti, senza incremento. G6B rimappa 0, 25, 50, 75% di indice di Z in 0, 0, 75, 100% entro il budget. Le uscite protette restano attive.

B. Sei alternative accoppiate a G6B. Applicare separatamente RQ e F alle sostituzioni per al più cinque sedute, senza riaddestrare i segnali derivati da Z. G9 diretto come confronto aggressivo. Una leva di costo K distinta dalla fascia percentuale G3. Su posizioni già aperte evitare soltanto gli incrementi il cui nozionale previsto al prezzo precedente paga più di fisso che di proporzionale alla tariffa base (1 / 0,0015). Non frenare vendite e nuovi ingressi. Provarla sola e con RQ o F. Nessuna griglia. Placebo di RQ e F con verdetto della sostituzione precedente nel medesimo catalogo. Ricalcolo integrale degli ordini. Identificare i percorsi duplicati.

C. Concentrazione, stabilità sui ritardi, volumi, attriti, aree e sottoinsiemi. Confronto appaiato a blocchi circolari di sei mesi sulle 82 date, 4.999 estrazioni, seme 20270102, famiglia delle sei alternative su entrambi i ritardi, intervalli simultanei sul vantaggio logaritmico totale. Controllo TradingCalc su rendimenti giornalieri netti anonimi. Diagnosi per singolo rinvio su TR FULL di RQ e F, escludendone uno alla volta con ricalcolo. Nessuna promozione automatica. Avanzare solo come ipotesi e distinguere il risultato storico da una conferma su date future.
