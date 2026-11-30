# Perseo U69 · Quanto migliora la scelta degli ETF

**30 novembre 2026.** Su Trade Republic, cercare periodi di mercato simili porta da 31 a **42 ETF vincenti su 68**. In Europa, misurare la forza di un ETF rispetto al suo gruppo porta da 27 a **37 su 68**. Negli Stati Uniti la base ne trova **36 su 68** e supera entrambe le alternative. I risultati indicano dove continuare la ricerca. Il cambio di strategia comune ai tre panieri resta ingiustificato.

### Due ETF al mese, sempre di cluster diversi

Un ETF è vincente quando il mese successivo chiude nel miglior 25% delle famiglie locali con rendimento osservabile. Le 34 decisioni da gennaio 2024 a ottobre 2026 danno 68 scelte per paniere. Tutte le coppie hanno entrambi gli esiti osservabili. Per superare il 70% occorrevano **48 su 68**.

| Regola per scegliere i due ETF | USA | Europa | TR |
| --- | --- | --- | --- |
| Classifica base del paniere | 36 · 52,9% | 27 · 39,7% | 31 · 45,6% |
| Periodi simili, ordine generale | 32 · 47,1% | 30 · 44,1% | **42 · 61,8%** |
| Forza rispetto al gruppo, ordine generale | 30 · 44,1% | **37 · 54,4%** | 35 · 51,5% |
| Regola adattiva, definita in seconda battuta | 36 · 52,9% | 34 · 50,0% | 32 · 47,1% |

**Trade Republic.** Il confronto con periodi simili aggiunge 11 vincenti (+16,2 punti). Il vantaggio compare nel 2024, nel 2025 e nei primi dieci mesi del 2026. Ritardando acquisto e vendita di una seduta, il confronto diventa 39 contro 26. Nei soli quattro mesi da luglio, 6 contro 4. U68 aveva raggiunto 35 su 68 sullo stesso periodo e con la stessa definizione.

**Europa.** La forza rispetto al gruppo aggiunge 10 vincenti (+14,7 punti). Anche qui il vantaggio compare in ciascuno dei tre anni. Con una seduta di ritardo restano 36 contro 29, e da luglio 6 contro 4. Negli USA lo stesso metodo scende da 36 a 30. Adottare ora una regola diversa in ogni paese sfrutterebbe la conoscenza di questi risultati.

**Il secondo passaggio sui primi dodici disperde buona parte del margine.** Cercare esplicitamente le probabilità più alte di entrare nel quarto migliore, dopo aver già ristretto la rosa, fa scendere TR da 42 a 36 con i periodi simili, e l'Europa da 37 a 34 con la forza di gruppo. I due modelli completi, nella forma prevista prima del test, ottengono rispettivamente 30/29/36 e 25/34/36 vincenti in USA/Europa/TR.

## Quanto migliora l'intera classifica

La correlazione di Spearman confronta l'ordine previsto di tutti gli ETF con quello dei rendimenti del mese seguente. Un valore vicino a zero indica scarso accordo. Si calcola separatamente ogni mese e poi si fa la media. Tutti i modelli vedono le stesse famiglie valutabili a ogni data.

| Ordine generale | USA | Europa | TR |
| --- | --- | --- | --- |
| Base | 0,081 | 0,052 | 0,107 |
| Periodi simili | 0,089 | **0,128** | **0,144** |
| Forza rispetto al gruppo | 0,082 | 0,098 | 0,115 |
| Adattivo esplorativo | 0,075 | 0,094 | 0,122 |

**I periodi simili migliorano l'ordine medio nei tre mercati.** Lo scarto è +0,008 negli USA, +0,076 in Europa e +0,037 su TR. Il piccolo guadagno USA coesiste con quattro vincenti in meno fra i primi due. In Europa il miglior ordine generale e la miglior coppia vengono da metodi differenti. Su TR i primi dieci dei periodi simili includono il 50,6% di vincenti contro il 51,5% della base, mentre migliorano i primi due. Sono tre verifiche diverse.

**La regola adattiva guarda ogni volta gli ultimi 24 mesi maturi.** Si affida al miglior metodo passato per la classifica e sceglie separatamente quello per la coppia, dando una preferenza iniziale alla base. Negli USA conserva tutte le 34 coppie della base. In Europa passa alla forza di gruppo in 10 mesi e ottiene 7 vincenti in più. Su TR passa ai periodi simili in 17 mesi e ottiene un solo vincente in più. Con esecuzione ritardata di una seduta la regola ottiene rispettivamente 34, 33 e 30 vincenti contro 34, 29 e 26 della base.

**Incertezza.** Con 10.000 ricampionamenti di blocchi di sei mesi, l'intervallo descrittivo al 95% del vantaggio individuale è da +1,5 a +33,8 punti per i periodi simili su TR e da 0,0 a +29,4 per i gruppi in Europa. Questi sono i casi più favorevoli individuati osservando i confronti. Nessuno dei due modelli completi supera il criterio simultaneo predefinito. Il periodo era già stato studiato, compresa l'estensione da luglio. I risultati autorizzano una verifica prospettica dei due segnali. Mantengo le basi attuali.

### Dati e perimetro

USA e Europa impiegano i punteggi nativi ricondotti ai rappresentanti locali deduplicati e il veto U67. In 22 e 15 mesi su 34, rispettivamente, i due nomi coincidono nello stesso ordine con la vecchia Top 2 archiviata prima di questi controlli. Su TR il riferimento replica tutti i nomi e gli esiti U67. In base al mese si ordinano 139–144 famiglie negli USA, 114–121 in Europa e 1.023–1.653 su TR. La composizione storica è ricostruita da cataloghi successivi. La selezione USA può conservare equivalenze economiche prive di una mappatura certa. USA ed Europa sono misurati da apertura ad apertura, TR da chiusura a chiusura. Pesi, stop, costi e CAGR non entrano nella precisione predittiva.

[Scelte mese per mese](results/MESI.csv) · [Confronti e intervalli](results/DELTA.csv) · [Decisioni adattive](results/ADATTIVO_SCELTA.csv)
