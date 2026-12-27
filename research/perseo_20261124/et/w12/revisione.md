# W12 · Verifica indipendente dei risultati

27 dicembre 2026. La verifica riguarda i dati con le impronte di W11 e le scelte della griglia dichiarata. Il controllo principale con `python W12/revisione.py` ricostruisce le selezioni dai saldi interni W10 e il patrimonio giornaliero dai movimenti, senza importare il selettore o il simulatore.

| Area | Scelte | Conti | Movimenti | Stop | Distanza minima esito Ridge–esecuzione |
|---|---:|---:|---:|---:|---:|
| TR | 612 | 161 | 31.659 | 3.315 | 18 sedute |
| USA | 612 | 161 | 28.961 | 3.865 | 17 sedute |
| EU | 612 | 161 | 21.024 | 741 | 18 sedute |

Confermate tutte le esclusioni, le scadenze di selezione e le date dei 12 aggiornamenti trimestrali S11. Corrispondono i controlli fissi W10 e i selettori completi W11. Riconciliati prezzi, stop, commissioni, limiti sugli acquisti, quote intere, dividendi, rendimenti mensili, CAGR e perdite massime. Scarto massimo giornaliero inferiore a 0,00000000003 in valuta locale. Per le 102 classificazioni di fase entrambi gli estremi del benchmark a 63 sedute hanno un’osservazione valida secondo la maschera dei dati.

Ricalcolate le bande dai patrimoni con frequenze dei mesi estratti. Il quantile simultaneo è 2,86698. Dodici bande includono zero e tre hanno ampiezza nulla perché coincidono le curve osservate. Questo non prova equivalenza futura. L’indicatore di shock è sempre abilitato per H_E0414 e disabilitato per H_S11. Le configurazioni complete differiscono quindi ogni giorno anche quando titoli e pesi coincidono.

## Supplemento esplorativo

In una verifica separata, applicando le stesse formule contabili ai registri supplementari, sono state confermate 306 scelte, 63 conti, 13.486 movimenti e 1.686 stop. Il graduale locale a nove strategie replica W11. Riconciliati dalle curve i nove confronti di contributo annuale, anche togliendo il 2025 o i tre mesi più favorevoli. Questi controlli aggiuntivi, eseguiti dopo il primo risultato, restano fuori dalle bande programmate.

## Portata

La verifica non ricostruisce autonomamente l’origine delle strategie, la disponibilità storica del catalogo, ogni segnale a monte o le effettive condizioni di esecuzione. Gli stessi 34 mesi sono già stati esaminati. I mesi con benchmark non positivo sono solo sei su TR e cinque ciascuno su USA ed EU. La verifica contabile e temporale non certifica superiorità strutturale.
