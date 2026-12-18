# Perseo · ET135 e ET135B · Profondità della graduatoria L07

18 dicembre 2026 · [Rapporto](Perseo_ET135.html) · [Tabella dei 420 risultati](Perseo_ET135_risultati.csv) · [Protocollo ET135](../../../../docs/perseo/esperimenti/2026-12-18_ET135_v1.md) · [Protocollo ET135B](../../../../docs/perseo/esperimenti/2026-12-18_ET135B_v1.md)

**Quanto deve essere ampio il gruppo di ETF da riordinare per individuare i futuri vincitori?** La regola dinamica D non raggiunge il criterio registrato in nessun mercato. Tenere R come riferimento dei dieci e ORIG come termine di confronto per i primi due. Il risultato lascia aperta la profondità ottimale. Nessuna modifica al modello operativo. L01–06 e L08–15, UNICA, E14 e V01 restano congelati.

## Test principale

Stessi dati di [ET134](../et134/README.md), 58.030 osservazioni ETF-piano idonee in 174 piani tra gennaio 2022 e ottobre 2026. Primo piano mensile, USA in USD, EU e TR in EUR, un rappresentante P01 idoneo per famiglia. Forte rialzo o ribasso se il rendimento tra le aperture dei due piani mensili si discosta di almeno 5 punti percentuali dalla mediana dei rendimenti validi del paniere. Nessun recupero di dati dopo la scadenza. La graduatoria è l’unico elemento in prova. Nessuna scelta di titolari, pesi od ordini di portafoglio.

R usa il prodotto intero dei ranghi ET90 e ORIG nei primi venti ET90. D varia soltanto la profondità K. Per ciascuna data si calcola l’eccesso positivo x della probabilità ET90 di rialzo sulla media degli idonei. K arrotonda per eccesso (Σx)² / Σ(x²), con minimo 10. Se il punteggio è uniforme si considerano tutti gli idonei. X usa il prodotto su tutti gli ETF. Il confronto con X serve a verificare se il filtro aggiunge valore.

G consente ai primi due ORIG di entrare nel riordino. F dà maggior rilievo alla testa sommando i reciproci dei ranghi aumentati di uno, con frazioni esatte e spareggio ET90. Le otto combinazioni delle tre scelte D, G e F includono R. I ordina per ORIG i dieci di R, DI quelli di D. Completano i 14 metodi ORIG, L07, ET90 e X. Nessuna ottimizzazione dei parametri dopo la misura.

| Paniere | K mediana e intervallo | Mesi NDCG | NDCG@10 R | NDCG@10 D | D − R | D − X |
|---|---:|---:|---:|---:|---:|---:|
| USA | 18 (12–30) | 32 | 0,36099 | 0,36837 | +0,00737 | +0,02710 |
| EU | 27 (21–46) | 30 | 0,33055 | 0,33006 | −0,00049 | −0,00542 |
| TR | 182,5 (142–289) | 28 | 0,43379 | 0,42364 | −0,01015 | −0,00280 |

K descrive le 33, 34, 28 date principali dal 2024. NDCG@10 assegna ai rialzi sconti decrescenti per posizione e divide per la disposizione ideale. Si escludono un mese USA e quattro EU senza vincitori forti. Nessun paniere raggiunge il margine di +0,01 su R. Senza i tre mesi più favorevoli D − R è −0,00321, −0,00054, −0,03840. Le bande simultanee a blocchi di tre, sei e dodici mesi comprendono zero rispetto a R e X per la NDCG@10. In TR le bande di D e DI rispetto a ORIG sono positive alle tre lunghezze. L’evidenza riguarda quel confronto specifico.

T2 pesa i primi due esiti (+1, 0, −1) con sconti normalizzati 1 e 1/log₂(3). D lascia intatti i primi due di R in USA ed EU. In TR il saldo aumenta di 0,02763 su 28 mesi e di 0,02345 su tutti i 33 completi. Rimangono 27 rialzi e si passa da 23 a 21 ribassi nel principale. Tutta la differenza di saldo proviene da marzo 2025 e luglio 2026. Il confronto esteso include un mese in più di ET134 in TR perché le graduatorie confrontate cambiano.

## Perché il recupero dei nomi esclusi non risolve il problema

Su TR, D ammette 23 delle 42 occorrenze dei primi due ORIG escluse dai venti ET90. Di queste, 21 entrano nei dieci, sei nei primi due. G da solo le ammette tutte e ne porta 34 nei dieci e sette nei primi due. Nel confronto G contro R i 34 ingressi nei dieci contano 8 rialzi forti, a fronte di 15 usciti. Il recupero ha un costo in termini di vincitori persi. In USA le dieci occorrenze recuperate da G non contengono rialzi e sostituiscono sei rialzi. L’Europa guadagna un rialzo.

| Effetto medio su NDCG@10 a parità delle altre scelte | USA | EU | TR |
|---|---:|---:|---:|
| Profondità D | +0,00652 | +0,00034 | −0,00990 |
| Recupero G | −0,01563 | +0,00286 | −0,01180 |
| Fusione F | +0,00854 | −0,01206 | −0,02071 |

Ogni valore media le quattro differenze ottenute attivando quella modifica. Nessun effetto è positivo ovunque. Le varianti secondarie restano diagnostiche.

## ET135B · Limiti condizionati sui dati mancanti

In TR la differenza D − R sul campione principale perde 0,01786 di NDCG@10 per la composizione dei dieci e guadagna 0,00771 per il loro ordine rispetto alla media delle permutazioni di ogni decina. In tutti i mercati l’intero divario dei punteggi per rialzi deriva dai posti 3–10. Aggiungendo cinque date escluse, D − R in TR è compreso fra −0,01667 e −0,01051 mantenendo fisse le etichette e la mediana P01. Si conoscono esattamente 31 differenze su 33. Negli altri due mesi ogni esito mancante ha lo stesso valore in entrambe le graduatorie. Questi limiti descrivono gli esiti assenti e non rappresentano bande di confidenza. D − X cambia segno passando da −0,00280 a +0,00178.

Storico già esaminato. Disponibilità dei cataloghi e rettifiche dei prezzi restano da certificare. Due date EU di questo periodo con chiusura locale successiva alla data di conoscenza di UNICA sono escluse nella sensibilità known. Per una verifica successiva tenere fissa la composizione dei dieci di R, confrontare l’ordine interno a parità di candidati e misurare separatamente rialzi e ribassi nei primi due. Richiedere date nuove prima di qualsiasi promozione.

## Replica e controlli

Da `research/perseo_20261124/et` eseguire `bash et135/replica.sh` nel checkout completo del ramo di ricerca. Ambiente Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0. Ripristinare la copia privata autorizzata `inputs/ETF/Perseo_Q_Ricerca_20261213.zip` con SHA-256 `471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424`. Nessun prezzo grezzo in questa cartella.

- ET135 · [registrazione](https://github.com/AM1975MA/Test/commit/5ed80fdaef3934b8ea0af49486c62c30e65c0681) · [posizioni](https://github.com/AM1975MA/Test/commit/9b511d8c13916c857e958d169ee29667afcd1820) · [misure](https://github.com/AM1975MA/Test/commit/539b3dc221e5878fea54d9cb131fdc17f6539ddd) · [verifica indipendente](revisione.md). [Profondità per data](lock/clock.csv), [copertura](out/coverage.csv), [mesi](out/monthly.csv), [sintesi](out/summary.csv), [bande](out/bands.csv), [esclusioni](out/access.csv), [cambi](out/moves.csv), [limiti T2](out/bounds.csv).
- ET135B · [registrazione](https://github.com/AM1975MA/Test/commit/b88e76041d50a17736bd199117e7cec0b0cb542f) · [misure](https://github.com/AM1975MA/Test/commit/91eddd847ad444d8f74d8cc4c12fe285fc62796b) · [controprova](b/revisione.md). [Limiti e componenti](b/summary.csv), [date](b/monthly.csv).
- Riconciliate 835 osservazioni mensili del padre. Riprodotti 522.270 ranghi, 114 contrasti per tre lunghezze di blocco con 12.000 estrazioni sincronizzate e 57 scomposizioni. I 13 contrasti costanti per lunghezza restano fuori dal massimo standardizzato. Cifre arrotondate separatamente.
