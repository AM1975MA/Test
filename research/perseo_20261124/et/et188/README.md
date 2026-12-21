# Perseo · ET188 · Quali strategie portare alla verifica finale?

**21 dicembre 2026 · Confronto storico concluso.** Terrei UNICA come riferimento e porterei avanti due domande distinte. La prima riguarda **E0013 senza interventi settimanali**, l'unica strategia che supera i criteri economici su tutti e tre i cataloghi completi. La seconda riguarda **UNICA con le sole opportunità settimanali O_7**, prima secondo la priorità fissata sui panieri TR fra le combinazioni che passano il catalogo TR. E14 rimane il confronto già candidato. Nessuna promozione operativa.

La scelta dipende dal tipo di prova. Il catalogo completo simula un conto con l'intera offerta disponibile nel modello. I panieri misurano quanto il risultato cambia quando si restringe l'offerta al 40%, 60% o 80%. Non costituiscono 90 storie di mercato indipendenti. Il campione principale copre 34 mesi, dal 2 gennaio 2024 all'apertura del 2 novembre 2026. CAGR dopo attriti simulati, prima delle imposte.

[Piano iniziale](PIANO.md) · [Controllo per singola settimana](OMISSIONI.md) · [Revisione e limiti](REVISIONE.md) · [Dati e replica](DATI.md)

## 1. La scelta tra le strategie di partenza

**E0414** è la variante ricordata come «e414». Condivide con E14 ed E0013 i titolari e le protezioni, ma porta il peso del favorito al 100% in due dei quattro stati previsti. E0013 lascia sempre una quota al secondo ETF prima delle protezioni. Su TR E0414 esclude il secondo in 1.762 dei 3.870 piani di verifica. Questo riduce le possibilità di correggere i pesi durante il mese.

| Strategia | CAGR mediano TR | Stress combinato | Entro il limite di perdita | Tutti i filtri | CAGR catalogo TR | Filtri sul catalogo |
|:---|---:|---:|---:|---:|---:|:---|
| UNICA | 42,29% | 28,11% | 90/90 | — | 65,43% | Riferimento |
| E14 | 46,58% | 29,80% | 44/90 | 7/90 | 81,01% | No |
| **E0013** | **48,26%** | **32,66%** | **27/90** | **7/90** | **89,81%** | **Sì** |
| E0414 | 46,78% | 32,62% | 9/90 | 3/90 | 92,93% | No |
| E0414 con concordanza | 49,76% | 34,10% | 14/90 | 5/90 | 93,05% | No |
| R3 | 50,87% | 33,04% | 59/90 | 9/90 | 69,88% | No |
| DIN | 52,29% | 34,42% | 58/90 | 13/90 | 72,75% | No |
| DIRETTO | 52,45% | 34,88% | 56/90 | 10/90 | 74,85% | No |
| S11 | 55,84% | 35,95% | 16/90 | 5/90 | 92,10% | No |

I filtri si applicano allo stesso conto. Si richiedono almeno un punto di CAGR su UNICA, nessuno svantaggio nei tre stress, perdita massima aggiuntiva entro un punto rispetto a UNICA in ogni scenario, vantaggio logaritmico positivo dopo aver eliminato i tre mesi più favorevoli al singolo conto e rendimento base almeno pari a F7. Un intervento settimanale deve anche migliorare la sua strategia di partenza. I filtri economici precedono il giudizio statistico.

**Perché E0013.** Sui panieri TR supera UNICA in 78 casi su 90. In 76 guadagna almeno un punto, in 26 combina quel guadagno con il limite di rischio. Solo nove hanno vantaggio residuo positivo dopo le tre omissioni individuali e sette soddisfano tutto. Sul catalogo TR il calo massimo è 27,15% rispetto a 26,31% di UNICA. I quattro scenari rispettano il limite. E0414 raggiunge 27,45%, un eccesso di 1,14 punti nello scenario base. Lo scarto rispetto al limite è piccolo ma era fissato prima della prova.

**Perché conservare E14 come confronto.** Rispetta il limite di perdita in 44 panieri, contro 27 per E0013. Sul catalogo TR supera il controllo di rischio ma, togliendo i tre mesi migliori, passa a −0,84 punti di CAGR rispetto a UNICA. Nello stesso esercizio E0013 mantiene +1,23 punti. Sui 90 panieri, eliminando per il gruppo novembre 2025, febbraio e maggio 2026, E0013 scende da +5,97 a −5,70 punti. La dipendenza dall'universo è sostanziale.

[Panieri TR](out/sintesi_verifica.csv) · [Catalogo TR](out/sintesi_catalogo.csv) · [Prove temporali](out/tempo_TR.csv.gz)

## 2. Quando è utile la lettura settimanale?

Il piano sceglie i titolari. Fra i piani ci sono 143 letture aggiuntive per conto su TR. La regola O_7 considera le 92 letture successive al primo piano del mese per cui la data di sette giorni dopo appartiene ancora allo stesso mese. Il segnale indica quale dei due ETF ha maggior probabilità di essere positivo a cinque sedute con almeno tre punti di vantaggio sull'altro. Se l'allarme supera la soglia e i vincoli lo permettono, il peso del titolo sale fino a due terzi per un massimo di cinque sedute, senza aumentare l'esposizione. Al massimo una modifica ogni 20 sedute.

| O_7 su TR | CAGR mediano | Vantaggio sulla propria base | Panieri migliorati | Entro il limite | Tutti i filtri | Vantaggio con stress combinato |
|:---|---:|---:|---:|---:|---:|---:|
| UNICA | 43,12% | +0,83 | 71/90 | 85/90 | **32/90** | +0,73 |
| E14 | 48,17% | +1,59 | 71/90 | 52/90 | 12/90 | +1,12 |
| E0013 | 51,09% | +2,82 | 70/90 | 27/90 | 11/90 | +0,67 |
| E0414 | 49,03% | +2,25 | 65/90 | 9/90 | 3/90 | +0,46 |
| DIN | 54,08% | +1,78 | 83/90 | 58/90 | 17/90 | +0,56 |
| S11 | 56,47% | +0,64 | 59/90 | 16/90 | 4/90 | +0,44 |

Tutti gli scarti sono in punti di CAGR calcolati prima dell'arrotondamento. La prova principale trasferisce i segnali del modello DIN di ET187. Per le opportunità richiede la stessa coppia e associa il segnale al titolo corretto. Per E0414 su 894 avvisi, quattro hanno una coppia diversa, 553 trovano il secondo ETF già azzerato, 83 il favorito del segnale già sufficientemente pesante. Restano 254 casi, di cui 161 attivati dopo gli altri vincoli. La mediana è di due interventi per conto.

**Il risultato dipende da come si genera l'avviso.** Ricalcolando le previsioni con le coppie della singola strategia, il contributo di O_7 sui 90 panieri passa da +2,25 a +0,30 punti su E0414, da +2,82 a −0,25 su E0013 e da +0,83 a −0,07 su UNICA. I punteggi usano soglie apprese sullo storico del relativo selettore. Per le coppie di E0414 la precisione dell'opportunità è 37,1% su 1.018 segnali valutabili, per quelle di DIN è 47,2% su 875. È una misura del segnale prima dei limiti del conto.

La difesa abbinata ai pesi, PO_7, porta E0414 al 49,31%, E0013 al 51,36% e UNICA al 42,95%. Sui rispettivi cataloghi TR completi non attiva alcuna difesa. Non emerge un motivo per renderla sistematica. Il massimo mediano osservato tra le 336 combinazioni, 56,92% con S11 e P+O senza calendario, soddisfa tutti i filtri su appena quattro panieri.

[Vincoli di esecuzione](out/vincoli_TR.csv) · [Precisione dei segnali](out/qualita.csv) · [Tutti i conti aggregati TR](out/conto_TR.csv.gz)

## 3. Quanto dipende da una sola decisione?

Dopo il confronto principale abbiamo tolto un avviso O_7 effettivamente utilizzato per volta e ripetuto l'intera sequenza di ordini. La soppressione può liberare una modifica successiva. Questo esercizio è distinto dall'eliminazione contabile di un mese a decisioni fisse.

| Strategia sul catalogo TR | Modifiche | Vantaggio O_7 | Segnale più influente | Vantaggio residuo |
|:---|---:|---:|:---|---:|
| UNICA | 3 | +4,28 | 17 agosto 2026 | +0,74 |
| E14 | 3 | +4,68 | 17 agosto 2026 | +0,81 |
| E0013 | 3 | +5,52 | 12 maggio 2025 | +0,02 |
| E0414 | 2 | +3,54 | 17 agosto 2026 | −0,56 |
| DIN | 5 | +2,86 | 15 giugno 2026 | +1,36 |

Sui 90 panieri TR, togliere il 17 agosto 2026 a UNICA con O_7 fa passare lo scarto sulla base da +0,83 a −0,63 punti. Il contributo del riesame su E0013 scende fino a +0,32 punti togliendo il 12 maggio 2025. Sul catalogo, con stress combinato e un singolo segnale escluso, il minimo per E0013 è −1,45 punti rispetto alla sua base. Il beneficio della modifica resta fragile.

[Omissioni per strategia e data](out/omissioni_TR.csv)

## 4. Quanto regge su altri mercati e periodi?

E0013 senza modifiche aggiuntive è l'unica delle 336 combinazioni a superare i filtri economici su tutti e tre i cataloghi sia nei 34 mesi sia nei 58 mesi dal 3 gennaio 2022. I due periodi sono sovrapposti. La prova a 58 mesi include le modifiche settimanali solo dal 2024.

| E0013 di partenza | CAGR dei panieri | Differenza da UNICA | Tutti i filtri | CAGR del catalogo | CAGR catalogo a 58 mesi |
|:---|---:|---:|---:|---:|---:|
| TR | 48,26% | +5,97 | 7/90 | 89,81% | 60,13% |
| USA | 49,24% | +10,60 | 40/90 | 84,46% | 60,13% |
| EU | 20,04% | +0,87 | 18/90 | 31,10% | 26,32% |

Il contributo settimanale di O_7 su E0013 è di circa −0,52 punti sui panieri sia USA sia EU. Anche per UNICA l'effetto settimanale è negativo nei due mercati di controllo. USA ed EU misurano la trasferibilità. La destinazione futura resta TR.

Nessuna delle 1.316 differenze economiche ha una banda simultanea al 95% che escluda zero, con blocchi di tre, sei o dodici mesi. A sei mesi la banda per il contributo O_7 su E0414 va da −5,50 a +10,00 punti. Su UNICA va da −6,14 a +7,80 punti. Anche gli intervalli percentili senza correzione di questi due confronti comprendono zero. Molte combinazioni e pochi mesi comuni limitano la precisione.

[Confronti TR](out/bande_TR.csv) · [Bande complete](out/bande.csv.gz) · [USA](out/conto_USA.csv.gz) · [EU](out/conto_EU.csv.gz) · [270 panieri](out/conto_TUTTI.csv.gz)

## 5. Che cosa promuovere

**Terrei invariata UNICA e chiuderei questa ricerca di combinazioni.** Per il prossimo confronto limiterei la scelta a due ipotesi e manterrei E14 come controllo già candidato.

- **UNICA con O_7** è la priorità secondo l'ordine TR registrato. Supera il catalogo e ottiene il maggior numero di successi congiunti nei panieri. I suoi 32 casi su 90 e lo scarto mediano di gruppo di soli +0,83 punti suggeriscono di registrare gli avvisi senza eseguire ordini.
- **E0013 senza interventi settimanali** è la prima candidata se si vuole sostituire l'intera strategia. La prestazione sui cataloghi è coerente, la frequenza di successo nei panieri TR rimane bassa. Conserverei il confronto diretto con E14 per misurare quanto costa in rischio la concentrazione aggiuntiva.
- **E0414, S11 e DIN** rimangono confronti di ricerca. Per riaprire la candidatura serve soprattutto risolvere la perdita aggiuntiva sul catalogo TR e dimostrare la stabilità su periodi nuovi.

Prima di un verdetto operativo servono disponibilità storica verificata, prezzi comprensivi delle distribuzioni, costi e cambio effettivi TR, un orizzonte di verifica fissato in anticipo e osservazioni nuove con ricevuta precedente all'apertura. I dati attuali terminano il 2 novembre 2026. Nessun ordine né raccolta automatica.
