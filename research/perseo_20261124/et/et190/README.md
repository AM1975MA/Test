# ET190 · Quale strategia regge sui tre panieri?

**21 dicembre 2026. E0013 è l'unica a superare tutti i criteri sui tre cataloghi interi, sia a 34 sia a 58 mesi.** Il risultato si indebolisce quando cambia l'insieme dei fondi disponibili. E14 batte UNICA più spesso sui tre mercati contemporaneamente. L'aggiunta settimanale O_7 porta un vantaggio solo su TR a livello di catalogo e di mediana. Terrei UNICA come riferimento e verificherei O_7 in simulazione solo su TR. Per sostituire l'intero modello il confronto rimane E0013 contro E14.

## 1. Tre cataloghi completi

Abbiamo rieseguito i conti con le regole originali di ET188 ed ET189 dal 2 gennaio 2024 al 2 novembre 2026. La tabella riporta il CAGR, cioè la crescita annua composta al netto dei costi simulati e prima delle imposte. I tre conti sono separati, in USD per gli USA e in EUR per Europa e TR. I confronti economici avvengono rispetto a UNICA nello stesso mercato.

| Strategia | USA | Europa | TR | Dove supera tutti i filtri |
|:---|---:|---:|---:|:---|
| UNICA | 67,57% | 28,08% | 65,43% | Riferimento |
| UNICA + O_7 | 65,99% | 27,43% | 69,71% | TR |
| E14 | 76,99% | 29,39% | 81,01% | Europa |
| **E0013** | **84,46%** | **31,10%** | **89,81%** | **USA, Europa e TR** |
| DIN | 63,94% | 25,69% | 72,75% | Nessuno |
| E0414 | 101,08% | 31,21% | 92,93% | Nessuno |
| S11 | 115,12% | 36,89% | 92,10% | Nessuno |
| F7 | 61,51% | 27,55% | 63,46% | Nessuno |

**Perché E0013.** Guadagna 16,88 punti annui negli USA, 3,02 in Europa e 24,38 su TR. Il calo massimo alle aperture in base è del 22,04%, 18,66% e 27,15%. Su TR UNICA perde al massimo il 26,31%. Restano 0,16 punti di margine rispetto alla tolleranza di un punto. Con costi e ritardo combinati E0013 conserva il vantaggio su tutti e tre i cataloghi. Nel periodo sovrapposto di 58 mesi dal 3 gennaio 2022 ottiene il 60,13%, 26,32% e 60,13%, contro 50,30%, 24,36% e 43,69% di UNICA.

**Perché escludere E0414 e S11 dalla promozione.** Superano i requisiti di rendimento dei tre cataloghi ma eccedono il rischio ammesso in ognuno. Nel peggiore dei quattro scenari, il calo aggiuntivo di E0414 rispetto a UNICA è di 3,08 punti negli USA, 3,99 in Europa e 1,14 su TR. Per S11 è di 7,88, 2,95 e 2,22 punti. Su TR DIN arriva a 3,08 punti e fallisce anche i controlli di tenuta negli stress e dopo il taglio dei tre mesi migliori. E14 perde il vantaggio residuo senza i tre mesi più favorevoli negli USA e su TR.

[Cataloghi e costi](out/cataloghi.csv) · [Conti, periodi e motivi di esclusione](out/conti.csv)

## 2. Quando cambia il paniere

In ciascun mercato ci sono 90 panieri di verifica, 30 per ciascuna dimensione obiettivo del 40%, 60% e 80%. Una terna abbina tre panieri della stessa dimensione e dello stesso indice, uno USA, uno europeo e uno TR. Ogni conto è giudicato separatamente. La penultima colonna richiede un CAGR superiore a UNICA in tutti e tre. L'ultima richiede tutti i criteri in tutti e tre.

| Strategia | Filtri USA | Filtri EU | Filtri TR | Vince sui tre | Passa sui tre |
|:---|---:|---:|---:|---:|---:|
| E14 | 25/90 | 17/90 | 7/90 | **61/90** | 0/90 |
| E0013 | **40/90** | **18/90** | 7/90 | 55/90 | **2/90** |
| UNICA + O_7 | 2/90 | 0/90 | **32/90** | 1/90 | 0/90 |
| DIN | 2/90 | 6/90 | 13/90 | 17/90 | 0/90 |
| E0414 | 13/90 | 1/90 | 3/90 | 42/90 | 0/90 |
| S11 | 11/90 | 4/90 | 5/90 | 40/90 | 0/90 |
| F7 | 0/90 | 1/90 | 6/90 | 4/90 | 0/90 |

**L'ostacolo per E0013 è la tenuta nel rischio.** Solo 12 terne su 90 rispettano il limite di perdita nei tre mercati, contro 32 per E14. Nei panieri TR E0013 batte UNICA 78 volte, ma solo 27 conti restano entro il rischio e solo nove conservano il vantaggio dopo i tre mesi migliori. Sette superano tutti i filtri insieme.

**Quanto contano gli abbinamenti?** I due successi completi di E0013 provengono uno dal gruppo al 60% e uno da quello all'80%. Rimescolando 10.000 volte i panieri entro dimensione, il 95% centrale dei conteggi va da zero a tre, con media 0,99. La media teorica è 0,98. A 58 mesi passa una sola terna. Nessun altro modello passa una terna completa. Il numero due dipende da come si abbinano i panieri. I rimescolamenti non aggiungono date né costituiscono un test di superiorità finanziaria.

[Terne internazionali](out/terne.csv) · [Rimescolamenti](out/permutazioni.csv) · [Medie esatte](out/attese_terne.csv)

## 3. Pesi e avvisi settimanali

Differenze fra CAGR mediani dei 90 panieri di ciascuna area, in punti percentuali annui. Le differenze sono calcolate prima dell'arrotondamento.

| Confronto | USA | Europa | TR |
|:---|---:|---:|---:|
| E14 rispetto a UNICA | +7,41 | +0,81 | +4,29 |
| E0013 rispetto a UNICA | +10,60 | +0,87 | +5,97 |
| E0013 rispetto a E14 | +3,18 | +0,06 | +1,68 |
| UNICA + O_7 rispetto a UNICA | −0,14 | −0,67 | +0,83 |

E0013 aggiunge concentrazione ai pesi di E14. Batte E14 in 78 panieri USA, 54 europei e 73 TR. Il calo mediano aumenta rispettivamente di 1,13, 1,35 e 3,46 punti. In Europa il guadagno di rendimento è minimo. Su TR il controllo tematico esplorativo di ET189 resta rilevante. Collocando in liquidità le esposizioni alla Corea e ai produttori di oro e rame, E0013 passa sotto UNICA di 4,88 punti nei panieri e 3,27 nel catalogo.

O_7 modifica per pochi giorni i pesi di ETF già in portafoglio. Sui cataloghi registra due interventi negli USA, quattro in Europa e tre su TR. Lo scarto su UNICA è −1,59, −0,65 e +4,28 punti. La regola di intervento si trasferisce male. Il monitoraggio settimanale senza ordini può restare utile per documentare i segnali. Il suo solo valore informativo non è misurato dal CAGR.

[Effetti per componente](out/componenti.csv) · [Vittorie simultanee](out/componenti_terne.csv) · [Controllo tematico ET189](https://github.com/AM1975MA/Test/blob/0a816886a10be87b8dcd657b89d7b40672f1c68f/research/perseo_20261124/et/et189/out/temi_TR.csv)

## 4. Tre panieri solo TR

Sono i primi ID di verifica di ciascuna dimensione, fissati nel piano prima della replica. In tutti e tre UNICA con O_7 è l'unica a passare i filtri.

| Paniere TR | UNICA | UNICA + O_7 | E14 | E0013 | Interventi O_7 |
|:---|---:|---:|---:|---:|---:|
| 71 · 40% | 25,25% | 27,03% | 27,37% | 29,53% | 2 |
| 171 · 60% | 37,25% | 38,66% | 36,38% | 38,00% | 2 |
| 271 · 80% | 47,16% | 50,97% | 50,14% | 52,21% | 3 |

**Questi esempi sono particolarmente favorevoli a O_7.** Nei tre gruppi completi la regola supera tutti i filtri rispettivamente in 7, 12 e 13 panieri su 30. Scegliendo un paniere per gruppo si ottengono 27.000 combinazioni. O_7 supera i filtri su tutti e tre i conti in 1.092 combinazioni, il 4,04%. E0013 e E14 ne superano 12 ciascuna. Questo controllo aggiuntivo conta combinazioni dei medesimi dati. La percentuale non è una stima della probabilità futura di guadagno.

[Esempi TR per tutte le strategie](out/esempi_TR.csv) · [Tutte le scelte di tre panieri TR](out/terne_solo_TR.csv)

## 5. Che cosa cambia per la decisione

Terrei separate le due valutazioni. **E0013** è la prima candidata se interessa una regola comune ai tre cataloghi completi. **E14** rimane il confronto più utile per misurare il costo della concentrazione. **UNICA con O_7** resta la prima proposta da osservare in simulazione per TR, con decisioni tracciate in anticipo e nessuna modifica automatica. Per il conto di riferimento manterrei UNICA.

La storia è la stessa di ET188 ed ET189. Le bande simultanee al 95% di ET188 conservano tutti i 1.316 confronti e includono lo zero. La replica verifica il calcolo e la sensibilità alla composizione. Per un'eventuale promozione mancano ancora una prova su date nuove, un orizzonte fissato in anticipo e la validazione della disponibilità dei fondi, dei rendimenti totali e degli attriti effettivi TR. Nessun ordine reale.

[Piano](PIANO.md) · [Controllo aggiuntivo](CONTROLLO_TR.md) · [Bande TR](out/bande_TR.csv) · [Revisione e replica](REVISIONE.md)
