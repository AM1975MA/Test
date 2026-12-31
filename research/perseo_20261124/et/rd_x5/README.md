# ETF-RD-X5 · Prima gli estremi, poi il verso

31 dicembre 2026 · Ricerca ETF su TR, USA ed EU · Richiesta «Ok annota bene le cose positive e procedi».

**Risultato da conservare.** Il rischio di finire agli estremi della graduatoria è molto più prevedibile del verso dello scostamento. L'uso più promettente è misurare il rischio relativo dei candidati e la capienza particolarmente scarsa prima di impegnare capitale. Il nuovo test non autorizza un'esclusione, un cambio di peso o una stima del profitto. F13 Z resta il riferimento.

[Registro delle evidenze utili e condizioni per riaprire le prove](PUNTI.md)

## 1. Gli ETF deboli si possono eliminare?

X5 analizza il rendimento di tre anni chiuso 21 sedute prima dell'inizio di ciascun mese. Il controllo si riferisce ai tre quinti centrali di quella classifica. I gruppi sono fissati prima di conoscere i rendimenti successivi. La tabella mostra quante volte un ETF finisce nel quinto peggiore e nel migliore a cinque sedute. Le percentuali sono medie di frequenze giornaliere sullo storico utilizzabile per ciascun mercato.

| Area | Peggiori fra i deboli | Peggiori fra i centrali | Migliori fra i deboli | Migliori fra i centrali | Rendimento deboli meno centrali |
|---|---:|---:|---:|---:|---:|
| TR | 22,3% | 17,2% | 17,0% | 17,0% | −7,6 pb |
| USA | 27,3% | 15,6% | 24,1% | 15,7% | −5,7 pb |
| EU | 28,1% | 14,9% | 24,7% | 14,2% | +2,2 pb |

L'eccesso di frequenza nel quinto peggiore a 5 sedute resta positivo anche controllando beta e volatilità. I divari di rendimento sono imprecisi. La volatilità distingue il rischio di entrare nell'ultimo quinto meglio del momentum triennale come stima puntuale in tutti e sei i confronti. Nessun criterio completo per l'esclusione è superato. [Quinti e sensibilità](esiti5/code.csv) · [Intervalli](esiti5/bande.csv) · [Criteri](esiti5/criteri.csv) · [Acquisti Z](esiti5/acquisti.csv).

## 2. Quando si inverte e quanto è rischio comune?

L'ipotesi nasce da [Daniel e Moskowitz](https://www.nber.org/papers/w20439). La combinazione tra ribasso a 504 sedute e volatilità a 21 sopra la mediana delle 252 stime precedenti è osservabile alla decisione. L'eventuale recupero successivo è solo una diagnosi. A cinque sedute l'allerta interessa 23 date TR distribuite su 2 mesi, 83 date EU in 9 mesi e 275 date USA in 18 mesi. Il rendimento relativo dei deboli migliora in TR ed EU e peggiora in USA rispetto alle altre date. Evidenza insufficiente per attivare una regola comune. Per TR ed EU il campione non soddisfa il minimo di 12 mesi interessati. [Stati](esiti5/regimi.csv) · [Differenze con errori HAC descrittivi](esiti5/delta_regimi.csv).

Sottraendo beta per il rendimento del riferimento, il divario dei deboli a cinque sedute su TR passa da −7,6 a −1,1 pb, a 21 da −35,1 a −8,5 pb. Come verifica distinta abbiamo proiettato i rendimenti giornalieri su azioni locali, governativi e oro nei 126 giorni fino alla prima seduta del mese, almeno 100 osservazioni. I riferimenti sono EXSA, XGLE, XAD5 in Europa e SPY, IEF, GLD negli USA. Le serie dei fattori sono escluse dal confronto a tre fattori. Il rendimento futuro dei riferimenti interviene soltanto nell'attribuzione. Il confronto europeo a tre fattori copre meno date. La scomposizione è ispirata alla domanda di [Blitz, Huij e Martens](https://www.sciencedirect.com/science/article/pii/S0927539811000041), con strumenti e test differenti.

## 3. Che cosa aggiungono le variabili?

X5B stima separatamente le probabilità di finire nei due quinti estremi e sotto la mediana. Un Brier minore indica un minore errore quadratico delle probabilità. Rispetto alla frequenza storica comune la sola volatilità migliora la previsione di entrambi gli estremi presi separatamente nei tre mercati e nei due orizzonti. Aggiungere beta aiuta in parte. Nessun vantaggio simultaneamente preciso del modello completo nei confronti di X5B per ciascun estremo separato. [Stime](esiti5/probabilita.csv) · [Confronti](esiti5/brier.csv) · [Finestre](esiti5/finestre_prob.csv).

X5D somma le probabilità dei due estremi e, per la direzione, divide la probabilità di arrivare fra gli ultimi per la somma. Non sono stati necessari tagli a uno. Il verso è valutato solo sugli esiti estremi. A 21 sedute la riduzione del Brier del modello completo contro la frequenza comune è 10,62% TR, 10,11% USA e 10,14% EU sull'estremo aggregato. Sul verso è rispettivamente +0,21%, +0,06% e −0,34%. Nessuno dei contrasti di direzione di X5D supera le bande simultanee. [Risultati](esiti5/estremi.csv) · [Intervalli](esiti5/bande_estremi.csv).

X5E e X5F distinguono il piccolo contributo della storia lunga da quello delle altre variabili. Il modello completo usa volatilità, beta, momentum a uno e tre anni. Le medie si riferiscono a previsioni dal marzo 2024 su TR, dal maggio 2008 negli USA e dal novembre 2014 su EU, fino a ottobre 2026. A 21 sedute, il divario alto meno basso nello scarto assoluto dalla mediana è 4,43 punti TR, 4,18 USA, 2,72 EU. Si tratta di scostamento relativo in entrambe le direzioni, distinto dalla perdita assoluta del conto.

| Area | Brier con anno | Brier aggiungendo il triennio | AUC completa | Aumento AUC |
|---|---:|---:|---:|---:|
| TR | 0,21352 | 0,21294 | 0,706 | 0,0002 |
| USA | 0,21339 | 0,21213 | 0,699 | 0,0015 |
| EU | 0,20817 | 0,20551 | 0,716 | 0,0038 |

Il miglioramento dell'ordinamento non è statisticamente preciso. Su una finestra comune di ricalibrazione, aggiornando mensilmente scala e intercetta con sole previsioni passate ed esiti maturi, il Brier del modello completo si riduce ulteriormente dello 0,00254 TR, 0,00188 USA e 0,00126 EU in unità assolute. Il vantaggio specifico del triennio dopo la correzione è ancora positivo con bande sopra zero in EU e USA, incerto in TR. Esaminare la calibrazione prima di aumentare la complessità. [Incrementi](esiti5/bande_ampiezza.csv) · [Stabilità](esiti5/stabilita_incrementi.csv) · [Calibrazione](esiti5/verifica.csv) · [Controprova](esiti5/bande_verifica.csv).

Su Z c1 si valutano dopo ricalibrazione 65 richieste di acquisto TR su 737 nell'intero registro, 222 su 578 EU e 406 su 471 USA. Il divario deriva anche dall'inizio diverso della finestra e dai filtri. Su TR i 65 casi riguardano 14 linee. Le richieste ripetute non sono repliche indipendenti. [Trasferimento](esiti5/trasferimento.csv) · [Dopo ricalibrazione](esiti5/verifica_acquisti.csv).

## 4. Quanto si può eseguire?

X5C e X5D misurano il residuo su richieste Z inviate dal 2024 senza stop, condizionatamente alle quantità già ammesse dal motore. Due ritardi del piano, una o due sedute. Partecipazione massima 10% nei casi c1 e c2, 1% in s1 e s2, sulla minore fra mediana a 20 sedute e volume effettivo del giorno. Il volume realizzato è solo una restrizione ex post. Non misura la profondità reale all'apertura. La selezione congelata Z non viene alterata dal filtro dei candidati.

Su 520 richieste TR c1, 100 sono incomplete. 80 incontrano limiti di volume e 21 il limite di prezzo, una entrambi. Nel medesimo scenario EU 23 e 4 casi distinti su 305 richieste. USA 7 per il prezzo e zero per volume su 268. Usare l'intera distribuzione dei volumi precedenti riduce l'errore quadratico medio delle frazioni su TR c1 rispetto alla quantità intera, ma l'errore assoluto sale dall'11,72% al 13,32%. La probabilità empirica migliora sul tasso comune, senza vantaggio stabile rispetto alle semplici fasce di capienza. Aggiungere la probabilità di superamento del limite non supera il criterio sui ritardi. La correzione di calendario modifica due quantità TR c1 su 520. [Quantità](esiti5/quote.csv) · [Probabilità](esiti5/incompletezza.csv) · [Controlli](esiti5/bande_ordini.csv) · [Prezzo](esiti5/bande_prezzo.csv).

## Controlli e limiti

- Minimo ADV21 di un milione di unità locali, gruppi17 e ulteriore deduplicazione per componenti con correlazione maggiore di 0,98 su 63 rendimenti disponibili. [Copertura](esiti5/igiene.csv). Dati X4, F29 rettificati in EU e USA, TR nominale da EQ17. L'ADV sui prezzi rettificati è approssimato. Cataloghi e cessazioni non certificati alla data. Esiti assenti esclusi dalla misurazione, con sensibilità descrittiva. Nessuna costruzione di un nuovo portafoglio.
- X5B usa regressioni logistiche L2 a calendario mensile, dati di stima non sovrapposti, massimo 756 sedute e ultimo esito separato di 21. Confronti numerici con scikit-learn, verifiche su prefissi e ricalcolo separato di soglie, Brier e richieste. [Rumore iniziale](esiti5/rumore.csv), [probabilità](esiti5/rumore_prob.csv), [replica con 512 pannelli ulteriori](esiti5/replica_rumore_prob.csv). In X5B un test su otto ha p nominale 0,033 e nella replica un altro 0,025. Dopo Holm i minimi sono 0,263 e 0,204. Nessun rigetto secondo il piano.
- Intervalli al 95% da 4.999 ricampionamenti a blocchi, correzione simultanea entro famiglia e area. I controlli successivi sono stati disegnati dopo aver visto i risultati precedenti. Il campione è riutilizzato e TR condivide strumenti con EU. Le 38 tabelle e i 63 file analitici privati coincidono byte per byte nella replica. La replica è tecnica. La conferma economica richiede dati nuovi e ordini simulabili con quantità e prezzi documentati.

## Protocolli e replica

[X5](https://github.com/AM1975MA/Test/blob/01adf084a25360edeeae7438fa4bf86f4e394c9e/research/perseo_20261124/et/rd_x5/PIANO.md) · [X5B](https://github.com/AM1975MA/Test/blob/ce3c80c536a6792392e79dcd7c501be5bfbf21e1/research/perseo_20261124/et/rd_x5/PROBABILITA.md) · [X5C](https://github.com/AM1975MA/Test/blob/96d79fac9cb2b20e8ee3ac658c5cc771c8dee7ab/research/perseo_20261124/et/rd_x5/RESIDUI.md) · [X5D](https://github.com/AM1975MA/Test/blob/62ea7cbcddfc321c60262dbcf9f06d710e2628fe/research/perseo_20261124/et/rd_x5/ATTRIBUZIONE.md) · [X5E](https://github.com/AM1975MA/Test/blob/4cbd4d5f16da4ebda7362bbcb76e9aea1d513325/research/perseo_20261124/et/rd_x5/AMPIEZZA.md) · [X5F](https://github.com/AM1975MA/Test/blob/4990b98fd82fbeab70a6f8300bbd842b17ddb75c/research/perseo_20261124/et/rd_x5/VERIFICA.md)

Python 3.12.16, Bash, sha256sum e unzip. Nella radice di lavoro creare due cartelle sorelle, `x3` con i sorgenti [X3–X4](https://github.com/AM1975MA/Test/tree/d150bc3beb7b6c980474adacff2abf0662cda072/research/perseo_20261124/et/rd_x3) e `x5` con i sorgenti e controlli di questa prova. Il pacchetto privato include le due cartelle. Avviare da una nuova radice contenente solo queste due cartelle. I sei archivi di origine sono elencati in `x3/files.sha256`. La correzione di calendario di X3B è un ingresso congelato con impronta. Il programma si arresta se le impronte differiscono.

```bash
python3 -m pip install -r x5/requirements.txt
bash x5/run.sh /percorso/archivi
```

Le tabelle sono in `esiti5`. Le previsioni, i valori individuali e le ricostruzioni degli ordini restano in `privati5` nel pacchetto privato. Negli identificativi interni j segue l'ordine del catalogo F29.
