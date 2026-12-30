# Perseo · ALFY-01K e ALFY-02F EXPERIMENTAL

30 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/782ae86321f3fda4f3ce7308a812b6009509f3d2/research/perseo_20261124/et/alfy/k01/PIANO.md) · [12 confronti](results/Alfy_01K.csv) · [JSON](results/Alfy_01K.json) · [Replica e fonti](REPLICA.md) · [Stato](results/gate01K.json)

**Decisione.** Tenere la permanenza come ipotesi da verificare. Nessuna promozione della selezione per gruppi. Nessuno dei 12 confronti principali supera Holm al 5%. Restano sospesi ALFY-02 ufficiale e ALFY-03. I dati non certificano la disponibilità delle versioni storiche al momento della decisione, le uscite, le distribuzioni e i frazionamenti. Zero controlli documentali chiusi sui 12 richiesti. Le prove tecniche sono distinte da questa certificazione.

## Confronti storici e periodo aggiuntivo

A è il punteggio Alfy individuale sul residuo PCA. M è il momentum a 63 sedute. C ordina i gruppi e dà priorità al rappresentante più liquido di ciascuno. P conserva i titoli ammissibili fino al rango 20 e fino a 30 al primo rinnovo. Si esce subito se il titolo perde l'ammissibilità. Dieci posizioni teoriche per metodo. ADV21 sempre almeno 1.000.000 USD in USA ed EUR in TR ed EU. TR è ricostruito su Xetra e condivide strumenti con EU.

Valori RESEARCH in punti base medi netti per intervallo, a parità di date per ciascuna coppia. Le colonne con N si riferiscono a CP meno MP. Lo storico va da fine 2020 al 2 novembre 2026. Le ultime due colonne riportano gli esiti oltre il taglio, prima e dopo i controlli mirati di XESC ed EPI. Sono gli stessi intervalli.

| Mercato | H | N storico | AP − A | AP − MP | CP − MP | t primario | N nuovo | Congelato | Corretto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 5 | 283 | +2,83 | −2,29 | −0,42 | −0,03 | 6 | +16,99 | +16,77 |
| TR | 5 | 296 | +7,28 | +2,40 | −3,47 | −0,29 | 6 | −28,62 | −26,66 |
| EU | 5 | 295 | +7,82 | +6,10 | −3,29 | −0,28 | 6 | −45,94 | −45,94 |
| USA | 21 | 59 | +41,85 | +25,13 | +90,91 | 1,42 | 1 | −252,28 | −252,28 |
| TR | 21 | 67 | +31,00 | +26,48 | −18,77 | −0,54 | 1 | +25,29 | +25,29 |
| EU | 21 | 67 | +19,86 | −2,69 | −37,77 | −1,08 | 1 | −6,54 | −6,54 |

Lo storico include anche i sottoinsiemi 2022–24 e 2026 fino al taglio. Il periodo aggiuntivo è nuovo rispetto a J ma retrospettivo, con coorte chiusa e serie revisionabili. Nessuna posizione iniziale. Con una sola osservazione a 21 sedute non c'è rinnovo e non si valuta la permanenza. A cinque sedute restano sei intervalli CP−MP. Si tratta di diagnosi, senza inferenza confermativa.

## Perché gli USA settimanali faticano

1. **Rotazione.** La quota media dei titoli sostituiti scende dal 64,2% di A al 44,4% di AP e al 40,1% di CP. Anche M scende dal 31,1% al 18,4% di MP. Su 283 coppie AP−A si risparmiano 9,87 pb sacrificando 7,04 pb lordi. Il beneficio netto di 2,83 pb è incerto. In STRESS AP−A scende a −8,29 pb.
2. **Dalla previsione alla selezione.** Rank IC medio del punteggio individuale +0,0399 e della forza dei gruppi +0,0442. La graduatoria completa che alterna i gruppi scende a −0,0276. L'appartenenza ai dieci ETF ha IC +0,0060 e con permanenza +0,0010. Le ultime misure sono binarie e non hanno la stessa scala. Il primo rappresentante di ogni gruppo supera la media del proprio gruppo di appena 0,01 punti percentili. Il vincolo di diversificazione e la priorità alla liquidità possono modificare l'ordine del segnale. La [diagnosi aggiuntiva](results/attribution.csv) su 290 date non identifica una causa statisticamente certa.
3. **Costi.** CP−MP dà +9,88 pb lordi, +10,31 pb di costo differenziale e −0,42 pb netti. Intervallo nominale 95% da −25,55 a +24,70 pb. A spread dimezzato il differenziale è +3,65 pb, a 2× −8,57 e a 3× −16,71. Sulle [279 date comuni ai sei metodi](results/same_dates.csv) A−M vale −6,34 e CP−MP −0,51. Il 2022–24 vale +14,70 per CP−MP, la parte del 2026 già in J −10,01.

**Controllo dei confronti secondari.** Un solo esito su 108 supera Holm. In EU STRESS a 5 sedute AP−A vale +13,03 pb, con +4,62 lordi e 8,41 di minori costi, 294 coppie, t 3,84 e p corretto 0,0164. AP−MP si ferma a +0,58 pb, t 0,05. È un miglioramento rispetto ad Alfy senza permanenza. Il vantaggio sul benchmark resta da dimostrare.

## Spread e costi di esecuzione

Il raccoglitore è stato provato su entrambe le aree. Nessun servizio periodico è stato attivato. Si misura lo spread pieno osservato per sede. Nessun prezzo d'asta, eseguito reale o book consolidato. Due sedute per sede, prima per la stima e seconda per la verifica. Nessun dato del test viene riportato sui costi storici.

| Sede e universo | Data di test | ETF osservati / idonei | Mediana osservata | Errore AR | Errore mediana | Errore Ridge |
|---|---|---:|---:|---:|---:|---:|
| Arca USA | 2 luglio | 34 / 478 | 12,74 | 56,65 | 20,99 | 15,50 |
| Texas USA | 2 luglio | 231 / 478 | 36,39 | 50,91 | 33,62 | 27,86 |
| Xetra ordinario EU | 30 dicembre | 36 / 38 | 4,17 | 22,21 | 5,14 | 5,20 |
| Xetra ordinario TR | 30 dicembre | 35 / 37 | 4,24 | 21,52 | 5,55 | 5,20 |

Errori assoluti medi in pb. La mediana di confronto è stimata il giorno precedente. In USA la prima rilevazione delle 09:30:00 non ha coppie valide successive all'apertura. A Xetra le prime quotazioni continue valide sono delle 09:04. La copertura europea è fortemente selezionata dal recupero del 18 dicembre. Con le variabili ferme al 16 dicembre, 225 titoli EU sul libro ordinario, l'errore Ridge è 6,75 pb e quello della mediana 7,47. [Tutte le sedi](results/spread_test.csv) · [Verifica a data fissa](results/fixed_spread_test.csv). Una sola giornata fuori campione non giustifica una sostituzione del costo.

## Qualità dei dati e contaminazioni

- **USA.** 482 raccordi accettati su 487. BSCQ, BSJQ, BSMQ e IBTG hanno sovrapposizione insufficiente. XRPI presenta prezzi e volumi con scala incompatibile. Nessuno dei cinque entra nell'estensione. Rimane il rischio di selezione retrospettiva. [3.856 aperture](results/second_source.csv) confrontate su otto date, nessuno scarto oltre lo 0,5%. Due volumi divergono oltre il 25%. Le fonti possono condividere dati a monte.
- **Distribuzioni USA.** Su 589 coppie ETF e data con almeno una distribuzione, 70 differenze oltre 0,001 USD o eventi mancanti oltre tale soglia. Alcune sono successive alle uscite. Nelle finestre di possesso selezionate il solo evento segnalato è EPI in STRESS a 5 sedute. [WisdomTree](https://www.wisdomtree.com/us/products/equity/epi) conferma 1,21220 USD con stacco 9 dicembre. Nella variante corretta cambiano anche le variabili e gli spread successivi. STRESS CP−MP passa da +23,66 a +30,89 pb. Il secondo archivio può a sua volta essere incompleto. Per EWZ [iShares](https://www.ishares.com/us/products/239612/EWZ) riporta 0,968988 USD al 15 dicembre, coerente con l'arrotondamento della prima fonte. Non si generalizza la correzione.
- **Identità europea.** Il simbolo [XUKS](https://live.deutsche-boerse.com/en/etf/xtrackers-ftse-100-short-daily-swap-ucits-etf-1c) è un inverso diverso dall'ISIN LU0380865021. Il raccordo lo aveva scartato. Il simbolo corretto [XESC](https://live.deutsche-boerse.com/en/etf/xtrackers-euro-stoxx-50-ucits-etf-1c) coincide su 24 barre di raccordo e 1.967 delle 1.970 storiche confrontabili entro la tolleranza. Restano tre differenze. L'errore accertato riguarda il collegamento al simbolo. Nessuna evidenza che l'inverso sia stato usato come serie dei prezzi storici. Il controllo separato recupera 288 su 288. TR STRESS a cinque sedute cambia da +21,18 a +6,89 pb. [Verifica](results/identity.csv).
- **Xetra, 18 dicembre.** Delle 287 serie raccordate inizialmente, una sola barra valida, 280 aperture mancanti e altre sei barre non valide. Dei 287 file a 15 minuti solo 37 ricostruzioni accettate. Le classifiche erano già fissate il 16 dicembre o prima. La soglia dell'80% resta insoddisfatta e il recupero non modifica i confronti. Nessun riempimento con osservazioni future.
- **Controlli temporali.** Test di J replicati, 17 su 17. Su 384 cammini casuali per orizzonte nessun allarme dopo correzione sui 24 test. Due allarmi nominali sullo Sharpe del momentum hanno imposto una pausa. Su 1.536 nuovi cammini p 0,461 e 0,501. La prova riguarda le regole di selezione e permanenza, con segnali sintetici e gruppi controllati. Non certifica la provenienza dei prezzi. [Previsioni congelate prima degli esiti](https://github.com/AM1975MA/Test/blob/3460a22bed7d663d9fdb6ab00d5e5c4232d00e51/research/perseo_20261124/et/alfy/k01/results/frozen.txt).

**Passo consigliato.** Fissare prima delle prossime osservazioni un confronto a regole invariate tra AP e MP e misurare separatamente il costo degli ordini davvero eseguiti. Preservare CP come controllo. Raccogliere anche uscite, eventi e composizione disponibili a ciascuna data. Evitare di selezionare un vincitore sulle sei settimane già esaminate.
