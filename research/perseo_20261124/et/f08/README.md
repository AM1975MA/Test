# F08 · Come cambia Perseo se impara dando più peso ai mercati simili

29 dicembre 2026 · Richiesta nella chat ETF «Ok ma intendevo anche nella parte di apprendimento». [Piano iniziale](PIANO.md) e [piano supplementare](PIANO_B.md). Dati già esplorati da gennaio 2020 a ottobre 2026, patrimonio valorizzato all'apertura del 2 novembre 2026. Nessun ordine reale.

**Decisione.** Tenere separati EJ e la variante L di F07. Scartare per ora sia la sostituzione del modello a memoria lunga sia il filtro appreso su L. La prima perde i grandi rialzi anche quando può cambiare soltanto una posizione. Il secondo coincide con L negli anni iniziali e aggiunge appena 0,16 punti annui nel caso centrale TR, con una perdita massima peggiore di 1,09 punti.

## 1 · Che cosa ha imparato il modello

La regola R ristima ogni mese i nove coefficienti Ridge, con la stessa importanza per ogni mese passato. D riduce il peso dei mesi lontani con emivita di dodici mesi. G privilegia quelli simili per direzione del mercato, volatilità e partecipazione al rialzo. C combina le due modifiche. A sceglie ogni mese una delle quattro regole dai risultati delle ultime dodici previsioni valutabili, con almeno sei esempi. La valutazione interna dà metà del peso alla correlazione fra graduatorie e metà alla posizione effettivamente ottenuta dai due ETF selezionati.

Tutte le alternative usano gli stessi nove indicatori derivati dai prezzi delle 127 sedute fino alla vigilia e lo stesso obiettivo relativo a 21 sedute, con attesa aggiuntiva di cinque sedute. Prima delle dodici date mature si conserva la selezione storica H con esecuzione EJ. Su TR la prima stima è del 2 febbraio 2021 e la prima selezione adattiva del 2 settembre 2021. Il periodo iniziale resta nel conto. La prova non può attribuire all'apprendimento alcun miglioramento nel 2020.

Il primo esperimento affida al modello due ETF al 50% ciascuno, entro i vincoli del simulatore. Il secondo conserva i pesi di Perseo e consente di sostituire solo l'ETF con peso minore se il candidato è diverso dai due già selezionati e ha un punteggio superiore a quello uscente. HR usa R e HA usa A. H continua a usare le scelte storiche di Perseo.

## 2 · Cosa succede a 10.000 € su TR

Rendimenti annui composti in percentuale sul conto continuo, salvo la colonna del singolo 2023. Calo massimo sull'intero percorso giornaliero. Ipotesi centrale con una seduta di ritardo. Gli importi sono arrotondati dopo il calcolo.

| Regola | 2020–22 | 2023 | Gen 2024–ott 2026 | Intero | Calo massimo | Saldo finale |
|---|---:|---:|---:|---:|---:|---:|
| H · Perseo EJ | 2,33 | 58,49 | 63,66 | 32,55 | −25,13 | 68.600 € |
| R · memoria lunga | 6,64 | 14,96 | 20,41 | 13,39 | −39,16 | 23.602 € |
| D · mesi recenti | −5,16 | 3,32 | 9,03 | 1,75 | −41,22 | 11.258 € |
| G · mesi simili | 1,16 | −9,43 | 8,68 | 2,54 | −35,30 | 11.871 € |
| C · entrambe | −4,83 | 27,18 | −1,39 | 0,76 | −37,74 | 10.535 € |
| A · selezione adattiva | 0,19 | 10,32 | −0,41 | 1,36 | −32,99 | 10.965 € |
| HR · intervento limitato con R | 2,55 | 48,60 | 66,44 | 32,35 | −25,22 | 67.897 € |
| HA · intervento limitato con A | 0,81 | 47,70 | 62,84 | 30,06 | −26,27 | 60.257 € |
| L · quota di mercato di F07 | 8,75 | 63,84 | 53,25 | 33,12 | −23,08 | 70.649 € |
| V · L con filtro sul rendimento | 8,75 | 63,84 | 53,69 | 33,28 | −24,16 | 71.225 € |
| K · L con filtro sul segno | 8,75 | 63,84 | 53,25 | 33,12 | −23,08 | 70.649 € |

Per EJ la stagnazione si concentra nel 2020–22. Alla fine del 2022 il saldo è di 10.716 €, a fine 2023 è già di 16.984 €. L arriva rispettivamente a 12.862 € e 21.072 €. L'intero vantaggio iniziale di V deriva dalla regola che aveva già F07. Ripartendo con 10.000 € a gennaio 2024, con stime mature ed esecuzioni ricominciate da zero, EJ rende il 62,98% annuo contro il 54,15% di L e il 53,08% di V. Il nuovo filtro non recupera il rendimento recente di EJ.

[Conti TR](risultati/cataloghi_TR.csv) · [Serie mensili](risultati/saldi_TR.csv) · [Anni](risultati/anni.csv) · [Periodi sotto il massimo](risultati/pause.csv) · [Dipendenza dai mesi](risultati/dipendenza.csv).

## 3 · Perché si perdono i grandi rialzi

Nei 62 confronti completi TR la coppia di R rende in media il 3,01% lordo a 21 sedute, quella di A l'1,08%. A vince 13 volte, perde 18 e pareggia 31. Limitandosi alle 55 date confrontabili con almeno sei precedenti validi, le medie sono 3,16% e 0,98%. Anche nel tratto iniziale i 21 confronti disponibili danno 0,82% e 0,27%. Tra i 30 sottopanieri TR, uno solo migliora la media lorda e due migliorano il rendimento annuo del conto. HA perde contro HR in tutti e 30.

| Stima | Regola scelta da A | Posizione in A dei primi due di R | Lordo R | Lordo A | Conto R | Conto A |
|---|---|---|---:|---:|---:|---:|
| 4 novembre 2024 | G | 3ª e 6ª | +45,56% | +2,09% | +28,18% | −0,48% |
| 2 aprile 2026 | C | 11ª e 38ª | +50,38% | +6,43% | +40,23% | −1,21% |

I due episodi spiegano il **72,96% dello scarto medio aritmetico lordo** fra le coppie. Escludendoli restano −0,54 punti per confronto. Questa percentuale riguarda solo la differenza lorda media. I conti seguono ordini, uscite e costi effettivamente simulati nelle 21 sedute dall'apertura successiva, rispettivamente dal 5 novembre al 4 dicembre e dal 7 aprile al 7 maggio. L'attribuzione diretta sul patrimonio risentirebbe anche delle posizioni precedenti. Le barre nominali TR confermano entrambi i movimenti lordi.

- A novembre il termine più importante nella variazione del distacco fra le coppie è la distanza dal massimo a 63 sedute. Il suo coefficiente passa da −0,0173 a +0,0172. I due ETF legati alla blockchain escono dai primi due.
- Ad aprile il peso assegnato ai mesi recenti e simili riduce 73 osservazioni storiche all'equivalente di 21,23 osservazioni di uguale peso, calcolato come inverso della somma dei quadrati dei pesi normalizzati. Il coefficiente del rendimento a cinque sedute passa da −0,0524 a +0,0452. Gli ETF legati a idrogeno e tecnologie pulite scendono nella graduatoria.
- G migliora la correlazione media di rango da 0,063 a 0,071 ma abbassa il rendimento medio della coppia dal 3,01% all'1,37%. La posizione relativa non misura l'entità dei guadagni che si perdono. Le variazioni dei coefficienti spiegano la scelta del modello. Non dimostrano che si potesse prevedere la dimensione dei due rialzi.

[Graduatorie](risultati/ranking.csv) · [Sottopanieri](risultati/ranking_meta.csv) · [Episodi](risultati/episodi_TR.csv) · [Contributi al punteggio](risultati/contributi.csv) · [Scelte](risultati/selezioni_TR.csv).

## 4 · Imparare il valore di un intervento

F08B è stata definita dopo la prima lettura del test di graduatoria. In F07, L destina metà al mercato quando questo sale a 63 sedute e i candidati gli restano dietro o lo eguagliano. In F08B il filtro può soltanto annullare questo intervento. Impara su mesi già conclusi, con altre cinque sedute di attesa, pesando i mesi simili secondo le tre condizioni di mercato e l'attivazione di L. Prima di dodici esempi segue L. V stima il differenziale di crescita logaritmica fra due conti storici continui, uno con metà fissa sul mercato e uno con EJ. K ne usa solo il segno. Il differenziale è una stima indiretta della convenienza dell'intervento. I risultati storici dei due conti non vengono accreditati al conto della prova.

V modifica tre dei 29 interventi di L su TR. Il risultato del mese migliora a novembre 2025 e agosto 2026 e peggiora a ottobre 2026. La differenza finale è +576 € dopo arrotondamento. Il rapporto fra rendimento annuo e calo massimo peggiora. Nei 30 sottopanieri TR si contano 2 vittorie, 13 pareggi e 15 sconfitte, con mediana di −0,12 punti annui. Con due sedute di ritardo V scende a 29,55% contro 29,58% di L. In stress a due sedute V segna 19,63%, L 18,70% ed EJ 18,65%.

| CAGR centrale | EJ | R | A | L | V |
|---|---:|---:|---:|---:|---:|
| TR | 32,55% | 13,39% | 1,36% | 33,12% | 33,28% |
| USA | 45,25% | 11,84% | 2,25% | 38,80% | 44,14% |
| EU | 14,61% | 12,75% | 10,97% | 14,56% | 14,98% |

[Interventi TR](risultati/interventi_TR.csv) · [Rinunce](risultati/rinunce.csv) · [Confronti](risultati/confronti_c1.csv) · [USA](risultati/cataloghi_USA.csv) · [EU](risultati/cataloghi_EU.csv).

## 5 · Verifiche e limiti

- Tre cataloghi, 1.848 colonne TR, 76 USA e 159 EU, con 30 metà sovrapposte per area. È richiesto lo storico disponibile alla data. Il conteggio delle colonne non certifica l'effettiva disponibilità passata presso il broker. TR usa barre nominali e distribuzioni, USA ed EU serie corrette. Ogni conto parte con 10.000 in valuta locale. Quote intere, limite del 95%, cassa prenotata, stop e costi, imposte escluse. Le simulazioni non dispongono del book storico. Il volume realizzato limita gli eseguiti simulati.
- c1 e c2 applicano rispettivamente una e due sedute di ritardo, limite di volume 10%, costo fisso unitario, 15 punti base e altri 10 per gli stop. s1 e s2 usano 1%, 30 e 50 punti base. Il limite dell'1% riguarda solo lo stress.
- Controllo della graduatoria con calcolo separato. 6.386 revisioni, 5.697 con almeno sei esempi e 689 ancora vincolate a R. Per modello 1.753.312 punteggi. Nessun cambio dei primi due rispetto alla replica di R. [Verifica della stima](verifica_ranking/VERIFICA.md).
- Ricostruiti separatamente 4.224 conti F08 e 768 conti aggiuntivi F08B, 8.497.580 saldi e 5.410.731 movimenti. Nessuno scarto di saldo oltre 0,0000001. Il controllo ha individuato sei casi in cui l'arrotondamento di K trasformava un pareggio in un valore positivo nei sottopanieri. Corretto il calcolo sommando prima della divisione e ripetuti i controlli in tutte le aree. V e i cataloghi completi restano invariati. [Conti](verifica_conto/totali.csv) · [Filtro](verifica_valore/totali_b.csv) · [Tagli temporali](risultati/tagli.csv).
- Intervalli simultanei al 95% sulle differenze di crescita logaritmica annualizzata mediante 10.000 ricampionamenti di blocchi circolari comuni di mesi. Blocchi di 6 mesi, sensibilità a 3 e 12. Confronti entro scenario, 84 nel piano e 108 con l'estensione. Per V meno L sul catalogo TR la banda centrale a sei mesi va da −2,43 a +2,67 punti logaritmici annui. I sottopanieri condividono titoli e date. La correzione non copre tutte le ricerche precedenti. [Bande](risultati/bande_completo_c1.csv).
- **Condizione di riesame.** Su nuove date, verificare un modello che conservi i coefficienti appresi sulla storia lunga e consenta solo correzioni parziali quando le previsioni precedenti hanno dimostrato un beneficio al netto dei costi sui primi due ETF. Misurare separatamente rialzi persi, protezione, calo e tenuta sui sottopanieri. Nessuna ulteriore taratura su questi dati.

[Replica e archivi](REPLICA.md) · [Impronte private](privati.sha256). Per i limiti metodologici delle ripetute selezioni sullo stesso storico si veda [Bailey et al., The Probability of Backtest Overfitting](https://escholarship.org/uc/item/4w1110bb). I valori di questo rapporto provengono dai file del progetto.
