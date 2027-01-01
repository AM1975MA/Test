# Perseo ETF · KR13–KR17 · Esposizione e regime

**ETF-KR13 · Regime di mercato · Piano del 1° gennaio 2027.** Su richiesta di proseguire KR12, testare il segno della media delle previsioni Kronos a 21 sedute come regolatore dell’esposizione di Z e I150. [Origine KR12](https://github.com/AM1975MA/Test/blob/b89ad819abc29b759f8219dc179162207a6ddafe/research/perseo_20261124/et/kronos/README.md) e [conti TC10](https://github.com/AM1975MA/Test/blob/518db5017d9ea72eea8df7d2e8b83dde80189dad/research/perseo_20261124/et/tc10/README.md). Calendari allineati per data locale. 123/121/119 origini TR/USA/EU, ultime quattro per area con calendario futuro incompleto. Usare l’ultimo dato disponibile entro cinque sedute a fine mese, da giugno 2024 a settembre 2026. Per il mese successivo mantenere il piano oppure ridurlo al 75% se il segno è negativo. Nessun segnale lascia il piano invariato. Confronti con regola di inversione a 21 sedute, quota fissa e taglio al 50%. Simulare c1, c2, s1, s2 da 10.000 € come in TC10. Nessun cambiamento operativo.

## Criteri fissati prima di simulare

La linea primaria è Z e quella di controllo è I150. Inizio del conto al 2 aprile 2024. Misurazione sulla ricchezza del conto dalla prima apertura di luglio 2024 alla prima di novembre 2026. Stessa quota sulle due componenti, esclusa la leva aggiuntiva. Non aumentare oltre il piano. Segnali dal calendario disponibile, senza richiedere la presenza dell'esito. Confrontare con il segno opposto al rendimento medio passato, un'esposizione fissa dell'87,5% e una fissa con la stessa media dei moltiplicatori decisi, quest’ultima solo diagnostica ex post. Verificare anche la direzione del rendimento di Z contro la previsione su ogni origine a 21 sedute e al calendario mensile. Non ottimizzare.

Conservare il saldo, rendimento composto, massimo calo da picco e durata sotto massimo, mesi ordinari e forti (Z c1 almeno +10% in euro), tre mesi migliori di Z c1, turnover ed eseguiti. La condizione di interesse economico in ciascuna area è migliorare rendimento totale e ordinari in c1 senza peggiorare calo massimo o composto dei forti. In assenza di forti usare i tre migliori come controllo. Per una conclusione comune servono anche vantaggio contro inversione, consistenza in c2, s1, s2, intervalli simultanei positivi per il guadagno medio logaritmico rispetto a base e inversione nei tre mercati. Bootstrap circolare mensile appaiato di blocchi da 2 e 4 mesi, 9.999 repliche. Verificare separatamente il periodo dal dicembre 2025 dopo la pubblicazione dei pesi e la dipendenza dalla scelta della data di decisione. Controllo della stabilità su due metà delle otto traiettorie.

I dati sono già stati esaminati. Il conto non permette di validare la stagnazione completa 2022–24. Solo una ripetizione su date nuove, con prezzi e piani coerenti, può dare conferma. Nessuna decisione reale delegata.

## Archivi privati

- Perseo_Kronos.zip SHA-256 957666d8d89f0fdc7af99afdf0b95b8d58f437918c36d875fa1f4cff513611ae
- Perseo_TC10_replica.zip SHA-256 9e3aa6f2663228b77447900e5b9d4f55354a37fa52f2357dd2af9f868ceacc64
- Archivi originali per il motore X3 secondo le impronte di TC09.
