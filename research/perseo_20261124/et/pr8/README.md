# PR8 · Quanto vale il segnale completo e dove si perde la selezione?

2 gennaio 2027 · chat ETF dopo PR7 · [Piano e richiesta](PIANO.md) · [Risultato prioritario](../../../../docs/perseo/RISULTATO_PR7.md) · [Origine dei dati e dei controlli](../pr7/REPLICA.md)

**Risultato da conservare.** Il G6B storico chiude a 87.692 € sul TR completo. Nelle 30 metà lo stesso modello con piano calcolato sul completo e sostituti interni arriva in media a 73.917 €, contro 36.600 € con le scelte autonome. Si recupera il 73,04% del divario. Il salto sui 47 mesi da −18,10% a +30,12% conta più della successiva modifica RQK. [PR7, segnale e acquisti](../pr7/out/rispetto_autonomi.csv).

## 1. RQK migliora il saldo ma non risolve i 22 nelle metà

Riferimento TR invariato. 10.000 € il 2 gennaio 2020 fino all’apertura del 2 novembre 2026, due sedute dal piano, prima delle imposte. Quote intere. 1 € più lo 0,15% per eseguito e uno 0,10% aggiuntivo sulle uscite protette. Nessun tetto ai volumi. I gruppi fissi di 22, 47 e 13 mesi di PR5 servono per la diagnosi. Prima si compone il risultato di ogni conto, poi si calcola la media aritmetica per le metà. Gli scarti derivano dai valori interi di calcolo.

| TR completo | 22 difficili | 47 ordinari | 13 eccezionali | Saldo finale |
|---|---:|---:|---:|---:|
| G6B | +1,37% | +27,55% | +578,26% | 87.692 € |
| RQK | +6,92% | +27,03% | +578,57% | 92.162 € |
| RQK meno G6B | +5,55 punti | −0,51 punti | +0,32 punti | +4.470 € |

| Media delle 30 metà TR | 22 difficili | 47 ordinari | 13 eccezionali | Saldo finale |
|---|---:|---:|---:|---:|
| G6B autonomo, solo riferimento PR7 | −10,35% | −18,10% | +408,72% | 36.600 € |
| G6B con piano completo e sostituti | −4,99% | +30,12% | +497,41% | 73.917 € |
| RQK con piano completo e sostituti | −1,66% | +30,20% | +497,73% | 76.598 € |
| RQK meno G6B a parità di sostituzione | +3,33 punti | +0,09 punti | +0,32 punti | +2.682 € |
| Metà che migliorano | 30/30 | 16/30 | 25/30 | 30/30 |

Su 15 divisioni complementari di 1.216 famiglie W17, ciascuna metà ammette 919–929 titoli attivi. L’indice passivo è comune. In assenza del titolo cerchiamo un fondo ammesso sui 63 rendimenti precedenti, correlazione almeno 0,90 e scarto quadratico medio entro la metà della deviazione standard dell’originale. Si conserva il sostituto finché valido per quella posizione. Se manca un candidato si lascia la relativa quota in cassa. RQ collega la decisione di rinvio alla precedente posizione effettivamente in portafoglio, evitando duplicati. K filtra piccoli incrementi. Costi unitari comuni, costi complessivi variabili. [Procedura](trasferisci.py) · [Esiti ai tre ritardi](out/trasferimento.csv) · [Effetti appaiati](out/effetti.csv)

- I 22 chiudono in positivo in 12 metà contro 10. Il massimo calo medio passa da −23,40% a −23,25%. Le 30 metà condividono segnale, finestre e parte degli strumenti.
- Senza il rinvio del 4 aprile 2022 restano 683 € di vantaggio e i 22 scendono a −4,21%. Si perde il 74,5% dell’incremento. Con lo spostamento dei rinvii al cambio successivo resta un vantaggio di 1.753 €. Solo K vale +539 € e supera G6B in 29 metà. Il solo rinvio vale +2.299 € in media. I contributi non sono additivi.
- Una seduta, media delle 30 con sostituti da 93.027 a 97.356 €, 22 da −9,01% a −4,68%. Zero condizionato, da 91.933 a 98.224 €, 22 da −12,15% a −6,10%. 30 saldi migliori su 30 in ciascun caso. Lo zero richiede che gli input e il piano precedano l’apertura. Mancano evidenze orarie complete.
- Le bande simultanee al 95% coprono i 30 confronti della fase A, cinque varianti, tre ritardi, due perimetri. Si ricampionano insieme 4.999 serie di 82 mesi in blocchi circolari di 6 con seme 20270102. Si usa il massimo scarto standardizzato sul rapporto dei patrimoni medi. Per RQK a due sedute nelle metà si osserva +3,63% con banda da −4,76% a +12,02%. Il segno resta incerto. Le colonne p025 e p975 sono intervalli singoli. Il ricampionamento condiziona sulle strategie già scelte.

## 2. Quando si ritrova il tema nelle scelte autonome?

Per ciascun titolo le 15 metà che lo escludono vengono esaminate a parte. Tre metà sono prive di tutte e tre le famiglie. Ognuna delle tre famiglie contiene un singolo ETF nel campione TR. Il nome dell’indice identifica il tema, con possibili omissioni di esposizioni indirette. Il controllo conta anche il sostituto correlato scelto da PR7, che potrebbe seguire un indice più ampio. [Codice e classificazione](temi.py) · [Riscontri](out/temi.csv)

| Episodio | Alternativa tematica con prezzo alla vigilia | Nel mese | Almeno una seduta in comune | In portafoglio a due sedute |
|---|---:|---:|---:|---:|
| Blockchain, dicembre 2023 | 14/15 | 12/15 | 2/15 | 2/15 |
| Semiconduttori, gennaio 2024 | 7/15 | 7/15 | 0/15 | 0/15 |
| Tecnologia cinese, settembre 2024 | 11/15 | 0/15 | 0/15 | 0/15 |

La presenza di un prezzo non garantisce l’ammissibilità. Nessuno dei tre sostituti specifici compare autonomamente nelle finestre del rispettivo originale. L’autonomia delle scelte W17 conserva segnali comuni a monte. I tre episodi sono stati scelti retrospettivamente.

## 3. Ristima locale separata da G6B storico

I piani archiviati incorporano selezioni precedenti U19, U75, U90, U109 e F7. Escludere titoli dai piani finali lascerebbe informazioni già confluite nei segnali. Per questa prova usiamo il codice locale TR20 estratto da Perseo_G6B_TR_replica.zip. Prima di calcolare gli indicatori costruiamo due pannelli distinti, uno con tutti i fondi e uno con le tre intere famiglie escluse. Restano indice comune, calendario, classificazioni W17 e serie macro esterne. Niente inversione S11, stop fisso al 5,5% su entrambi. Le decisioni intermedie della catena usano una seduta fissa, i conti finali 2, 1, 0. [Pannelli](taglia.py) · [Selezione e ristima](isolato.py) · [Conti locali, inclusi i controlli Z](out/locali.csv) · [Finestre](out/finestre.csv)

| Selezione con regola di allocazione G6B, due sedute | Tutti i 1.848 | Senza le tre famiglie | 22 sui 1.845 | 47 sui 1.845 | 13 sui 1.845 |
|---|---:|---:|---:|---:|---:|
| Graduatoria locale | 16.310 € | 12.976 € | −23,30% | −4,20% | +76,59% |
| Singoli | 5.637 € | 7.262 € | −33,80% | −33,27% | +64,39% |
| Gruppi | 11.547 € | 8.755 € | −31,24% | −20,06% | +59,27% |

La graduatoria locale usa una riserva W19, cinque variabili e almeno 24 mesi maturi. Ci sono 61 stime per pannello con scadenza degli esiti di addestramento prima di luglio 2026. Per i controlli a 63 sedute si sceglie una linea per famiglia in base al controvalore mediano precedente. Si confrontano i singoli con gruppi a legame completo sui rendimenti delle ultime 126 sedute, distanza 1 meno correlazione fino a 0,20 e almeno due famiglie. Per ciascun gruppo si usa la forza mediana e si sceglie il rappresentante più vicino al centro.

Tutti e tre i metodi riprendono il tema blockchain in 18 sedute su 18, i semiconduttori in 0 su 20 e la tecnologia cinese in 0 su 19 su entrambi i pannelli. Sul pannello ridotto la blockchain è effettivamente detenuta rispettivamente in 12, 12 e 10 delle 18 sedute corrispondenti. Il controllo locale non riproduce le scelte del completo. Non si può attribuire la differenza dal G6B storico all’esclusione di tre famiglie. La selezione per gruppi migliora quella per singoli ma resta sotto la graduatoria locale e non supera la verifica delle tre finestre.

**Decisione.** Mantenere G6B come riferimento. Dare priorità alla provenienza delle graduatorie. Prima di una nuova esclusione ricostruire quelle storiche fino alla coincidenza delle scelte sul completo. Solo dopo verificare la selezione senza intere famiglie, su date nuove e annotando l’ora dei dati e il primo prezzo successivo. Nessuna modifica operativa.

## 4. Replica e verifiche

Ripartire da una [replica PR7](../pr7/REPLICA.md) nella stessa radice. Estrarre il pacchetto privato Perseo_PR8_replica.zip. Il solo argomento è la cartella contenente l’archivio privato originale Perseo_G6B_TR_replica.zip. Impostare la variabile ETF_ARCHIVI con il relativo percorso. Eseguire in una copia di lavoro. Per generare il PDF bastano i prospetti aggregati, ReportLab e i due caratteri Lato come in PR7.

```bash
bash pr8/replica.sh "$ETF_ARCHIVI"
python3 pr8/pdf.py Perseo_PR8_TR.pdf
```

[Controllo contabile](riscontri.py) · [Controllo delle metriche](verifiche.py) · [TradingCalc](out/tc.csv) · [Impronte dei risultati](output.sha256) · [Dati e codice di partenza](input.sha256) · [Impronte dei registri privati](privato.sha256)

- 558 conti sullo storico, 240.079 eseguiti simulati e 108 riscontri con un secondo motore. Coincidenza dei 90 controlli G6B sulle metà di PR7 e dei sei controlli completi di PR6. Altri 36 conti locali con 28.171 eseguiti e 18 riscontri indipendenti di calcolo su saldi e ordini. La perturbazione di prezzi rettificati e volumi successivi alle prime 1.180 sedute lascia invariati i piani e i saldi precedenti su tutte e tre le varianti ridotte. Controllo parziale di causalità.
- TradingCalc 2.17.0 su 14 serie di 1.741 rendimenti giornalieri a due sedute. Rendimento annualizzato, volatilità, massimo calo e Sharpe semplice annualizzato su 252 sedute verificati con differenza inferiore a 3 × 10⁻¹⁵. Per le metà il servizio calcola le metriche della curva media. I prospetti della fase A riportano anche la media delle metriche individuali. Nella replica si verificano le risposte già archiviate, senza nuove chiamate.
- Una seconda esecuzione in una cartella distinta da PR7, senza risultati PR8 preesistenti, riproduce tutte le sei tabelle e i nove file privati verificati per impronta. La prima verifica della lista input cercava anche il generatore PDF PR7 estraneo ai calcoli. La lista è stata corretta prima della replica. Le serie e gli ordini restano privati. Il pacchetto di replica include le risposte del servizio e le scelte simulate, le matrici dei prezzi si ricostruiscono dalle fonti già archiviate.
