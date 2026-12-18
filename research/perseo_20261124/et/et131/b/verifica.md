# ET131B · Verifica indipendente dell’intercetta

18 dicembre 2026 · [Protocollo](https://github.com/AM1975MA/Test/commit/b71a7b512aaa2a7ed1ed0d28fce65ceaae382515) · [Parametri congelati](https://github.com/AM1975MA/Test/commit/d466a123097a350224d312ec0c77413fad16326e) · [Replica](../review_b.py)

**Verdetto.** La correzione del livello comune è calcolata come previsto. Il vantaggio rispetto alla frequenza storica F resta incerto. L’ordine delle coppie rimane identico. Il risultato del confronto ET131 non cambia.

## Verifiche

Ho ricostruito il campione dai dati ET119 e dalle previsioni ET131. La presenza di un vicino idoneo è valutata prima di osservare gli esiti. Ciascuna linea entra una sola volta nel mese, anche con più vicini, e viene valutata se il suo rendimento è osservabile ed estremo. Il segno e la disponibilità finale del vicino sono irrilevanti. Per il controllo sui rappresentanti anche il vicino deve essere un rappresentante.

Ho ricavato F attribuendo lo stesso peso totale a ogni mese con casi maturi e aggiungendo sei mesi neutri. Ho risolto l’equazione del livello mediante bisezione sul moltiplicatore positivo del rapporto fra probabilità di rialzo e di ribasso. La media corretta cresce strettamente con il moltiplicatore. La soluzione è quindi unica. Le date di scadenza usate per la stima sono tutte anteriori al trimestre di applicazione.

- I 174 record di piano corrispondono a 60 combinazioni di trimestre e mercato. Scarto assoluto massimo dell’intercetta inferiore a 4,54 × 10⁻¹³.
- Sui 3.359.450 confronti idonei prima dell’esito, incluse le date di sviluppo e quelle senza esito finale completo, nessuna inversione o modifica di parità. Variazione massima della probabilità di coppia inferiore a 3,89 × 10⁻¹⁶.
- Verificate le 1.000 righe mensili, le 30 sintesi e le 36 bande simultanee con le omissioni. Per il ricampionamento ho ricostruito le molteplicità dei mesi estratti. Replica dalla cartella di ricerca con `python3 et131/review_b.py`.

## Quanto aggiunge la correzione?

Il vantaggio Brier è calcolato come errore del controllo meno errore di C. Un valore positivo favorisce C. Il periodo di verifica interno parte da gennaio 2024. Un mese informativo ha un voto.

| Mercato | Mesi | Estremi con vicino | Su P | Su F | Su F senza i tre mesi più favorevoli | Banda su F, blocchi di 6 mesi |
|---|---:|---:|---:|---:|---:|---:|
| USA | 33 | 396 | +0,00905 | +0,00314 | −0,00145 | [−0,00770, +0,01398] |
| EU | 34 | 377 | −0,00227 | −0,00552 | −0,01160 | [−0,02597, +0,01493] |
| TR | 33 | 4.919 | +0,00072 | +0,00731 | +0,00430 | [−0,00323, +0,01786] |

In USA e TR C supera il neutro nel Brier con bande positive a tutte le lunghezze, ma il confronto con F include sempre zero. Negli USA F indica il segno positivo in ogni mese e ottiene il 64,13% di risposte corrette contro il 59,63% di C. La previsione C indica rialzo nel 90,40% medio dei casi. Nei 30 mesi USA con entrambi i segni, l’accuratezza bilanciata passa dal 55,82% di P al 48,34% di C. Una riduzione del Brier può dunque coesistere con un peggioramento nel riconoscere entrambi i segni. In TR, omettendo i tre mesi più favorevoli rispetto a P, anche il piccolo vantaggio su P diventa negativo.

Questa diagnosi successiva a ET131 riguarda il segno individuale condizionato all’estremo. Lo storico è già stato esaminato. Nessuna estensione del verdetto alla selezione o al conto.
