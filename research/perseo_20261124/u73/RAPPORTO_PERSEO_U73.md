# Perseo U73 · Scegliere prima il gruppo

**Terrei U44.** U73 trova qualche vincitore in più negli USA, eguaglia U72 in Europa e ne perde su Trade Republic. Nessuna variante verificata si avvicina al 70% di ETF scelti fra i primi due assoluti del mese successivo.

Ho riaddestrato i modelli separatamente su ciascun paniere, con la stessa regola. Ogni mese si parte dall’intero catalogo locale deduplicato con punteggio disponibile, si ordinano i gruppi, si scelgono due gruppi diversi e si prende un ETF per ciascuno. Da gennaio 2020 a ottobre 2026 ci sono 82 mesi e 164 posti per mercato. Superare il 70% richiede 115 successi individuali. L’ultima posizione si chiude il 2 novembre.

### ETF effettivamente scelti fra i primi due assoluti · su 164

| Metodo | USA | Europa | TR |
| --- | --- | --- | --- |
| U72, confronto diretto | 17 | 19 | 15 |
| Gruppi scelti solo con segnali locali | 18 | 19 | 12 |
| Gruppi scelti anche con conferma estera | **21** | 19 | 12 |
| Stessi gruppi, riaddestrando anche la scelta dell’ETF | 19 | 19 | 12 |
| Variante che dà più peso ai periodi simili esteri | 18 | 14 | 8 |

**Dove si perdono i vincitori?** Nei due gruppi scelti dal modello con conferma estera, la rosa dei due candidati per gruppo conteneva al massimo **24 vincitori negli USA, 27 in Europa e 13 su TR**. Il selettore finale ne ha presi 19, 19 e 12. Su TR, persino risolvendo perfettamente l’ultima scelta, si recuperava un solo centro. Per raggiungere 115 sarebbe dovuta cambiare soprattutto la scelta dei gruppi o dei candidati ammessi per gruppo.

**Quanto è credibile il miglioramento?** Rispetto a U72, la differenza di precisione del modello completo è +1,2 punti negli USA, zero in Europa e −1,8 su TR. Gli intervalli simultanei al 95% vanno rispettivamente da −3,0 a +5,5, da −4,7 a +4,7 e da −6,2 a +2,6 punti. Nessuno dei 27 confronti primari permette di stabilire un vantaggio o uno svantaggio con quel criterio.

[Risultati per anno e periodo](results/SINTESI.csv) · [Intervalli appaiati](results/INTERVALLI.csv) · [Cambi di gruppo o titolo](results/SCAMBI.csv)

## Quanto aiutano conferme e periodi simili?

**La conferma estera dà il segnale più interessante negli USA.** Tenendo fisso l’ETF rappresentante di ciascun gruppo, aggiungere il confronto con indici equivalenti all’estero cambia la coppia in 21 mesi USA. In quattro mesi guadagna centri assoluti e in uno ne perde, per un saldo di tre. In Europa cambia 24 coppie per un saldo zero, su TR ne cambia 11 con saldo zero.

La copertura varia molto. Escludendo lo stesso ISIN o la stessa quotazione e contando una sola volta ogni esposizione, hanno una conferma estera il **27,4% dei gruppi USA, il 28,9% degli europei e il 9,5% di TR**. In quest’ultimo paniere solo 17 delle 164 posizioni scelte dal modello completo appartengono a un gruppo coperto. Nessuna di queste 17 arriva nei primi due assoluti, otto entrano nel quartile. La copertura ridotta limita quanto si può concludere sul segnale per TR.

### ETF nel miglior 25% · su 164

| Metodo | USA | Europa | TR |
| --- | --- | --- | --- |
| Riferimento locale U69 | 82 | 69 | 74 |
| U72 | 69 | 65 | 73 |
| U73, gruppi con conferma estera | 74 | 68 | 70 |
| U73, gruppi e rappresentanti riaddestrati | **76** | **70** | **70** |
| U73, periodi simili esteri | 72 | 57 | 73 |

Il modello completo migliora il quartile rispetto a U72 negli USA e in Europa, rimane sotto U69 negli USA e su TR. In Europa quattro dei 164 posti del modello completo hanno esito ignoto all’esecuzione ordinaria. Anche attribuendo loro quattro successi, il risultato nel quartile sale solo a 74. Ritardando entrata e uscita di una seduta il confronto U73 completo/U72 per i primi due è 16/14 USA, 21/22 Europa e 13/15 TR. Nel quartile è 65/64, 67/70 e 69/75.

**I periodi analoghi sono stati cercati in entrambi gli altri panieri.** Per ciascuno si sono selezionati fino a otto mesi passati in cui ampiezza dei rialzi e volatilità estere somigliavano allo stato locale. Si è dato più peso ai risultati locali di quegli stessi mesi, con fit congelato a fine giugno nelle ultime quattro decisioni. Rispetto al modello completo ordinario si perdono uno, cinque e quattro centri assoluti rispettivamente negli USA, in Europa e su TR.

**Classifica generale.** La correlazione media di Spearman del modello completo passa, rispetto a U72, da 0,020 a 0,026 negli USA, da 0,033 a 0,037 in Europa e da 0,040 a 0,046 su TR. U69 sullo stesso periodo otteneva 0,047, 0,039 e 0,085. L’aumento su U72 è piccolo e gli intervalli includono zero.

[Copertura delle fonti](results/COPERTURA_FONTI.csv) · [Esiti per copertura e numero di candidati](results/ESITI_PER_COPERTURA.csv) · [Precedenti esteri più vicini](results/ANALOGO_PIU_VICINO.csv)

## Rendimento e verifica

**Il conto 50/50 migliora su U72 in tutti i panieri.** Le posizioni vengono pesate allo stesso modo e hanno gli stessi costi, quindi il confronto misura l’effetto economico delle scelte. Su TR si guadagna rendimento annualizzato anche se si prendono meno primi due assoluti. Nel caso europeo il vantaggio di precisione sul quartile dipende anche dal giorno di esecuzione.

### CAGR / MaxDD · 2 gennaio 2024 – 2 novembre 2026

| Metodo | USA | Europa | TR |
| --- | --- | --- | --- |
| U72 al 50/50 | −5,8% / −40,5% | 18,5% / −34,9% | 14,6% / −53,3% |
| U73 completo al 50/50 | 6,4% / −38,6% | 28,7% / −28,8% | 27,8% / −34,7% |
| Riferimento locale U69 al 50/50 | 63,2% / −30,9% | 28,9% / −25,8% | 60,9% / −18,5% |
| U44 con le proprie regole | 58,2% / −20,8% | 32,1% / −25,6% | 41,3% / −26,9% |

Il conto parte da 10.000, è ribilanciato mensilmente e include 15 punti base sul controvalore movimentato più un’unità monetaria per ordine. Il MaxDD usa le valorizzazioni giornaliere prima degli ordini. U44 comprende i propri pesi e protezioni. Su TR impiega anche un universo diverso e prezzi di apertura, mentre i conti locali usano le chiusure.

**Riproducibilità.** Per paniere ci sono 70 date distinte di fit locale su finestre fino a 48 mesi. Nei primi nove mesi si mantiene U72 per la scarsità di esiti già maturi. Le ultime quattro decisioni conservano le stime del segnale del 30 giugno; le osservazioni correnti continuano ad aggiornarsi. I dati esteri hanno una chiusura di data strettamente precedente al giorno del segnale locale. I percentili sono relativi al mercato fonte, senza conversione valutaria. Le equivalenze di indice e il catalogo sono ricostruiti da archivi disponibili nel 2026.

**Verifica statistica.** Sono stati ricampionati insieme i risultati degli stessi mesi, in 10.000 campioni a blocchi di sei mesi. Gli intervalli simultanei riguardano tre confronti, tre misure e tre mercati. Il controllo dei periodi simili è esplorativo ed è stato specificato dopo aver visto i risultati del primo esperimento. L’intero storico era già stato utilizzato nello sviluppo di Perseo; la sequenza cronologica delle previsioni non fornisce nuovi mesi indipendenti.

**Decisione.** Conserverei il modello dei gruppi USA con rappresentante fisso come ipotesi da verificare sui mesi successivi. Per la strategia comune ai tre panieri mantengo U44 e il riferimento locale U69 per le misure di selezione.

[Conto economico e costi](results/ECONOMIA_U44.csv) · [Protocollo iniziale](PROTOCOLLO.md) · [Protocollo sui periodi analoghi](PERIODI.md) · [Verifiche sulle serie troncate](results/PREFISSI.csv)
