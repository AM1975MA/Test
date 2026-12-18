# ET151 A–E · Direzione, falsi positivi e CAGR ET137C–151

18 dicembre 2026 · [Protocollo](https://github.com/AM1975MA/Test/blob/c61ee5ca58503cff58905b9532c55756cb434a0b/docs/perseo/esperimenti/2026-12-18_ET151ABCDE_v1.md) · [Blocco](https://github.com/AM1975MA/Test/blob/5f60a8c4890fc36de581db5bef3bcf666f0e3d24/research/perseo_20261124/et/et151/lock.csv) · [Perseo_ET151_CAGR.html](https://chatgpt.com/library?file_id=libfile_fde3_f-d9fe518819fc8191916a55af80fb85b8_549d1bce98388191a0aeb13709c4eff9&account_id=personal)

**Decisione.** Tenere separata la previsione dell'ampiezza. Nessuna promozione della direzione. A parità di falsi il modello a due stadi centra più avvisi corretti ma meno episodi distinti. R, UNICA, altri layer e conto invariati. Storico già analizzato. Conferma indipendente ET150E ed ET151 ancora aperta oltre ottobre 2026.

## A–C · 1.084.498 ETF-giorno dal 2022

Tutti gli idonei validi P01, un rappresentante per famiglia. 703.151 righe di valutazione da gennaio 2024 a ottobre 2026, 682.272 con percorso valido. USD per USA, EUR per EU e Trade Republic (TR). Stessa finestra ET149 tra apertura seguente e quinta chiusura. 50.408 variazioni assolute di almeno 4%, su finestre sovrapposte. Le giornate senza esito completo sono censurate. AdaGrad cumulativo per mercato. Alla chiusura t si usa al massimo l'origine t−6. Pesi, somme quadratiche, conteggi e avvisi pendenti salvati annualmente. Ripresa 2026 identica su 234.352 righe, compresi gli stati finali.

| Misura | USA | EU | TR |
|---|---:|---:|---:|
| Frequenza estrema | 10,09% | 5,43% | 7,39% |
| Frequenza nel decile di rischio | 33,32% | 13,27% | 28,00% |
| AUC ampiezza | 0,798 | 0,712 | 0,810 |
| AUC direzione fra estremi, tutte le date | 0,532 | 0,611 | 0,523 |
| Accuratezza bilanciata segno fra estremi | 52,53% | 56,20% | 51,84% |
| AUC direzione nel decile di rischio | 0,520 | 0,534 | 0,503 |
| AUC direzione per coppie simultanee | 0,497 | 0,513 | 0,482 |
| Intervallo 95% per coppie simultanee | 0,446–0,549 | 0,423–0,608 | 0,450–0,513 |

AUC 0,5 indica assenza di ordinamento utile. L'analisi aggiuntiva [per seduta](paired.csv) confronta solo rialzi e ribassi estremi dello stesso giorno. Media uniforme su 413, 91 e 562 giorni con entrambi i segni. Bootstrap circolare 3.000 repliche di blocchi di 21 sedute, intervalli marginali. Il vantaggio aggregato EU si riduce molto. Nel 2026 l'AUC aggregata di direzione è 0,460, 0,453, 0,478.

[Dettaglio](direction.csv). Prima logistica su tutti per l'ampiezza. Secondo stadio sui soli estremi maturi per il segno. Base ET149, aggiunta sequenze e tag ET150, oppure mediane, ampiezza della partecipazione ai rialzi, scarti dal paniere e interazioni sulle finestre 1, 2 e 3 intese come singole sedute recenti e sui rendimenti a 3 e 10 giorni. Modello completo con entrambi i gruppi. AUC base 0,499/0,600/0,522, con sequenze 0,511/0,597/0,509, con confronti relativi 0,518/0,600/0,530. Nessun vantaggio stabile nei tre mercati.

## D–E · Falsi positivi

Due regressioni dirette stimano le probabilità di +4% e −4% separatamente. La variante hard triplica il peso per classe degli errori del decile diretto già maturati e dei movimenti estremi opposti. gate scarta gli avvisi hard senza conferma del segno condizionato. Due stadi usa probabilità di ampiezza × probabilità condizionata del segno.

Confronto ET150 joint su identiche occasioni R4 e D4 con tag assente oggi e ieri. Successo rigoroso se primo inizio tra terza e quinta seduta e prezzo successivo di almeno 4% nel verso corretto. Ogni altro avviso valutabile è falso per questo obiettivo, anche quando il tag arriva troppo presto. Nessun filtro retrospettivo di avanzamento ≤1%. La copertura distinta richiede in più inizio verificato su idonei. Curve interpolate separatamente per tag e mercato, descrittive. Il filtro gate non reintegra gli scarti.

| Modello | Veri al decile | Falsi al decile | Episodi al decile | Episodi a 131.445 falsi | Falsi a 2.065 episodi |
|---|---:|---:|---:|---:|---:|
| ET150 joint | 3.521 | 131.445 | 2.065 | 2.065 | 131.445 |
| Due stadi | 3.788 | 131.547 | 1.908 | 1.906 | 144.467 |
| Diretto | 3.710 | 131.571 | 1.896 | 1.894 | 144.134 |
| Ponderazione errori | 3.500 | 131.462 | 1.938 | 1.938 | 142.423 |
| Astensione | 2.147 | 76.496 | 1.655 | 1.880 | 150.099 |

A parità di 3.521 avvisi corretti, i falsi dei due stadi scendono a 121.237 (−7,8%). A parità di episodi distinti aumentano del 9,9%. [Avvisi](matched.csv) e [episodi](distinct_match.csv) rispondono a domande diverse. Per D4 nel decile dei due stadi si osservano 7.931 perdite almeno del 4% e 9.309 rialzi almeno del 4%, a prescindere dal tag. Per R4 sono 9.666 i rialzi e 8.149 i ribassi. Nessun beneficio complessivo dimostrato nella riduzione dei falsi.

## CAGR · confronto diagnostico

[Confronto lordo](compare.csv) e [dettaglio per mercato](cagr.csv). 805 varianti comuni più 71 esclusioni di famiglia solo USA. Inclusi benchmark e combinazioni ridondanti. Simulazioni distinte a posteriori su 33 periodi da apertura del piano di gennaio 2024 ad apertura del piano di ottobre 2026. CAGR = prodotto dei fattori di crescita elevato a 12/33 meno uno. Liquidità infruttifera. Nessun cambio fra valute. Costi ipotetici 10 punti base per lato sul valore assoluto scambiato dopo la deriva dei pesi, inclusi ingresso e uscita. Nessuna fiscalità. Calo massimo a fine mese. Dati mancanti lasciati a rendimento zero o −10% nello stress lordo, senza scegliere sostituti. 400 su 36.249 ETF-mese, 3 EU, 397 TR. Rischi di disponibilità storica e rettifiche. La sensibilità non delimita la perdita massima.

- ET137C R e controlli equiponderati, R2 primi due R e I2 primi due ORIG tra i dieci R. U, H e P sono 1.000 percorsi per mercato e controllo con estrazioni riprodotte e verificate, dieci casuali, dieci abbinati e due casuali fra i dieci. Lo scambio di segno statistico non determina posizioni.
- Punteggi per titolo, decile superiore arrotondato per eccesso e pari ripartiti al confine, tra i candidati originari. ET138–140 spesso un solo ETF dei dieci. ET140 C usa i cinque ammessi. ET143 panel e ET144–147S usano tutti i candidati disponibili. Le probabilità di ribasso e le perdite attese sono invertite. Indicatori di ampiezza o classe centrale usati come semplici ordinamenti di controllo. ET146 excl limitato ai primi 20 USA senza la famiglia esclusa.
- Previsioni di maggioranza ET139–143, dieci R se probabilità >0,5 altrimenti liquidità. ET138 freq ricostruita con F di ET139, identica su date comuni. ET143 fixed include 30 indicatori e 435 coppie, tune le 12 configurazioni di regolarizzazione. Un rendimento non è assegnato alle sole statistiche o a proposte senza previsioni, incluso ET147 A–E distinto da ET147S.
- ET148–151 segnale della chiusura precedente disponibile sul ticker ancora presente nel piano. Avvisi rialzisti senza tag ribassisti, equiponderati. Per punteggi continui ET149–150 differenza R4 meno D4 e per ET151 two probabilità di estremo moltiplicata per il saldo direzionale. Con gate nella prova economica si ordina fra i candidati rialzisti condizionati. L'universo può differire per disponibilità del segnale, vedi calendar.csv.
- [Cinque sedute](five.csv) come controllo supplementare sui punteggi giornalieri e sugli avvisi ET148 h5. Cinque quote iniziali uguali, partenze sfalsate, acquisto all'apertura successiva, uscita alla quinta chiusura. Solo cicli interi entro il periodo comune, niente leva. Ogni quota capitalizza separatamente. Costi 10 pb per lato ad ogni ciclo. TR due stadi ha 2,77% di peso medio senza esito, CAGR lordo 14,45%, stress −0,79%, con soli costi 3,46%.

## Ripresa

Eseguire bash et151/replica.sh dalla radice et con gli artefatti ET119–150 ricostruiti, PERSEO_Q sullo ZIP Q originale e le dipendenze Python delle prove precedenti. Il pacchetto contiene risultati, percorsi economici, codice, stati e punteggi ET151. Per leggere le dieci colonne di scores.npy usare in ordine ampiezza, base, sequence, relative, full, direct su e giù, hard su e giù, frequenza. Righe in ordine data e ticker della matrice valid con fam≥0. Per la prossima verifica fissare un solo avviso per episodio e confrontare il segno tra strumenti della stessa giornata.