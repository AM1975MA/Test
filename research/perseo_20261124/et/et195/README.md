# ET195 · Quanto dipendono le finaliste TR dai settori?

22 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». [Piano r1](https://github.com/AM1975MA/Test/blob/184fb8b8d78c5ff89b5f77e61dfd5a3c8deb4bcd/research/perseo_20261124/et/et195/PIANO.md) · [Controlli](REVISIONE.md) · [Dati e rapporto riservati](ARCHIVIO.md). Storico già esplorato. Destinazione futura solo TR. Nessun avvio di V01 o ordine reale.

**Decisione.** Tenere UNICA come riferimento. Per la verifica futura in simulazione mantengo UO come prima variante sul catalogo, X come sfidante da seguire in parallelo e E0013 come confronto di rendimento. Nessuna promozione. La debolezza di UO è il margine minimo che rimane togliendo i minerari. Quella di X è la dipendenza da tre mesi. Il primato di E0013 sul catalogo integro cambia quando si restringe l’universo.

## 1. Quanto pesa l’esclusione di oro e argento?

Otto ETF azionari dedicati esclusi su 1.848 TR. Esposizioni indirette e metalli fisici restano ammessi. Zero codici dedicati nei cataloghi di progetto USA ed EU, controlli invariati per questa esclusione. [Copertura](out/copertura.csv). CAGR del 2 gennaio 2024 – 2 novembre 2026, 34 mesi, al netto degli attriti simulati. Calo massimo alle aperture espresso in positivo.

| Modello | CAGR TR integro | TR ridotto | Variazione in punti | Calo ridotto | Sharpe | Sortino | Mediana ridotta su 90 | Batte UNICA | Passa tutti i filtri |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| UNICA | 65,43% | 32,58% | −32,84 | 28,39% | 1,069 | 2,166 | 24,06% | — | — |
| UO | 69,71% | 33,50% | −36,21 | 28,39% | 1,088 | 2,215 | 24,24% | 64 | 15 |
| X | 76,30% | 39,03% | −37,27 | 25,63% | 1,294 | 2,622 | 28,70% | 75 | 21 |
| E0013 | 89,81% | 36,50% | −53,31 | 33,20% | 1,031 | 2,020 | 25,91% | 64 | 1 |

Differenze calcolate prima dell’arrotondamento. ET194 neutralizzava tre contributi a pesi osservati. CAGR rispettivi di 33,40%, 34,94%, 40,81%, 43,82%. La differenza fra gli esperimenti incorpora sia i cinque ulteriori strumenti esclusi sia la riselezione.

## 2. Come cambiano le decisioni?

[Scambi F7](scambi.py), [selezione](selezione.py), [pesi e avvisi](pesi.py), [esecuzione](conti.py). Dal 2020 ricalcolo sulle maschere ridotte senza reintegrare codici. Graduatoria ammissibile dai punteggi originali, gruppi di correlazione sul catalogo ridotto, selezione, calibrazione e veti F7, pesi, riserva, TRAIL, stop e rientri. L’esclusione riguarda una sola area per volta. Restano fissi i segnali esterni, le specifiche e i 210 panieri di sviluppo delle stime DIN e O_7. Non si simula la rimozione economica del settore dai dati di mercato. UO aggiunge O_7 a UNICA. X applica O_7 a DIN senza vincolo di correlazione, con tetto di crisi e filtro shock di UNICA dal 2024. C è la stessa base senza O_7.

Sul catalogo TR ridotto UO interviene tre volte. Guadagna 0,92 punti su UNICA, perde 0,25 punti nello stress congiunto. X interviene cinque volte e guadagna 1,48 punti su C (37,56%), con 212 ordini contro 194. Il vantaggio di X su UNICA resta positivo nei tre stress, minimo +0,36 punti col ritardo. Il calo di E0013 può superare quello di UNICA di 9,40 punti negli scenari considerati. [Esiti](out/esiti.csv) · [Basi](out/controlli.csv).

## 3. Quali altri settori contano?

14 esclusioni singole, inclusi tre sottogruppi sovrapposti ai settori generali. 38 casi attivi su 42. Su TR senza tecnologia CAGR 32,94% UNICA, 35,98% UO, 72,41% X e 50,72% E0013. Senza energia, 43,76%, 44,20%, 68,69% e 58,04%. Senza materiali inclusi i minerari, 35,72%, 37,11%, 37,29% e 37,68%. Cambiano anche le alternative, quindi le differenze non si sommano.

## 4. Quali sostituti emergono?

[Transizioni](out/sostituzioni.csv) · [Destinazioni](out/settori.csv). Catalogo TR senza minerari, 43 piani completi su 43 per ogni modello. Cambiano 12 coppie, 10 con titolare escluso e due indirette per la modifica della proposta F7 (3 gennaio 2025 e 2 luglio 2026). X registra acquisti in 13 ingressi su 13, inclusi tre nell’energia. Nei panieri X cambia 967 piani su 3.870 contro 987 del ramo con vincolo. Conta 1.166 ingressi, 1.017 con acquisto. L’energia raccoglie 347 ingressi, di cui 297 con acquisto. Gli ingressi sono titoli nella nuova coppia assenti dal piano integro della stessa data. Si contano ripetizioni, eventuali posizioni già presenti e almeno un acquisto entro il piano successivo. Nomi e date nel rapporto privato.

## 5. Cosa scegliere per TR?

UO supera i filtri del catalogo TR in 10 esclusioni su 14, X in 2 (tecnologia ed energia), E0013 in 5. Sui 90 TR X guida per CAGR mediano in tutte e 14. E0013 supera i filtri del catalogo in 10/12 esclusioni attive USA e 8/12 EU, UO e X in zero. I panieri e le esclusioni condividono titoli e calendario.

Sul catalogo TR senza minerari nessuna finalista passa. Per X, +6,45 punti annui su UNICA e −2,76 punti di calo. Il rapporto fra montanti al netto di febbraio 2026 diventa +5,62% cumulato. Tolti anche settembre 2026 e giugno 2024 scende a −2,38%. Sui 90, differenza tra mediane +4,65 punti e mediana degli scarti appaiati +6,99. Lo storico sovrapposto di 58 mesi vede passare X (30,33% contro 23,95% sul catalogo, 28/90 panieri). Le [bande simultanee](out/bande.csv) a sei mesi sul primario includono zero. Per X contro UNICA sul catalogo da −20,74 a +33,64 punti, tra mediane da −22,84 a +32,14. Nessuna inferenza prospettica.

Prossimo passo proposto, verifica dei dati TR prima della simulazione prospettica con regole bloccate. Accertare stato storico, cessati, rendimenti totali, valuta, orari e spread. Nessun cambio automatico di riferimento.
