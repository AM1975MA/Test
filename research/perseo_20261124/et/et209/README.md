# ET209 · Conviene cambiare il secondo ETF?

**Manteniamo Ridge 0,1 come controllo del ranking locale.** Il filtro di correlazione sembra efficace quando consente a UNICA di investire più capitale. Nel 50/50 a rischio iniziale uguale, il nuovo secondo ETF perde il confronto in 60 panieri TR su 90. Nessuna delle cinque varianti principali supera i criteri di avanzamento. ORIG, F7 e UNICA restano invariati.

25 dicembre 2026 · Simulazioni da 10.000 € · Aprile 2022 – ottobre 2026 · 55 decisioni mensili · [Piano iniziale](https://github.com/AM1975MA/Test/blob/25019c841322ed24302221f4433e021dbbb78901/research/perseo_20261124/et/et209/PIANO.md) · [Diagnosi aggiuntive](https://github.com/AM1975MA/Test/blob/4b338df5571e5f5144a105a011e5ad8564bab169/research/perseo_20261124/et/et209/DIAGNOSI.md)

## Perché il filtro sembrava funzionare

Il primo ETF resta identico. Il riferimento R prende il secondo classificato. La variante C scorre i successivi nove nomi finché trova una correlazione inferiore a 0,80 con il primo, su 63 sedute di cui almeno 45 comuni. In mancanza di alternative conserva il secondo originale.

| Gestione sui 90 panieri TR | CAGR R | CAGR C | Scarto C−R | Vince C | Vince entro +1 punto di calo |
|:--|--:|--:|--:|--:|--:|
| UNICA ordinaria | 14,12% | 19,02% | +4,88 pp | 80 | 36 |
| UNICA a pari rischio iniziale | 11,91% | 10,66% | −1,11 pp | 35 | 23 |
| 50/50 a pari rischio iniziale | 18,82% | 18,43% | −0,72 pp | 30 | 28 |

Ogni CAGR è la mediana dei 90 conti. Lo scarto è la mediana delle 90 differenze appaiate. Le due operazioni danno valori diversi. Il calo è la massima perdita dal picco fra aperture. Le vittorie confrontano il CAGR netto degli attriti.

**La riserva di liquidità spiega buona parte della differenza.** Nella replica autonoma W03, UNICA dimezza l'investimento se la correlazione raggiunge 0,80. Sostituire il secondo ETF può quindi liberare metà del capitale. Con C l'esposizione media mediana sale dal 70,0% all'86,9%, la volatilità realizzata dal 21,44% al 25,01% e il calo massimo mediano dal 26,06% al 30,03%.

Nella diagnosi successiva abbiamo incrociato le due coppie con le due decisioni mensili sulla riserva. Tutte le altre regole restano attive. I quattro percorsi includono gli effetti successivi di costi, cassa e stop.

| Nomi | Riserva | CAGR mediano | Volatilità | Calo massimo |
|:--|:--|--:|--:|--:|
| Originali | Originale | 14,12% | 21,44% | 26,06% |
| Originali | Del filtro | 21,21% | 26,75% | 29,21% |
| Filtrati | Originale | 12,53% | 20,93% | 26,61% |
| Filtrati | Del filtro | 19,02% | 25,01% | 30,03% |

Con i nomi originali, cambiare solo la riserva migliora 88/90 panieri, con uno scarto mediano di +6,93 punti annui e rischio più alto. Tenendo la riserva originale e cambiando i nomi lo scarto è −1,24 punti, 30/90. Sono simulazioni esplorative sullo stesso periodo. Gli effetti non si sommano. Non ne deriva l'indicazione di ridurre la liquidità.

## L07 · Quanto conta la penalità Ridge

Ridge ristima ogni mese i coefficienti. La penalità determina quanto li riduciamo per contenere l'adattamento al rumore. Il confronto principale usa il 50/50 sulla quota investita, senza le protezioni di UNICA, con la stessa volatilità prevista per ogni alternativa nello stesso mese e paniere.

| Ranking | Correlazione di rango | Percentile dei due | CAGR | Calo | Vittorie su R |
|:--|--:|--:|--:|--:|--:|
| Momentum a 63 sedute | 0,0035 | 46,83 | −3,60% | 47,42% | 0 |
| Ridge 0,01 | 0,0393 | 58,10 | 14,64% | 20,54% | 4 |
| **Ridge 0,1 · R** | **0,0393** | **60,95** | **18,82%** | **20,07%** | — |
| Ridge 1 | 0,0396 | 59,53 | 15,60% | 19,64% | 22 |
| Penalità scelta sul rango · N | 0,0269 | 58,41 | 14,60% | 19,58% | 8 |
| Penalità scelta sui primi due · T | 0,0408 | 59,89 | 17,12% | 20,00% | 8 |

N sceglie 1 in 35 mesi, 0,1 in 15 e 0,01 in 5. T sceglie 0,1 in 41 e 0,01 negli altri 14. T migliora lievemente l'ordinamento complessivo rispetto a R, ma i primi due finiscono mediamente più in basso. Fra le penalità fisse, 0,01 ottiene il miglior percentile dei primi dieci (57,48 contro 57,25 di R), senza trasferire il vantaggio ai due acquistati.

La correlazione di Spearman è calcolata sul catalogo locale. I percentili misurano la posizione successiva a 21 sedute nel catalogo, poi mediata sui panieri. 50 rappresenta la metà della graduatoria. Per i due selezionati si assegna 50 agli esiti mancanti come in W03. R ha 9.714 esiti osservati su 9.720 posti in 54 mesi. Il mese finale è incluso nel conto ma non ha 21 sedute successive.

## L08 e L09 · Il contributo del secondo nome

Su 4.950 piani TR, C modifica 1.860 secondi ETF. Il sostituto mediano arriva dal quarto posto. Dei 1.824 scambi con entrambi gli esiti osservabili, 729 migliorano il rendimento lordo a 21 sedute (40,0%). Lo scarto medio è −1,36 punti e quello mediano −2,06. Dando lo stesso peso a ciascuna data la media è −1,34 punti.

Nel controllo aggiuntivo, inserendo una sola sostituzione alla volta in R a pari rischio 50/50, 863 su 1.860 migliorano il patrimonio alla decisione successiva o a fine prova e 867 migliorano il saldo finale. La differenza mediana finale è −35,20 €. I percorsi si sovrappongono e non vanno sommati.

| Variante | CAGR mediano | Scarto su R | Banda simultanea 95% in pp | Vittorie | Con calo entro +1 pp |
|:--|--:|--:|--:|--:|--:|
| N · Penalità sul rango | 14,60% | −4,05 | −10,95 / +2,86 | 8 | 8 |
| T · Penalità sui due | 17,12% | −1,46 | −4,26 / +1,34 | 8 | 8 |
| C · Filtro 0,80 | 18,43% | −0,72 | −7,74 / +6,29 | 30 | 28 |
| D · Soglia adattiva | 16,52% | −2,18 | −5,84 / +1,48 | 3 | 3 |
| J · Penalità e soglia adattive | 16,58% | −2,65 | −6,27 / +0,98 | 2 | 2 |

D rinuncia al filtro in 41 mesi, usa 0,60 in otto e 0,80 in sei. J attiva il filtro in sei mesi. Per isolare il secondo ETF, JL mantiene la penalità scelta da J togliendo il filtro. J perde 1,85 punti mediani su JL, con zero vittorie. Applicato a N, il filtro fisso (NC) migliora di 0,98 punti su N in 54/90, ma resta 2,00 punti sotto R e perde 0,79 su N con UNICA a pari rischio.

**Il solo primo ETF** raggiunge il 20,07% mediano e batte R in 49/90, di cui 33 entro un punto di calo aggiuntivo. Calo mediano 21,29%, volatilità 19,54% contro 19,04% di R. Tolti i tre mesi più favorevoli resta −9,68% relativo cumulato. Questo controllo non giustifica il passaggio a un unico ETF.

## L10 · Quanto resiste ai costi

| 50/50 a pari rischio | R | C |
|:--|--:|--:|
| Base | 18,82% | 18,43% |
| Costi variabili doppi | 16,06% | 15,63% |
| Una seduta di ritardo | 19,12% | 17,87% |
| Entrambi | 16,37% | 15,10% |
| Limite di volume 1%, solo stress | 8,75% | 7,37% |

Mediana di 209 eseguiti per entrambe, con costi cumulati mediani di 1.770 € per R e 1.821 € per C. Sotto stress combinato C perde 1,50 punti appaiati. Eliminando i tre differenziali mensili più favorevoli di ciascun paniere, a scelte ferme, C perde il 14,81% cumulato relativo. Nelle tre taglie al 40%, 60% e 80% del catalogo, C vince rispettivamente 10, 12 e 8 volte su 30. Nella verifica aggiuntiva limitando il rischio alle sole due alternative R e C, senza tetto del 20%, C perde 1,55 punti nel 50/50 e 2,09 con UNICA.

**Catalogo TR intero, separato dai 90.** Con UNICA ordinaria R e C rendono 18,51% e 28,12% annui. Con UNICA a pari rischio 14,25% e 13,33%. Nel 50/50 a rischio comune 20,15% e 20,18%. Sul catalogo, con la stessa riserva del filtro, ritroviamo i saldi di [W04](https://github.com/AM1975MA/Test/blob/b649c074e891e2c264ad3f6e36b0e6fa2bc477e5/research/perseo_20261124/et/w04/README.md) di 31.035,38 € con i nomi originali e 31.174,54 € con la sostituzione. La differenza a favore del cambio è di soli 139,16 € in 55 mesi. Nei 90 panieri, con questa stessa regola sulla riserva, cambiare il nome perde 1,81 punti mediani e vince 39 volte.

## Trasferibilità e limiti

Nel controllo aggiuntivo a pari rischio 50/50, lo scarto mediano C−R è +0,53 punti negli USA (57/90) e −1,82 in EU (14/90). J e T coincidono per risultato in EU con +1,36 punti e 75/90. Negli USA perdono rispettivamente 2,19 e 3,53 punti. Ricalcolo locale, quote frazionarie in valuta locale, prezzi rettificati e solo scenario base all'estero. Questi confronti non hanno guidato le scelte TR.

**Walk-forward annidato.** Ogni seconda seduta mensile usa prezzi fino alla vigilia. Dal 2020, nove variabili trasformate per rango (rendimenti a 5, 21, 63 e 126 sedute, due volatilità, distanza dal massimo, rischio negativo e frequenza dei rialzi). Occorrono ultima chiusura e 100 rendimenti validi su 126. Ridge prevede il rango del rendimento logaritmico tra le chiusure del giorno del piano e 21 sedute dopo. I mesi hanno peso uguale. Primo fit dopo 12 gruppi maturi, scelta dopo almeno 12 previsioni interne progressive già valutabili. Minimo cinque sedute fra fine degli esiti e nuova decisione a entrambi i livelli. Soglie candidate nessuna, 0,60, 0,80 e 0,95. La validazione si svolge sull'intero catalogo locale. Solo dopo si applicano le 90 maschere ET182 ai candidati. I titoli delle maschere fanno parte del catalogo di stima.

Su TR 69 stime e 2.167 abbinamenti fra date interne ed esterne. Il gruppo del 4 dicembre 2023 ha solo quattro esiti validi, quindi non entra nella stima né nella validazione. Resta nel conto. Nessuno scarto su 55 prefissi di prezzo, 10 alterazioni del futuro e 102 controlli di prefisso sui conti del catalogo. Ricontrollati i coefficienti con minimi quadrati su matrice ampliata e i 60.060 obiettivi di rischio 50/50, incluso il catalogo. Replica di 220 coppie W03 e del riferimento TR sui cinque scenari. Riconciliazione di ordini, cassa e patrimonio per 15.470 conti TR.

**Rischio.** A ogni piano, per ogni paniere, volatilità annualizzata dei rendimenti log giornalieri pesati nelle 63 sedute precedenti, su giorni comuni, con almeno 30 osservazioni. Il minimo fra le alternative e il 20% è il budget comune. Si riduce l'esposizione senza leva. La volatilità prevista media sui 90 è 17,57% nel 50/50 e 14,56% nel gruppo UNICA normalizzato, che include la riserva prima delle protezioni. I budget sono distinti fra gruppi. La parità vale all'obiettivo iniziale, prima di arrotondamenti, deriva dei prezzi, stop e altri interventi. Nel 50/50 C realizza il 18,99% di volatilità mediana, R il 19,04%. Con UNICA normalizzata rispettivamente 14,66% e 14,37%.

**Esecuzione.** Dal 1° aprile 2022 all'apertura del 2 novembre 2026. Prezzi nominali Xetra come approssimazione TR, quote intere, dividendi lordi accantonati, imposte e liquidazione finale escluse. 1 € e 15 punti base per lato, 10 aggiuntivi sugli stop UNICA al 5,5%. Margine temporaneo 5%. Lo stress di volume limita gli acquisti all'1% della mediana delle 20 sedute precedenti. Il modello dimensiona ed esegue alla stessa apertura simulata. Nel 50/50 base R e C hanno una mediana di sei ordini oltre il volume giornaliero registrato. Mancano quotazioni ed eseguiti TR per quantità.

**Incertezza.** 20.000 ricampionamenti mensili appaiati a blocchi circolari di sei mesi, stesse date su tutti i panieri, bande simultanee con massimo scarto standardizzato sui cinque contrasti sia nei 90 sia nel catalogo. Tutte includono zero anche a tre e dodici mesi. I panieri condividono titoli e date. Gli intervalli condizionano sui percorsi osservati e non correggono la ricerca precedente. Lo storico era già noto. Non sono certificate le versioni originarie dei prezzi, il catalogo disponibile all'epoca e gli strumenti cessati.

**Decisione.** Nessuna promozione. Per una verifica su date successive a ottobre 2026, mantenere i due nomi Ridge 0,1 e isolare la riserva di liquidità con rischio comune. L'eventuale vantaggio deve sopravvivere a costi, ritardo e concentrazione mensile.
