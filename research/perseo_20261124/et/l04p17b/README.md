# Il rimbalzo spiega meglio le settimane deboli

**Perseo ETF · L04P17B · 24 dicembre 2026**  
Il mercato TR era già sceso in 49 delle 53 settimane con scarsa partecipazione. In 35 di queste 49 occasioni ha recuperato nelle due sedute successive. La soglia del 50% individua quasi sempre una flessione già visibile nei prezzi. Resta incerto quanto aggiunga conoscerla dopo aver misurato la flessione.

## Frequenza e capacità di previsione

Alla chiusura dell’ultima seduta settimanale, partecipazione debole significa che al massimo metà del peso del catalogo, equilibrato per famiglie, è salita nelle ultime cinque sedute. Il risultato è il segno del log rendimento medio dalla prossima apertura alla chiusura della seconda seduta. Il movimento tra la chiusura del segnale e l’apertura successiva è escluso.

| Area | Rialzi dopo debolezza | Rialzi negli altri casi | Rialzi dopo debolezza e calo | BA di W nelle deboli |
|---|---:|---:|---:|---:|
| TR | 36/53 · 67,9% | 45/94 · 47,9% | 35/49 · 71,4% | 67,08% |
| USA | 35/58 · 60,3% | 50/89 · 56,2% | 29/46 · 63,0% | 42,17% |
| EU | 39/63 · 61,9% | 42/84 · 50,0% | 36/59 · 61,0% | 59,29% |

La BA è la media delle percentuali di rialzi e ribassi riconosciuti. Il **71,41% di L04P16** era la BA del modello storico su tutte le 53 settimane deboli TR. Il 71,4% di questa tabella indica la frequenza dei rialzi su 49 settimane. La somiglianza è casuale. Il modello settimanale W, con il taglio temporale comune di L04P17, riconosce 25 rialzi su 36 e 11 ribassi su 17. Prevedere sempre rialzo indovinerebbe ugualmente 36 volte su 53, perdendo tutti i ribassi.

Il divario TR tra settimane deboli e altre è +20,05 punti di frequenza dei rialzi. La banda descrittiva al 95% con blocchi di tre mesi va da +3,49 a +35,84 punti. Restringendo alle settimane già in calo, il confronto diventa 35/49 contro appena 3/5. La differenza scende a +11,43 punti, con banda da −32,56 a +60,86. I casi di confronto sono solo sei negli USA e uno in EU. L’effetto specifico della partecipazione resta difficile da isolare.

## 1 · Rimbalzo dopo la perdita

Dopo debolezza e calo TR, il rendimento medio successivo è +0,303%, con mediana +0,288%. La quota di recuperi non cresce con regolarità al crescere della perdita. Oltre una deviazione standard a cinque sedute si osservano 16 rialzi su 23, sotto tale livello 19 su 26. Questa suddivisione è esplorativa.

Il blocco R considera l’entità del calo a cinque sedute rispetto alla volatilità e la distanza dal massimo delle ultime venti sedute. Includerlo nel modello che contiene già esaurimento e settori migliora la stima delle probabilità in tutte le aree. **È l’unico dei cinque confronti principali che supera i controlli fissati.** Inserito da solo in W, dà un beneficio più piccolo e incerto su TR e peggiora il Brier negli USA.

| Modello sulle 53 date TR | Brier ↓ | BA | Rialzi colti | Ribassi colti | Falsi allarmi |
|---|---:|---:|---:|---:|---:|
| W senza partecipazione | 0,22885 | 61,36% | 23 | 10 | 13 |
| W settimanale | 0,22766 | 67,08% | 25 | 11 | 11 |
| W + rimbalzo | 0,22567 | 68,30% | 28 | 10 | 8 |
| W + esaurimento e settori | 0,24216 | 51,14% | 22 | 7 | 14 |
| W + tutti e tre | 0,23606 | 53,76% | 26 | 6 | 10 |

Il Brier misura l’errore quadratico delle probabilità di rialzo. Più è basso, meglio è. Aggiungere solo R a W corregge quattro previsioni e ne guasta due. Il vantaggio di 0,00199 ha una banda al 99% da −0,00734 a +0,01128 a tre mesi. Il modello completo perde cinque ribassi rispetto a W.

## 2 · La pressione ribassista si sta esaurendo?

Confrontiamo le ultime due sedute con le tre precedenti. L’indicatore richiede che diminuiscano sia la perdita media giornaliera sulle linee in ribasso, calcolata come somma ponderata sul catalogo, sia la quota di linee in calo. È una misura indiretta basata sui prezzi. Non osserviamo flussi e ordini di vendita.

| Dopo debolezza e calo | Pressione in attenuazione | Altri casi |
|---|---:|---:|
| TR | 11/18 · 61,1% | 24/31 · 77,4% |
| USA | 12/17 · 70,6% | 17/29 · 58,6% |
| EU | 13/24 · 54,2% | 23/35 · 65,7% |

In TR attendere questa conferma escluderebbe 24 dei 35 rimbalzi. Il divario di −16,3 punti ha una banda descrittiva a tre mesi da −37,8 a +6,1 punti. Negli USA il segno si inverte. Non emerge una conferma trasferibile dell’esaurimento.

## 3 · I settori rimasti indietro recuperano?

Usiamo i nove ETF settoriali di L04S3. La dispersione è alta se lo scarto tipo dei nove rendimenti a cinque sedute supera la mediana delle settimane precedenti. Confrontiamo i tre settori più deboli con i tre più forti, classificati prima del movimento. Il differenziale è la differenza tra i loro log rendimenti medi nelle due sedute successive, in punti percentuali.

| Area | Dispersione alta | Dispersione bassa | Differenza | Banda 95% a 3 mesi |
|---|---:|---:|---:|---:|
| TR | +0,428 | −0,194 | +0,623 | +0,148 a +1,114 |
| USA | +0,220 | −0,212 | +0,432 | −0,264 a +0,996 |
| EU | +0,520 | −0,114 | +0,634 | +0,192 a +1,158 |

Su TR i ritardatari superano i leader in 22/34 casi ad alta dispersione e 8/19 negli altri. Il catalogo sale in 25/34 contro 11/19 casi. La differenza fra i rendimenti medi del catalogo è +0,286 punti, con banda da −0,074 a +0,637. **L’evidenza più interessante riguarda il recupero relativo dei settori.** La direzione complessiva resta più incerta. In 50 delle 53 settimane i settori hanno segni misti, perciò la sola presenza di segni diversi discrimina poco. TR ed EU usano le stesse proxy europee. Queste bande sono esplorative, senza correzione per i confronti secondari.

## Quanto aggiunge ogni informazione

Guadagno Brier sulle settimane deboli. Un numero positivo indica che aggiungere l’informazione migliora le probabilità. Le ultime tre righe misurano il contributo di ciascun blocco aggiunto per ultimo, mantenendo gli altri due.

| Confronto primario | TR | USA | EU | TR senza candidati | Panieri TR positivi |
|---|---:|---:|---:|---:|---:|
| Partecipazione 5 e 20 giorni in W | +0,00119 | +0,00010 | −0,00621 | −0,00351 | 90/90 |
| Tre blocchi insieme su W | −0,00840 | +0,01410 | −0,00990 | −0,00543 | 0/90 |
| Rimbalzo R | +0,00610 | +0,00655 | +0,00783 | +0,00198 | 90/90 |
| Esaurimento E | −0,00979 | +0,01181 | −0,01938 | −0,01096 | 0/90 |
| Divergenze D | +0,00331 | +0,00590 | +0,00992 | +0,00141 | 90/90 |

La banda TR al 99% per R va da +0,00179 a +0,01077 a tre mesi e da +0,00194 a +0,00984 a sei. Il minimo omettendo un anno alla volta è +0,00586. Per D entrambe le bande includono zero. I contributi medi nei sei ordini d’ingresso sono R +0,00443, E −0,01363 e D +0,00080. I 90 panieri condividono molte linee e le previsioni del catalogo. Non rappresentano 90 conferme indipendenti. Aggiungere solo R a W migliora 88 panieri TR su 90.

### Controlli esplorativi dopo gli esiti

- Tenendo fissa la penalità selezionata da W, il vantaggio di aggiungere R è +0,00385 TR, +0,00325 USA e +0,00322 EU. Scegliendo la penalità di ogni modello separatamente si ottiene +0,00199, −0,00128 e +0,00230. La differenza negli USA consiglia prudenza.
- Su TR la sola distanza dal massimo migliora W di 0,00401, la sola perdita normalizzata peggiora di 0,00112. Entrambe le bande descrittive al 95% comprendono zero. Togliendo la volatilità da W si perde 0,01623 su TR, ma si guadagna negli USA.
- Sulle stesse date deboli, stimare R in tutte le settimane anziché attivarlo solo sotto la soglia migliora il Brier di 0,00130 TR, 0,00431 USA e 0,00218 EU. La banda TR a tre mesi va da −0,00227 a +0,00711. Il semplice indicatore di perdita a cinque giorni batte quello di debole partecipazione in tutte le aree, a parità delle sette variabili di W.

## Decisione e prossima verifica

Conservare W come confronto. Su date nuove confrontarlo con R attivo sempre e con R limitato alle settimane deboli, mantenendo una penalizzazione comune come controllo. Valutare a parte il recupero relativo dei ritardatari dopo alta dispersione. Nessuna modifica a L04, S, F7, ORIG o UNICA.

### Metodo e limiti

34 rinnovi mensili e 147 chiusure mature per area dal 5 gennaio 2024 al 23 ottobre 2026. La chiusura del 30 ottobre è priva di esito completo. Addestramento espansivo dal 2020, validazione interna mensile dal 2022, stime esterne dal 2024. Prima seduta del mese come taglio. Sono ammessi solo esiti già chiusi prima del taglio a entrambi i livelli. Ridge con standardizzazione sul passato, quattro penalità, scelta sull’errore quadratico dei rendimenti e probabilità dai residui interni. Parità al rialzo.

Per i cinque confronti primari, 10.000 ricampionamenti appaiati a blocchi circolari di tre e sei mesi, bande al 99% per confronto e lunghezza. Servono entrambi i limiti inferiori positivi, segno positivo omettendo ciascun anno e conferme di segno USA, EU e TR esclusi i gruppi candidati. Le bande descrivono le previsioni congelate sullo storico già esaminato. Le varianti successive non costituiscono nuove conferme.

Dati EQ17 e L04P17, universi storici ricostruiti, senza tutte le versioni originali delle revisioni. Tutte le date valutate dispongono di nove settori. Nella settimana EU del 5 giugno 2020 i due indicatori settoriali sono posti a zero per dati mancanti. Escludere la settimana lascia invariati i segni dei cinque confronti sul catalogo EU. Una seconda implementazione ha riprodotto le probabilità e i rendimenti sono stati ricalcolati dai prezzi. Verifica interna. Nessuna attribuzione causale, simulazione di conto o stima dei costi.

[Piano](https://github.com/AM1975MA/Test/blob/02af6ead7b16ae04746c88981fa68ae57a7e29cc/research/perseo_20261124/et/l04p17b/PIANO.md) · [Previsioni e impronte](https://github.com/AM1975MA/Test/commit/86dbf018c8ae68996f6a51381b310eee91bf46ca) · [Risultati e controlli](https://github.com/AM1975MA/Test/commit/5ec90ddc8e213d02e92439695ea060174d27c000)
