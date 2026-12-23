# L04P2 · Quali sequenze anticipano un’inversione del segno?

**23 dicembre 2026 · Mantenere il settore S su A2.** Nessuna delle otto configurazioni ha anticipato le inversioni con sufficiente robustezza sul decile A2 di TR, USA o EU. Il modello con tutte le sequenze e le matrici aumenta i falsi cambi nei tre mercati. Sul catalogo TR il dissenso tra gruppi è un indizio da verificare. Non autorizza un cambio automatico di segno. Nessuna modifica a UNICA, ORIG, F7, pesi o difese.

[Mandato e criteri](https://github.com/AM1975MA/Test/blob/f5d5da59e32bcd6b7f26a3386ff42568896e82a9/research/perseo_20261124/et/l04p2/PIANO.md) · [Otto eventi](https://github.com/AM1975MA/Test/blob/f5d5da59e32bcd6b7f26a3386ff42568896e82a9/research/perseo_20261124/et/l04p2/METODI.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/5830a8662842161d3042c79d002b1fd722d26da2) · [Verifica aggiuntiva](https://github.com/AM1975MA/Test/commit/8633659914bdc7cbd0293ade977c087811058b68) · [Segnali isolati](https://github.com/AM1975MA/Test/commit/bca0f5bf613343bb99984e331292f05f721276f0) · [Replica](RIPRODUZIONE.md) · [Controllo indipendente](audit.txt)

## 1. Risultato del confronto principale

X in questa prova identifica solo la logistica di L04P2. Non è il portafoglio X di altre prove. Per S usiamo il settore congelato in L04S3. Il decile A2 è la selezione a maggiore ampiezza prevista da L03, congelata prima degli esiti. BA è l’accuratezza bilanciata su movimenti di almeno il 3% in venti sedute, con pesi uniformi fra date, famiglie e linee. Le transizioni riguardano lo stesso codice in due mesi adiacenti, entrambe le volte in selezione e con esito estremo.

| A2 | BA S → X | Falsi cambi S → X | Dannosi S → X | Recuperi S → X | Inversioni esatte S → X |
|---|---:|---:|---:|---:|---:|
| TR | 59,89 → 57,54% | 325 → 394 su 852 | 148 → 195 | 177 → 199 | 146 → 119 su 584 |
| USA | 47,01 → 48,19% | 21 → 35 su 72 | 10 → 19 | 11 → 16 | 6 → 11 su 54 |
| EU | 56,25 → 50,60% | 29 → 34 su 74 | 18 → 21 | 11 → 13 | 16 → 15 su 60 |

Il falso cambio F segue la definizione storica, cambio di previsione mentre il verso resta stabile. Comprende danni H, da giusto a sbagliato, e recuperi, da sbagliato a giusto. Per E entrambi i versi dell’inversione devono essere corretti. Su TR i 69 falsi cambi aggiuntivi derivano da 47 danni e 22 recuperi in più. Il numero di cambi segnalati sulle inversioni passa da 224 a 225. Le inversioni con entrambi i segni sbagliati salgono da 78 a 106. Il richiamo dei rialzi scende da 72,09% a 67,00%, quello dei ribassi passa da 47,69% a 48,09%.

Su A2 nessuno dei 90 panieri di ciascuna area soddisfa insieme F e H in calo, perdita di BA inferiore a 2 punti e perdita di E inferiore a 5. Mediana della differenza BA rispettivamente −2,52, +1,71 e −4,70 punti. I panieri condividono segnali e strumenti. Su TR, per blocchi da sei mesi, le bande simultanee al 95% di X meno S sono BA −7,61 a +2,49, F −2,30 a +23,38, H −1,64 a +12,35, E −11,18 a +5,44 punti. I risultati non giustificano né la promozione né una tesi generale di inferiorità per ogni futuro periodo. [Bande](bands.csv) · [Panieri](baskets.csv) · [Risultati completi](summary.csv).

## 2. Quale sequenza anticipa la rotazione?

Per ogni ticker costruiamo otto blocchi di cinque sedute già chiuse. Un movimento è concorde quando segue il segno dell’ultimo estremo concluso. Il segnale collettivo combina gruppo PCA, vicini contemporanei e due gruppi che storicamente precedevano il ticker. I primi quattro casi confrontano le due metà delle 40 sedute. Gli ultimi quattro sono controlli sovrapposti. La frequenza grezza è condizionata a un nuovo estremo. Δ data è la media, a parità di mese, del tasso di inversione con la configurazione meno quello senza. Le numerosità sono quelle delle coppie A2 attive di TR. [Tutte le aree e i limiti](events.csv).

| ID | Configurazione | Inversioni / casi | Frequenza | Δ data in punti |
|---|---|---:|---:|---:|
| 1 | Concorde in entrambe le metà | 184/480 | 38,33% | +2,33 |
| 2 | Da concorde a contraria | 71/153 | 46,41% | −11,43 |
| 3 | Da contraria a concorde | 203/480 | 42,29% | +5,85 |
| 4 | Contraria in entrambe le metà | 81/175 | 46,29% | −13,28 |
| 5 | Anticipatori contrari, poi conferma dei vicini | 22/99 | 22,22% | −12,38 |
| 6 | Anticipatori contrari senza conferma dei vicini | 89/245 | 36,33% | +3,13 |
| 7 | Calo della correlazione e seconda metà contraria | 16/37 | 43,24% | −10,05 |
| 8 | Anticipatori contrari e vicini concordi negli ultimi dieci giorni | 173/393 | 44,02% | +9,71 |

La configurazione 2 ha la frequenza grezza più alta su TR A2. Nelle date in cui è possibile confrontarla con gli altri strumenti, il differenziale cambia segno rispetto al confronto aggregato. Nessuna configurazione di A2 supera i requisiti su numerosità e bande in nessuna delle tre aree.

**L’unica indicazione locale è la 8 nel catalogo TR.** Sono 467 inversioni su 1.230 casi, 37,97% contro 34,39% fuori evento. Il divario grezzo è +3,57 punti. Con 28 date appaiate, stesso peso per ciascuna, sale a +19,40 punti, banda a sei mesi da +5,69 a +33,76. I due confronti pesano diversamente i mesi e le righe. Nel catalogo USA la differenza per data è −3,01 punti, in EU +12,09, entrambe incerte. Su TR A2 la banda va da −13,91 a +25,76 punti. Sul catalogo TR l’evento 8 porta con X a 458 falsi cambi contro 430, 338 danni contro 294 e 184 inversioni esatte contro 125. Più inversioni riconosciute in questo sottoinsieme non bastano a stabilizzare il segnale.

**Controlli aggiunti dopo i risultati.** Appaiando anche il segno precedente sul catalogo TR, il divario dell’evento 8 scende a +11,82 punti. Richiedendo almeno cinque osservazioni per parte in ciascuno strato scende a +6,74, con banda da −5,31 a +18,09. Sui soli scambi regolari la banda include zero. Includendo anche esiti correnti piccoli, il vantaggio nel prevedere una vera inversione estrema prima di sapere se si verificherà un estremo è +0,69 punti, con banda da −7,73 a +7,61. Questo è il limite decisivo per l’impiego in anticipo. [Date e verso iniziale](strata.csv).

## 3. Cosa aggiungono le matrici?

Le matrici sono ricalcolate su ciascuna delle 165 rose storiche, comprese quelle di avvio. Il modo PCA esclude il contributo recente diretto del titolo. Le matrici di correlazione C0, C1 e C5 confrontano tutte le linee del mercato. Per i ritardi si sottrae la media giornaliera degli z attivi. Per distinguere l’orientamento temporale si confronta il legame j→i con i→j. Sono associazioni storiche. Il ritardo non dimostra causalità economica. La variazione di C0 sui due blocchi da venti sedute è un ulteriore predittore. [Riepiloghi](net.csv).

| Stima del rischio di inversione TR A2 | Brier ↓ | BA % | Falsi | Danni | Esatte |
|---|---:|---:|---:|---:|---:|
| Settore S | — | 59,89 | 325 | 148 | 146 |
| Frequenza storica B | 0,2446 | 59,89 | 325 | 148 | 146 |
| Sequenza del gruppo PCA G8 | 0,2401 | 59,97 | 329 | 156 | 133 |
| Vicini contemporanei C8 | 0,2548 | 58,47 | 374 | 168 | 139 |
| Anticipo a una seduta L1 | 0,2561 | 58,78 | 346 | 148 | 137 |
| Anticipo a cinque sedute L5 | 0,2532 | 58,17 | 389 | 178 | 146 |
| Tre reti NET | 0,2668 | 57,81 | 380 | 175 | 135 |
| Individuale e PCA senza reti IG | 0,2487 | 59,81 | 350 | 164 | 128 |
| Modello congiunto X | 0,2689 | 57,54 | 394 | 195 | 119 |
| Matrix Profile MP | 0,2559 | 59,69 | 338 | 152 | 148 |
| Dynamic Time Warping DTW | 0,2530 | 58,83 | 366 | 179 | 156 |
| Frammenti SH | 0,2473 | 59,89 | 325 | 148 | 146 |

Il Brier misura l’errore quadratico medio del rischio di inversione sulle sole coppie attive. Le altre colonne valutano le decisioni sull’intero perimetro A2, mantenendo S quando lo specialista non interviene. L’aggiunta delle reti a IG cambia il Brier di +0,02017 TR, −0,00359 USA e +0,03224 EU. Le bande comprendono zero in tutte le aree. Su TR l’ordine temporale completo perde 0,02427 rispetto agli stessi valori ordinati per grandezza e 0,02877 rispetto alla sola PCA G8. Anche queste differenze sono incerte. [Rischi](brier.csv) · [Confronti](delta.csv).

Su TR A2 X assegna un rischio medio del 68,6% a 268 casi oltre la soglia d’inversione, ma il verso cambia solo 105 volte (39,18%). Nei 335 casi sotto soglia di prosecuzione avvengono 141 inversioni (42,09%). Nelle 1.288 coppie attive si indovina il secondo segno 724 volte contro 803 di S. I dati non sostengono l’uso delle soglie come filtro. [Fasce](decisions.csv).

## 4. Le sequenze isolate riducono i falsi cambi?

Controllo esplorativo su 16 regole, due per evento. A impone inversione del segno realizzato precedente quando l’evento appare, V mantiene quel verso. Negli altri casi si usa S. Le decisioni sono state congelate prima del punteggio aggiuntivo, dopo l’analisi principale. [Regole isolate](solo.csv).

- V4 su TR A2 riduce i falsi da 325 a 324 e i danni da 148 a 140. BA 60,55%, ma le inversioni esatte scendono da 146 a 133. In EU falsi 29→20 e inversioni esatte 16→20. In USA falsi 21→26. Nessuna delle sedici regole supera tutte le bande.
- V3 su TR A2 riduce i danni a 71, con 260 recuperi e 331 falsi complessivi, 137 inversioni esatte e BA 59,65%. È una sensibilità utile se il danno ha un costo diverso dalla correzione.
- Forzare l’inversione sul dissenso A8 aumenta le esatte TR A2 da 146 a 181 ma i danni salgono a 237, i falsi a 364. Anche qui i cambi diventano più frequenti.

## 5. Copertura, limiti e decisione

Su 55.088 righe per metodo, X è applicabile a 10.818 TR, 1.048 USA e 1.389 EU. Negli altri casi si usa S. Sulle 4.661 righe A2 TR, 3.961 esiti sono disponibili, di cui 2.659 estremi. I 700 esclusi possono introdurre selezione. Di 1.436 coppie estreme TR A2, 1.288 sono attive. Senza sovrapposizioni i falsi crescono da 285 a 362. Richiedendo regolarità in entrambi i mesi passano da 26 a 38 su 99 casi stabili. Solo cinque coppie estreme per F7 TR. Sul catalogo TR la BA scende da 54,79 a 54,24%, in USA cresce da 53,96 a 55,06%, in EU cala da 53,57 a 51,01%. [Copertura](health.csv) · [Regolarità](sensitivity.csv) · [Finestre disgiunte](disjoint.csv).

La replica indipendente conferma i cinque grafi, 3.564.255 archi selezionati complessivi con ripetizioni, i segni principali e le 24 bande A2. Le selezioni, le serie rettificate e le previsioni S di partenza rimangono input storici congelati. I periodi sono già stati usati per sviluppare il progetto. Rivedere l’evento 8 solo su nuove date, composizioni dell’epoca e liquidità documentata. Per lo studio della stabilità tenere separati costi delle inversioni perse, degli errori introdotti e degli errori corretti. Nessun aggiornamento operativo.
