# Perseo · ET186 · Quando conviene riesaminare il portafoglio?

**21 dicembre 2026 · Prova conclusa.** Conserverei il piano mensile e registrerei ogni settimana i segnali senza generare ordini automatici. Tra i due ETF la lettura aggiornata riconosce meglio le occasioni. Per le difese conta anche la velocità del recupero. Il semplice superamento di una soglia di perdita non basta per decidere di dimezzare l'esposizione.

La simulazione su Trade Republic (TR) copre 34 mesi, dal 2 gennaio 2024 all'apertura del 2 novembre 2026. Si usano 90 panieri di verifica su TR. I 90 USA e i 90 EU servono da controlli. Altri 630 panieri servono allo sviluppo. I tre cataloghi interi sono conti separati. Lo storico è già stato esplorato. Rendimenti al netto degli attriti simulati, prima delle imposte. La destinazione futura resta solo TR.

[Piano iniziale](PIANO.md) · [Controllo esplorativo](CALENDARI.md) · [Revisione e limiti](REVISIONE.md) · [Riproduzione e dati](DATI.md)

## 1. Quanto serve la previsione sul secondo ETF?

DIN è la regola di pesatura studiata in ET185. Parte dal 50/50 di R3. La probabilità P di vittoria del secondo ETF e il valore V di un'inversione dei pesi indicano il lato. G stima il beneficio netto del sovrappeso rispetto al 50/50. Per il primo incremento, G deve superare il proprio errore standard.

Su TR, **prefissare il secondo ETF e applicare il solo filtro di guadagno G riproduce DIN su tutte le 3.870 decisioni** dei 90 panieri. In 803 casi si passa a due terzi sul secondo ETF, in 3.067 si resta al 50/50 e nessun caso arriva a tre quarti. Anche i risultati nei quattro scenari coincidono. Qui P e V non aggiungono decisioni osservabili. Questo risultato dipende dal periodo e dal mercato. La stessa semplificazione cambia 573 decisioni negli USA e 481 in EU.

Imporre sempre due terzi al secondo, anche senza stima disponibile, riduce il CAGR mediano dal 52,29% al 48,96%. Far scegliere il lato a V e poi applicare G porta al 52,45%, con 322 sovrappesi in più sul primo. Quest'ultima variante batte DIN in 40 panieri su 90 e la mediana delle differenze individuali vale −0,16 punti.

[Decisioni per area](out/pesi.csv) · [Risultati completi](out/economia.csv.gz)

## 2. Che cosa vediamo prima del prossimo piano?

Ci sono 34 primi piani mensili e 9 aggiornamenti aggiuntivi. Le 148 prime aperture settimanali ne condividono 5 con i piani. Restano **143 letture aggiuntive**. Su 17 di queste il primo piano del mese deve ancora arrivare. In questi casi valgono i titoli del piano precedente. Si aggiornano le caratteristiche alla chiusura precedente e si ristima il modello una volta al mese sui soli esiti maturi. La soglia è il 90° percentile storico dei punteggi per compito.

Per misurare il vantaggio informativo confrontiamo, sulle stesse aperture e per gli stessi ETF, l'avviso aggiornato con quello dell'ultimo piano tenuto fermo. L'orizzonte è di cinque sedute. Per la coppia conta anche indicare il titolo giusto.

| Segnale | Ultimo piano fermo | Aggiornato | Veri su avvisi aggiornati | Falsi | Eventi rilevati |
|---|---:|---:|---:|---:|---:|
| Rischio sul conto | 32,0% | 35,9% | 419 / 1.166 | 747 | 17,6% |
| Opportunità fra i due ETF | 28,1% | 37,2% | 535 / 1.437 | 902 | 15,4% |
| ETF esterno alla coppia | 35,1% | 27,4% | 402 / 1.465 | 1.063 | 32,7% |

Le prime due percentuali sono la precisione, ossia la quota di avvisi corretti. L'ultima è la quota di eventi effettivi colti. La copertura limitata impedisce di interpretare l'assenza di un allarme come una conferma di sicurezza. Un singolo episodio può coinvolgere molti panieri e più finestre.

- **Rischio.** Il conto DIN con le protezioni già in vigore perde almeno il 3% da un'apertura a una delle cinque successive. In 248 casi l'allarme aggiornato coglie una perdita che si verifica prima del rinnovo, contro 170 a punteggio fermo. In 183 dei 248 il piano precedente taceva. Nei casi anticipati la soglia è raggiunta dopo 4 sedute mediane e restano 8 sedute mediane prima del rinnovo. Si tratta di due intervalli diversi.
- **Coppia.** Il titolo indicato chiude le cinque sedute in positivo e supera l'altro di almeno tre punti. Gli esiti corretti maturati prima del rinnovo sono 397 contro 366. In 197 casi il piano precedente non dava alcun avviso e in altri 31 indicava il lato errato.
- **Esterno.** Il primo ETF idoneo della graduatoria ORIG di piano, di famiglia diversa dai titolari, deve guadagnare e superare la media della coppia di almeno tre punti. I successi prima del rinnovo scendono da 275 a 243. Il titolo resta sotto osservazione. L'intero universo non viene riordinato ogni settimana.

Anche contando al massimo un successo per paniere e intervallo di piano, gli aggiornamenti portano i successi precoci da 104 a 229 per il rischio, da 271 a 300 per la coppia e da 246 a 193 per l'esterno. In una diagnosi retrospettiva con lo stesso numero di avvisi per metodo, la precisione sulla coppia passa da 29,1% a 36,6%, sul rischio da 24,2% a 27,7% e sull'esterno da 34,5% a 27,8%.

### Quanto è solido il segnale?

Il confronto richiede sia la stima aggiornata sia quella di piano. Su TR sono utilizzabili 136 date su 143, in 33 mesi. Gennaio 2024 non offre un confronto abbinato. Restano 11.740 osservazioni per il rischio, 11.711 per la coppia e 11.061 per l'esterno. Il conto include tutti i 34 mesi. La tabella usa il Brier, errore quadratico medio delle probabilità, per cui valori più bassi sono preferibili.

| TR | Aggiornato | Piano fermo | Frequenza passata | Banda 95% della differenza dal piano |
|---|---:|---:|---:|---:|
| Rischio | 0,15879 | 0,15922 | 0,16060 | −0,00519 a +0,00433 |
| Coppia | 0,12287 | 0,12477 | 0,12775 | −0,00566 a +0,00185 |
| Esterno | 0,09880 | 0,09893 | 0,10500 | −0,00296 a +0,00268 |

Su TR tutte e tre le bande includono zero. Sui 270 panieri la coppia migliora di 0,00114 rispetto al piano, con banda da −0,00213 a −0,00016 a blocchi di sei mesi. Il vantaggio statistico si mantiene a dodici mesi e scompare a tre. Sui soli 33 mesi comuni ai tre mercati la lettura a sei mesi conferma la stessa conclusione. I punteggi sull'esterno mostrano perché un errore medio appena migliore può convivere con un numero maggiore di falsi avvisi alla soglia operativa.

[Calendario TR](out/calendario_TR.csv) · [Stime datate](out/stime.csv) · [Avvisi](out/avvisi.csv) · [Intervalli fra piani](out/intervalli.csv.gz) · [Errori](out/brier.csv) · [Bande](out/bande_previsioni.csv) · [33 mesi comuni](out/bande_33mesi.csv)

## 3. Conviene intervenire?

La lettura senza ordini mantiene il percorso DIN. Nelle prove con intervento si consente **al massimo una modifica aggiuntiva ogni 20 sedute**. Scade dopo cinque sedute o al successivo piano, se arriva prima. La difesa ha precedenza e dimezza l'esposizione obiettivo. L'opportunità alza fino a due terzi il peso dell'ETF segnalato, solo con entrambi i titolari attivi. Le protezioni giornaliere restano in vigore per tutti.

| Prova sui 90 panieri TR | CAGR mediano | Perdita P90 | Modifiche mediane | Ordini mediani |
|---|---:|---:|---:|---:|
| DIN, sole regole precedenti | 52,29% | 29,70% | 0 | 193 |
| M, al primo piano del mese | 51,15% | 29,76% | 4 | 201 |
| PIANI, a tutte le 43 date | 51,23% | 29,76% | 5 | 203 |
| W, piani e settimane | 51,22% | 29,63% | 11 | 219 |
| FERMO, stesse date W con punteggi di piano | 50,97% | 29,76% | 7 | 206 |
| W con la sola difesa | 52,08% | 29,02% | 6 | 208 |
| W con la sola opportunità | 52,21% | 29,70% | 7 | 210,5 |

Il CAGR è la crescita annua composta. La perdita P90 è il 90° percentile tra i panieri del massimo calo da un picco alle aperture. Più è bassa, meglio è. Gli ordini includono l'operatività ordinaria e gli stop nei 34 mesi.

Su 12.870 letture aggiuntive (143 per 90 panieri), W cambia obiettivo 832 volte. **Il 93,5% non produce una nuova decisione straordinaria.** Includendo i piani, 3.094 segnali utili al conto prima dei vincoli portano a 960 interventi, 506 difese e 454 sovrappesi, distribuiti su 49 date. Le modifiche richiedono anche ripristini. L'aumento mediano a parità di paniere è di 27 ordini e 135,31 unità monetarie di costi simulati rispetto a DIN.

| W rispetto a | Scarto dei CAGR mediani | Mediana degli scarti | Vittorie | Banda simultanea 95% |
|---|---:|---:|---:|---:|
| DIN | −1,08 punti | −1,36 | 19/90 | −6,77 a +4,61 |
| Mensile M | +0,07 punti | +0,35 | 57/90 | −5,95 a +6,09 |
| Calendario PIANI | −0,01 punti | +0,24 | 50/90 | −5,95 a +5,93 |
| FERMO | +0,24 punti | +0,60 | 57/90 | −5,99 a +6,48 |

W riduce la perdita massima rispetto a M in 73 panieri. Confrontato con DIN la riduce in 41 e la aumenta in 47. Il limite di un punto di perdita aggiuntiva rispetto a UNICA in tutti e quattro gli scenari è rispettato da 62 panieri con W e da 58 con DIN. Con la sola difesa il P90 migliora di 0,68 punti a fronte di 0,22 punti di CAGR in meno. Con la sola opportunità 61 panieri battono DIN, ma lo scarto tra le mediane resta −0,09 punti.

### Due episodi sul catalogo TR intero

**14 aprile 2025.** L'indicatore di rischio passa dal 26,8% al 39,6%. Dopo due sedute il calo supera la soglia. Il recupero successivo porta DIN a +4,25% nelle cinque sedute e W, che aveva ridotto l'esposizione, a +2,11%. Un allarme corretto può portare a una difesa costosa.

**12 gennaio 2026.** Il punteggio sul primo ETF sale dal 21,1% al 28,4%. Nelle cinque sedute il primo guadagna il 5,37%, il secondo perde il 6,13%. W chiude a +1,48% e DIN a −0,26%. Il 19 gennaio un nuovo allarme corretto non genera un altro intervento perché il limite delle 20 sedute è attivo. Gli esempi descrivono percorsi già avviati e non isolano l'effetto del singolo ordine.

### Stabilità e costi

W precede M in 16 finestre su 23 di dodici mesi e in tutte le 11 di ventiquattro. Contro DIN vince solo 5 finestre su 23 e nessuna delle 11 più lunghe. Togliendo maggio 2025, mese di maggior vantaggio medio logaritmico rispetto a M, il divario W meno M passa da +0,07 a −1,87 punti. Le finestre si sovrappongono. Nei quattro scenari lo scarto W meno DIN vale −1,08 punti nel caso base, −1,43 con costi doppi, −0,97 con ritardo di una seduta e −1,08 nello stress combinato.

Sul catalogo TR intero DIN ottiene 72,75%, W 70,07%, M 68,84% e PIANI 68,93%. È un solo conto. Sui 90 panieri aggiungere W a E14 porta il CAGR mediano dal 46,58% al 45,55% e su UNICA dal 42,29% al 41,18%. Per questi due modelli l'allarme di rischio resta quello di DIN e l'opportunità si applica solo sulla stessa coppia. W meno DIN sui 90 USA vale −0,21 punti e sui 90 EU −1,39. Sul totale dei 270 il CAGR mediano passa da 34,56% a 31,91%.

[Attività](out/attivita.csv) · [Confronti appaiati](out/scarti.csv.gz) · [Anni](out/anni.csv) · [Finestre](out/finestre.csv) · [Omissioni](out/omissioni.csv) · [Incertezza economica](out/bande_conto.csv)

## 4. Se si guarda esattamente una volta alla settimana?

Questo controllo **esplorativo** è stato definito dopo aver visto i risultati principali. Restano attivi i rinnovi e gli stop di DIN. Il calendario riguarda soltanto la possibilità di modifiche aggiuntive.

| Calendario sperimentale TR | CAGR mediano | Rispetto a DIN | Batte DIN | Modifiche mediane |
|---|---:|---:|---:|---:|
| S, una lettura a inizio settimana | 50,74% | −1,56 punti | 19/90 | 10 |
| X, solo settimane fuori piano | 50,74% | −1,56 punti | 19/90 | 10 |
| X, sola difesa | 51,28% | −1,01 punti | 13/90 | 6 |
| X, sola opportunità | 52,58% | +0,29 punti | 70/90 | 6 |

S e X coincidono sui panieri TR perché nelle cinque date condivise con il piano non scatta alcuna modifica. S perde 0,41 punti di CAGR mediano rispetto a M, pur battendolo in 54 panieri su 90. Le due statistiche riassumono aspetti diversi della distribuzione.

**La pista più interessante è spostare occasionalmente il peso tra i due titolari fuori piano.** Sei modifiche mediane in 34 mesi, circa 18 ordini in più. La variante supera DIN in 20 finestre di dodici mesi su 23 e in tutte le 11 di ventiquattro. Ma i 535 interventi sono concentrati in 34 date. Basta escludere gennaio 2026 per scendere da +0,29 a −0,28 punti. Con 30 punti base per lato lo scarto è −0,09. Con ritardo e stress combinato è rispettivamente +1,75 e +1,54 punti. Sul catalogo TR intero è +1,08 nel caso base, su USA ed EU a panieri separati è −0,15 e −0,69. Il risultato primario non cambia.

[Calendari alternativi](extra/calendari.csv) · [Sensibilità](extra/sensibilita.csv) · [Controllo degli eseguiti](extra/audit.csv)

## Decisione e prossima verifica

Manteniamo UNICA come riferimento e E14 come candidata precedente. Nessuna promozione, nessun ordine reale. La verifica su TR non dimostra un vantaggio economico della nuova frequenza. Tutti i 32 confronti economici con variabilità misurabile includono lo zero nelle bande simultanee a blocchi di 3, 6 e 12 mesi. Due confronti sono identici per costruzione dei pesi osservati su TR.

Per la prossima prova registrerei su date nuove, prima di ogni apertura settimanale, il rischio a cinque sedute, il titolo favorito nella coppia, la variazione dal piano e la decisione simulata. L'esito predefinito è mantenere i pesi. Per la difesa misurerei separatamente il calo temporaneo e la perdita ancora presente dopo cinque sedute, incluso il costo del rientro. Per l'opportunità terrei fissa la regola fuori piano. Rimangono da verificare l'idoneità storica effettiva dei fondi, i rendimenti totali e gli attriti reali su TR. Non è stato programmato alcun monitoraggio.
