# ET126 · Uscita e rientro

**Risultato locale.** Il Freno di ET09 è primo per l’uscita, con un vantaggio fragile. SHOCK_DEPTH è primo per il rientro sul campione intero. LOCK1 prevale in EU e TR. Le due graduatorie misurano scelte isolate, ciascuna dalla medesima situazione di partenza. I valori non sono sommabili.

**Lettura.** Punti base medi per evento sul capitale della singola linea, incluse le decisioni di attesa. Più alto è meglio. La media dei ranghi assegna lo stesso peso ai tre panieri e il rango medio agli ex aequo. I campioni sono appaiati per regola entro ciascun paniere. Le date differiscono fra panieri. Graduatorie descrittive su eventi in parte contemporanei o sovrapposti, senza intervalli di superiorità. Prezzi e commissioni simulati. Campione di sviluppo dal gennaio 2022 all’ottobre 2026.

## Uscita a cinque sedute

| Regola | Rango medio | USA, 55 | EU, 10 | TR, 36 |
|---|---:|---:|---:|---:|
| F9 | 2,33 | +20,8 | −30,7 | +26,0 |
| F8 | 3,00 | +14,9 | −30,7 | +19,8 |
| Mantenere | 4,00 | 0,0 | 0,0 | 0,0 |
| R9 | 4,50 | −9,4 | −30,7 | +15,9 |
| Breve9 | 4,83 | −9,3 | −30,7 | +0,8 |
| R8 | 5,33 | −9,4 | −30,7 | +0,8 |
| Breve8 | 6,00 | −13,5 | −30,7 | +0,8 |
| MarketOff | 6,00 | −13,5 | −30,7 | +0,8 |
| UNICA | 9,00 | −24,6 | −50,3 | −167,1 |

F9 e F8 sono i freni di ET09 e ET08, distinti dai modelli di graduatoria con sigla simile. Usano il differenziale fra probabilità di prosecuzione del ribasso e di rimbalzo a cinque sedute. R8 e R9 confrontano le probabilità di rimbalzo con un modello essenziale, Breve8 e Breve9 usano una seduta. MarketOff regola la distanza con la volatilità e la riporta al 5,5% in allerta. La versione UNICA usa il 5,5% fisso.

Si parte da ogni vendita rapida della versione storica UNICA. Ogni regola decide nella stessa seduta se vendere alla propria barriera o rimanere investiti. In caso di vendita si usa il minore fra apertura e barriera, tolti 15 pb e un’unità monetaria. Si confrontano la cassa e il valore alla quinta apertura della quantità iniziale mantenuta, senza ulteriori operazioni. Il denominatore è il controvalore lordo al prezzo di stop originale. I 101 eventi con prezzo finale corrispondono a 51, 10 e 33 giornate nei singoli mercati. Il confronto non valuta l’effetto di vendite successive, ribassi evitati a più lungo termine o protezione del conto nelle crisi.

F9 vende 29, 9 e 20 volte. Omettendo i tre eventi migliori di ciascun paniere, la media contro mantenimento passa a −50,9, −361,9 e −73,0 pb. Dal 2024 F9 vale +6,4, −38,7 e −61,0 pb e mantenere è primo per rango medio. In EU il campione comprende solo dieci casi e sette regole sono alla pari.

## Rientro dopo vendita UNICA

| Regola | Rango medio | USA, 55 | EU, 10 | TR, 34 |
|---|---:|---:|---:|---:|
| SHOCK_DEPTH | 1,83 | +293,2 | +646,8 | +498,4 |
| LOCK1 | 2,67 | +206,6 | +692,2 | +571,9 |
| FAST | 2,83 | +281,8 | +646,8 | +489,9 |
| SHOCK | 3,33 | +283,5 | +577,8 | +407,7 |
| MA5_CAP | 6,00 | +206,1 | +442,0 | +354,8 |
| ADAPT | 6,33 | +276,1 | +393,5 | +324,1 |
| LOCK5 | 6,33 | +172,1 | +420,8 | +370,7 |
| CAUTIOUS | 6,67 | +222,8 | +405,1 | +316,8 |
| Cassa | 9,00 | 0,0 | 0,0 | 0,0 |

Per ogni vendita UNICA la cassa iniziale è identica al netto della vendita. Si riacquista lo stesso strumento all’apertura del primo giorno sbloccato secondo le regole del controllore storico. La prova termina alla prima fra l’apertura del rinnovo nativo successivo e la ventunesima seduta. Il rientro deve precedere tale termine. Se la regola non sblocca in tempo, il capitale rimane in cassa. Si reinveste la somma disponibile e si liquida al termine, pagando 15 pb e un’unità monetaria per ciascuna operazione. La differenza contro cassa ferma è divisa per la cassa iniziale. Il test esclude nuovi stop, limiti sistemici e riallocazioni del conto durante il periodo. Le 99 osservazioni utilizzabili coprono 51, 10 e 32 date. In 5, 0 e 5 casi il termine arriva prima o al primo possibile rientro di qualunque regola.

LOCK1 e LOCK5 attendono rispettivamente fino alla seconda e alla sesta seduta dopo la vendita. FAST consente il rientro dal secondo al quarto giorno, CAUTIOUS dal quarto al settimo, ADAPT dal secondo al settimo. Prima della scadenza serve una chiusura in aumento, più forte del riferimento a due giorni e con metà della discesa recuperata. MA5_CAP richiede una chiusura in aumento sopra la media a cinque sedute entro il settimo giorno. SHOCK_DEPTH passa dal calendario FAST a CAUTIOUS per vendite almeno l’8% sotto la chiusura precedente. SHOCK considera anche l’ampiezza dei ribassi di mercato.

SHOCK_DEPTH rientra in 47, 9 e 28 eventi. Senza i tre migliori, la media rimane +115,7, +221,0 e +360,2 pb. La media del peggior decimo arrotondato in eccesso è −1.412,3, −450,6 e −577,6 pb. LOCK1 ha code peggiori in tutti i panieri sul campione completo, ma sale al primo posto per rango medio dal 2024. Queste differenze non dimostrano una superiorità futura.

## Replica e controlli

Dalla cartella et eseguire `python3 et126/exit/compare.py`. Il programma legge in privato gli archivi Perseo_ET05_Ricerca.zip, Perseo_ET08_Ricerca.zip e Perseo_ET09_Ricerca.zip da inputs/ETF oppure inputs, controllandone gli SHA-256 nel sorgente. Per la riconciliazione D2 usa i registri orders di et118/out. Esporta esclusivamente aggregati in checks.csv, scores.csv e compact.csv. Il campo omit3_bp rimuove i tre eventi migliori della singola regola, senza ricalcolare un conto.

Le 104 vendite di riferimento coincidono per data, linea e prezzo tra ET05, ET08 ed ET09. Le quantità sono verificate fra ET05 ed ET09. La ricostruzione delle soglie è stata confrontata con tutti i 498 stop archiviati degli otto percorsi base ET09. Sul controllo D2 di ET118 coincidono le chiavi data e linea di 56 vendite USA su 56, 10 EU su 10 e 36 TR sulle 38 storiche e 37 D2. Pertanto la classifica usa solo la versione storica ET09 senza mescolare i percorsi. I prezzi mancanti o i periodi privi di scadenza completa escludono l’evento per tutte le regole del layer.
