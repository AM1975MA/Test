# F17 · Quando conviene attendere prima di comprare

29 dicembre 2026 · Perseo ETF · [Piano iniziale](https://github.com/AM1975MA/Test/blob/6738a770d2a6137f506b6a6b04cc39bae036b3e1/research/perseo_20261124/et/f17/PIANO.md) · [Piano del supplemento](https://github.com/AM1975MA/Test/blob/3b05e2889ed619b169309548d842344fb7d77800/research/perseo_20261124/et/f17/PIANO_R.md) · [Riepilogo](sintesi_completa.csv) · [Istruzioni di replica](REPLICA.md)

**Decisione. Tenere F13 Z come riferimento di ricerca.** La regola principale P risparmia 44,10 € nei 22 mesi ordinari TR ma peggiora il rendimento dal −5,25% al −5,84%. La variante esplorativa g ottiene −5,17%, con 24,15 € di costi in meno e un fattore composto nei 13 mesi eccezionali pari al 100,83% di Z. Sul catalogo TR g supera i dieci criteri nel caso base. Il vantaggio di rendimento è piccolo e dipende dal periodo. Non c'è conferma sufficiente per sostituire Z.

## Rendimenti e costi sul catalogo TR

Simulazione con 10.000 € iniziali, costi inclusi, imposte escluse. Ordini eseguiti con una seduta di ritardo, scenario c1. La finestra dei 22 comprende gennaio 2022 – novembre 2023 senza luglio 2022. Quella dei 44 parte da gennaio 2020 e termina a novembre 2023. Sono rendimenti cumulati dei mesi in cui H c1 ha guadagnato meno del 10%. Lo stesso calendario ex post viene mantenuto per tutte le strategie del medesimo paniere. Includendo luglio 2022 i 23 mesi effettivi rendono +4,99% per Z, +4,33% per P e +5,07% per g.

| Regola | 22 ordinari | Costi 22 | Eseguiti 22 | 44 ordinari | Fattore forti / Z | CAGR | Calo max | Finale |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Z · riferimento | −5,25% | 1.233,86 € | 320 | +6,08% | 100,00% | 39,41% | −23,80% | 96.850 € |
| P · principale | −5,84% | 1.189,76 € | 289 | +5,42% | 99,89% | 38,92% | −25,29% | 94.525 € |
| B · beneficio oltre costo | −4,22% | 1.229,60 € | 317 | +9,54% | 97,72% | 39,22% | −26,34% | 95.946 € |
| R · rinvio dei piccoli acquisti | −5,00% | 1.185,07 € | 281 | +5,67% | 101,17% | 39,14% | −25,32% | 95.572 € |
| g · rinvio selettivo | −5,17% | 1.209,72 € | 299 | +6,16% | 100,83% | 39,54% | −23,78% | 97.458 € |

Le regole P, B, R e g conservano 13 mesi su 13 sopra soglia. Il rapporto dei fattori confronta i prodotti ∏(1+r), dove r è il rendimento mensile dopo gli attriti. Un valore di 100,83% indica un fattore superiore dello 0,83% rispetto a Z. Nei 13 mesi g migliora sei volte, pareggia due e perde cinque volte, con peggior differenza di circa −0,005 punti. Aprile 2026 contribuisce per +0,851 punti nel mese. Escludendolo, il rapporto nei 12 forti restanti è 100,11%, mentre il vantaggio annualizzato ricalcolato sull'intera serie senza quel mese diventa −0,019 punti. [Singoli rialzi](tranche/risultati/rialzi.csv) · [Dipendenza](tranche/risultati/dipendenza.csv) · [Riepilogo dei rialzi](tenuta_rialzi.csv).

## I cinque punti

1. **Beneficio previsto.** A ogni nuovo piano Z si confrontano le quantità desiderate con quelle in conto, ai prezzi di vigilia. L'etichetta è il risultato lordo ipotetico delle differenze di quantità tenute per cinque sedute, diviso per il controvalore mosso. Il conto effettivo è poi rieseguito con i vincoli. Dei 111 cambi TR valutabili con vendite e acquisti, 55 avrebbero superato il costo stimato. L'errore quadratico medio in radice peggiora da 185,14 a 192,12 punti base contro la media storica. Anche negli USA e in EU l'errore aumenta, rispettivamente da 235,27 a 245,11 e da 127,42 a 133,53. [Previsioni](risultati/previsioni.csv).
2. **Costo.** A rinvia se la previsione lorda non è positiva, B anche se è positiva ma insufficiente a coprire i costi. B guadagna 1,03 punti sui 22 rispetto a Z, ma perde il 2,28% del fattore forte e peggiora il calo. Escludendo maggio 2022, nei mesi ordinari restanti lo scarto diventa −0,26 punti. I preventivi sui 111 vettori completi di TR sommano 5.719 €, a fronte di 2.974 € liquidati nelle corrispondenti prime aste, stop esclusi. La stima presuppone che tutto venga eseguito, anche in più sedute. Molte quantità sono riproposte o cambiano, quindi gli importi non sono direttamente confrontabili come errori di tariffa. [Preventivi](risultati/commissioni_teoriche.csv).
3. **Mantenimento.** D chiede anche una probabilità di cambio vantaggioso non superiore al 50%. Nel confronto ipotetico sugli ordini di Z, rinvierebbe 14 cambi, dei quali dieci avrebbero guadagnato al netto del costo previsto. Sui 111 cambi l'errore di Brier sale da 0,2533 a 0,2617. Il conto ricalcolato scende a −6,12% e la pausa massima passa da 497 a 592 giorni. Il risparmio di 82,38 € nei 22 mesi non compensa le occasioni perse. [Confronto con il mantenimento](risultati/cambi_Z.csv).
4. **Quantità.** M e S ampliano la fascia minima sul ridimensionamento dei titoli mantenuti al 3% e 5%. V sceglie fra nessun cambio, metà e intero, con penalità di scostamento dal piano. X protegge i rialzi in corso e Y applica anche la fascia del 5%. V ottiene il CAGR più elevato del primo blocco, 39,81%, ma perde circa l'1,02% del fattore forte. R rinvia un acquisto parziale entro il 5% del patrimonio quando si sta anche vendendo e la cassa di vigilia non basta. Gli eseguiti di R sotto il 5% passano da 140 a 99 nei 22 mesi. R riduce i costi relativi in tutte le 90 metà, ma peggiora il calo TR. [Taglie](risultati/taglie_TR.csv) · [Azioni](risultati/esecuzione.csv).
5. **Ricomposizione.** N massimizza l'utilità, C aggiunge il risparmio e P controlla anche la tenuta storica dei rialzi a entrambi i ritardi. Negli 82 mesi TR, inclusi i ripieghi iniziali, P sceglie Z per 36 mesi, S per 29, R per 15 e M per due. Nessuna regola predittiva sui cambi completi entra nel conto principale TR. P riduce il peso dei costi di 0,267 punti composti nei 22 ma perde 0,857 punti di contributo di mercato. [Decisioni](risultati/decisioni_TR.csv) · [Conto](risultati/costi_TR.csv).

| Blocco principale, TR c1 | 22 ordinari | 44 ordinari | Fattore forti / Z | Criteri su 10 | Metà con tutti i criteri su 90 |
|---|---:|---:|---:|---:|---:|
| M | −5,71% | +5,99% | 99,87% | 5 | 15 |
| S | −5,40% | +7,82% | 99,45% | 7 | 8 |
| A | −5,15% | +8,48% | 97,77% | 8 | 6 |
| B | −4,22% | +9,54% | 97,72% | 6 | 7 |
| D | −6,12% | +9,30% | 97,17% | 5 | 7 |
| V | −5,21% | +9,13% | 98,98% | 8 | 1 |
| X | −4,97% | +6,32% | 98,71% | 6 | 2 |
| Y | −5,90% | +6,25% | 98,90% | 5 | 4 |
| R | −5,00% | +5,67% | 101,17% | 7 | 10 |
| N | −5,92% | +5,32% | 99,53% | 3 | 6 |
| C | −5,92% | +5,32% | 99,53% | 3 | 7 |
| P | −5,84% | +5,42% | 99,89% | 5 | 8 |

## Perché rinviare solo alcuni acquisti

Il supplemento è stato formulato dopo gli esiti di R. L'idea è chiedersi se l'importo comprabile adesso abbia un vantaggio atteso a una seduta maggiore della singola commissione fissa potenzialmente evitabile. Il rinvio lascia la possibilità di riesaminare il piano successivo. Non garantisce l'acquisto del giorno dopo.

La distinzione tra entrate e incrementi spiega un caso importante. In aprile 2025 Z guadagna il 3,19%, R l'1,00%, a (rinvio degli incrementi) il 3,17%, b (rinvio dei nuovi ingressi) l'1,05% e g il 3,19%. L'effetto comprende anche le quantità ereditate dai mesi precedenti. Il [diario mensile](tranche/risultati/mensili.csv) è coerente con un danno legato al rinvio di entrate.

| Supplemento, TR c1 | 22 ordinari | 44 ordinari | Fattore forti / Z | CAGR | Criteri su 10 | Metà con tutti i criteri |
|---|---:|---:|---:|---:|---:|---:|
| a · aumenti | −5,22% | +6,04% | 100,38% | 39,51% | 9 | 23/90 |
| b · nuovi ingressi | −5,10% | +5,33% | 100,85% | 39,01% | 6 | 6/90 |
| i · solo indice | −5,26% | +6,00% | 100,01% | 39,38% | 6 | 9/90 |
| j · escluso indice | −4,95% | +5,80% | 101,10% | 39,16% | 7 | 17/90 |
| **g · beneficio a una seduta** | **−5,17%** | **+6,16%** | **100,83%** | **39,54%** | **10** | **20/90** |
| u · margine prudente | −5,25% | +6,08% | 100,00% | 39,41% | 6 | 17/90 |
| n · utilità | −5,29% | +6,03% | 99,95% | 38,99% | 5 | 19/90 |
| c · costi | −5,34% | +5,98% | 100,18% | 39,02% | 6 | 20/90 |
| p · costi e rialzi | −5,34% | +5,98% | 100,18% | 39,02% | 6 | 20/90 |

I tre selettori n, c e p del supplemento sono indicati come N, C e P nei file della cartella tranche. Il selettore p fallisce anche nel supplemento. Su TR g rinvia 37 delle sue 131 occasioni, compresi 25 ingressi. Sulla linea separata di riferimento risultano 109 previsioni valutabili. L'errore a una seduta è 177,86 punti base contro 173,69 della media storica. Il vantaggio del conto non dimostra che il modello di previsione sia superiore. La versione prudente u non interviene sul catalogo TR c1. [Occasioni](previsioni_tranche.csv) · [Risultati completi](tranche/risultati/quadro.csv).

## Cosa resta del miglioramento

I due criteri sui costi confrontano la somma delle commissioni di ciascun mese divise per il capitale all'inizio dello stesso mese. Sono distinti sia dagli euro, influenzati dal patrimonio, sia dai contributi al rendimento composto. Gli altri otto criteri riguardano le due finestre ordinarie, il fattore forte e il numero di rialzi sopra soglia, il CAGR, il calo massimo, la pausa più lunga e lo stallo pre-2024. La durata dello stallo in Z è 342 sedute trascorse da almeno 63 sedute senza un nuovo massimo, in g è 341. La pausa massima scende da 497 a 496 giorni.

Nei 22 mesi di TR Z sostiene 7,563 punti di costo composto e g 7,416. Il risparmio di 0,147 punti è in parte assorbito da circa 0,070 punti in meno sui movimenti di mercato. Resta +0,077 punti. Sull'intero periodo g passa da 1.082 a 1.038 eseguiti e da 8.338,79 € a 8.269,38 € di costi. La riduzione normalizzata è 0,166 punti nei 22 e 0,273 negli 82. In [questa scomposizione](tranche/risultati/costi_TR.csv) lo scarto di esecuzione degli stop è distinto dalle commissioni.

| Catalogo c1 | Ordinari della finestra | Z | P | g | CAGR Z → g | Fattore forte g / Z | Costi ridotti da g¹ | Migliorano gli ordinari¹ | Tutti i criteri¹ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TR | 22 | −5,25% | −5,84% | −5,17% | 39,41 → 39,54% | 100,83% | 30/30 | 29/30 | 3/30 |
| USA | 23 | +34,15% | +25,24% | +34,37% | 40,38 → 40,38% | 100,0008% | 30/30 | 24/30 | 7/30 |
| EU | 20 | −8,05% | −7,69% | −7,87% | 14,63 → 14,57% | 99,87% | 30/30 | 29/30 | 10/30 |

¹ Le ultime tre colonne riguardano le 30 metà per area. Lo scarto mediano di g nelle 30 TR è +0,353 punti ordinari. Per i 90 panieri g mantiene il fattore forte in 43 e migliora insieme costi, ordinari e fattore forte in 39. In USA la variazione non arrotondata del CAGR del catalogo è −0,001 punti. Le metà si sovrappongono e le date sono comuni, per cui non ci sono 90 repliche indipendenti. [Panieri](panieri.csv) · [Conti annuali](anni.csv).

| TR, 22 mesi | Z | P | R | g | Fattore forte g / Z | Criteri g |
|---|---:|---:|---:|---:|---:|---:|
| c1 | −5,25% | −5,84% | −5,00% | −5,17% | 100,83% | 10/10 |
| c2 | +0,04% | −0,20% | +0,21% | +0,02% | 100,07% | 6/10 |
| s1 | −11,02% | −11,03% | −10,97% | −11,04% | 100,59% | 6/10 |
| s2 | −8,67% | −8,73% | −8,52% | −8,56% | 99,66% | 8/10 |

Senza aprile 2023 g perde 0,027 punti contro Z nei 21 ordinari residui. Se il conto viene riaperto nel 2024 conservando la storia del modello, il CAGR di g è 62,84% contro 66,29% di Z. Il nuovo capitale cambia il peso della commissione fissa e delle quote intere.

Nel supplemento le bande simultanee al 95% coprono 126 confronti sui rendimenti e 60 sui costi per scenario e finestra, con 10.000 ricampionamenti circolari appaiati per blocchi di 3, 6 e 12 mesi. A sei mesi per TR, scarto medio mensile g−Z nei 22 ordinari +0,0037 punti logaritmici con intervallo da −0,0214 a +0,0288. Il risparmio medio mensile è +0,0075 punti di costo con intervallo da +0,0020 a +0,0131. Il primo intervallo comprende zero e il secondo lo esclude con tutte e tre le lunghezze. Negli 82 mesi il risparmio non è conclusivo con blocchi di 12 mesi. Per la media delle metà TR le bande degli ordinari sono positive con tutte e tre le lunghezze. Queste correzioni non assorbono la selezione del supplemento dopo F17 né la ricerca precedente. [Rendimenti](tranche/risultati/bande_c1_ord22.csv) · [Costi](tranche/risultati/bande_c1_costi22.csv).

## Controlli e limiti

Conti dal primo giorno di mercato di gennaio 2020 al 2 novembre 2026, 82 mesi. I mesi del 2026 terminano a ottobre. TR ed EU usano EUR, USA USD. Capitali distinti e conti chiusi per la verifica all'ultima apertura senza liquidazione forzata. Stesse ipotesi e pannello di F16. Modelli aggiornati ogni mese con almeno 24 etichette mature, embargo di cinque sedute, scelta degli stimatori sulle ultime 60 previsioni mature, almeno 12 per scegliere. Il selettore esterno richiede almeno 12 mesi e due forti maturi, senza usare i risultati del mese da decidere. Per P il veto sui forti riguarda entrambi i ritardi passati e non garantisce il prossimo rialzo. Le prove a cinque sedute possono sovrapporsi.

La [riconciliazione principale](audit/totali.csv) e quella [supplementare](tranche/audit/totali.csv) coprono 8.448 conti inclusi 384 ricalcoli di R identici, 14.380.520 saldi e 8.906.946 eseguiti, senza divergenze, errore massimo inferiore a 9 × 10⁻¹¹. Il controllo separato della [cronologia](revisione/verifica.csv) e il suo [adattamento alle tranche](tranche/audit/verifica.csv) ricostruiscono 45.756 scelte mensili senza differenze e rispettivamente 27.993 e 8.705 previsioni. Il collaudo del riconciliatore ha rilevato le 75 anomalie introdotte. Il simulatore consente più di due posizioni effettive per indice e code. Gli ingressi di Z sono congelati. I controlli delle stime assumono i vettori richiesti da Z e verificano dati derivati, durata, stime e selezione.

Non è stata introdotta alcuna operazione reale. Disponibilità passata sul broker, dati corretti a posteriori, strumenti cessati e volumi non verificati a livello di singola esecuzione restano limiti del campione Alfy. Una verifica utile consiste nel congelare Z e g e confrontare sulle prossime date indipendenti il prezzo di esecuzione della tranche, la commissione davvero evitata e l'eventuale rialzo perso. Non proseguire con una ricerca di soglie sullo stesso periodo per promuovere g.
