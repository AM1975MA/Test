# F03 · Cosa rimane del vantaggio di H

29 dicembre 2026 · Perseo ETF · [Piano iniziale](https://github.com/AM1975MA/Test/blob/d5f4c3bfd752a79149f291152186ea6602a93b18/research/perseo_20261124/et/f03/PIANO.md) · [Replica](REPLICA.md) · [685 schede](copertura.csv) · [Conti](cataloghi.csv) · [Incertezza](bande.csv)

**BP resta il riferimento di ricerca.** H è il blocco delle quattro proposte storiche. Con acquisti coperti prima dell'apertura, su TR precede il voto completo BP di 3,69 punti percentuali di crescita annua composta. Il vantaggio cambia molto fra mesi e panieri. La banda simultanea include zero e la disponibilità originaria di tutti i dati è ancora da provare. Nessun aggiornamento operativo. W21-N resta separato.

Ripresa della chat ETF «Chiarimento su W21» e del riesame congiunto del 29 dicembre. La base documentale è la revisione [549e217](https://github.com/AM1975MA/Test/tree/549e217f399f6c6a105cdb850c626179d2b6f22c) e l'archivio privato Perseo_Verifiche.zip. Il riesame aveva evidenziato l'effetto sul conto della capienza misurata a fine giornata e del riuso della cassa. F03 verifica le origini di H e separa l'importo finanziabile dall'eseguito simulato. Storico già utilizzato, regole congelate e nessuna nuova ricerca di parametri.

## 1. Quali test sono stati ripetuti?

| Verifica più approfondita effettuata in F03 | Schede |
|---|---:|
| Esiti rigenerati da input congelati | 11 |
| Ricalcolo parziale, dalla singola formula alla replica di un componente | 207 |
| Solo cronologia | 32 |
| Solo riscontro documentale | 408 |
| Lacuna individuale | 27 |

Le undici schede sono ET12, ET13, ET14, ET175, W11, W12, W14, W15, W16, W21 e W22. ET12–14 condividono un pacchetto. Il conteggio riguarda schede e non esperimenti indipendenti. La [mappa integrata](copertura.csv) aggiorna il [solo censimento storico](storico/README.md) senza trasferire l'esito di una variante all'intera famiglia. Restano da ricostruire ET01–04 e 23 voci OLC. [Impronte](impronte.csv) e [ingressi W13](ingressi_W13.csv).

- **W21.** Su 34 mesi di valutazione da gennaio 2024 a ottobre 2026 sono riconciliate 22.134 tarature e tutti i 109 file previsti. Nei 30 sottopanieri TR la taratura congiunta T perde contro D in 24, con mediana di −9,42 punti di CAGR e un calo massimo peggiore di 2,70 punti. [Confronti originali](../w21/confronti.csv).
- **W22.** I 116 file coincidono. Disattivare insieme le tarature dei pesi e dello stop restituisce 6,17 punti mediani su TR rispetto a T. Rimangono −1,68 punti rispetto a D. Sono mediane di differenze appaiate distinte. L'intervento penalizza USA ed EU. [Confronti originali](../w22/confronti.csv).
- **W21-N.** Collaudo storico ripetuto su 837 percorsi e 187.750 movimenti. Isolare la stima dello stop cambia 56 attivazioni TR e 76 USA per ciascuno dei due modelli dinamici. I gruppi condividono fonti. Zero mesi prospettici completi. Il [protocollo](../w21n/README.md) indica come primo intervallo candidato il 4 gennaio–1° febbraio 2027, subordinato a calendari, acquisizione e attestazioni tempestive. Il modello di registro resta vuoto.
- **Anomalie risolte e aperte.** Ripristinato scores.csv di ET175, 1.099 righe dati e 64 esiti identici. Verificati 120 conti. La regola S resta respinta. Recuperate le dipendenze EQ19B/C e verificati 9.828 percorsi D2 di ET202B. Per W13 i 31 esiti coincidono, ma differiscono due impronte su 31 input. W13 resta parziale. [Dettagli storici](storico/README.md).

## 2. Gli alberi di F02 si riproducono?

[LightGBM nativo](ranking/README.md) riproduce 3.506.624 punteggi su 12.772 stime e 38.316 coppie, scarto zero. La replica riguarda il motore nativo e gli input salvati. Nei 116 massimi a pari merito USA, 35 non rispettano la precedenza prevista per Ridge. Correggendo solo tale precedenza cambiano 79 coppie di voto in 65 revisioni su 18 universi. Dopo il riesame della gestione cambiano gli ordini in 26 delle 32 combinazioni di ramo e universo coinvolte, con effetti sul CAGR da −2,755 a +2,745 punti. I saldi dei tre cataloghi interi restano identici. BP non usa questo spareggio. Non è stato sovrascritto F02.

## 3. Quanto si riesce a ricostruire di H?

[Origini e tagli](dati/LEGGIMI.md) · [Controllo dei saldi U47](u47.csv) · [Verifica fino agli eseguiti](catena.csv)

Il codice originale core47.py è presente nello ZIP U47 del 28 novembre. È superata la lacuna segnalata da W08 e W09 per quel sorgente. Verificate le metriche da 267.300 saldi su 162 curve e 1.620 periodi. Il campo storico di controllo su sei casi è una costante nel riepilogo. La prova effettiva è la riesecuzione separata delle sei simulazioni di riferimento, 9.900 saldi, 468 decisioni mensili e 3.530 ordini coincidenti fino a giugno 2026. A 15 punti base ricostruito anche il blocco U44 di W09. Le altre varianti U47 non sono tutte rieseguite.

Riconciliati 177.120 ranghi U76 inclusi gli assenti, 269 piani attivi U109, 271 piani F7 e 8.339 formazioni per ciascuna regola D e NO_CLUSTER. S11 riproduce 3.405 stime valide con 372 verifiche trimestrali. In EU il calendario alternativo cambia i nomi in 110 delle 2.460 formazioni delle metà per regola, nessuna sul catalogo intero. I piani rigenerati riproducono esattamente i saldi e gli ordini di 558 percorsi completi e 837 prefissi. I tagli conservano i segnali esterni indicati nel verbale. Restano irrisolti alcuni dati intermedi, la composizione disponibile all'epoca e l'ora di pubblicazione. H resta una diagnosi storica.

## 4. Quanto incide la cassa?

Tre cataloghi e 90 metà W17 sovrapposte, da gennaio 2020 all'apertura del 2 novembre 2026, 82 mesi. Capitale iniziale di 10.000 euro su TR ed EU e 10.000 dollari negli USA. Saldi netti dei costi simulati prima delle imposte. I cali massimi si misurano alle aperture. BP aggrega nove proposte Ridge e quattro storiche con voto per coppia diversa. R e H isolano i due blocchi dopo l'avvio storico comune e conservano le difese previste. I quattro voti H condividono molte informazioni.

| Catalogo TR | CAGR iniziale | CAGR con prenotazione | Calo massimo | Calmar | Sortino | Saldo finale € |
|---|---:|---:|---:|---:|---:|---:|
| BP | 23,34% | 16,91% | −28,93% | 0,584 | 1,213 | 29.083 |
| H | 26,81% | 20,60% | −27,16% | 0,758 | 1,467 | 35.963 |
| R | 13,18% | 12,51% | −39,16% | 0,319 | 0,866 | 22.374 |
| H con modalità BP | 27,31% | 21,18% | −28,03% | 0,756 | 1,513 | 37.176 |

Il [conto iniziale](controllo_BP.csv) coincide con W31 in 279 percorsi, 483.786 saldi e 155.556 ordini. La [variante finanziata in anticipo](esecuzione.csv) riduce il CAGR TR di BP di 6,43 punti e quello di H di 6,21. L'effetto comprende limite di prezzo, disponibilità e riesame. La differenza fra H e H con modalità BP mostra che anche la gestione successiva allo stop conta.

Ordini a una seduta, quote intere, commissione unitaria più 15 punti base per lato, altri 10 sugli stop. Cassa impegnata prima delle vendite al limite del 102% della chiusura precedente più costi, riesame successivo in caso di fondi insufficienti. Quantità all'invio limitate al 10% del volume mediano delle 20 sedute precedenti. Il volume della giornata limita a posteriori gli eseguiti simulati e non viene usato per liberare budget simultaneo. Questo vincolo non prova la liquidità in apertura. Nello stress la soglia è 1%, il costo è 30 più 50 punti base sugli stop.

[Controllo indipendente TR](revisore/LEGGIMI.md) su 624 conti, 1.087.008 saldi e 346.372 eseguiti simulati. Scarto massimo inferiore a 8 × 10⁻¹² euro. Con la sola mediana, 3.366 combinazioni di strumento e seduta superano l'intero volume giornaliero e 1.649 eseguiti ricadono su barre che non soddisfano i requisiti W10. Con entrambi i limiti i due conteggi sono zero. Mancano dati di asta ed eseguiti del broker.

## 5. Che cosa aggiunge il confronto semplice?

| CAGR con doppio limite | BP | H | R | ETF ampio | Rotazione 126 |
|---|---:|---:|---:|---:|---:|
| TR | 16,91% | 20,60% | 12,51% | 13,43% | 3,82% |
| USA | 38,51% | 47,64% | 19,36% | 14,31% | 0,25% |
| EU | 9,00% | 13,04% | 7,53% | 9,00% | 4,46% |
| TR stress | 7,97% | 13,90% | 3,74% | 13,42% | 0,30% |
| USA stress | 32,36% | 42,22% | 14,50% | 14,30% | −4,04% |
| EU stress | 2,33% | 7,70% | 0,89% | 8,98% | 2,98% |

[Cataloghi e periodi](cataloghi.csv) · [Rendimenti log mensili](mesi_cataloghi.csv). Sul catalogo TR in stress a H rimangono circa 0,48 punti rispetto all'ETF. In EU in stress H gli resta dietro. Gli ETF ampi delle griglie sono IE00B5BMR087, SPY ed EXSA.DE. Acquisto unico alla prima apertura finanziabile con dimensionamento al 95% e liquidità residua. Su TR il primo eseguito è il 30 gennaio 2020 per la finestra sui volumi. La disponibilità al broker non è verificata. M126 seleziona mensilmente i primi due rendimenti a 126 sedute fino alla chiusura precedente, equipondera l'esposizione obiettivo BP alla revisione e usa le difese comuni. Confronta una regola di gestione diversa. Per isolare la modalità a parità di nomi e pesi usare H_modoBP.

## 6. Il vantaggio è credibile?

| H meno BP nella prova centrale | Scarto CAGR, punti | Mediana su 30 metà | Vittorie CAGR | Calmar e Sortino migliori | Banda 95% in punti log annui |
|---|---:|---:|---:|---:|---:|
| TR | +3,69 | +1,79 | 17/30 | 17/30 | −13,92 a +20,14 |
| USA | +9,13 | +5,72 | 22/30 | 20/30 | −12,42 a +25,19 |
| EU | +4,03 | −0,16 | 14/30 | 12/30 | −5,49 a +12,76 |

[Periodi](anni.csv) · [Concentrazione](concentrazione.csv) · [Metà](meta.csv) · [Bande](bande.csv). Gli scarti sono calcolati prima dell'arrotondamento. Su TR fino a fine 2025 H cresce del 21,10% annuo contro 15,40% di BP. Da gennaio 2024 alla fine osservata, a posizioni conservate, 34,94% contro 23,90%. Nei soli dieci mesi del 2026 il rendimento cumulato è invece 13,99% contro 23,11%. Maggio 2026 contribuisce per il 62% del saldo logaritmico a favore di H. Escludendolo dalla serie già realizzata, lo scarto annualizzato scende a +1,40 punti. Omettendo i tre mesi più favorevoli, il differenziale log cumulato diventa −16,12 punti. Sono diagnosi a posteriori, senza ricalcolare gli ordini successivi.

Su TR si stimano +3,11 punti log annui, una grandezza diversa dallo scarto di CAGR. Bootstrap circolare appaiato sulle date, 10.000 campioni, seme 29032026, blocchi di sei mesi e controllo a tre e dodici. Correzione simultanea su 60 confronti per periodo e blocco, senza correzione per l'intera storia della ricerca. Le tre bande TR includono zero. Le metà misurano la sensibilità alla composizione. Non vanno sommate come osservazioni indipendenti.

**Punto di ripresa.** Chiudere le discordanze di W13, acquisire prove della composizione e della disponibilità temporale dei dati, verificare gli eseguiti e mantenere il registro W21-N distinto. Se H sarà ricostruibile in tempo utile, servirà un protocollo dedicato fissato prima di osservare nuovi esiti. La verifica odierna non soddisfa i requisiti di passaggio.
