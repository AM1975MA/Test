# Perseo · ET184 · Un confronto statistico fra strategie

21 dicembre 2026 · [Piano iniziale](PIANO.md) · [Scelte fissate](SCELTE.md) · [Analisi successiva](ESTENSIONE.md) · [Revisione indipendente](REVISIONE.md) · [Rapporto interattivo](https://chatgpt.com/library?file_id=libfile_fde3_f-2887b2b5284c8191b1779857f1e3b35a_549d1bce98388191a0aeb13709c4eff9&account_id=personal)

**Mandato.** L'operatività futura interesserà esclusivamente Trade Republic. USA ed EU sono campioni di confronto. L'obiettivo è capire quale regola regge a cambiamenti del paniere e del periodo, isolare i meccanismi utili e stabilire se combinarli. Ogni conto è simulato separatamente nella sua valuta locale. Nessuna ripartizione del capitale tra le aree.

**Verdetto.** Nessun modello dimostra superiorità statistica. UNICA rimane il riferimento ed E14 la candidata precedente. Per la prossima prova conservare R3 come confronto semplice per i panieri TR e R2 per misurare il contributo della concordanza con i pesi F7. Le due ricomposizioni sono diagnostiche posteriori. Nessun aggiornamento operativo.

## 1. Quale modello è superiore?

Le 100 repliche stratificate per ciascun 40%, 60% e 80% del catalogo sono annidate. 300 per area, 900 complessive. Repliche 1–70 per scegliere, 71–100 per verificare. TR contribuisce per 90 dei 270 panieri della verifica. Misure dal 3 gennaio 2022 all'apertura del 2 novembre 2026, 58 mesi, al netto dei costi simulati D2 e prima delle imposte. Aperture locali distinte. I 900 panieri condividono titoli e mesi già studiati. Il riscontro riguarda la composizione e non costituisce una conferma su date nuove.

| Regola | Ruolo | CAGR mediano 270 | CAGR mediano 90 TR | Perdita P90 TR | Vittorie TR su UNICA |
|---|---|---|---|---|---|
| UNICA | Riferimento | 20,93% | 25,37% | 38,02% | — |
| E14 | Candidata precedente | 23,33% | 28,02% | 39,27% | 73/90 |
| V | Scelta a finestre sui 630 | 22,48% | 28,82% | 47,91% | 63/90 |
| S10 | CAGR sui 630 | 27,48% | 30,68% | 48,18% | 74/90 |
| S00 | Massimo osservato sui 270 | 28,06% | 30,83% | 45,04% | 70/90 |
| S11 | Massimo osservato sui 90 TR | 25,30% | 33,43% | 47,51% | 78/90 |
| R2 | Approfondimento, peso F7 con C | 24,26% | 32,35% | 36,52% | 86/90 |
| R3 | Approfondimento, 50/50 | 24,32% | 31,75% | 35,02% | 87/90 |

La perdita P90 è il 90° percentile dei drawdown massimi individuali alle aperture, espresso in valore positivo. S11 ottiene 8,06 punti in più di UNICA tra mediane su TR. La mediana dei 90 scarti appaiati è +7,60 punti. L'intervallo semplice a blocchi per la differenza di mediane va da −3,45 a +25,96 punti e quello simultaneo da −28,22 a +44,34. 0/276 differenze significative sui 270 e 0/276 su TR dopo correzione congiunta, anche con blocchi di tre e dodici mesi. Se si omette luglio 2022 dai rendimenti realizzati, il margine di S00 su S10 nei 270 e quello di S11 su A11 nei 90 TR cambiano segno.

Il confronto è condizionato ai percorsi osservati. Ai fini dell'incertezza si usano 4.000 sequenze comuni di 58 mesi in blocchi circolari di sei, mantenendo gli stessi mesi per conti e regole. Si ricalcola il CAGR di ogni conto e si confrontano le mediane. Correzione a un passo col massimo assoluto dei contrasti centrati, divisi per la loro deviazione standard bootstrap. Famiglie distinte definite nel piano, compresa quella con 552 confronti primari. I mesi sono pochi, le finestre si sovrappongono, i modelli non vengono riaddestrati a ogni ricampionamento. [Tabelle per coppia](out/coppie.csv) · [Scarti appaiati](out/appaiati.csv) · [Piano](PIANO.md) · [Riferimento metodologico](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## 2. Come usare la statistica per migliorare i singoli componenti?

[42 confronti su 15 componenti](out/layer_verifica.csv) · [Bande per componente](out/test_layer.csv) · [Abbinamenti fattoriali](out/effetti.csv) · [Riepilogo](out/robustezza.csv) · [Incertezza](out/test_fattori.csv). Effetti in punti di CAGR rispetto a E0444 standard quando non altrimenti specificato.

- L01–L03. Il filtro più severo migliora TR di 0,27 punti ma aumenta la perdita P90 di 2,88. Rimuovere il recupero degli equivalenti costa 1,25 punti. Il ripiego sul rialzo estremo costa 4,11. Mantenere gli equivalenti e verificare la disponibilità alla singola data.
- L04–L06. La sola probabilità P riduce il CAGR TR di 0,79 punti. La previsione del vantaggio V lo alza di 2,65 su TR e lo riduce di 2,38 sui 270. Il dimezzamento sul doppio calo costa 2,20 punti su TR. C richiede sia P superiore al 50% sia V positivo. Su 3.767 decisioni standard valutabili dal 2024 su TR, l'esattezza della scelta lorda passa dal 47,09% al 51,77%. L'errore di P supera quello della previsione costante al 50% e V non batte la previsione nulla in errore quadratico. Verificare la calibrazione prima di concentrare il peso. [Previsioni](out/previsioni.csv) · [Scarti temporali](out/previsioni_blocchi.csv).
- L07–L09. Il solo momentum come ripiego costa 16,49 punti su TR, i primi due in graduatoria 6,21. Togliere l'obbligo di cluster distinto nel ripiego aggiunge 1,96 punti su TR e 2,05 sui 270. Il cambiamento non elimina la stratificazione iniziale dei panieri. In 56 su 90 casi TR l'ultimo scambio F7 non cambia il CAGR.
- L10 e L15. Solo raddoppiare il costo percentuale da 15 a 30 pb per lato, a ticket invariato di un'unità, esclude zero dopo correzione su 84 confronti a sei mesi. Perdita di 4,47 punti sui 270 e 5,73 su TR. Su TR il risultato è sensibile alla lunghezza del blocco. Ritardare di una seduta costa 2,52 punti su TR. La combinazione con costi raddoppiati e altri 10 pb sugli stop costa 8,56. Sono stress imposti.
- L11–L12. Togliere il tetto di crisi migliora il CAGR TR di 1,11 punti. Disabilitare la protezione shock aggiunge 1,33 punti e aumenta la perdita P90 di 1,09. Pesi uguali contro la concentrazione E0444 aggiungono 2,57 punti su TR e tolgono 12,25 punti di perdita P90. Sui 270 la crescita scende di 2,45 punti. Verificare le pesature per ciascuna area.
- L13–L14. Rimuovere il Freno costa 4,44 punti su TR. Rimuovere TRAIL costa 3,00 e alza la perdita P90 di 3,92. L'attesa fissa di quattro sedute costa 0,53 punti e aumenta la perdita di 1,90. Conservare il rientro adattivo come riferimento.

**Concordanza.** Sui 90 TR il passaggio a C migliora la mediana in 80 abbinamenti di configurazioni su 80, tipicamente di 1,33 punti. Su USA ed EU zero su 80. Su TR il segno positivo si ripete 43/80 volte sui 210 della scelta, 74/80 sui 300 complessivi, 16/80 sul catalogo intero. Nel 2024, 2025 e nei primi dieci mesi 2026 le frequenze sui 90 sono 80, 27 e 42 su 80. Gli 80 confronti usano gli stessi mercati e periodi. Nessuno dei 45 effetti e differenze fra aree esclude zero dopo correzione. A parità di pesi, S11 batte S10 su 48/90 conti TR e solo 42/90 togliendo i tre mesi più favorevoli al vantaggio logaritmico medio. [Concordanza](out/concordanza.csv) · [Episodi](out/episodi.csv).

## 3. Quali ricomposizioni conservare?

Il criterio di stabilità sceglie la mediana più alta tra le 47 mediane mobili a dodici mesi. Scegliendo solo sui risultati USA ed EU si ottiene E0244_00000 con CAGR mediano del 30,17% sui 90 TR. Scegliendo sui soli 210 TR si ottiene E0344_10000 con 28,65%. I segnali a monte possono essere stimati sui tre mercati. Il filtro di perdita P90 per area in selezione conserva solo UNICA e F7. Le scelte di gennaio effettuate a dati interrotti a novembre precedente, su 630 e 420, deludono nel 2024 su TR e superano UNICA nel 2025 e nei dieci mesi del 2026. Si confrontano tratti di conti distinti. [Modelli e selezioni](out/modelli.csv) · [Tratti annuali](out/annuali.csv).

R2 e R3 mantengono le coppie della selezione di S11, recupero degli equivalenti, scambio finale F7, riserva, TRAIL corretto, Freno e rientro adattivo. Non impongono diversità di cluster nel ripiego, tetto di crisi o shock. R2 limita il favorito ai pesi F7, di norma due terzi contro un terzo, invertendolo solo con C. R3 divide in due la quota investibile prima delle protezioni. I pesi effettivi possono quindi essere diversi dal 50/50. In queste due varianti la perdita P90 sui 90 TR scende rispetto a S11 di 10,99 e 12,49 punti. Il vecchio limite di rischio per singolo conto rispetto a UNICA resta rispettato soltanto in 38/90 e 43/90, contro 8/90 di S11.

Su tutti i 300 TR, R3 dà 32,64% mediano e 35,53% di perdita P90. Sul catalogo TR intero R3 scende in graduatoria, 49,91% contro 54,44% di E14 e 60,89% di S11. Su 35 finestre a 24 mesi R3 batte la mediana di UNICA solo 12 volte nei 90 TR e R2 13. I confronti successivi sono esplorativi. [Ricomposizioni](out/ricomposizione.csv) · [Confronti diretti](out/appaiati_extra.csv) · [Bande](out/test_ricomposizione.csv) · [Taglie](out/taglie_extra.csv).

## 4. Replica e fonti

Dal pacchetto privato estratto, nella cartella che contiene et184, usare `bash et184/replica.sh` per controllare impronte, matrici, contabilità e misure dei sottogruppi. Per ripetere dall'origine usare `bash et184/replica.sh /percorso/archivi` con i quattro ZIP indicati nel [piano](PIANO.md) nella stessa directory. Si crea una directory nuova. Per il rapporto usare `python -B et184/rapporto.py`. Ambiente verificato Linux, Python 3.12, NumPy 2.3.5, pandas 2.2.3, zstandard 0.25, SciPy 1.17, scikit-learn 1.8, unzip e g++. Nessun collegamento esterno necessario al ricalcolo.

Le 40 tabelle e configurazioni della replica integrale coincidono con l'originale. I CSV compressi si confrontano dopo decompressione. Verificate 195.048 corrispondenze con ET182 e 75.600 con ET183. L'archivio privato include anche le matrici individuali e le sequenze di 6.972.181 eseguiti simulati di base inclusa la fase di inizializzazione, sui 20 modelli e controlli della diagnosi. Gli altri percorsi si ricreano dalle regole. [Controllo contabile](out/contabilita.csv) e [stress](out/contabilita_stress.csv).

Il simulatore mantiene lo stato precedente al 2022, utilizza date e disponibilità di fonte già conservate ed esclude le imposte. Le aperture possono sottostimare la perdita infragiornaliera. La prova senza 112 integrazioni D2 conserva coppie e segnali a monte. L'eseguibilità effettiva dei prezzi, i rendimenti totali e la disponibilità originaria restano da accertare. Il successivo controllo utile è a regole fisse su date nuove, con R2, R3, S11, E14 e UNICA sul catalogo TR intero e sui sottoinsiemi. Tenere USA ed EU come verifica di trasferibilità.
