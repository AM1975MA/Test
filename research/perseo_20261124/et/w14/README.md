# W14 · Quanto resta quando gli ordini sono parziali?

**Su TR terrei E0013 con le revisioni. Verificherei a parte la gestione della liquidità.** Se il selettore mensile decide anche pesi, esposizione, stop e revisioni, peggiora il rapporto rendimento/rischio in tutti e tre gli scenari principali su TR. Con due sedute di ritardo, scegliere solo come gestire la liquidità alza lo Sharpe da 1,40 a 1,45. L'intervallo simultaneo della differenza va da −0,86 a +0,96. Il vantaggio resta incerto.

Il principale ostacolo all'esecuzione emerge il **6 febbraio 2025**. Per IE00B77D4428, il 5% della mediana di 725 quote consentiva di comprarne 36 intere. Su Xetra ne risultano scambiate quattro nell'intera seduta. Una variante prudente ne chiede due, ancora metà del volume. Mancano quotazioni denaro e lettera, profondità e conferme di esecuzione su Trade Republic.

## 1 · Il confronto su 10.000 € in TR

Gennaio 2024 – ottobre 2026, 34 mesi, ultima valorizzazione all'apertura del 2 novembre. Ogni cella indica **CAGR e Sharpe**. Costi di simulazione inclusi, imposte escluse. Le righe di stress con uno e due giorni usano gli stessi attriti e la stessa capacità. L'ultima riga applica un vincolo sui volumi osservati a fine giornata ed è solo una sensibilità a posteriori.

| Scenario TR | E0013 fissa | Solo liquidità | Scelta completa | Liquidità prudente |
|:--|--:|--:|--:|--:|
| Base | 72,84% · 2,26 | 85,82% · 2,39 | 58,06% · 2,00 | 82,03% · 2,35 |
| Ritardo 1 | 51,04% · 1,80 | 56,77% · 1,82 | 40,01% · 1,50 | 53,35% · 1,75 |
| Ritardo 2 | 38,16% · 1,40 | 43,18% · 1,45 | 31,34% · 1,23 | 40,02% · 1,38 |
| Ritardo 1 e limite 1% | 47,39% · 1,72 | 52,72% · 1,76 | 39,03% · 1,50 | 51,66% · 1,74 |
| Ritardo 2 e volume finale | 37,34% · 1,37 | 41,00% · 1,40 | 30,11% · 1,19 | 38,68% · 1,34 |

Il CAGR dell'85,82% in base proviene dal selettore di liquidità. In 33 mesi su 34 ha scelto la sostituzione. L'unico altro mese è gennaio 2024, in cui ha usato il filtro originale. Applicare sempre la sostituzione rende l'80,22% in base e il 42,97% con due sedute di ritardo. Il divario in base dipende quindi da una sola decisione iniziale e dai suoi effetti successivi sul conto.

## 2 · Quali modifiche aiutano?

Tutte le righe seguenti usano due sedute di ritardo, 30 punti base per lato, 50 in più sulle uscite da stop e il 5% della mediana dei volumi precedenti. Si cambia un solo elemento alla volta rispetto a E0013 fissa, salvo i due selettori e Ridge.

| Strategia | CAGR | Sharpe | Sortino | Calo massimo | Ordini |
|:--|--:|--:|--:|--:|--:|
| E0013 fissa | 38,16% | 1,40 | 2,06 | -24,06% | 178 |
| Senza revisioni | 33,00% | 1,21 | 1,79 | -25,90% | 166 |
| Soglia 250.000 | 32,21% | 1,26 | 1,86 | -27,50% | 132 |
| Posizione ridotta | 38,05% | 1,40 | 2,07 | -24,02% | 175 |
| Sostituzione fissa | 42,97% | 1,44 | 2,15 | -29,45% | 222 |
| Pesi più uniformi | 35,44% | 1,42 | 2,14 | -22,90% | 169 |
| Esposizione 80% | 31,06% | 1,40 | 2,08 | -19,90% | 165 |
| Stop al 5,5% | 26,27% | 1,06 | 1,55 | -31,71% | 205 |
| Solo liquidità | 43,18% | 1,45 | 2,16 | -29,49% | 219 |
| Scelta completa | 31,34% | 1,23 | 1,86 | -29,47% | 213 |
| Ridge + UNICA | -2,47% | -0,01 | -0,02 | -42,09% | 252 |

- **Revisioni.** Su TR i nove aggiornamenti aggiuntivi portano il CAGR dal 33,00% al 38,16% e lo Sharpe da 1,21 a 1,40. Lo Sharpe con revisioni supera quello senza in tutti i 32 abbinamenti a parità di altre regole per ciascuno dei tre scenari principali. I confronti sono correlati e condividono gli stessi nove eventi. In USA ed EU le due varianti coincidono nel periodo. Lasciare al selettore di liquidità anche la scelta delle revisioni non cambia i rendimenti ottenuti.
- **Liquidità.** Su TR, durante le 43 formazioni esterne con revisioni, 14 posizioni non superano il filtro iniziale. Si trova un sostituto per 10. Le altre quattro posizioni restano liquide in quel piano. Aumentare la soglia da 100.000 a 250.000 riduce il rendimento. Il tetto per posizione modifica poco lo Sharpe.
- **Pesi ed esposizione.** Avvicinare i pesi alla parità o ridurre l'esposizione all'80% aiuta di poco lo Sharpe a due sedute, ma lo riduce in base e a una seduta. Lo stop fisso al 5,5% peggiora tutti e tre i confronti TR rispetto alla distanza variabile ET08.
- **Costo ed esposizione.** A due sedute il selettore di liquidità espone in media l'88,6% contro il 75,8% della fissa. I costi fissi e proporzionali cumulati passano da 3.098 a 4.204 €, con lo slittamento sugli stop già nel prezzo. Il calo massimo aumenta in valore assoluto di 5,43 punti. Il calo è una misura descrittiva, senza vincoli nella scelta.

## 3 · Ordini e vendite urgenti

Il controllo W13 con filtro e revisioni è stato replicato su tutte le date e gli ordini dei tre mercati in base, ritardo due e combinato W13. Il CAGR di base TR passa dal 72,93% al 72,84% introducendo esecuzioni parziali. Nello stress a due sedute il conto W14 con vendite integrali rende il 38,48%, contro il 38,16% con vendite limitate. Il combinato W13 limitava solo gli acquisti all'1% e non conservava allo stesso modo i residui.

Con una seduta di ritardo, la fissa lascia un'uscita incompleta su 15 stop e il selettore di liquidità due su 17. Serve una seduta aggiuntiva. Nello stress all'1% il selettore ne lascia sette su 18, con un'attesa massima di due sedute. A due sedute la differenza di rendimento è dovuta all'insieme dei vincoli di negoziazione. Nessuno stop del selettore rimane parziale in quello scenario.

**Verifica aggiunta dopo aver osservato il caso di febbraio.** Ogni acquisto viene limitato anche al 5% del decimo percentile dei volumi delle 20 sedute passate, contando gli zeri. Il selettore mantiene le scelte originali. A due sedute i superamenti del 100% del volume TR scendono da uno a zero e quelli del 10% da sei a tre. In base i superamenti del 10% salgono da nove a dieci. Lo Sharpe a due sedute scende da 1,45 a 1,38. Un tetto sul dato finale riduce il CAGR prudente dal 40,02% al 38,68%. Il vincolo finale può cambiare anche la cassa disponibile per altri acquisti alla stessa apertura. Nessuno dei due test dimostra l'eseguibilità degli ordini.

## 4 · Dipendenza dal periodo e dagli altri mercati

Su TR, con due sedute di ritardo, il vantaggio della gestione di liquidità è concentrato nel 2024. Nel 2025 e nel 2026 parziale il rendimento è inferiore a quello della fissa. Le percentuali sotto sono rendimenti del periodo, senza annualizzazione.

| TR | 2024 | 2025 | Gen–ott 2026 |
|:--|--:|--:|--:|
| E0013 fissa | 20,19% | 47,38% | 41,09% |
| Solo liquidità | 47,53% | 44,74% | 29,50% |

Confronto sugli altri cataloghi, alle stesse condizioni di stress a due sedute. Il capitale iniziale è di 10.000 USD in USA e 10.000 € in EU.

| Strategia | CAGR | Sharpe | Sortino | Calo massimo | Ordini |
|:--|--:|--:|--:|--:|--:|
| USA · E0013 fissa | 59,05% | 1,72 | 2,65 | -22,96% | 182 |
| USA · Solo liquidità | 59,05% | 1,72 | 2,65 | -22,96% | 182 |
| USA · Scelta completa | 46,28% | 1,64 | 2,48 | -18,65% | 183 |
| EU · E0013 fissa | 14,80% | 0,89 | 1,28 | -17,20% | 130 |
| EU · Solo liquidità | 15,34% | 0,93 | 1,33 | -17,77% | 128 |
| EU · Scelta completa | 13,34% | 0,93 | 1,32 | -15,93% | 127 |

I conti USA della fissa e del selettore di liquidità coincidono. In EU il miglioramento dello Sharpe è di circa 0,04. Le 72 bande simultanee sulle differenze rispetto alla fissa comprendono tutte lo zero, incluse 12 uguaglianze esatte negli USA. Sono confronti su percorsi già selezionati. Le bande non correggono tutte le esplorazioni storiche di Perseo.

## 5 · Metodo e decisione

I tre cataloghi sono quelli congelati in W10. Per ogni mercato e ciascuno dei 34 mesi si confrontano 64 configurazioni su tre scenari. La finestra interna cresce da aprile 2022 alla prima apertura del mese precedente, inclusa solo per il patrimonio. Il punteggio è (Sharpe + Sortino / 1,5) / 2. Si sceglie il massimo del peggiore punteggio dei tre scenari. Il fattore 1,5 è una scelta di scala fissata nel piano. La nuova regola entra alla prima formazione del mese mantenendo conto e blocchi. I segnali storici U109/F7 e gli obiettivi W10 sono congelati. L'annidamento riguarda le decisioni W14.

**Controlli.** 1.032 percorsi principali e 144 di sensibilità, 213.938 movimenti simulati, 306 selezioni mensili. Riconciliazione giornaliera di cassa, posizioni, crediti e patrimonio. Bootstrap appaiato con 10.000 repliche di blocchi circolari di 21 sedute, massimo degli scarti standardizzati per mercato e correzione di Bonferroni fra aree. Cataloghi retrospettivi, possibili revisioni dei dati, ammissioni TR incomplete e periodi già esaminati limitano le conclusioni.

**Decisione di ricerca.** Mantenere Ridge 0,1 + UNICA come controllo generale ed E0013 fissa come riferimento di esecuzione. Confrontare su nuove date la fissa e la sola gestione di liquidità con revisioni, registrando per ogni ordine simulato orario, lato, quantità disponibile, spread e residuo. Verificare anche la vendita urgente. Nessuna modifica automatica alla strategia operativa.
