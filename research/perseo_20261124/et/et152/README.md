# ET152 A–E · Intensità, ORIG e UNICA sul conto D2

18 dicembre 2026 · [Protocollo](https://github.com/AM1975MA/Test/blob/b55eebdecd17b463e8ef4bac6838845f9bf5fc8d/docs/perseo/esperimenti/2026-12-18_ET152ABCDE_v1.md) · [Piani bloccati](https://github.com/AM1975MA/Test/blob/92bbbc66c22f8086854dc47a0d59f6d67ed05b12/research/perseo_20261124/et/et152/plans.csv) · [Perseo_ET152.html](https://chatgpt.com/library?file_id=libfile_fde3_f-ef8a0850c9748191b52ff57fe0b3cd5c_549d1bce98388191a0aeb13709c4eff9&account_id=personal)

**Decisione.** Mantenere UNICA. Respinta la combinazione fissa al 25% di intensità sui primi venti R. L'astensione richiede un controllo a pari esposizione prima di attribuirle un vantaggio. Nessun aggiornamento operativo a R, ORIG, UNICA, pesi, costi, stop o ordini.

## Perimetro

34 piani P01 per mercato da gennaio 2024 a ottobre 2026. Valutazione da prima apertura 2024 a prima apertura di novembre 2026, solo storico già visto. Punteggi ET151 cumulativi su tutti gli idonei dal 2022 rigenerati e confrontati per SHA256, ripristino degli stati di fine 2025 verificato. Previsione della chiusura prima del piano, lezioni fino all'origine t−6 con esito a t−1. I cambi di rappresentante o dati invalidi possono lasciare un ETF senza segnale, con rango neutro nella combinazione e senza veto.

## A e B · Su cinque sedute

| Misura | USA | EU | TR |
|---|---:|---:|---:|
| Punteggi nei 680 posti | 680 | 622 | 629 |
| Estremi assoluti ≥4% nei venti | 164/680 | 113/621 | 318/603 |
| Estremi nei due a maggiore intensità | 27/68 | 16/67 | 37/65 |
| Di cui ribassi | 15 | 7 | 16 |
| AUC ampiezza nei venti | 0,637 | 0,549 | 0,532 |
| Date con entrambi i segni nei venti | 16 | 5 | 9 |
| AUC ORIG fra estremi simultanei | 0,446 | 0,550 | 0,622 |
| AUC segno ET151 simultaneo | 0,530 | 0,350 | 0,428 |
| AUC ORIG nella metà più intensa | 0,436 | 0,667 | 0,494 |
| Date in questa metà | 14 | 3 | 5 |

[Misure](amplitude.csv) su segnali e prezzi validi. [Confronti](pairs.csv) del segno tra coppie estreme con date a peso uguale. Campioni troppo piccoli per una scelta affidabile. I due più intensi sono una diagnosi distinta dai due scelti dalla combinazione.

## C e D · Cambia solo la decisione in prova

ORIG globale è OO di ET127. I2 e I20 scelgono per ORIG tra i primi dieci e venti di R, qui con conti identici. C ordina i venti per 75% rango percentile ORIG e 25% rango di intensità. Sign usa il saldo direzionale al posto dell'intensità. D dimezza (half) o annulla (skip) la quota se lo strumento è fra i primi cinque per intensità nei venti e il segno condizionato è sotto il 50% di rialzo. La quota liberata passa alla riserva del motore. Nessun terzo ETF. Identico controllo su I20.

C cambia l'insieme dei titoli richiesti rispetto a I20 in 16/34, 18/34 e 18/34 piani. Il differenziale cumulato dei log rendimenti rimane negativo anche togliendo il mese peggiore relativo in ogni mercato. [Diagnostica](diagnostic.csv) a posteriori, senza ricalcolare lo stato.

## E · [Conto](result.csv) e [falsi](false.csv)

CAGR / calo massimo giornaliero in percentuale. Ultima terna con falsi su scelte a peso positivo valutabili. Le colonne seguono USA, EU, TR.

| Variante | USA | EU | TR | Falsi USA · EU · TR |
|---|---:|---:|---:|---|
| UNICA | 67,57 / −24,84 | 28,08 / −18,83 | 65,43 / −26,31 | 52/67 · 57/66 · 52/67 |
| ORIG | 19,58 / −26,43 | 8,66 / −21,41 | 57,22 / −26,62 | 56/67 · 60/67 · 51/66 |
| I2 e I20 | 9,72 / −25,77 | 8,89 / −21,41 | 64,74 / −28,73 | 55/67 · 59/66 · 41/64 |
| C | 1,72 / −39,56 | 4,84 / −22,60 | 36,98 / −35,46 | 57/67 · 55/66 · 41/64 |
| C metà | −0,38 / −34,48 | 4,74 / −20,75 | 32,16 / −35,46 | 57/67 · 55/66 · 41/64 |
| C astensione | −2,08 / −30,50 | 4,61 / −22,05 | 29,75 / −35,46 | 37/46 · 49/59 · 33/52 |
| I20 metà | 14,30 / −23,92 | 8,72 / −21,20 | 58,63 / −28,73 | 55/67 · 59/66 · 41/64 |
| I20 astensione | 17,53 / −23,92 | 8,55 / −20,98 | 53,12 / −28,73 | 38/49 · 58/65 · 36/57 |
| Sign | 17,38 / −36,35 | 5,98 / −23,86 | 8,25 / −38,61 | 55/67 · 55/66 · 43/64 |

Un falso indica una scelta lunga con rendimento lordo inferiore al +4% dall'apertura del piano alla quinta chiusura. Comprende guadagni modesti. È un obiettivo di confronto imposto a tutti. Esiti mancanti esclusi. Il conto applica separatamente prezzi osservabili e stop. Su TR C dà 16 perdite di almeno il 4% su 64 contro 8/67 di UNICA e 5/66 di ORIG. Sulle posizioni effettive dopo gli ordini d'apertura e prima degli stop intragiornalieri, 15/61 contro 8/66 e 5/65. false.csv separa i due denominatori, le perdite semplici e il peso dei falsi. La definizione differisce dall'inizio dei tag di ET151.

Motore ET127 e prezzi Q D2. Eredità dal 2020 con capitale originario di 10.000 USD USA o EUR EU/TR. Ripartizione per slot di UNICA, limiti, stop nativi, rientri, costo di 15 pb per lato più una unità per ordine. La correlazione prevista dal motore è ricalcolata sulle coppie con dati antecedenti. Ogni modifica vale fino all'evento nativo seguente. NAV di apertura, anni effettivi su 365,2425. Riconciliazione con ET127 su controlli continuativi dal 2022 di UNICA e OO. Per ET152 tutte le varianti ereditano invece UNICA fino al primo piano 2024, quindi il CAGR ORIG può differire da ET127. Tutti i saldi ricostruiti da ordini e quantità entro 10⁻⁷. [Bande](bands.csv) descrittive al 95% da 12.000 bootstrap circolari di sei mesi sui differenziali log mensili, in punti base. Storico breve, test multipli, disponibilità originaria, costi effettivi e rettifiche non verificati. Nessuna prova su mesi nuovi.

## [Raccordo ET151](bridge.csv)

I2 riproduce i CAGR diagnostici equiponderati dei 33 mesi precedenti. Applicando le sole quote iniziali del piano con residuo infruttifero e poi l'intero conto D2 sulle stesse aperture si ottengono rispettivamente USA 33,75 → 30,61 → 16,89%, EU 16,95 → 13,76 → 9,87%, TR 68,28 → 62,70 → 82,11%. Ultimo passaggio al periodo comune di 34 mesi nella tabella. Non attribuire l'intera differenza alle commissioni.

## Replica e ripresa

Dalla radice et, bash et152/replica.sh con Q privato e dipendenze dei cicli precedenti, poi python et152/report.py. Lo ZIP contiene anche gli ordini, i punteggi per piano e gli esiti per titolo. Prossima verifica proposta su date nuove, congelare la coppia UNICA e confrontare solo il veto con un controllo a eguale esposizione e frequenza. ET150E indipendente ancora aperto.