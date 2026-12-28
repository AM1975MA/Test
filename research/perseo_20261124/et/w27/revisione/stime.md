# W27 · Controprova del walk-forward annidato

Il [piano depositato](https://github.com/AM1975MA/Test/blob/32123121f09e00370bc0f7e49f25985df874b558/research/perseo_20261124/et/w27/PIANO.md) richiede che, per ciascun orizzonte, il modello completo riduca il Brier contro **entrambi** i controlli in tutte e tre le aree, con limiti inferiori simultanei positivi e segni stabili fino al 2025. La verifica indipendente conferma che il criterio fallisce già sulle stime puntuali.

## Ricalcolo

[Programma](stime.py) · [Controlli per area e orizzonte](stime.csv). Eseguire `python -B W27/revisione/stime.py` dalla radice con i file privati. Il calcolo riparte dal pannello di settore e non importa il motore principale. Per ogni esclusione settoriale ricostruisce i confronti relativi, le scadenze ammesse, ciascun fit crescente e le sei ultime validazioni utilizzabili. Con una decomposizione ai valori singolari per ciascun sottoinsieme ristima le 16 varianti e seleziona la penale. Solo dopo legge le previsioni originali per il confronto.

- 93 universi, gennaio 2024–ottobre 2026, 11.291 cali osservati contando le presenze ripetute nei panieri e nei cataloghi. Delle 22.582 coppie evento–orizzonte, 9 hanno meno di sei origini interne utilizzabili. Sono esclusi due casi mensili TR, sei mensili USA e un caso USA a cinque sedute. Restano 22.573 previsioni per specifica e 22.569 esiti osservabili. Mancano quattro esiti TR a cinque sedute.
- Su 361.168 probabilità, scarto massimo assoluto inferiore a 6,8 × 10⁻¹⁵. Concordano tutte le penali, le frequenze, le numerosità del fit esterno, le date massime di maturazione e le sei origini interne. Nessuna discordanza tra i motori alla soglia 0,50. Fra le classificazioni base e completo cambiano 5.234 segni. Sono segnali settoriali, con ripetizioni, senza ordini.
- Minimo 15 mesi distinti di fit esterno. L'ultima validazione dista almeno tre mesi di calendario dall'origine esterna sul mensile, due mesi a cinque sedute. Le righe di stima e validazione escludono il settore obiettivo anche dal calcolo delle medie relative.

## Controprova del giudizio

Riduzione media del Brier sui 30 panieri per area. Un valore positivo favorisce il completo. Stessa ponderazione per settore nel singolo paniere, poi per paniere nel mese e infine per mese utile.

| Area | Mensile contro base | Mensile contro frequenza | 5 sedute contro base | 5 sedute contro frequenza |
|---|---:|---:|---:|---:|
| TR | −0,011430 | −0,021710 | −0,020457 | −0,032118 |
| USA | −0,002289 | −0,007244 | −0,006626 | −0,013645 |
| EU | −0,003527 | −0,011620 | −0,000419 | −0,011764 |

I 24 ordini di inserimento dei blocchi restituiscono la differenza totale con tolleranza 2 × 10⁻¹⁵. Nel controllo con seme distinto 2781 e 10.000 repliche di blocchi circolari di sei mesi sincronizzati, senza ristima, nessuno dei 36 limiti inferiori simultanei al 95% è positivo. L'unico intervallo interamente negativo è quello mensile TR contro la frequenza, da −0,03952 a −0,00390. Le altre bande includono zero. Il campione copre al massimo 34 mesi di calendario.

**Conclusione.** Respinta la candidatura del modello completo. Restano inconclusivi i singoli contributi. La forza relativa mensile ha un contributo medio positivo nelle tre aree, ma fino al 2025 in EU vale −0,000252. F include anche la finestra a 63 sedute assente dalla base e riusa il rendimento a 21. Una prova su date nuove dovrebbe distinguere l'apporto dei livelli a 21 e 63 da quello delle medie degli altri settori. Questa verifica riguarda il calcolo a valle del pannello congelato. Disponibilità storica dei cataloghi, esecuzione e utilità dopo i costi restano fuori dal verdetto.
