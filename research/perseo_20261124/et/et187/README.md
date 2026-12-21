# Perseo · ET187 · Quando è utile intervenire tra due piani?

**21 dicembre 2026 · Esito della prova storica.** Conserverei il riesame settimanale come osservazione. Lascerei invariati il piano mensile e gli stop giornalieri. Il test principale ottiene un CAGR mediano del **52,25% contro il 52,29%** del modello di partenza. La pista più interessante da verificare su date nuove è un piccolo spostamento tra i due ETF già presenti quando manca almeno una settimana al cambio del mese.

La prova copre 34 mesi, dal 2 gennaio 2024 all'apertura del 2 novembre 2026. Priorità ai 90 panieri di verifica Trade Republic (TR). Altri 90 USA e 90 EU servono da controllo. I tre cataloghi interi sono conti distinti. I rendimenti sono simulati al netto dei costi ipotizzati, prima delle imposte. I panieri condividono titoli e date. Lo storico è già stato usato per altre prove.

[Piano iniziale](PIANO.md) · [Incroci](INCROCI.md) · [Calendario](ORIZZONTE.md) · [Revisione](REVISIONE.md) · [Riproduzione](DATI.md) · [Nuove osservazioni](AVANTI.md)

## 1. La prova principale

DIN applica i pesi dinamici di ET185 alle date di piano. Su TR ci sono 34 primi piani del mese, 9 aggiornamenti e **143 letture settimanali aggiuntive per conto**. Quando le due date coincidono prevale il piano. I segnali usano soltanto informazioni disponibili alla chiusura precedente. La graduatoria degli ETF resta quella del piano.

La difesa dimezza temporaneamente l'esposizione. L'opportunità sposta il peso fino a due terzi sul titolare favorito, se la coppia è attiva, senza aumentare il totale. L'obiettivo del segnale è riconoscere a cinque sedute un ETF positivo con almeno tre punti di vantaggio sull'altro. La difesa ha precedenza. Vale al massimo una modifica ogni 20 sedute, per cinque sedute o fino al prossimo piano se precedente. Restano attivi stop e blocchi di rientro.

| Regola sui 90 panieri TR | CAGR mediano | Scarto da DIN in punti | Meglio di DIN | Modifiche mediane | Perdita massima P90 |
|:---|---:|---:|---:|---:|---:|
| DIN · Nessuna modifica extra | 52,29% | — | — | 0 | 29,70% |
| R · Difesa ET186 | 51,28% | −1,01 | 13 | 6 | 29,02% |
| O · Opportunità ET186 | 52,58% | +0,29 | 70 | 6 | 29,70% |
| X · R e O | 50,74% | −1,56 | 19 | 10 | 29,63% |
| P · Difesa con persistenza | 52,69% | +0,39 | 46 | 4 | 29,45% |
| N · Difesa con beneficio stimato positivo | 51,92% | −0,37 | 0 | 0 | 29,70% |
| RP · Entrambi i filtri difensivi | 51,92% | −0,37 | 0 | 0 | 29,70% |
| ON · Opportunità con beneficio stimato positivo | 52,32% | +0,02 | 14 | 0 | 29,70% |
| **C · RP e O, prova principale** | **52,25%** | **−0,04** | **56** | **7** | **29,70%** |
| CN · RP e ON | 52,11% | −0,19 | 10 | 1 | 29,70% |

Il CAGR è il rendimento composto annualizzato. Gli scarti sono differenze tra mediane calcolate prima dell'arrotondamento. P90 è il 90° percentile tra i conti della perdita massima dal picco, misurata alle aperture. Una modifica può comportare più ordini, incluso il ripristino.

C migliora 56 conti su 90 e la mediana delle differenze individuali è +0,28 punti. La differenza fra i CAGR mediani resta −0,04 punti, con banda simultanea al 95% da −4,79 a +4,70. Rispetto alle sole opportunità O, aggiungere RP peggiora 39 conti e lascia invariati gli altri 51 nello scenario base. Completando poi le 15 combinazioni possibili, P insieme a O arriva al 52,28%, con 47 vittorie su 90.

[Conti](out/economia.csv.gz) · [Frequenze](out/attivita.csv) · [Bande principali](out/bande_conto.csv) · [Incroci aggiuntivi](extra/scarti.csv)

## 2. Il rischio di un rimbalzo

Consideriamo un calo di almeno il 3% dall'apertura di osservazione in una delle cinque aperture successive sul conto DIN già protetto. Lo chiamiamo persistente solo se la perdita è ancora almeno del 3% alla quinta. Su 12.870 osservazioni conto per data si possono valutare 12.189 previsioni. Ci sono 2.452 cali e 1.714 perdite persistenti. Uno stesso ribasso di mercato può interessare molti panieri.

| Segnale TR | Avvisi | Date | Persistenti | Transitori | Nessun calo del 3% | Precisione | Quota dei persistenti rilevati |
|:---|---:|---:|---:|---:|---:|---:|---:|
| R · Rischio iniziale | 1.236 | 43 | 308 | 121 | 807 | 24,9% | 18,0% |
| P · Filtro di persistenza | 361 | 23 | 134 | 13 | 214 | 37,1% | 7,8% |
| RP · Anche beneficio previsto positivo | 50 | 5 | 0 | 0 | 50 | 0,0% | 0,0% |

**P riduce i falsi allarmi, ma lascia passare 1.580 perdite persistenti su 1.714.** Dei 147 casi P in cui il calo si verifica, 134 persistono. Quel 91,2% è condizionato all'avvenuto ribasso. La precisione prima di conoscerne l'esito è 134 su 361. Anche l'errore delle probabilità condizionali, misurato dal punteggio di Brier, peggiora da 0,2276 per la frequenza storica a 0,2387 per il modello. Valori inferiori indicano maggiore accuratezza.

I 121 ribassi transitori segnalati da R includono 83 recuperi integrali, 63 dei quali il 14 aprile 2025. P esclude tutti gli 83. Il filtro RP è troppo selettivo su questo campione. Le 47 difese effettive della combinazione C risalgono tutte al 29 gennaio e 26 febbraio 2024.

[Ribassi](out/rischio.csv) · [Errori delle probabilità](out/errori.csv) · [Confronto a pari numero di avvisi](extra/pari_numero.csv)

## 3. Quanto costa uscire e rientrare?

Per ogni data e conto si riparte dallo stesso DIN e si simula una sola variazione. Si misura lo scarto logaritmico netto fino all'apertura successiva al ripristino, includendo il rientro. Un punto base equivale a 0,01 punti percentuali. Le prove isolate possono sovrapporsi e i loro benefici non si sommano.

| Azione isolata su TR | Casi valutabili | Utili | Scarto medio in punti base logaritmici |
|:---|---:|---:|---:|
| Dimezzamento R | 1.118 | 368 | −81,6 |
| Dimezzamento P | 361 | 149 | +4,7 |
| Dimezzamento RP | 50 | 1 | −88,6 |
| Sovrappeso O | 1.065 | 461 | +11,5 |

Per R lo scarto era −76,7 punti base prima del ripristino. Gli oneri incrementali medi sull'intero episodio sono 9,93 punti base del patrimonio iniziale, di cui 3,43 nella seduta di ripristino. Questi costi sono già inclusi nell'esito e quella seduta comprende anche variazioni di prezzo e altri eventuali ordini. Per RP il modello stimava +23,7 punti base. La previsione di beneficio economico ha sbagliato anche il segno medio.

**Conta quanto tempo rimane al piano.** In 38 letture TR su 143 il piano seguente arriva prima della quinta seduta. Tra i 134 avvisi P con perdita poi risultata persistente, la difesa aiuta in 9 casi su 63 con durata ridotta e in 71 su 71 con tutte le cinque sedute. Questi ultimi riguardano appena sei date. L'esito del ribasso e la data effettiva di rientro sono informazioni note soltanto a posteriori.

[Episodi](out/episodi.csv.gz) · [Durata ed esito](durata.csv) · [Scadenze](tempo/calendario.csv)

## 4. Quanto tempo resta prima del cambio di mese?

Questa ipotesi è nata dopo l'esame dei risultati. Per evitare di usare la data futura del piano si richiedono due condizioni osservabili. Il primo piano del mese deve essere già passato e tra sette giorni di calendario si deve essere ancora nello stesso mese. Su TR passano **92 date su 143**. Sette di queste restano più brevi di cinque sedute.

| Variante esplorativa TR | CAGR mediano | Scarto da DIN in punti | Meglio di DIN | Modifiche mediane | Banda simultanea 95% in punti |
|:---|---:|---:|---:|---:|---:|
| O_7 · Soli pesi | 54,08% | +1,78 | 83/90 | 4 | da −2,70 a +6,26 |
| P_7 · Sola difesa | 53,61% | +1,32 | 62/90 | 2 | da −2,68 a +5,31 |
| PO_7 · Entrambe | 54,24% | +1,95 | 81/90 | 5 | da −3,15 a +7,05 |

**O_7 modifica i pesi in 388 casi su 12.870, il 3,0%, concentrati in 21 date.** Gli ordini mediani complessivi salgono da 193 a 210. PO_7 aggiunge difese ma può anche far saltare opportunità. In totale interviene 494 volte, 116 difese e 378 spostamenti di peso. Rispetto a O_7 migliora 45 conti, ne peggiora 26 e lascia invariati 19. Il vantaggio individuale mediano è appena 0,006 punti.

Sul **catalogo completo TR** i percorsi O_7 e PO_7 coincidono. Cinque spostamenti e nessuna difesa. Il CAGR simulato passa dal 72,75% di DIN al 75,61%. La perdita massima è 28,26% contro 26,31% di UNICA, riferimento per il rischio. L'eccesso di 1,95 punti supera il limite di un punto. Nello scenario combinato arriva a 3,08 punti.

[Confronti sul calendario](tempo/scarti.csv) · [Ampiezza dei panieri e cataloghi](taglie.csv) · [Incertezza](tempo/bande_conto.csv)

## 5. Che cosa resta sotto stress?

Scarto del CAGR mediano rispetto a DIN nello stesso scenario, in punti percentuali. Il costo base è 15 punti base per lato più una unità per ordine. La prova combinata raddoppia il costo proporzionale, ritarda di una seduta e aggiunge 10 punti base agli stop.

| Confronto | O_7 | P_7 | PO_7 |
|:---|---:|---:|---:|
| TR · Base | +1,78 | +1,32 | +1,95 |
| TR · 30 punti base per lato | +1,62 | +1,03 | +1,53 |
| TR · Ritardo di una seduta | +0,66 | +0,30 | +0,70 |
| TR · Stress combinato | +0,56 | +0,18 | +0,40 |
| TR · Esclusi i tre mesi più favorevoli a ciascuna regola | +0,22 | 0,00 | +0,33 |
| USA · Base | −0,26 | +0,32 | +0,17 |
| EU · Base | −0,69 | −1,05 | −1,37 |

Omettendo solo gennaio 2026 il vantaggio di O_7 scende a +0,17 punti. Per O_7 e PO_7 i tre mesi più favorevoli sono gennaio e giugno 2026 e maggio 2025. L'omissione mantiene fisse le decisioni. O_7 prevale in 19 finestre mobili di 12 mesi su 23, con quattro pareggi, e in tutte le 11 finestre di 24 mesi. Le finestre si sovrappongono.

La dimensione del paniere conta. Per O_7 il vantaggio è +0,45, +0,95 e +2,47 punti sui tre gruppi di 30 panieri con il 40%, 60% e 80% del catalogo. Con O_7, 62 su 90 guadagnano almeno un punto nella prova base e 41 soddisfano anche il limite di rischio in tutti e quattro gli scenari. Per PO_7 sono 69 e 47. Il solo limite è rispettato da 58 conti su 90, come per DIN. Il P90 della perdita massima è circa 29,70% per DIN, O_7 e PO_7.

[Finestre](tempo/finestre.csv) · [Mesi esclusi](tempo/omissioni.csv) · [Controlli sui conti](tempo/audit.csv)

## 6. Decisione e prossima verifica

**UNICA resta il riferimento. E14 resta candidato. Nessuna promozione.** Il confronto più informativo da conservare su nuove date TR è DIN contro O_7, registrando anche O senza calendario per isolare il contributo della regola. Annotare ogni settimana motivi di astensione, stato delle posizioni, allarmi e costi effettivi del ripristino. Tenere P e PO_7 come verifiche separate. Tutti i risultati di questo rapporto sono retrospettivi.

L'ultimo piano documentato è di ottobre 2026. L'archivio comune termina all'apertura del 2 novembre. Mancano osservazioni successive con piano e previsioni registrati in anticipo. Il registro è predisposto e collaudato con dati sintetici. Nessuna raccolta automatica o operazione attivata.

[Protocollo prospettico](AVANTI.md) · [Registro](registro.py) · [Test del registro](test_registro.py) · [Revisione e limiti](REVISIONE.md)
