# ET143 · Quanto segnale rimane fuori dal campione usato per scegliere?

18 dicembre 2026 · [Piano A–E](../../../../docs/perseo/esperimenti/2026-12-18_ET143ABCDE_v1.md) · [Estensione F](../../../../docs/perseo/esperimenti/2026-12-18_ET143F_v1.md) · [Copertura](coverage.csv)

**Risultato.** Le 30 variabili hanno circa 8–9 dimensioni effettive nella correlazione dei ranghi. Non sono 8–9 segnali predittivi. Nessun vantaggio robusto delle coppie selezionate in anticipo sui singoli. Il campione allargato aiuta la classificazione dei forti rialzi nell’intero universo, ma non dimostra capacità di ordinare la crescita futura. Tenere i due livelli di verifica separati.

## A–E · Una previsione al mese

I dieci ETF di R sono selezionati prima dell’esito, uno per famiglia. Si prevede se prevalgano rialzi o ribassi ad almeno 5 punti percentuali dalla mediana dei rappresentanti validi P01 fra aperture. Neutri esclusi dal voto. Gennaio 2024–ottobre 2026, storico dal 2022 per stimare. Esclusi pareggi e mesi incompleti. USA USD, EU e Trade Republic (TR) EUR. La BA è la media fra percentuali di maggioranze positive e negative riconosciute. Una previsione costante vale 50%.

| Procedura | USA 18+/8− | EU 17+/12− | TR 20+/11− |
|---|---:|---:|---:|
| ET140B | 55,56% | 48,04% | 43,18% |
| A · singolo selezionato sul passato | 54,17% | 57,84% | 35,68% |
| B · coppia selezionata sul passato | 68,06% | 44,36% | 35,68% |
| C · coppia con filtro di correlazione | 68,06% | 44,36% | 35,68% |
| D · L1 | 46,88% | 47,06% | 50,00% |
| D · Elastic Net | 42,36% | 50,25% | 47,50% |
| D · ridge locale | 52,78% | 45,59% | 57,27% |
| E · ridge comune | 49,31% | 41,91% | 43,18% |
| E · Elastic Net comune | 59,03% | 43,63% | 45,68% |

**A e B.** Si stimano ogni mese 30 regressioni individuali e 435 coppie. La selezione progressiva usa solo le prestazioni già mature. In USA la coppia scelta recupera 6/8 maggioranze negative contro 2/8 del singolo, ma perde quattro maggioranze positive (11 contro 15). Il punteggio logaritmico rispetto a 0,5 passa da +0,017 a −0,003 bit per mese. In EU e TR le coppie danno rispettivamente −0,269 e −0,099 bit. I valori esprimono il guadagno medio del log score, non una stima diretta dell’informazione mutua. Il controllo storico di frequenza vale +0,016, −0,016 e +0,041 bit. Nessuno dei 48 contrasti delle procedure supera tutte le durate. [Prestazioni](performance.csv) · [Scelte per mese](policy.csv) · [Bande](bands.csv)

| Mercato | Miglior singolo retrospettivo | BA | Una delle migliori coppie retrospettive | BA |
|---|---|---:|---|---:|
| USA | ΔQ90 | 73,61% | ΔQ90 e W1 centrata | 85,42% |
| EU | ΔQ50 | 75,74% | movimento normalizzato e ΔQ50 | 75,74% |
| TR | W1 | 64,32% | interazione ΔM × ΔD e W1 centrata | 70,91% |

Q90 e Q50 sono i quantili dei logit dei dieci. W1 centrata misura il cambiamento della forma della distribuzione dopo aver sottratto la media. In USA la coppia fissa riconosce 15/18 maggioranze positive e 7/8 negative. Il limite simultaneo inferiore del guadagno contro 50% è almeno +4,07 punti fra le durate, nella famiglia esplorativa di 1.395 modelli. La scelta progressiva non la individua in nessuno dei 26 mesi. Tutto il vantaggio su ΔQ90 da solo si concentra nel 2024. Nella verifica successiva di 2.610 differenze nessun incremento sul singolo supera il criterio simultaneo a tutte le durate. La ricerca precedente sugli stessi dati non è corretta da queste bande. [Modelli fissi](fixed.csv) · [Anni](winners.csv) · [Incrementi](increment.csv)

**C.** Su 34 piani le dimensioni effettive dei ranghi sono 9,25 USA, 8,47 EU e 8,76 TR. Rango lineare 29, poiché ΔQ90−2ΔQ50+ΔQ10 è già determinato dalle tre variazioni. Rispettivamente 10, 10 e 7 coppie su 435 superano la soglia descrittiva di Spearman assoluto 0,8 o di informazione mutua aggiustata a terzili 0,5. La coppia USA ha rho −0,098 e AMI 0,036. Una bassa dipendenza non garantisce utilità predittiva. [Ridondanze](redundancy.csv)

**D ed E.** La penalità è scelta su errori passati. L1 lascia in media 0,03, 1,59 e 0,18 coefficienti attivi per piano dal 2024, Elastic Net locale 5,21, 5,76 e 2,09. Unire i mercati non migliora stabilmente la BA. Le date sovrapposte non sono repliche indipendenti. Il controllo cohort in performance.csv applica i segnali comuni già stimati alla maggioranza di tutte le famiglie, senza cambiare il target di addestramento. È distinto da F.

## F · Una previsione per ogni ETF idoneo

Confronto aggiunto su richiesta durante ET143. Stesse date e stessa specifica per addestramento sui dieci oppure su tutti i rappresentanti idonei. Rendimento semplice fra aperture da Q e correzioni ET126. Un solo rappresentante P01 per famiglia, righe con esito valido. Peso totale identico per data di addestramento. Segnali individuali ET119 e due variabili comuni congelate. Si varia il campione della nuova regressione, non l’addestramento dei segnali a monte. I dati dei singoli ETF non si ottengono duplicando il voto di gruppo.

| Mercato | Mesi comuni | Dieci, ETF-mese | Tutti, ETF-mese | Ticker distinti sui dieci / tutti | Famiglie valide per mese |
|---|---:|---:|---:|---:|---:|
| USA | 33 | 330 | 2.343 | 27 / 72 | 71 |
| EU | 34 | 340 | 3.545 | 34 / 124 | 96–110 |
| TR | 32 | 320 | 29.126 | 50 / 1.297 | 717–1.081 |

35.014 contro 990 osservazioni, 35,4 volte, con gli stessi 99 mesi-mercato. Includendo anche il mese TR con nove esiti su dieci si arriva a 35.957 ETF-mese. La mediana ET119 include i rappresentanti validi anche se privi di previsione. Il confronto richiede una previsione utilizzabile. I ticker possono ripetersi fra panieri e mesi.

### Riconoscere un forte rialzo rispetto a tutti gli altri esiti

AUC media a pari peso per mese con entrambe le classi. 50% corrisponde al caso. Non è la percentuale di ETF che salgono né il rendimento.

| Mercato | Test su tutti, training dieci → tutti | p originale ET119 | Test sui dieci, training dieci → tutti | Mesi informativi tutti / dieci |
|---|---:|---:|---:|---:|
| USA | 65,24% → 76,63% | 78,18% | 45,51% → 46,47% | 32 / 28 |
| EU | 52,75% → 79,93% | 79,33% | 56,76% → 55,37% | 30 / 26 |
| TR | 55,58% → 81,04% | 81,41% | 51,26% → 47,20% | 32 / 22 |

L’incremento di AUC e la riduzione del Brier contro il training sui dieci sono robusti sul paniere intero nei tre mercati. Il segnale p iniziale già raggiunge livelli simili. Nessun miglioramento robusto sui dieci. Nella diagnosi aggiuntiva limitata ai soli estremi, la stessa probabilità di forte rialzo addestrata su tutti dà AUC 39,88%, 50,50%, 43,23% sul catalogo idoneo. Non è un modello addestrato appositamente sul segno fra estremi. La distinzione fra rialzi ed esiti ordinari spiega parte rilevante delle alte AUC. [Estremi](tails.csv)

### Crescita e segno assoluto

| Mercato | Spearman crescita su tutti, training dieci → tutti | Errore assoluto medio su tutti, dieci → tutti | Errore della media storica | Brier rendimento positivo, dieci → tutti |
|---|---:|---:|---:|---:|
| USA | +0,006 → +0,022 | 4,19 → 3,70 pp | 3,60 pp | 0,239 → 0,247 |
| EU | +0,030 → −0,027 | 3,04 → 2,72 pp | 2,59 pp | 0,261 → 0,241 |
| TR | +0,017 → −0,038 | 4,08 → 2,99 pp | 2,91 pp | 0,262 → 0,255 |

Su tutti l’errore scende rispetto alla stima addestrata sui dieci, ma la semplice media passata di tutti ha errore inferiore nei tre mercati. Nessun ordinamento utile dimostrato. [Pannello](panel_summary.csv) · [Bande di F](panel_bands.csv)

## Controlli e ripresa

Bootstrap circolare sincronizzato su 34 mesi di calendario con lacune, 12.000 repliche per durata di 3, 6 e 12 mesi. Famiglie separate per procedure, modelli fissi, incrementi successivi e 30 confronti del pannello. Campioni piccoli e storico esplorato. Nessuna promozione, UNICA invariata. Prossimo controllo proposto, apprendere il segno condizionato all’estremo sull’intero universo e verificare separatamente il trasferimento ai dieci, conservando ΔQ90 e W1 centrata per nuove date.

Replica da research/perseo_20261124/et con `bash et143/replica.sh`. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Archivio privato autorizzato inputs/ETF/Perseo_Q_Ricerca_20261213.zip o variabile PERSEO_Q, SHA-256 471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424. Previsioni individuali private, 37.519 righe prima degli esiti e impronte per data in panel_lock.csv. Archivio privato Perseo_ET143_risultati.zip SHA-256 a2ce2fc79ff95e2f56396523070efb29585df6c0953a0d4085ff53767a2cb028. Verifiche delle etichette da aperture, selezione solo su esiti conclusi prima del piano, replica di 22 CSV con impronte identiche. Stessi dati e autore.

[Protocollo](https://github.com/AM1975MA/Test/commit/244dfa550e55a268c6c7684d8db9b48db00fa65f) · [Estensione F](https://github.com/AM1975MA/Test/commit/536d3706a8f1f6f340ff0397fe778df9fd3387e2) · [Procedure](https://github.com/AM1975MA/Test/commit/4c5cf5ee52e6f72c64978e7cfb3b57aba2178ded) · [Previsioni F](https://github.com/AM1975MA/Test/commit/c1dba40504e19d0e1dfdca187f9a1870354b68e0) · [Esiti F](https://github.com/AM1975MA/Test/commit/b709a55a04a0c545f20fd97139f957536f554cac) · [Esiti A–E](https://github.com/AM1975MA/Test/commit/06328cd55c803e64800796130f9756e127cacba8)