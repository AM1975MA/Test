# Perseo · ET202A · Lista di acquisto dinamica

22 dicembre 2026 · [Piano antecedente](PIANO.md) · [Lista](LISTA.md) · [Verifiche](REVISIONE.md) · [Replica e strumento](RIPRISTINO.md) · [ET201](../et201/README.md)

**Decisione.** Tenere separati universo di apprendimento e lista di acquisto. Non adottare i due filtri per TR. X resta candidata di ricerca, UO isola O_7, UNICA è il riferimento. Nessuna modifica operativa. La prova verifica questa specifica regola con la cassa come destinazione delle somme bloccate. Altri criteri e una riallocazione fra i soli ammessi restano domande aperte.

## 1. Che cosa cambia per ciascun ETF?

Gli input di apprendimento, le stime e i piani della variante A di ET201 restano congelati. Nessun riaddestramento. Ogni settimana la stessa regola rilegge l’intero catalogo con le chiusure disponibili fino alla vigilia. Un ETF escluso resta osservato, può essere venduto o ridotto, non incrementato. Il rientro restituisce un permesso. Non genera operazioni.

A non aggiunge limiti a ET201. Q richiede completezza dei prezzi e volatilità stimabile. D aggiunge a Q una soglia di rialzo corretta per volatilità e richiede due letture deboli per uscire, tranne quando si perde Q. Il [piano](PIANO.md) indica soglie e finestre. Le 148 letture effettive TR danno 1.181 ammessi medi con Q e 744,5 con D su 1.848. La riduzione aggiuntiva rispetto a Q è il 37,0%. D registra 11.299 ingressi, di cui 10.720 rientri, e 11.294 uscite. Sono eventi ripetuti. Il 26 ottobre 2026 restano 737 ammessi, con 54 ingressi e 72 uscite. [Flussi](out/lista_settimane.csv) · [Tre aree](out/lista_consistenza.csv)

## 2. Il segnale migliora?

Su TR a 20 sedute D guadagna 0,253 punti medi contro gli esclusi. La disponibilità degli esiti differisce fra i gruppi, 99,3% contro 86,8%. Entro i soli Q lo scarto è 0,274 punti, positivo in 17 mesi su 34. IC di rango medio A/Q/D 0,1213 / 0,1296 / 0,1220. D conserva il 61,5% dei dieci migliori ranghi. [Qualità](out/lista_qualita.csv)

Diagnosi esplorativa successiva. Scorrendo ORIG fino ai primi dieci ammessi e confrontando solo i 24 mesi TR con tutti gli esiti, rendimento lordo medio a 20 sedute 2,29% A contro 1,92% D. Differenza −0,38 punti. Migliori 12, pari 4, peggiori 8. Su EU e USA −0,13 e −0,33 punti. I rendimenti futuri servono solo alla valutazione. Nessuna riallocazione nelle simulazioni di portafoglio. [Primi dieci](out/primi10.csv)

## 3. Che cosa succede al conto?

Catalogo TR, simulazioni in euro 2 gennaio 2024 – 2 novembre 2026. Base a quote intere con capitale 10.000 euro. L limita gli acquisti al 5% del volume mediano precedente, P all’1% con maggiorazione sulle vendite grandi. Ordini da 1 euro più 15 punti base. Valori lordi di imposte, distribuzioni lorde separate. I panieri condividono la stessa storia. [Metriche](out/metriche.csv) · [Differenze appaiate](out/confronti.csv) · [Bande](out/bande.csv)

| Modello | CAGR A L / P | CAGR Q L / P | CAGR D L / P | Q batte A su 90 L / P | D batte A su 90 L / P |
|---|---:|---:|---:|---:|---:|
| UNICA | 64,52 / 49,71% | 65,28 / 51,01% | 24,85 / 21,99% | 61 / 65 | 6 / 5 |
| UO | 68,00 / 51,49% | 68,80 / 52,84% | 24,74 / 22,47% | 62 / 67 | 6 / 5 |
| X | 72,99 / 57,63% | 72,94 / 57,99% | 40,98 / 41,83% | 39 / 44 | 0 / 0 |

Su L con X, D riduce il calo massimo dal 19,26% al 9,32% e gli ordini da 216 a 120. Sharpe 1,954 → 1,416 e Sortino 6,122 → 4,709. Cassa media 16,5% → 48,8%. Su P cassa 32,6% → 54,0%. Dei 111 acquisti originari L, 56 sarebbero vietati da D, di cui 53 con Q valido. Nel percorso effettivamente simulato con D si hanno 59 acquisti e 61 vendite. La differenza fra i conteggi dipende dal percorso. [Attività](out/attivita.csv)

Nessuno dei 12 confronti principali supera tutti i criteri. Anche Q su UO perde il vantaggio relativo senza i tre mesi più favorevoli. Le 24 bande simultanee al 95% con blocchi di sei mesi includono zero. Neppure nei controlli frazionari D2 TR, EU, USA si superano i criteri. Risultati descrittivi su date riutilizzate, senza conferma indipendente.

## 4. Quali limiti contano?

Il 27 ottobre 2025 e il 9 marzo 2026 gli acquisti sono sospesi per insufficiente copertura. Altre tre letture con copertura anomala a una data usata come base per i rendimenti coincidono con 2.456 uscite per perdita di Q su 4.490. Nelle tre settimane ricadono 2 dei 56 acquisti esclusi di X su L. Nessuna attribuzione causale del danno a quei buchi. Prima di usare un filtro, distinguere indisponibilità dei dati e debolezza del segnale, controllare tutti gli estremi e confrontare il risultato con pari esposizione. Verificare anche la selezione fra i candidati ammessi prima dei pesi.

I controlli temporali riguardano il filtro sull’archivio congelato. Catalogo retrospettivo, nessuna ricostruzione delle revisioni storiche, volumi Xetra e vendite ipotizzate eseguibili. Mancano eseguiti TR reali. Nessun ordine.
