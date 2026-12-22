# Perseo · ET203 · Quando usare la prevedibilità per sostituire un ETF

22 dicembre 2026 · [Piano antecedente](PIANO.md) · [Scelte indipendenti](SCELTE.md) · [Revisione del conto](REVISIONE.md) · [Replica](RIPRISTINO.md) · [ET202B](../et202b/README.md)

**Decisione.** Approfondire C su TR mantenendo A come controllo di X. Sul conto prudente C ha il CAGR più alto del catalogo, migliora 76 panieri su 90 e richiede una quota del volume giornaliero inferiore ad A e D nel caso peggiore. B resta il confronto per il rendimento mediano e D per il rischio. La superiorità di C su B non è dimostrata. Nessuna promozione operativa. UNICA rimane il riferimento del progetto, non rivalutato in ET203.

## 1. Che cosa abbiamo isolato?

A riproduce X. B è la lista settimanale di ET202B, con scelta dei titolari e veto per gli acquisti. Q impone solo i requisiti corretti di qualità dei dati di B. Le tre versioni usano gli stessi segnali globali. A e B replicano le scelte e i saldi di ET202B. Con Q la coppia del catalogo TR rimane invariata rispetto ad A. Su P il CAGR sale di 0,36 punti contro i 5,10 di B. B supera Q su 75 panieri. [Confronti diretti](out/diretti.csv)

## 2. C preserva i titolari?

A decide quando cambiare ciascun posto. C sceglie il primo candidato ammesso tra la proposta di A e le alternative compatibili secondo l’ordine originale. Il titolare scelto resta associato al codice di A finché A lo riconferma, anche se cambia lato. L’associazione segue i piani, non il possesso dopo eseguiti e stop. Nessun veto sui successivi incrementi e rientri tecnici. Gli avvisi e le protezioni restano attivi. C modifica 19 dei 64 ingressi sul catalogo TR, conserva le 22 conferme e differisce da A in 20 dei 43 piani. Nessuna deroga per mancanza di candidati. [Piani](out/scelte_piani.csv)

## 3. D seleziona meglio?

D preferisce il secondo candidato compatibile se il primo è fuori lista e il secondo dentro. Modifica 10 ingressi. C e D cambiano coppia in 41 piani su 43, come A. Su TR il confronto lordo a 20 sedute fra sostituto e proposta di A dà −0,05 punti medi per C, 9 successi su 19, e +1,22 per D, 5 su 10. D scende a −2,24 senza il singolo episodio del 2 aprile 2026. La mediana di D è −0,60 punti. Tenere separati esiti dei singoli ETF e risultati dei conti. [Esiti](out/scelte_esiti.csv) · [Sensibilità](out/scelte_sensibilita.csv)

## 4. Quanto arriva al portafoglio?

Storico comune 2 gennaio 2024 – 2 novembre 2026, 34 mesi. Simulazioni in euro, capitale iniziale 10.000, quote intere e distribuzioni lorde separate. Dopo attriti e prima delle imposte. L limita gli acquisti al 5% del volume mediano precedente, P all’1% con maggiorazione sulle vendite grandi. Le mediane sono differenze di CAGR appaiate contro A. [Metriche](out/metriche.csv) · [Stress](out/audit_soglie.csv)

| X | CAGR L | CAGR P | Calo P | Sharpe P | Sortino P | Panieri migliori L / P | Mediana L / P in punti |
|---|---:|---:|---:|---:|---:|---:|---:|
| A · controllo | 72,99% | 57,63% | 17,13% | 1,738 | 5,561 | — | — |
| B · lista | 70,67% | 62,74% | 17,11% | 1,706 | 4,943 | 63 / 77 | +6,07 / +7,26 |
| C · sostituzioni | 72,02% | 64,43% | 17,14% | 1,811 | 5,865 | 61 / 76 | +6,54 / +6,88 |
| D · conferma | 74,26% | 63,98% | 17,09% | 1,817 | 5,949 | 58 / 60 | +2,57 / +2,75 |
| Q · controllo dati | 72,94% | 57,99% | 17,13% | 1,715 | 5,366 | 59 / 70 | +0,54 / +0,39 |

Su P, C supera B di 1,70 punti sul catalogo e in 48 panieri su 90, con differenza mediana di +0,13 punti. C supera D in 77 panieri su 90. Nel conto L prevale D sul catalogo. Il 3 giugno 2025 le quantità assolute aggregate per titolo e seduta di A e D su L raggiungono il 193,4% e il 177,3% del volume giornaliero Xetra. Il massimo di C su L è 37,9%, su P 7,6% contro 38,4% di A e D. [Volumi](out/audit_volumi.csv)

**Parità sul catalogo.** Riscalature diagnostiche distinte al minimo comune giornaliero. Si misura l’esposizione dopo gli ordini di apertura e prima degli stop, oppure il rischio stimato sui rendimenti delle 63 sedute precedenti dopo un minimo di 20. Si scalano i rendimenti netti, senza leva o costi aggiuntivi. Su P C contro A guadagna 7,44 punti a esposizione comparabile. Sulle stesse 700 sedute passa da +6,98 senza riscalatura a −2,14 a rischio stimato comparabile. D a pari rischio stimato perde 0,39 punti. Il rischio realizzato può ancora differire. [Parità](out/parita.csv) · [Date comuni](out/stesse_date.csv)

**Diagnosi aggiuntiva.** Sui 90 panieri P il confronto C contro A passa da 73 migliori sulle 700 sedute a 45 a pari rischio stimato. Mediana da +6,03 a +0,02 punti. D arriva a 39 migliori e B a 50. Con finestre di rischio 21 e 126 su P, C resta sotto A sul catalogo e vince su 61 e 41 panieri. Q a 63 sedute guadagna 2,22 punti sul catalogo ma il saldo relativo cumulato scende a −0,07% neutralizzando marzo–giugno 2026, intervallo scelto a posteriori per la concentrazione delle differenze. [Panieri](out/panieri_parita.csv) · [Finestre](out/finestre_rischio.csv) · [Omissione diagnostica](out/senza_marzo_giugno.csv)

## 5. Che cosa manca?

Sul catalogo P, C e D superano tutti i criteri economici salvo la concentrazione. C guadagna il 12,71% cumulato rispetto ad A. Togliendo novembre 2025 resta +3,08%, togliendo anche gennaio 2026 scende a −3,65% e senza aprile 2026 arriva a −9,09%. Per D la sequenza è +11,84%, +2,31%, −3,47%, −5,65%. Omissioni sui fattori di crescita mensili, a decisioni fissate. Se si tolgono a ciascun paniere i suoi mesi favorevoli, solo 11/90 con C e 4/90 con D superano tutte le soglie su P. Le 48 bande simultanee a blocchi di 3, 6 e 12 mesi comprendono zero. [Mesi comuni](out/mesi_comuni.csv) · [Bande](out/bande.csv)

Nel controllo frazionario D2 C contro A migliora 67 panieri su 90 TR, 46 EU e 12 USA. Scarti sul catalogo −1,68, +0,45 e −31,37 punti rispettivamente. Trasferibilità insufficiente. I panieri condividono periodi e strumenti. Catalogo retrospettivo, nessuna verifica di negoziabilità storica puntuale o esecuzione reale Trade Republic.

**Condizione di riesame.** Congelare A, B, C e D prima delle prossime osservazioni. Su date nuove verificare se C conserva il vantaggio con rischio comparabile e uscite effettivamente realizzabili. Nessun avvio automatico.
