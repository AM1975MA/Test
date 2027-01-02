# Perseo ETF · Il confronto senza tetto ai volumi

**Senza il tetto, RQK supera G6B di 4.470 € sul catalogo TR.** I 22 mesi difficili chiudono in positivo per entrambi. RQK cede circa mezzo punto negli altri 47. Il vantaggio complessivo dipende quasi tutto da un rinvio di aprile 2022. Manteniamo G6B come riferimento di ricerca.

## Quanto rende il modello a parità di condizioni

Simulazione con 10.000 € dal 2 gennaio 2020 all’apertura del 2 novembre 2026. Due sedute di ritardo, stessi prezzi e costi per tutti. Ogni ordine ammissibile è libero dal tetto sui volumi. Rimangono quote intere, budget, regole di prezzo, calendario, uscite protette e cassa. I saldi includono le posizioni ancora aperte, prima delle imposte.

| Strategia | 22 difficili | Altri 47 | 13 forti | Saldo | Calo massimo |
|---|---:|---:|---:|---:|---:|
| G6B | +1,37% | +27,55% | +578,26% | 87.692 € | −24,94% |
| RQK | **+6,92%** | +27,03% | +578,57% | **92.162 €** | −25,05% |
| Solo rinvio RQ | +6,62% | +27,01% | +578,51% | 91.887 € | −24,98% |
| Solo filtro K | +1,97% | +27,64% | +578,84% | 88.355 € | −25,05% |
| I150 | +0,69% | +26,06% | +544,39% | 81.793 € | −24,96% |
| F13 Z | +0,53% | +6,90% | +582,24% | 73.320 € | −25,17% |

**I 22 sono positivi nel complesso.** G6B e RQK chiudono in guadagno 11 mesi su 22 ciascuno. RQK supera G6B in 14 di quei mesi e porta il rendimento composto dei 69 mesi ordinari dal +29,29% al +35,82%. Negli altri 47 il divario è di −0,5145 punti sui dati completi. I 13 eccezionali restano pressoché invariati nel complesso, anche se RQK fa peggio in 8 di essi. Le tre colonne sono rendimenti composti di gruppi di date disgiunti, senza annualizzazione. Il saldo deriva dal prodotto dei tre fattori.

**RQK** usa i pesi di G6B, può rimandare per un massimo di cinque sedute un cambio di ETF quando il nuovo strumento risulta più debole e quattro stime G8 concordano. Il filtro K evita i piccoli incrementi di posizioni già aperte sotto circa 667 unità di valuta locale. K da solo centra gli obiettivi nel catalogo TR intero a due aperture. Il miglioramento sui 47 è di appena 0,09 punti e non si conferma in modo stabile. [Tutti i conti TR](out/senza_tetto_TR.csv)

## Quantità venduta e prezzo ottenuto

**Il limite dell’1% l’abbiamo introdotto noi.** TR identifica il catalogo di ETF ricostruito per il progetto. Per simulare le quantità nelle prove di stress abbiamo usato le serie giornaliere Xetra corrette. Il volume scambiato ieri non dice quante quote un compratore sia disposto ad acquistare adesso. I market maker possono offrire più liquidità di quella che suggeriscono gli scambi storici. Anche quando si vendono tutte le quote, il prezzo finale può differire da quello visto sullo schermo.

**Un esempio verificato nel simulatore.** Il 16 aprile 2020 un ordine di vendita riguardava 102 quote, circa 1.923 € alla chiusura precedente. La mediana dei 20 giorni precedenti era 5.779 quote, gli scambi del giorno 15.521. La vecchia formula prendeva il valore minore e arrotondava per difetto l’1%, ottenendo 57. Rimanevano 45 quote. Ripartendo dallo stesso conto e liberando solo quella vendita, il simulatore esegue tutte le 102 quote allo stesso prezzo ipotizzato. I due esiti illustrano un’assunzione. Non abbiamo una contabile del cliente per quel giorno.

**Perché tenere separata l’esecuzione.** Nel conto G6B senza tetto, 47 vendite su 201 sono entro 2.000 €, la mediana è 5.554 € e il 90° percentile 31.439 €. Il capitale cresce nel test e gli importi cambiano. In cinque casi la quantità simulata supera perfino il volume di giornata registrato dalla singola fonte. Questo richiede cautela sul prezzo teorico se si vuole replicare il conto. Con l’1% risultavano 410 giornate con almeno una vendita ordinaria incompleta e 50 richieste senza alcuna quota ceduta. Nessun rifiuto reale del broker è documentato da questi numeri. [Importi](out/importi.csv) · [Sensibilità](out/volume.csv)

[Trade Republic Italia, ordini e prezzo indicativo](https://support.traderepublic.com/it-it/901) · [Trade Republic Italia, sedi di esecuzione](https://support.traderepublic.com/it-it/925) · [Vanguard Italia, liquidità degli ETF](https://www.it.vanguard/content/it-pro-aem/it/it/professional/approfondimenti/etf-obbligazionari-e-costo-totale-degli-investimenti)

## Come il tetto cambia la classifica

Due aperture, stessi segnali congelati e stessi oneri. I primi tre casi descrivono stress artificiali. Solo l’ultima riga è il nuovo confronto principale.

| Tetto giornaliero | G6B | RQK | WB con lista congelata |
|---|---:|---:|---:|
| 1% | 48.540 € | 46.737 € | 58.006 € |
| 5% | 87.065 € | — | 91.150 € |
| 10% | 92.211 € | 94.575 € | 94.293 € |
| **Nessuno** | **87.692 €** | **92.162 €** | **87.376 €** |

La prova al 5% riguardava G6B e WB. Cambiando un tetto si modifica la sequenza di posizioni, cassa, costi e prezzi. Un rinvio può anche aiutare. Perciò il 10% può finire sopra il conto libero. G6B passa da 1.634 eseguiti all’1% a 537 senza tetto. La differenza fra i saldi non misura un costo del broker.

**WB** aveva scelto sostituti usando la capacità stimata all’1%. Tenendo quei nomi e togliendo il tetto dagli eseguiti, i 22 rendono +3,69%, i 47 +25,69% e i 13 +570,46%. Il vantaggio sui saldi scompare. Disattivando anche il motivo della sostituzione, WB torna per costruzione a G6B. W e WB sono controlli separati dalla graduatoria principale.

Prima della precisazione dell’utente erano già stati calcolati i sostituti su tre cataloghi. Nel vecchio stress TR all’1% la graduatoria dinamica D raggiunge +12,31% sui 47 e +0,60% sui 22. L’abbinamento per esposizione E e la variante ED producono lo stesso conto, 50.596 €. Nessuna delle quattro proposte migliora WB congiuntamente. Il controllo casuale arriva a 58.010 €. La selezione basata sui volumi si ferma qui. [Esiti iniziali](out/TR.csv) · [Selezioni](out/selezione.csv) · [Cambio di priorità](CORREZIONE.md)

## Quanto incidono il ritardo e i costi

| Senza tetto | 22 difficili | Altri 47 | 13 forti | Saldo |
|---|---:|---:|---:|---:|
| G6B · 1 seduta | −3,39% | +27,58% | +823,57% | 113.840 € |
| RQK · 1 seduta | +4,41% | +27,47% | +822,73% | 122.812 € |
| G6B · 2 sedute | +1,37% | +27,55% | +578,26% | 87.692 € |
| RQK · 2 sedute | +6,92% | +27,03% | +578,57% | 92.162 € |
| G6B · 2 sedute, costi zero | +8,54% | +46,79% | +612,55% | 113.526 € |
| RQK · 2 sedute, costi zero | +14,10% | +46,41% | +612,98% | 119.107 € |

Gli oneri base ipotizzati sono 1 € per eseguito più 0,15% del controvalore e 0,10% aggiuntivo sulle uscite protette. Azzerarli significa ricalcolare anche gli ordini successivi. La differenza comprende il reinvestimento dei costi risparmiati. La soglia di K resta fissa per confrontare la stessa regola. Gli oneri simulati non sono una tariffa attribuita a Trade Republic.

## Quanto pesa un singolo rinvio

**Un solo rinvio spiega circa l’88% del vantaggio a due aperture.** Tra gli 11 segnali di rinvio di RQK, 5 intervengono in quel conto. Togliendo soltanto il rinvio del 4 aprile 2022 e ricalcolando le operazioni, il saldo scende da 92.162 a 88.230 €, con i 22 al +2,35% e i 47 al +26,97%. Rimangono circa 538 € in più di G6B. Alla prima apertura il peso del medesimo episodio è circa l’80%. Spostando invece tutti i segnali al cambio successivo il controllo a due aperture arriva a 91.663 € e centra anche i 47. Questo indebolisce l’attribuzione del vantaggio alla precisione del segnale. [Omissioni](out/omissioni.csv)

**La stabilità è insufficiente.** RQK batte G6B nel saldo di 16 metà del catalogo TR su 30, con mediana del vantaggio +0,04%. Solo una soddisfa il criterio congiunto. Le metà sono 15 coppie sovrapposte, quindi non sono 30 osservazioni indipendenti. Il vantaggio del +5,10% sul saldo del catalogo intero ha una banda simultanea al 95% da −6,40% a +18,00% nel ricampionamento a blocchi. Sui 22, togliendo i tre mesi più favorevoli a RQK, il vantaggio si riduce da 5,55 a 0,04 punti. [Metà dei cataloghi](out/meta.csv) · [Bande](out/blocchi.csv) · [Mesi](out/contributi.csv)

| RQK rispetto a G6B · due sedute | Saldo relativo | 22 in punti | 47 in punti |
|---|---:|---:|---:|
| TR | +5,10% | +5,55 | −0,51 |
| USA | −1,37% | −2,42 | +1,26 |
| EU | −3,70% | −2,41 | −2,36 |

I confronti sono interni a ciascuna area. I gruppi di mesi sono gli stessi per rendere leggibile il trasferimento. [USA](out/senza_tetto_USA.csv) · [EU](out/senza_tetto_EU.csv)

## Decisione e controlli

**Tenere G6B come riferimento.** RQK resta il candidato per i 22. Per migliorare i 47 conviene isolare l’effetto dei piccoli ribilanciamenti e dei costi, confrontando K e RQK con il controllo temporale sulle prossime date non usate per la scelta. Mantenere separato il costo di esecuzione osservato, quando saranno disponibili prezzi denaro e lettera, quantità, sede, orario ed eventuali contabili. Nessun ordine reale.

Il confronto misura una strategia simulata con i piani storici disponibili. La rimozione del tetto riguarda l’esecuzione. Restano le serie di prezzo e i cataloghi ricostruiti, con possibili distorsioni nella disponibilità storica e nelle scelte già incorporate. I gruppi dei 22, 47 e 13 mesi sono retrospettivi. I risultati non dimostrano validità su date nuove, né garantiscono di ottenere gli stessi prezzi. Nessun riaddestramento.

I 108 conti completi privi di tetto restituiscono gli stessi movimenti e saldi anche oscurando tutti i volumi al motore C++. Controlli incrociati sui 162 conti completi, 30 repliche con PR4, 1.620 conti sulle metà e 17 verifiche TradingCalc. [Metodo di replica](REPLICA.md) · [Metriche verificate](out/tc.csv) · [Piano iniziale](PIANO.md)
