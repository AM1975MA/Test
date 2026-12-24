# L04P15 · Perché scattano i falsi allarmi?

**Mantenere S.** Su TR un segnale di ribasso dopo una settimana debole può intercettare una vera inversione oppure anticipare troppo la fine del rialzo. I dati disponibili all’apertura non permettono di distinguerli con affidabilità. Dopo cinque sedute emerge un indizio sull’ampiezza del movimento successivo, da verificare su altre date.

Perseo ETF · 24 dicembre 2026 · Chat «Proverei a comprendere cosa genera i falsi allarmi per poterli discriminare in modo causale». [Piano](https://github.com/AM1975MA/Test/blob/cada41cba25d77f77746a408a1f6b0fc9b04a231/research/perseo_20261124/et/l04p15/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/07701079a9413054bd6f27b21b5429b7dec1b97b) · [Controllo aggiuntivo](https://github.com/AM1975MA/Test/blob/65db3d3cfcc6a9ae07f6b3249ccdcc6922370e5f/research/perseo_20261124/et/l04p15/CONTROLLO.md).

## 1. Quali cambi vale la pena evitare?

S è il segnale settoriale usato in L04P7. Il campione A2 comprende il decile con maggiore ampiezza prevista, con lo stesso ETF selezionato in entrambe le date. Il rendimento va dall’apertura alla ventesima chiusura. Entrambi i movimenti devono raggiungere almeno il 3% in valore assoluto, con scambi in tutte le sedute.

| TR · gennaio 2024 – ottobre 2026 | Casi | Significato |
|---|---:|---|
| Cambi di S con direzione reale stabile | 325 | Falsi cambi secondo la definizione storica |
| Da errore a segno corretto | 177 | Bloccarli prolungherebbe un errore |
| Da segno corretto a errore | 148 | Danni effettivi |
| Danni con precedente già chiuso | 141 | Il filtro poteva riconoscere il presupposto |
| Inversioni esatte con precedente già chiuso | 135 | Da conservare singolarmente |

I sette danni e le undici inversioni esatte restanti hanno la precedente finestra ancora aperta. Dei 458 cambi valutabili in anticipo su entrambe le selezioni, 276 hanno poi un secondo estremo. In L04P7 i 302 casi richiedevano A2 solo nel mese corrente. Qui entrambe le selezioni devono essere presenti per attribuire il danno. Il modello si addestra sul catalogo intero.

Su 141 danni, 88 sono passaggi al ribasso e 53 passaggi al rialzo. Le frequenze di errore sono 88/141 (62,4%) e 53/135 (39,3%). Nei casi dannosi 44 ETF non chiudono mai dalla parte prevista durante le venti sedute e 26 la raggiungono persino di almeno tre punti prima di finire dalla parte opposta. Nei restanti 71 il movimento favorevole rimane sotto il 3%. È una lettura a posteriori.

### La stessa configurazione genera esiti opposti

Il segnale passa al ribasso dopo un rialzo ben previsto. La maggioranza del catalogo sale sulle ultime 20 sedute ma scende sulle ultime cinque. La quota di rialzi è pesata per famiglia con esclusione della famiglia del titolo. Le percentuali sotto sono mediane per data fra i casi valutati.

| Rinnovo TR | In rialzo a 20 sedute | In rialzo a 5 | Falsi ribassi | Ribassi veri |
|---|---:|---:|---:|---:|
| 4 giugno 2024 | 58,7% | 32,7% | 0 | 7 |
| 4 agosto 2025 | 60,0% | 31,8% | 13 | 0 |
| 3 settembre 2025 | 58,2% | 14,6% | 11 | 0 |
| 5 maggio 2026 | 77,7% | 48,4% | 33 | 6 |
| 2 giugno 2026 | 86,0% | 46,6% | 1 | 7 |

Il confronto giugno 2024 e agosto 2025 mostra il limite della regola. Con ampiezza quasi identica, gli esiti si ribaltano. Nelle sette date con questa configurazione si contano 59 falsi ribassi su 83, il 71,1%. Ma il tasso medio a pari peso per data è 46,0%. I tre rinnovi peggiori, individuati a posteriori, generano 57 di quei 59 errori. Negli altri quattro sono 2 su 20. Escludere le date peggiori è una prova di concentrazione, non un criterio disponibile in anticipo.

Bloccare quei cambi porterebbe i falsi complessivi da 325 a 272 e i danni da 148 a 89. Si perderebbero però **27 inversioni esatte** e se ne aggiungerebbero 19. Il vincolo fallisce. Con soglie di partecipazione del 60% e 40% resterebbe una perdita, e tutti i 13 errori diretti evitati proverrebbero dal solo agosto 2025. Sui ribassi nello stesso quadro si osservano 1 falso su 3 negli USA e 3 su 3 in EU, copertura insufficiente.

### Segnali deboli oppure cambi collettivi?

- Vicino allo zero del punteggio S, con modulo sotto 0,20, 33 errori su 60 contro 108 su 216 altrove. Il vantaggio di evitare i segnali deboli è incerto.
- Quando il punteggio perde forza si osservano 77 errori su 127 contro 64 su 149. Confrontando i due gruppi all’interno degli stessi mesi la differenza media è solo +0,14 punti percentuali.
- Quando il mercato a cinque giorni contraddice S si osservano 42 errori su 68 contro 99 su 208. Su 14 date appaiate lo scarto è +33,7 punti. Nessuna data consente però di separare questo contrasto dal verso di S a parità di direzione. Bloccare tutti i dissensi eliminerebbe anche 26 inversioni vere.
- Nei 141 errori la componente di mercato realizzata e lo scarto del titolo dal mercato contraddicono entrambi S in 104 casi. Solo il mercato lo contraddice in un caso, solo lo scarto in 36. Il mercato qui è il rendimento medio delle altre famiglie osservabili. Questa scomposizione descrive gli esiti e non è disponibile all’ingresso.

## 2. Il filtro riesce a riconoscerli all’apertura?

Prova a finestre crescenti con selezione interna, su 22 rinnovi esterni da gennaio 2025 a ottobre 2026. Per ciascun mercato il filtro sfrutta segnali congelati dal 2024. Un errore di Brier inferiore è migliore. Il veto scatta se la probabilità di falso raggiunge l’80%. Tutte le osservazioni dello stesso giorno restano insieme.

| A2 | Casi con esito estremo | Brier filtro | Frequenza storica | Falsi evitati direttamente | Inversioni perse direttamente |
|---|---:|---:|---:|---:|---:|
| TR | 209 | 0,2970 | 0,2432 | 0 | 1 |
| USA | 9 | 0,2785 | 0,2376 | 0 | 0 |
| EU | 23 | 0,3124 | 0,3051 | 3 | 1 |

TR produce quattro veti fra 349 segnali A2 con precedente idoneo. Tre non rientrano nel confronto fra estremi. Tenendo anche conto del primo segno della coppia successiva, i falsi salgono da 255 a 256, i danni rimangono 121 e le esatte scendono da 106 a 105. Nessuno dei 90 panieri A2 TR riduce insieme falsi e danni senza perdere esatte. Sul catalogo TR i danni scendono da 606 a 562, ma si perdono 15 esatte e se ne aggiungono 22. L’AUC media entro data sul decile è 0,444 su appena 12 date con entrambe le classi.

## 3. Che cosa cambia se aspettiamo cinque sedute?

Controllo esplorativo aggiunto dopo la prima diagnosi. Alla quinta chiusura si distingue se il titolo si è mosso nella direzione indicata da S. Le 425 osservazioni TR con rendimento disponibile comprendono anche i movimenti piccoli. Il secondo confronto riparte dall’apertura della sesta seduta e si chiude alla ventesima.

| TR · A2 | Segno finale dall’ingresso | Segno delle sole 15 sedute residue |
|---|---:|---:|
| Confermato alla quinta chiusura | 76,4% | 51,2% (104/203) |
| Smentito o fermo | 26,1% | 46,4% (103/222) |

Il primo confronto include il movimento usato per definire la conferma. Nel secondo lo scarto sul segno diventa incerto e nel 2025–26 si inverte, 43,9% contro 48,9%. Limitandosi ai due estremi originali, attendere avrebbe scartato 115 errori ma anche 25 inversioni esatte.

**L’indizio utile riguarda quanto si muove il titolo.** Confrontiamo nello stesso mese e nello stesso verso ETF confermati e smentiti. Moltiplichiamo il rendimento dalla sesta apertura alla ventesima chiusura per +1 sui rialzi previsti e −1 sui ribassi. Mediamo prima i confronti disponibili per verso e poi le date a pesi uguali. Lo scarto è una differenza descrittiva tra gruppi, senza ordini o costi.

| Campione | Date appaiate | Scarto medio | Banda 95% a 6 mesi |
|---|---:|---:|---:|
| TR A2 | 17 | +2,54 punti | +0,40 a +4,68 |
| TR catalogo | 27 | +0,94 punti | +0,21 a +1,62 |
| USA catalogo | 16 | +0,94 punti | −0,69 a +2,93 |
| EU catalogo | 13 | +1,09 punti | +0,14 a +1,93 |

TR A2 è positivo su 12 date su 17. Resta +2,52 punti a famiglie equiponderate, +2,05 limitando ogni rendimento a ±10% e +2,66 togliendo le tre date peggiori. Nei 90 panieri sovrapposti il segno è sempre positivo, con mediana +2,57 punti. Questi panieri condividono la stessa storia. Il solo 2025–26 ha 11 date confrontabili e la banda comprende zero. Sostituire le cinque sedute successive con le cinque precedenti dà −0,46 punti.

Sulle 15 date A2 in cui è disponibile anche il confronto con ETF a segnale invariato, il vantaggio aggiuntivo rispetto a questi ultimi è +1,88 punti, con banda da −0,92 a +4,63. Rimane possibile che parte del risultato rifletta una normale persistenza di breve periodo. Sul catalogo TR questo confronto dà +1,15 punti, negli USA +0,26 e in EU +0,88. Per A2 USA ed EU si hanno zero e una data confrontabile a pari verso. Il controllo riguarda il potenziale residuo, non prova una capacità stabile di anticipare il segno.

## 4. Da dove vengono i 154 falsi allarmi aggiuntivi di L04P14?

Qui l’unità è il gruppo settimanale. Un falso allarme è una previsione di ribasso seguita da rendimento positivo a venti sedute, senza soglia del 3%. La somma combina mercato e forza relativa. Il diretto prevede il rendimento del gruppo in un unico passaggio. Sui 1.566 allarmi TR della somma, 1.071 hanno esito osservabile.

| TR · gruppi a 20 sedute | Falsi allarmi | Ribassi corretti |
|---|---:|---:|
| Comuni ai due modelli | 445 | 308 |
| Aggiunti dalla somma | 206 | 112 |
| Eliminati dalla somma | 52 | 18 |
| Differenza netta | +154 | +94 |

**Il principale innesco dei nuovi allarmi TR è la stima del mercato.** Ho ricostruito la calibrazione originale e sostituito una previsione alla volta con la sua media storica disponibile, mantenendo fissa la distribuzione degli errori. I due esperimenti si sovrappongono.

| Fra i nuovi allarmi della somma | Falsi che spariscono | Ribassi veri persi |
|---|---:|---:|
| TR · mercato riportato alla media | 195/206 | 103/112 |
| TR · forza relativa riportata alla media | 22/206 | 17/112 |
| USA · mercato riportato alla media | 13/13 | 6/6 |
| EU · mercato riportato alla media | 9/23 | 8/12 |
| EU · forza relativa riportata alla media | 19/23 | 12/12 |

Scoprire quale componente attiva l’allarme non basta per scegliere quali allarmi respingere. In 196 dei 206 falsi nuovi il mercato finisce in rialzo, ma sale anche in 93 dei 112 ribassi del gruppo correttamente previsti. In 122 dei 206 falsi nuovi lo scarto positivo tra rendimento realizzato e previsto è maggiore sulla componente relativa che su quella di mercato. Il meccanismo che accende il segnale e la fonte dell’errore finale possono quindi differire.

Le probabilità mediane di rialzo sui nuovi segnali sono quasi uguali, 49,36% nei falsi e 49,54% nei veri. La soglia del 50% dipende dalla distribuzione degli errori storici. Anche con rendimento puntuale positivo si può quindi stimare una probabilità di rialzo inferiore al 50%. Imporre una stima puntuale negativa a tutti gli allarmi della somma toglierebbe 449 falsi e 327 veri. Resterebbero 202 falsi e 93 veri.

Nel 2025–26 il filtro a venti sedute su TR ha Brier 0,2303 contro 0,2280 della frequenza su 322 casi. Zero veti. A cinque sedute 0,2477 contro 0,2473. A venti sedute negli USA ci sono solo tre date di allarme esterne e la procedura ricorre alla frequenza per insufficiente storia di validazione. In EU il Brier è 0,2681 contro 0,2520 su 28 casi. Anche il controllo ritardato dei gruppi TR dà solo 41,7% contro 41,4% di ribassi nelle quindici sedute residue dalla quinta chiusura.

## Verifiche e decisione

Il secondo livello usa logistica Ridge con penalità 0,01, 0,1 o 1, statistiche di normalizzazione calcolate sul solo train e scelta sul Brier interno a pari peso per data. Validazione progressiva da luglio 2024. Al primo segnale del mese entrano solo esiti già chiusi. Per S gli ingressi sono forza corrente e precedente, verso, ampiezza precedente, rendimento del titolo e ampiezza del mercato a cinque e venti giorni orientati al segnale e quota di cambi. Per i gruppi usiamo le probabilità dei modelli congelati e la quota di allarmi contemporanei. La definizione di falso di S è condizionata a un secondo estremo solo per apprendimento e valutazione dopo la maturazione.

I confronti con il quinto giorno, le configurazioni 5/20, le prove di sensibilità e il confronto a segnale invariato sono esplorativi. Bande descrittive con 10.000 estrazioni circolari di mesi in blocchi da tre e sei. Nessuna correzione per tutte le ipotesi esplorate. I dati sono storici e già studiati. Gli interventi sulla previsione identificano dipendenze del calcolo, non cause economiche. Nessuna stima di rendimento ottenibile, costi, ordini o variazione di UNICA, S, F7 e ORIG.

**Prossima verifica proposta.** Congelare una misura di conferma al quinto giorno e confrontarla su nuove date con il semplice momentum a parità di verso, volatilità e famiglia. Valutare separatamente il potenziale residuo e il costo dei primi cinque giorni, senza usare il movimento già avvenuto come risultato futuro.

L’archivio privato include le fonti congelate P6 e P14, le previsioni, i dettagli per data e gli script. Da una cartella vuota con l’archivio estratto eseguire `bash p15/replay.sh`. Verifica locale CPU con Python 3.12, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0. CSV principali in p15. sign e paths ricostruiscono S, test e bands il filtro, pullback e impact la configurazione 5/20, delay e robust il controllo ritardato, placebo il confronto a segnale invariato, decomp e ablation l’origine degli allarmi di gruppo.
