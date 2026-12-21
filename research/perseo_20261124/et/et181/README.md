# Perseo · ET181 A–G · Conviene invertire i pesi tra i due ETF?

21 dicembre 2026 · [Piano iniziale](PIANO.md) · [Piani congelati](previsioni.csv) · [Analisi successiva](ESTENSIONE.md) · [Rapporto interattivo](Perseo_ET181.html) · [Confronti economici](confronti.csv) · [Verifica economica preliminare](schermo.csv) · [Verdetto integrato](verdetto.csv).

**Promozione respinta.** Il doppio segnale C migliora il CAGR simulato di E14 in tutti e tre i conti. Si limita però a cinque decisioni su 111. Due riguardano la medesima coppia negli USA. Il miglioramento della previsione del vincitore è inconclusivo. Conservare UNICA ed E14 come candidata già registrata. Nessuna modifica operativa.

## 1. Quale dei due ETF vince?

Mandato della chat ETF dopo ET180. Verificare se si può riconoscere prima dell'apertura il vincitore tra i due titolari, con attenzione all'Europa. ET114–117 studiavano il rinforzo del favorito, ET122–125 il segno a parità di rischio, ET170–173 il moto e il rango, ET176 lo scarto fra molti abbinamenti. Qui le stime usano esclusivamente coppie F7 effettivamente scelte. I pesi già emersi da ET180 costituiscono confronti storici sullo stesso periodo. [Piano prima dei risultati](https://github.com/AM1975MA/Test/commit/bcea07e3f07d7f8cf44946a25b404910064d3402) · [previsioni prima dell'aggregazione](https://github.com/AM1975MA/Test/commit/e30de68e7428334571b9d106f6699b9f9d73a769).

Titoli F7, favorito U109 e intensità del piano di partenza congelati. I due modelli usano le stesse sei caratteristiche, compresa la scomposizione fra variazione notturna e intragiornaliera. Stima ridge congiunta a pesi uguali tra aree e mesi, aggiornata trimestralmente. Dati di apprendimento dal 2022. Ogni esito di training deve essere terminato, seguito da una seduta locale di embargo e disponibile prima del trimestre. Le variabili nuove rispettano la data più vecchia fra known e prior. Su sei formazioni europee dal 2022 le date differiscono. Correttezza delle date osservata negli archivi congelati, senza ricertificare le fonti originali.

Nei 34 mesi di sviluppo da gennaio 2024 all'apertura del 2 novembre 2026 si osservano 34 / 34 / 43 piani, compresi nove rinnovi supplementari in TR. La misura di vittoria usa le aperture effettive fra piano e piano, l'ultima finestra termina con la valorizzazione finale. Ultimo piano e sole prime formazioni riportati anche separatamente in [accuratezza.csv](accuratezza.csv) e [favorito.csv](favorito.csv). Ogni piano pesa uno nei conteggi. Per l'inferenza TR si aggrega prima per mese.

| Scelte del vincitore di prezzo | USA | EU | TR |
|---|---:|---:|---:|
| Favorito iniziale | 22/34 | 22/34 | 21/43 |
| P · Probabilità di vittoria | 21/34 | 23/34 | 20/43 |
| V · Beneficio netto sul conto | 21/34 | 19/34 | 25/43 |
| C · Entrambi favorevoli | 22/34 | 23/34 | 21/43 |
| M · Conferma di trend | 22/34 | 21/34 | 21/43 |

In termini di Brier, P riduce l'errore rispetto alla frequenza passata di 0,00246 / 0,00701 / 0,00146. L'errore quadratico di V contro zero migliora in USA e TR e peggiora in Europa. Nessuno dei due guadagni risulta dimostrato nelle bande simultanee principali. I cinque interventi di C sostituiscono tre scelte perdenti e due vincenti. Si passa da 65 a 66 risposte corrette. Il conteggio complessivo non corregge per dipendenze o frequenza dei rinnovi. Su TR C migliora un piano di un mese con più rinnovi e peggiora un piano di un mese con un solo rinnovo. A mesi equiponderati, scende dal 50% al 48,53%.

## 2. Quanto cambia il conto?

P scambia i pesi se la probabilità del compagno supera il 50%. V richiede beneficio previsto positivo sul NAV E14, con difese, costi e stop isolati fino all'apertura del rinnovo. C richiede entrambe le condizioni. H divide a metà nei casi C. M è un controllo meccanico di conferma della forza relativa a 21 e 63 sedute. Il portafoglio continuo contabilizza le conseguenze successive e gli ordini del rinnovo. Importi separati in dollari negli USA e in euro negli altri conti. Il capitale iniziale di 10.000 si riferisce al 2020. Crescita composta su giorni effettivi con anno di 365,2425 giorni. Prima delle imposte. Base 15 pb per lato più 1 per ordine.

| Variazione su E14 in punti di CAGR sui 34 mesi | USA | EU | TR |
|---|---:|---:|---:|
| P · 7 inversioni | +4,91 | +0,12 | −5,35 |
| V · 40 inversioni | +4,46 | −5,00 | −1,75 |
| **C · 5 inversioni** | **+7,75** | **+0,12** | **+0,16** |
| M · 1 inversione | 0,00 | −0,55 | 0,00 |
| H · 5 passaggi alla parità | +3,95 | +0,06 | +0,08 |

In TR, V indovina quattro vincitori in più ma riduce il CAGR. In EU solo quattro scambi su undici risultano giusti con V. In USA cinque esiti su 34 mostrano segno diverso tra il vantaggio di prezzo e la convenienza economica dell'inversione isolata. I due obiettivi sono distinti.

| Regola iniziale → con C · CAGR 34 mesi | USA | EU | TR |
|---|---:|---:|---:|
| UNICA | 67,57 → 76,10% | 28,08 → 28,20% | 65,43 → 65,57% |
| E14 | 76,99 → 84,74% | 29,39 → 29,51% | 81,01 → 81,17% |
| E0013 | 84,46 → 94,62% | 31,10 → 31,25% | 89,81 → 89,92% |
| E0414 | 101,08 → 112,14% | 31,21 → 31,36% | 92,93 → 93,05% |

**Raccordo a ET180.** Nei primi 24 mesi i piani restano quelli originari. Sui 58 mesi gennaio 2022–ottobre 2026 E0414 passa da 69,62 / 28,24 / 61,32% a 75,03 / 28,33 / 61,38%. E0013 passa da 60,13 / 26,32 / 60,13% a 65,24 / 26,41 / 60,19%. I cali massimi con C sono −27,92 / −21,63 / −27,45% e −22,04 / −18,66 / −27,15%. [Conti, periodi e scenari](conti.csv).

## 3. Il vantaggio resiste?

- **USA.** Due piani della coppia VTI/UNG, 2 aprile e 2 maggio 2024. In aprile E14 con C dà il 75% a UNG e il 25% a VTI prima delle difese. Maggio conferma lo stesso obiettivo senza alcun ordine aggiuntivo. È un solo episodio di allocazione su due rinnovi. Il compagno perde il confronto di prezzo ad aprile ma migliora il conto protetto. L'omissione di maggio riduce il vantaggio da +7,75 a +0,64 punti. Togliendo l'intera coppia il vantaggio scompare.
- **EU.** Un solo cambio da XXSC.DE verso EXV3.DE il 2 marzo 2026. A 30 pb per lato circa +0,12 punti, con una seduta di ritardo −0,17 e nello stress congiunto −0,16.
- **TR.** Due interventi, 3 gennaio 2025 e 11 agosto 2026. Senza quello di agosto il saldo contro E14 è −0,17 punti. Senza i tre mesi più favorevoli diviene negativo anche il differenziale log cumulato. [58 omissioni individuali](omissioni.csv).
- Escludendo dal training la coppia corrente nello stesso conto, i cinque interventi non cambiano. Ritardando la maturazione di un trimestre diventano undici, i vantaggi +6,18 / +0,12 / −1,75 pp. [Diagnostiche successive](diagnosi.csv) registrate [dopo i risultati principali](https://github.com/AM1975MA/Test/commit/a03895088e3f90d5c5cff1eb0c128cffa84e101d) e [scelte di sensibilità](https://github.com/AM1975MA/Test/commit/463630c184c1c45ff80d967f6d496bea18cf3bd0).
- [Bande](bande.csv) simultanee bilaterali al 95% calcolate con 12.000 bootstrap sincronizzati a blocchi circolari di mesi e seme 20261212. Per sei mesi di blocco nessun limite locale positivo sui 16 confronti non degeneri di 18. Quattro limiti economici positivi sui 97 non degeneri di 105, tutti E0414 con nuova regola contro UNICA negli USA. Nessuno rispetto al proprio controllo di partenza. Sensibilità a 3 e 12 mesi, rispettivamente zero e un limite locale positivo, due e dieci economici. Le colonne degeneri non qualificano una prova. Lo storico è riutilizzato e i modelli sono congelati nelle repliche bootstrap. Nessuna delle 20 combinazioni supera i filtri puntuali complessivi.

## 4. In quale area il problema offre più margine?

**Rettifica rispetto all'ipotesi dopo ET180.** Per questi due titolari l'Europa ha il minor margine storico osservato. Mantenere sempre il favorito in EU ottiene 29,39% su E14, il 50/50 24,59%, invertire sempre 19,14%. Conoscendo in anticipo il vincitore di prezzo, ipotesi irrealizzabile, il CAGR di E14 sarebbe aumentato di +23,14 / +8,59 / +28,07 punti. Conoscendo l'esito netto isolato dell'inversione, +26,30 / +8,59 / +28,50 punti. [Dati con informazione futura](futuro.csv) segregati dal test. Non rappresentano previsioni o massimi matematici. L'ordine degli interventi cambia il percorso reale.

**Ripresa dopo ET181.** Tenere fermo il favorito. Per l'Europa verificare a monte se la rosa o la scelta della coppia ha escluso un vincitore davvero negoziabile, distinguendo il valore della rosa da quello del selettore finale, come in ET127. Per USA e TR servono coppie nuove, orari attestati prima dell'apertura e più episodi indipendenti. Nessuna apertura automatica di osservazioni, conferme o ordini. La proposta L03 rimane separata.

## Replica e controlli

[60 controlli](parita.csv) e 19.304 ordini dal 2022, importi e commissioni identici a ET180. Saldi terminali, CAGR, ordini e calo massimo riconciliati. NAV base alle aperture entro 5 × 10⁻¹⁰ in valuta di conto. 194 stati di formazione verificati a prefisso e con prezzi futuri alterati. 12 stime trimestrali con almeno 23 mesi maturi per area, 36 verifiche area-trimestre. La prova verifica i nuovi segnali sui piani preesistenti. Non ricertifica l'intera raccolta P01, disponibilità e rettifiche originarie, liquidità, eseguibilità effettiva o dividendi.

300 percorsi di conto sui quattro scenari D2, inclusi i controlli. [Azioni](azioni.csv.gz) · [ordini](ordini.csv.gz) · [rendimenti log mensili](mesi.csv.gz) · [NAV](nav.csv.gz). Il dettaglio di chiusure e aperture originarie resta nell'archivio privato autorizzato. [Impronte dei file necessari](input_completi.sha256) · [Risultati](risultati.sha256). Python 3.12 con le dipendenze indicate, su Linux. Dal pacchetto estratto eseguire `python et181/replica.py --verifica` oppure `python et181/replica.py` per ricostruire i risultati in isolamento. Dal repository, nella cartella et, usare `python et181/replica.py /cartella/archivio` indicando la cartella contenente Perseo_ET12_ET14_Ricerca.zip. La seconda esecuzione ha riprodotto le 24 tabelle iniziali byte per byte. La revisione indipendente di A–E ha confermato il rigetto e rilevato che lo schermo preliminare considera soltanto i filtri di conto. Il controllo aggiunto in verdetto.py include le condizioni predittive e registra le omissioni per E14. Nessuna combinazione raggiunge il passaggio che richiederebbe ulteriori omissioni sugli altri riferimenti. La revisione locale non attesta la data esterna della registrazione e non equivale a prova su dati nuovi.
