# Perseo ETF · Bilancio dopo ET155

19 dicembre 2026 · Riesame dello storico · Nessuna modifica operativa

**La scelta dei due ETF è il risultato più difendibile.** Riconoscere la probabilità di una forte oscillazione è il secondo risultato utile. La scelta del segno, del peso e del momento di uscita rimane fragile. UNICA resta il riferimento. E14 con Freno ET08 è la candidata da confrontare su date nuove. V01 resta ferma.

## 1. Quanto dipende dal periodo?

Ho ricalcolato i conti D2 dalle aperture del 3 gennaio 2022 al 2 novembre 2026. Si parte dallo stato ereditato dal 2020. I risultati sono simulati al netto dei costi base di 15 punti base per lato più 1 per ordine, prima delle imposte. Conti separati in USD per USA e in EUR per EU e TR.

| UNICA | USA | Europa | TR |
|---|---:|---:|---:|
| CAGR sui 58 mesi | 50,30% | 24,36% | 43,69% |
| CAGR primi 24 mesi | 28,79% | 19,27% | 17,63% |
| CAGR ultimi 34 mesi | 67,57% | 28,08% | 65,43% |
| Massimo drawdown alle aperture | −24,84% | −18,83% | −26,31% |
| Sedute consecutive sotto il massimo | 115 | 199 | 491 |
| Quota della crescita logaritmica nei tre mesi migliori | 31,6% | 30,9% | 45,1% |
| CAGR con stress combinato ET127 | 42,13% | 18,28% | 34,44% |

Separazione all’apertura del 2 gennaio 2024. La concentrazione divide la somma dei tre maggiori rendimenti logaritmici mensili per la somma dei 58, tra prime aperture. Non equivale a rifare il conto evitando quei mesi. Il massimo drawdown alle aperture non misura il peggior calo intraday. Lo stress combina maggiori costi, ritardo e attrito sugli stop. Su TR la versione storica S dà 42,65% contro 43,69% D2. Confrontare sempre simulazioni della stessa versione.

**Lettura.** Negli USA e in TR la finestra recente è molto più favorevole. Il 65,43% di TR descrive i 34 mesi recenti. Usarlo come previsione ordinaria ignorerebbe sia il primo biennio sia la durata delle perdite. [Conti ET127](https://github.com/AM1975MA/Test/blob/8a7f3a5219c1e1107a2fd93965304d2dc16dded4/research/perseo_20261124/et/et127/out/all.csv) · [Raccordo ET152](https://github.com/AM1975MA/Test/blob/8a7f3a5219c1e1107a2fd93965304d2dc16dded4/research/perseo_20261124/et/et152/README.md)

## 2. Che cosa batte davvero il caso?

[ET63 e 63B](https://github.com/AM1975MA/Test/blob/8a7f3a5219c1e1107a2fd93965304d2dc16dded4/research/perseo_20261124/et/et63/README.md) isolano i nomi su 51 mesi comuni osservabili. Due ETF al 50%, rendimento semplice lordo per piano, senza le difese del conto. Il confronto con ETF simili controlla volatilità e andamento a 63 sedute.

| Misura | USA | Europa | TR |
|---|---:|---:|---:|
| Probabilità storica di battere due ETF casuali nel singolo mese | 63,0% | 65,8% | 55,3% |
| Vantaggio medio sui simili, punti per piano | +1,99 | +1,55 | +1,21 |
| Banda simultanea 95%, blocchi di sei mesi | +0,22 a +3,76 | +0,46 a +2,64 | −0,47 a +2,89 |
| Sequenze simili almeno alla pari su 1.000 | 1 | 0 | 55 |
| Mesi in cui il favorito batte il secondo | 32/51 | 29/51 | 22/51 |

**L’Europa ha il CAGR più basso e la prova più stabile sulla coppia.** Il vantaggio rispetto ai simili sopravvive anche con blocchi di tre e dodici mesi. Negli USA la banda attraversa zero a tre mesi. TR resta incerto. Contro i due migliori per momentum a 63 sedute tutte le bande comprendono zero. Settore, leva, correlazione e valuta restano possibili spiegazioni. Il confronto non dimostra extrarendimento rispetto a un indice investibile equivalente.

Eliminando i tre contributi migliori del favorito rispetto al secondo, il margine medio diventa −0,11 / −0,01 / −2,23 punti. Questo limita la fiducia nel sovrappeso automatico. Il test non dimostra che invertire i pesi funzionerebbe.

## 3. Dove si perde informazione

- **Universo e filtri.** ET119–121 ed ET130 trovano informazione sulla dimensione del movimento. In ET130 la calibrazione di L03 riduce l’errore di Brier rispetto a ET90 del 3,18% / 2,02% / 3,35%. In ET144 l’AUC degli estremi passa da 0,835 / 0,814 / 0,851 sull’universo a 0,595 / 0,620 / 0,582 nei dieci R. Un gruppo più omogeneo rende l’ordinamento difficile. Il calo da solo non prova che R distrugga informazione.
- **Ordine e direzione.** ET137C trova in TR un vantaggio nella composizione dei dieci contro il caso semplice. Con rischio simile la copertura massima è 50,9% contro l’80% preregistrato. L’ordine interno resta incerto. ET141–143 non dimostrano un contributo indipendente stabile degli indicatori aggiunti.
- **Moto e ottanti.** ET18–27, ET145–146 e ET147S non giustificano una nuova regola. Nei primi venti USA la velocità angolare porta dal 67,3 al 74,5% sulle 184 coppie di estremi opposti identificati dopo l’esito. Sulle 2.623 coppie a rischio simile entrambi i metodi restano al 56,1%. Il quarto ottante TR scende dal 69,1% storico al 55,6% nel 2026 parziale.
- **Episodi.** ET148–151 consentono apprendimento cumulativo, ripresa e tagging. In ET149 la precisione sale dal 21,1 al 22,7% a parità di avvisi. ET150 guadagna 5.203 anticipi a 3–5 sedute aggiungendo 41.813 falsi. ET151 sui 703.151 ETF-giorno di test ha AUC di ampiezza 0,798 / 0,712 / 0,810, ma per direzione nella stessa seduta 0,497 / 0,513 / 0,482. Molti ETF nella medesima seduta condividono lo stesso evento di mercato.
- **Trasferimento al conto.** ET152 mostra che inserire il 25% di intensità nel punteggio sui venti R porta il CAGR a 1,72% / 4,84% / 36,98%. ET153 intercetta sei perdite di almeno un punto di capitale su 24 veti, sacrificando 17 contributi positivi. ET154 protegge i grandi vincitori ma cinque veti su sette danneggiano il conto. ET155 penalizza sette rialzi di almeno l’8%, tutti sopra il 90° percentile stimato. Il problema è sottostimare la coda positiva proprio quando si decide di ridurre.

## 4. Quanto valgono le modifiche operative?

| CAGR sui 34 mesi recenti | USA | Europa | TR |
|---|---:|---:|---:|
| UNICA | 67,57% | 28,08% | 65,43% |
| ORIG globale ET152 | 19,58% | 8,66% | 57,22% |
| ET154 protetto | 67,34% | 27,83% | 62,76% |
| Caso appaiato ET154 | 66,91% | 28,08% | 63,16% |
| ET155 graduale | 52,44% | 28,07% | 56,75% |
| Caso appaiato ET155 | 61,84% | 25,04% | 56,61% |

Ogni controllo ha la stessa esposizione media effettiva della propria variante, ottenuta ponderando a posteriori 128 estrazioni per mercato. Le date possono differire. UNICA conserva l’esposizione nativa. ORIG globale non coincide con la catena U109/F7 e non isola il puro effetto dei pesi.

ET155 ha 27 interventi dannosi su 40. In USA UNG e PPLT spiegano l’80,5% delle opportunità perse. In EU il drawdown migliora da −18,83% a −14,41%. Ripristinando insieme giugno e luglio 2024 torna a −18,90% e il CAGR scende al 25,56%. Questa sensibilità successiva non mantiene l’esposizione costante. Stesso minimo il 5 agosto. [Verifica europea](https://github.com/AM1975MA/Test/blob/8a7f3a5219c1e1107a2fd93965304d2dc16dded4/research/perseo_20261124/et/et155/europe.csv)

## 5. Che cosa tenere in ricerca

**E14 con Freno ET08.** Sullo stesso storico D2 di 58 mesi combina tre correzioni di TRAIL_PROFIT con una diversa gestione dello stop.

| Conto | CAGR UNICA → E14 | Drawdown UNICA → E14 | Δ CAGR con stress combinato |
|---|---:|---:|---:|
| USA | 50,30 → 56,87% | −24,84 → −20,98% | +8,68 pt |
| EU | 24,36 → 25,16% | −18,83 → −17,33% | +0,86 pt |
| TR | 43,69 → 54,44% | −26,31 → −26,25% | +4,82 pt |

Il vantaggio di CAGR è positivo in 60 scenari su 60, tutti sullo stesso storico. Le tre bande simultanee al 95% della differenza logaritmica annualizzata includono zero. Su TR le correzioni aggiuntive non cambiano il risultato del solo Freno. In EU, tolti i tre mesi più favorevoli, rimangono appena 0,12 punti log cumulati. [Prova ET14-E](https://github.com/AM1975MA/Test/blob/8a7f3a5219c1e1107a2fd93965304d2dc16dded4/research/perseo_20261124/et/et12/Perseo_ET12_ET14.md) · [Controllo ET28](https://github.com/AM1975MA/Test/blob/8a7f3a5219c1e1107a2fd93965304d2dc16dded4/research/perseo_20261124/et/et28/README.md)

**Numero di posizioni.** In ET28–31 un solo ETF supera E14 per CAGR di 9,41 / 4,41 / 3,68 punti, peggiorando il drawdown di 6,94 / 2,44 / 4,13 punti. A rischio comparabile il vantaggio si riduce e in TR si inverte. Due posizioni restano un compromesso del riferimento. Il numero ottimo resta aperto.

**Stop e riserva.** Da ET05–10 a ET128 la volatilità aiuta a evitare alcune uscite premature. U93 perde il vantaggio logaritmico togliendo i tre mesi migliori. In ET129 la sola cassa spiega 4,29 dei 5,55 punti di drawdown recuperati in USA e 2,17 dei 2,49 in TR. Prima di attribuire merito a un modello va pareggiata l’esposizione.

**Sostituzioni.** Dal confronto F7/U109 ai cicli ET79–118 la difficoltà è comune. In ET83 solo 20 cambi su 52 battono il titolare. ET99 evita 31 perdite su 32 ma rinuncia a 19 opportunità su 20. Un filtro quasi inattivo può sembrare accurato. Valutare il beneficio netto a pari frequenza di intervento.

## 6. Decisione e prossima prova

1. Conservare UNICA e congelare E14 come unica candidata complessiva. Registrare su date nuove le decisioni prima dell’apertura, anche quelle di mantenimento. Osservare Freno da solo per distinguere il contributo delle correzioni.
2. Verificare disponibilità storica di P01, rettifiche, proventi, valute e costi effettivi. P00 dimostra riproducibilità interna. P01 rimane parziale. I prezzi disponibili non certificano un rendimento totale investibile.
3. Per ET156 dare precedenza alla calibrazione sui titolari rispetto a tutti gli idonei. Misurare in anticipo falsi allarmi, vincitori sacrificati, danni evitati e differenziale netto rispetto a mantenere. Nessuna nuova soglia scelta sugli stessi episodi. Proposta, nessun test avviato.

## Copertura

Riesame del [registro](https://github.com/AM1975MA/Test/blob/8a7f3a5219c1e1107a2fd93965304d2dc16dded4/docs/perseo/REGISTRO.md), della [linea di ricerca](https://github.com/AM1975MA/Test/blob/8a7f3a5219c1e1107a2fd93965304d2dc16dded4/docs/perseo/LINEA_RICERCA.md), dei 15 [layer](https://github.com/AM1975MA/Test/blob/8a7f3a5219c1e1107a2fd93965304d2dc16dded4/docs/perseo/LAYER.md), delle sintesi storiche e delle 86 schede, revisioni e piani Markdown collegati dall’[indice ET10–155](https://github.com/AM1975MA/Test/blob/8a7f3a5219c1e1107a2fd93965304d2dc16dded4/research/perseo_20261124/et/README.md). ET147S è distinta da ET147 A–E rimasta proposta. ET01–04 non reperiti nelle fonti consultate. Non si presume che gli identificativi consecutivi rappresentino esperimenti indipendenti. Verificati gli hash dei blocchi e degli esiti ET152–155, ricalcolata UNICA con D2 e riconciliati i percorsi giornalieri recenti. Gli altri risultati provengono dalle prove archiviate, senza riesecuzione integrale.

Rapporti iniziali consultati

- [Perseo_ET05_ETF.html](https://chatgpt.com/library?file_id=libfile_fde3_f-b90c7563fd8c81918a40db85435f0d05_549d1bce98388191a0aeb13709c4eff9&account_id=personal)
- [Perseo_ET06_Stop.html](https://chatgpt.com/library?file_id=libfile_fde3_f-69a90b235b9c81918dbd975b443f670d_549d1bce98388191a0aeb13709c4eff9&account_id=personal)
- [Perseo_ET07_Crolli.html](https://chatgpt.com/library?file_id=libfile_fde3_f-0b62f6cf51f481919e9c76f5f64bea16_549d1bce98388191a0aeb13709c4eff9&account_id=personal)
- [Perseo_ET08_Rimbalzi.html](https://chatgpt.com/library?file_id=libfile_fde3_f-9c469d4952608191a61757416bb79469_549d1bce98388191a0aeb13709c4eff9&account_id=personal)
- [Perseo_ET09_Rimbalzi.html](https://chatgpt.com/library?file_id=libfile_fde3_f-f59ae972911c8191a89f65601de283b9_549d1bce98388191a0aeb13709c4eff9&account_id=personal)
