# ET129 · Quanto rischio riducono i pesi e quanto la liquidità?

18 dicembre 2026 · [Protocollo](../../../../docs/perseo/esperimenti/2026-12-18_ET129_v1.md) · [Rapporto interattivo](Perseo_ET129.html) · [150 conti](Perseo_ET129_conti.csv) · [Precedente](../et128/README.md)

**Conservare il calcolo del rischio iniziale. Lasciare invariata UNICA.** In tutti i 348 piani la regola congiunta riporta l’esposizione teorica ai due stop al bersaglio. La riduzione del calo massimo negli USA e in TR viene in gran parte dalla liquidità. In Europa il calo resta quasi identico. Nessuna delle 24 varianti con stop adattivo supera tutti i criteri economici. Le previsioni ET99 conservano un possibile ruolo locale. Su TR la scadenza della previsione e quella della decisione divergono in 18 coppie su 55.

## Il compito dei pesi

Distanza U93 pari a tre deviazioni standard dei rendimenti log sulle 63 sedute precedenti, tra 5,5% e 12%. Per ogni peso originario w si calcola b = w × 5,5% / distanza al primo piano del mese. La variante pesi ridistribuisce la quota iniziale secondo le proporzioni di b. La variante cassa mantiene le proporzioni originarie investendo la somma di b. Insieme applica direttamente b. Eventuali riduzioni temporanee native restano attive. I coefficienti scadono al rinnovo F7, lo stop si aggiorna giornalmente. Nessuna leva aggiunta, liquidità a rendimento zero. Le quote effettive possono variare dopo esecuzioni e rientri.

| UNICA con U93 | USA | EU | TR |
|---|---:|---:|---:|
| Piani iniziali modificati su 58 | 45 | 21 | 38 |
| Rischio nominale medio iniziale, base → insieme | 6,94 → 5,45% | 5,34 → 5,17% | 6,52 → 5,45% |
| Sedute sopra il bersaglio, base → insieme | 69,64 → 34,41% | 31,44 → 15,11% | 55,44 → 34,25% |
| Rischio nominale massimo giornaliero, insieme | 7,95% | 7,79% | 8,79% |
| Volatilità annua, base → insieme | 27,20 → 20,84% | 18,94 → 18,54% | 27,35 → 23,21% |
| Media dei tre mesi peggiori, base → insieme | −11,25 → −8,59% | −7,87 → −7,45% | −14,22 → −10,31% |
| Sedute consecutive sotto il massimo, base → insieme | 115 → 163 | 199 → 199 | 435 → 438 |

Il rischio nominale è la somma dei pesi per le distanze. Il bersaglio è 5,5% della sola quota ETF originaria. Errore massimo iniziale inferiore a 10⁻¹⁵ in frazione di capitale. La misura quotidiana valorizza le posizioni all’apertura dopo gli ordini e prima dello stop, con tolleranza 10⁻⁸, escluso il saldo terminale. Si tratta di una misura convenzionale. Le soglie effettive si riferiscono alla chiusura precedente, i prezzi possono saltarle e il calcolo non garantisce un limite di perdita. [Piani, concentrazione e volatilità stimata con covarianza](out/local.csv). Per PO su TR mancano due stime di covarianza su 58 e due distanze individuali sono riportate al minimo.

## Che cosa cambia nel conto

| CAGR e calo massimo con U93 | USA | EU | TR |
|---|---:|---:|---:|
| UNICA base | 52,51% / −20,98% | 24,61% / −18,83% | 50,23% / −26,25% |
| Soli pesi | 48,79% / −19,01% | 24,51% / −18,83% | 49,12% / −25,92% |
| Sola cassa | 42,33% / −16,70% | 23,12% / −18,83% | 43,25% / −24,08% |
| Insieme | 40,03% / −15,43% | 23,04% / −18,83% | 42,22% / −23,75% |
| PO 50/50 base | 12,56% / −46,02% | 9,29% / −24,12% | 76,69% / −37,67% |
| PO insieme | 8,64% / −32,58% | 8,21% / −24,13% | 52,32% / −29,80% |

PO usa la rosa ET90 e il selettore ORIG. Il riferimento operativo resta UNICA a stop fisso 5,5%, con CAGR D2 di 50,30 / 24,36 / 43,69%. A liquidità pianificata identica, passare da sola cassa a insieme migliora il calo massimo di 1,27 punti USA, circa zero in EU e 0,32 in TR. Le differenze di CAGR sono −2,30 / −0,08 / −1,03 punti. A volatilità pareggiata a posteriori il divario di CAGR fra insieme e sola cassa è −0,28 / −0,12 / −0,16 punti. Contro la base U93 è +0,93 / −1,03 / +0,29 punti. [Controllo ex post](out/matched.csv) ottenuto riducendo il percorso più volatile. Non è negoziabile ex ante.

## Previsione e orizzonte effettivo

Su UNICA si sposta fino al 10% della quota congiunta in base al differenziale previsto ET99 diviso per la volatilità mensile dello scarto. Variante tilt a capitale investito invariato e variante cap con ulteriore riduzione se necessario. Il confronto locale usa tilt contro insieme. La tabella usa le stesse finestre da piano a piano per ciascun mercato. I contributi sono punti base medi di rendimento semplice del portafoglio. Le prime due righe di contributo isolano il trasferimento iniziale, senza costi, stop o operazioni intermedie.

| Diagnosi ET99 | USA | EU | TR |
|---|---:|---:|---:|
| Direzione corretta | 28/57 | 28/58 | 30/55 |
| Riduzione MSE rispetto a scarto previsto zero | +0,35% | −2,74% | +1,09% |
| Contributo a scadenza mensile | +0,278 | −0,380 | +0,108 |
| Contributo al rinnovo F7 | +0,278 | −0,380 | −0,014 |
| Differenza netta con stop fisso | +0,540 | −0,454 | −0,099 |
| Differenza netta con U93 | +0,483 | −0,460 | −0,013 |

Nei 18 casi TR con rinnovo anticipato il contributo medio passa da +0,477 a +0,106 pb, nei 37 restanti è −0,072 pb su entrambi gli orizzonti. Questo basta a invertire la media complessiva. In USA la differenza log media U93 è +0,430 pb sulle finestre comuni e −0,429 togliendo le tre migliori. I risultati sono fragili. Su tutti i 58 mesi contabili, da prima apertura a prima apertura, il differenziale log medio di tilt è −0,171 / −0,465 / −0,247 pb. Cambiano calendario, copertura e metrica. Manca l’esito ET99 di ottobre 2026 USA e TR e di novembre e dicembre 2023 TR. [Coppie](out/pairs.csv) · [Attribuzione esplorativa successiva sui conti esistenti](out/bridge.csv). Le commissioni riaggiunte in gross sono solo quelle direttamente addebitate nel periodo. La diagnosi non identifica un effetto causale isolato degli stop.

**Prossima verifica.** Valutare direttamente lo scarto fra i titolari fino al rinnovo F7, usando soltanto informazioni disponibili al piano. Confrontare con zero e con la previsione mensile sulle stesse coppie prima di intervenire sui pesi. Conservare separatamente il controllo giornaliero del rischio.

## Controlli e replica

Gennaio 2022 – ottobre 2026 e saldo all’apertura seguente. Stato ereditato D2, USA in USD, EU e TR in EUR. 48.134 eseguiti simulati dal 2022, compresi quelli ripetuti tra varianti. Rientro SHOCK_DEPTH. Commissione fissa 1 più 15 pb per lato, stress a 30 pb, ritardo di una seduta, combinazione con altri 10 pb sugli stop. [Criteri](out/screen.csv) applicati rispetto alla base della stessa selezione con U93. Calo migliorato di almeno un punto, tre mesi peggiori in media almeno invariati, sacrificio di CAGR al massimo 0,5 punti anche sotto stress e calo sotto stress peggiorato al massimo di un punto. 30 controlli ET128 su ordini e saldi. Scarto massimo delle ricostruzioni inferiore a 3 × 10⁻¹⁰ in valuta.

[48 confronti](out/bands.csv) sulle differenze log mensili, ricampionamento circolare congiunto, 12.000 repliche. Tutte le bande simultanee al 95% includono zero con blocchi di 6 o 3 mesi. A 12 mesi solo la cassa PO in TR è negativa con banda che esclude zero. Lo storico è già stato utilizzato per sviluppare le ipotesi. Disponibilità dei fondi, prezzi rettificati e rendimenti totali non sono certificati. Nessuna validazione prospettica o modifica di produzione.

[Registrazione](https://github.com/AM1975MA/Test/commit/0aebaf916203096c3836b3f920d993c1e6d317bc) · [Piani congelati](https://github.com/AM1975MA/Test/commit/a55cf4da603754c812072fcbf1470a63cb883304) · [Risultati](https://github.com/AM1975MA/Test/commit/b0b4ea801ce201525dec156dedef0801186f71d7). Dalla cartella research/perseo_20261124/et, con i pacchetti privati Q e M5 secondo [impronte](inputs.sha256), [controlli](check_inputs.sha256) e [ambiente](../et126/environment.txt), eseguire il comando seguente.

```bash
bash et129/replica.sh
```
