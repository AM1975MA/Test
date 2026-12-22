## Dove si perde l’informazione {#riscontri}

**Perseo identifica i movimenti ampi molto meglio di quanto ne distingua il verso.** La prima verifica che farei riguarda il segno del rendimento totale a 20 sedute. Stimerei separatamente quanto aggiunge l’informazione specifica di un ETF rispetto a quella comune alla giornata. Il confronto deve avvenire sulle stesse date, con dati disponibili prima degli ordini simulati.

| Prova TR | Misura storica | Interpretazione |
|:--|:--|:--|
| [ET151](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et151/README.md) · 5 sedute, soglia ±4% | AUC ampiezza **0,810**. AUC segno fra gli estremi **0,523**. Nel decile a maggior rischio **0,503**. | Prevedere che il prezzo si muoverà molto lascia quasi intatta l’incertezza sul verso nei casi più rischiosi. |
| [ET151](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et151/README.md) · Stessa data | AUC direzionale **0,482** su 562 giornate con entrambi i segni. Intervallo marginale 95% **0,450–0,513**. Nel 2026 AUC aggregata **0,478**. | L’apparente capacità di ordinare rialzi e ribassi mescolando le date non si ritrova nello stesso giorno. Anche un segnale comune può essere utile, ma non sceglie i nomi. |
| [ET157](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et157/README.md) e [ET158](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et158/README.md) · 5 sedute | 22.418 rialzi su 41.753 estremi. Brier di ET151 **0,26769**, ricalibrato **0,25765**, frequenza storica **0,25487**, costante 50% **0,25000**. | Valori inferiori sono migliori. Una chiamata sempre rialzista centra il 53,69% con accuratezza bilanciata del 50%. La ricalibrazione ha pendenza negativa in 32 rinnovi su 34, fortemente dipendenti. Invertire il segnale dopo averlo osservato richiederebbe una verifica nuova. |
| [ET172](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et172/README.md) · 20 sedute | Accuratezza bilanciata del segno del **residuo** su sé stesso **53,49%**. Per il **totale** con movimento di almeno il 3%, modello ricomposto **43,64%** [32,84–55,72], diretto **44,74%**, senza mercato **53,86%**. | Il contributo del mercato stimato è il primo da verificare. L’intervallo simultaneo indicato riguarda solo il modello ricomposto. Le popolazioni della prima e delle altre misure differiscono. |
| [ET172](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et172/README.md) · Diagnosi secondaria | Segno previsto del solo residuo applicato al totale estremo **54,68%**. Vantaggio **+1,63 punti** sul controllo per data e decile di volatilità. USA **+0,96**, EU **+0,11**. | Indicazione esplorativa. Il controllo utilizza informazioni sugli eventi osservati per il confronto statistico. Non è una previsione utilizzabile alla vigilia. |
| [ET173](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et173/README.md) · Coppie simili | Ordine corretto dei rendimenti totali **50,23%** [46,67–53,80] contro **50,35%** di ORIG. 106.100 coppie osservate in 34 piani. | Stabilire chi rende di più è una domanda diversa dal segno assoluto. Confronti ripetuti sugli stessi fondi e periodi. Mancano 31.237 confronti TR. |

**Tre obiettivi da tenere distinti.** Il segno assoluto dice se il capitale sale o scende. Il segno relativo dice se il fondo batte la mediana. Il segno del residuo misura la componente che la stima di mercato e gruppo lascia inspiegata. Un ETF in perdita del 2% con una mediana del −6% è un vincitore relativo. Per il segno assoluto la risposta corretta è ribasso.

In [ET130](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et130/README.md) il Brier TR di riferimento 0,23918 riguarda scarti mensili di almeno cinque punti dalla mediana. In [ET162](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et162/README.md) la ricomposizione con beta stimato a cinque sedute arriva al 49,12% bilanciato su TR. I due numeri non misurano la stessa cosa. Lo storico 2024–ottobre 2026 è già stato usato per scegliere ipotesi e metodi.

## Il punto nascosto nelle tabelle di ET172 {#code}

Il confronto più utile riguarda **due previsioni dello stesso rendimento totale**. R usa solo la previsione del residuo individuale. G + R aggiunge la componente del gruppo depurata dall’esposizione al mercato. Entrambe omettono il contributo esplicito del mercato in fase di ricomposizione. Il mercato rimane nella costruzione delle componenti.

| Segnale TR | Tutti a 20 sedute¹ | Estremi ±3% | Controllo sugli estremi | Scarto |
|:--|--:|--:|--:|--:|
| Mercato + gruppo + residuo | 47,39% | 43,64% | 43,22% | +0,42 pp |
| Previsione diretta | 47,89% | 44,74% | 44,92% | −0,18 pp |
| Gruppo + residuo | **53,33%** | 53,86% | 52,14% | **+1,72 pp** |
| Solo residuo | 52,71% | **54,68%** | 53,05% | **+1,63 pp** |

¹ Accuratezza bilanciata, media fra quota di rialzi riconosciuti e quota di ribassi riconosciuti. 783.254 esiti TR validi diversi da zero, di cui 279.379 estremi, su finestre sovrapposte. Le differenze sono calcolate prima dell’arrotondamento. Fonti [direction.csv](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et172/direction.csv), [matched.csv](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et172/matched.csv) e [score.py](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et172/score.py).

**Quanti ribassi riconosce davvero R?** Sui soli estremi intercetta circa il **54,63% dei rialzi e il 54,73% dei ribassi**. Sull’insieme dei movimenti le quote diventano **66,95% e 38,47%**. G + R sull’insieme intercetta **59,76% e 46,89%**. La percentuale bilanciata nasconde una difficoltà concreta sui ribassi ordinari. Per questo terrei una misura distinta per ciascun verso.

Queste quote sono ricostruite algebricamente dalle colonne pubblicate, senza una nuova simulazione. Se $b$ è la frazione di previsioni positive, $\pi$ la frequenza dei rialzi reali e $D=2BA-1$, la sensibilità è $b+(1-\pi)D$ e la specificità è $1-b+\pi D$. Gli estremi TR erano positivi per il 67,83%. Dire sempre rialzo batterebbe R per accuratezza grezza, perdendo ogni singolo ribasso.

**Quanto regge il vantaggio?** Il controllo conserva per ciascun giorno e decile di volatilità la frazione di segnali positivi fra gli eventi. La differenza misura informazione aggiuntiva fra strumenti simili. Non elimina il possibile valore di un segnale che riguarda tutto il mercato.

| Mercato | R sugli estremi a 20 sedute | G + R sugli estremi | Vantaggio R / G + R sul rispettivo controllo |
|:--|--:|--:|--:|
| USA | 52,70% | 52,24% | +0,96 / +0,36 pp |
| EU | 52,30% | 51,50% | +0,11 / −0,11 pp |
| TR | 54,68% | 53,86% | +1,63 / +1,72 pp |

Su TR l’accuratezza bilanciata di R sugli estremi sale dal **50,32%** a 5 sedute al **53,32%** a 10 e al **54,68%** a 20, sempre con soglia 3%. Cambiano gli eventi al variare dell’orizzonte. La somiglianza tra orizzonti non prova stabilità temporale. [annual.csv](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et172/annual.csv) riporta i risultati annuali del modello completo, non l’andamento annuale di R e G + R. Le bande secondarie di [direction.csv](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et172/direction.csv) per R e G + R sugli estremi TR sono 50,78–60,73% e 50,11–59,23%. La correzione programmata su nove confronti primari non copre la scelta a posteriori fra tutte le varianti e non riguarda il margine sul controllo. La stabilità resta aperta.

## Quale matematica metterei alla prova {#metodo}

### 1 · Un rendimento medio positivo può nascondere molti ribassi

Se un fondo fa +10% in quattro scenari su dieci e −2% negli altri sei, il rendimento medio è +2,8% e la probabilità di rialzo è 40%. Per riconoscere il verso conviene stimare direttamente la probabilità. Per stimare il risultato economico servono anche le dimensioni dei guadagni e delle perdite.

Al termine della seduta $t$ uso solo l’informazione disponibile $\mathcal F_t$. Mantengo la convenzione di [ET172](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et172/README.md) per l’evento sul rendimento semplice, con ingresso alla prossima apertura e uscita alla ventesima chiusura. La soglia del 3% è un riferimento già studiato, scelto per confrontabilità. Il [codice di valutazione](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et172/score.py) converte il log rendimento in rendimento semplice prima di selezionare gli estremi.

$$R=\frac{C_{t+20}}{O_{t+1}}-1,\qquad E=\{|R|\geq 0{,}03\}$$

La prima uscita è $P(R>0\mid\mathcal F_t)$ su **tutti** gli ETF idonei. Per L04 interessa anche la probabilità condizionata. Definisco $p_+=P(R\geq 0{,}03\mid\mathcal F_t)$ e $p_-=P(R\leq -0{,}03\mid\mathcal F_t)$. Allora

$$a=p_++p_-,\qquad q=\frac{p_+}{p_++p_-}.$$

$a$ misura la probabilità di un movimento ampio. $q$ ne misura il verso, se si verifica. Se $a=0$ la quantità $q$ è indefinita. Con $a$ molto piccolo la stima è fragile. Produrre le previsioni prima di osservare $E$. Registrare anche la probabilità centrale $1-a$.

<div id="demo"></div>

### 2 · Il candidato principale e i due avversari

**A · Probit diretto regolarizzato.** Lo userei come primo confronto. Una versione stima il segno su tutti i rendimenti, una seconda il segno sui soli estremi già maturati. Entrambe emettono una previsione per ogni riga prima dell’esito. Mantenere separati i risultati. Pönkä [7] trova un vantaggio per modelli binari in un esempio USA. La percentuale grezza di successi non basta a misurare la capacità di anticipare i ribassi.

**B · Modello congiunto di ampiezza e segno. È la mia prima scelta di ricerca per L04.** Ispirato a Brou e Luger [1] e Anatolyev e Gospodinov [2]. Rispetto a ET151 la novità è permettere alla probabilità del verso di variare anche **all’interno** degli estremi e sfruttare i movimenti moderati per stimare coefficienti condivisi. Le fasce di ampiezza sono una mia discretizzazione del problema. Lo studio [1] valuta il rendimento in eccesso mensile del mercato USA, non il successo di questo adattamento su TR.

Per iniziare userei solo tre fasce di $|R|$ con confini 0, 3%, 6% e infinito. Stimare le probabilità delle fasce $w_k$ con una logistica multinomiale. Per ogni fascia stimare $s_k$, probabilità di rialzo dato che il movimento appartiene alla fascia, con un probit che condivide le pendenze e riduce le differenze fra fasce verso zero. Le fasce 2 e 3 sono quelle estreme. Per i rendimenti esattamente nulli stabilire una massa separata o la classe «non positivo» e riportarne l’incidenza.

$$P(R>0\mid\mathcal F_t)=\sum_{k=1}^{3} w_k s_k,\qquad q=\frac{w_2 s_2+w_3 s_3}{w_2+w_3}.$$

L’ampiezza futura è un’etichetta nell’addestramento. In previsione **si somma su tutte le ampiezze possibili**. Usare la fascia che effettivamente si realizzerà introdurrebbe informazione futura. Se $s_2=s_3$, suddividere la coda non aggiunge informazione direzionale. Questo fornisce un confronto diretto con il modello a due stadi.

**C · Distribuzione ordinata.** Stimare le probabilità cumulative a −3%, zero e +3%, imponendo che siano ordinate. Prevedere le due code e il segno con un’unica distribuzione coerente [4]. Consentire asimmetria fra code soltanto se regge sui periodi successivi. La regressione quantilica [5] è utile per il rischio di coda, ma un buon quantile negativo non garantisce di distinguere un crollo da un rialzo dello stesso ordine.

## Come cercare un segnale che preceda il movimento {#cause}

**Separare la cronologia dalla causalità economica.** Una previsione causale nel tempo usa solo dati già osservabili. Un segnale che aggiunge informazione sul futuro al netto del passato può indicare precedenza predittiva. Per sostenere che uno shock produca un effetto servono anche ipotesi identificative e una fonte di variazione plausibilmente esogena. La stabilità fra regimi è un controllo utile ma non basta a escludere cause comuni [12].

### Il primo confronto fattibile con i prezzi

Si parte dal segnale R congelato di ET172. Per capire se la giornata porta informazione o rumore, separare un livello comune, un termine del gruppo e un segnale specifico. Per ciascuna fascia $k$:

$$s_{i,k,t}=\Phi(\alpha_k+\beta_R z_{i,t}+\beta_G g_{i,t}+\beta_M m_{i,t}+\delta_k z_{i,t}).$$

$\Phi$ è la funzione di ripartizione normale. $z$ è la previsione standardizzata del residuo di ET172, $g$ e $m$ sono i contributi previsti di gruppo e mercato, incluse le esposizioni del fondo ove pertinenti. Ogni previsione usata per stimare il secondo modello deve essere stata prodotta fuori campione dal primo, alla sua data. La fascia centrale è il riferimento con $\delta_1=0$. Penalizzare le pendenze con Ridge e più fortemente le due interazioni. Lasciare la scelta dell’intensità a una validazione cronologica interna, su una griglia breve prestabilita.

1. **R da solo** come base. Aggiungere prima G e poi M, conservando identici dati, orari e criterio. Esaminare anche il mercato da solo, con una sola osservazione per data. Centrare i segnali individuali rispetto ai pari per verificare dove nasce il margine.
2. **Togliere il fondo e la sua famiglia dai riferimenti** di gruppo e mercato e stimare le esposizioni solo sul passato. Confrontare con la costruzione originale di ET172, che includeva il fondo. È un controllo contro l’effetto meccanico della partecipazione al gruppo, non la prova che il test precedente usasse il futuro.
3. **Variare una sola fonte d’informazione alla volta.** Controllare se il rischio residuo aggiunge segno alla volatilità complessiva [3, 6]. L’assenza di valore sul singolo ETF impedisce di usare quel dato come selettore anche se la probabilità comune migliora.

### Il primo esperimento con informazione nuova

**Verificare se i settori clienti anticipano quelli fornitori** [7–9]. Per gli ETF azionari coperti, fissare una matrice economica clienti–fornitori dalla versione già pubblicata, con pesi settoriali dell’ETF disponibili a quella data. La variabile candidata è la media ponderata delle sorprese di rendimento dei clienti, depurate dal mercato e osservate prima della decisione. Confrontarla con la storia del settore fornitore e con il mercato. Non assumere che la stessa relazione valga per obbligazioni, materie prime o prodotti inversi.

**Controlli che possono smentirla.** Invertire i legami, usare pesi uniformi, lasciare un giorno in più fra segnale e apertura ed eliminare fonti con orari ambigui. Ripetere per settori e periodi predefiniti. Se l’effetto scompare allineando i fusi orari, verificare prezzi fermi e negoziazione asincrona. Se funziona anche con legami invertiti, l’interpretazione clienti–fornitori si indebolisce. Un annuncio inatteso e datato, con esposizioni anteriori, controlli per shock comuni e assenza di anticipazione, sarebbe un passo ulteriore verso un’analisi causale.

**Limite attuale.** [ET163](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/research/perseo_20261124/et/et163/README.md) trovava appena 29 etichette di gruppo compilate su 1.848 voci TR, comprese etichette non settoriali. Occorrono composizioni, cambi, coperture valutarie e legami storici datati. I gruppi ricavati dai prezzi non certificano la filiera. Per ora questa è una proposta separata.

## Quando chiamerei stabile il segnale {#verifica}

Questo è un disegno proposto. Le soglie esemplificative e la data di chiusura vanno fissate nel piano prima di nuovi esiti. Nessuna prova nuova è stata eseguita.

### Prima della previsione

- **Popolazione.** Analisi su tutti gli ETF idonei del catalogo della data. Un peso totale per famiglia e poi per data. Confronto di replica con la ponderazione originale. Tenere separati catalogo TR, 90 panieri TR sovrapposti, EU e USA. Conservare strumenti usciti, casi non valutabili e motivi di esclusione. Filtri di acquisto separati.
- **Calendario.** Previsioni giornaliere alla chiusura con orario effettivo, piano mensile P01 valutato a parte. A 20 sedute usare solo esiti interamente maturi prima della stima. Rimuovere dal training le finestre che attraversano l’inizio della validazione, incluse le fasi di calibrazione. Ripetere il calcolo troncando i dati alla singola data e verificare che la previsione coincida.
- **Memoria.** Stima in espansione con aggiornamenti mensili e conservazione delle probabilità originarie. Una combinazione con la frequenza cumulativa può ridurre previsioni troppo sicure [11]. Usarla come confronto distinto. Una finestra breve può servire alla diagnostica senza cancellare la storia. Vietato scegliere a posteriori il verso del segnale.

### Tre verifiche, in ordine

| Domanda | Misura | Condizione proposta |
|:--|:--|:--|
| L04 distingue il segno degli estremi? | Brier medio di $q$ fra gli estremi osservati, poi sensibilità, specificità, accuratezza bilanciata e AUC nella stessa data. | Battere 50% fisso, frequenza storica maturata e probit diretto a parità di righe. Per i modelli che producono solo segni confrontare la misura bilanciata o calibrarli su previsioni storiche fuori campione. |
| Si poteva sapere prima dove intervenire? | Punteggio di Brier a tre classi, rialzo forte, fascia centrale e ribasso forte. Verificare anche la probabilità di segno su tutti i rendimenti. | Congelare L03 e confrontare gli stessi ETF ad alta probabilità di movimento. Rendicontare estremi mancati, falsi allarmi e quota di date coperte. Poi provare la coppia L03 e L04 nuova. |
| L’informazione si mantiene? | Scarti appaiati per data, anno, regime definito in anticipo e campioni non sovrapposti. Conservare le due classi separate. | Richiedere margine positivo con banda simultanea inferiore sopra zero contro i controlli previsti. Verificare che il vantaggio resti togliendo i tre mesi più favorevoli e che nessun singolo episodio lo determini. Se i dati non bastano, verdetto aperto. |

Per il Brier il vantaggio è errore del controllo meno errore del candidato. La misura va presentata anche come serie temporale [13]. Per rendere controllabile il numero di prove, fissare un solo candidato principale B a 20 sedute e un numero limitato di confronti. Dichiarare 5 e 10 sedute secondari. Per le differenze ricampionare blocchi di calendario comuni a tutti gli strumenti, conservando le dipendenze fra ETF, metodi e panieri [14–15]. Una scelta iniziale è tre mesi con sensibilità a sei, coerente con la sovrapposizione. Con 34 mesi la precisione resta limitata. Una verifica su periodi successivi è essenziale.

**Astensione.** Pubblicare sempre la probabilità, anche quando non si emette un segno. Come prova secondaria confrontare la copertura piena con il 20% dei casi più lontani da 0,5 fra gli ETF segnalati da L03 alla stessa data. Fissare prima la copertura. Misurare separatamente rialzi, ribassi, quota di eventi reali catturati e giorni senza segnali. Un risultato ottenuto eliminando quasi tutti i ribassi non è sufficiente.

**Decisione.** Prima cercare stabilità predittiva. Soltanto dopo misurare se cambiano le scelte F7 e il risultato netto a parità di costi, ritardi e rischio. Mantenere UNICA, ORIG, F7, pesi e protezioni. ET206 resta sospeso. I dati storici non consentono di attribuire una percentuale di successo futura al modello.

## Lettura critica dei 15 studi {#studi}

Ricerca mirata SciSpace del 22 dicembre 2026 su dipendenza del segno, ampiezza, code, causalità temporale, informazioni settoriali e instabilità. Inclusi studi metodologici, articoli empirici e versioni di lavoro. Selezione per pertinenza al problema, con esclusione dei duplicati e degli studi sui soli pesi di portafoglio. La selezione non è una meta-analisi. I diversi bersagli e orizzonti impediscono di mediare le percentuali di successo.

Le schede usano il testo disponibile su SciSpace, talvolta il solo abstract. Controlli ulteriori sulle pubblicazioni e sui PDF di progetto S01, S06 e S07. Gli anni riflettono le versioni indicate. Ogni titolo rimanda alla scheda SciSpace.

**[1] Brou e Luger · 2026**  
[A new decomposition approach to modeling financial returns: Conditioning sign on magnitude](https://scispace.com/papers/a-new-decomposition-approach-to-modeling-financial-returns-gqj2i5orhmeh)

Rendimento mensile in eccesso del mercato USA. Modellano il verso condizionandolo all’ampiezza e integrano le componenti nella previsione. Il vantaggio fuori campione riguarda il rendimento previsto. Il trasferimento alla precisione del verso degli ETF rimane da misurare.

**[2] Anatolyev e Gospodinov · 2010**  
[Modeling Financial Return Dynamics via Decomposition](https://scispace.com/papers/modeling-financial-return-dynamics-via-decomposition-3ushhsf9gu)

Modello binario del segno e modello dell’ampiezza legati da una copula. Offre una struttura flessibile per la dipendenza. Su una storia breve stimare anche la copula introduce ulteriore incertezza.

**[3] Christoffersen e Diebold · 2003 · NBER**  
[Financial Asset Returns, Direction-of-Change Forecasting, and Volatility Dynamics](https://scispace.com/papers/financial-asset-returns-direction-of-change-forecasting-and-3o6zchw0tb)

Con media condizionata non nulla, una volatilità prevedibile può rendere prevedibile il segno. Indicano particolare interesse per orizzonti intermedi. Non identificano venti sedute come ottimo universale.

**[4] Anatolyev e Baruník · 2017 · articolo 2019**  
[Forecasting dynamic return distributions based on ordered binary choice](https://scispace.com/papers/forecasting-dynamic-return-distributions-based-on-ordered-5774kwz5wo)

Probabilità cumulative ordinate, applicate a 29 azioni liquide USA. Un unico modello può collegare le previsioni a soglie diverse. La qualità della distribuzione non sostituisce la verifica di L04.

**[5] Demirer, Pierdzioch e Zhang · 2016 · SSRN**  
[On the Short-Term Predictability of Stock Returns: A Quantile Boosting Approach](https://scispace.com/papers/on-the-short-term-predictability-of-stock-returns-a-quantile-2vbn51vyxg)

Il boosting sui quantili mostra un certo contenuto informativo nella coda inferiore. Risultato utile per il rischio di perdita, insufficiente a stabilire la capacità di discriminare entrambe le code.

**[6] Chevapatrakul · 2013**  
[Return sign forecasts based on conditional risk: Evidence from the UK stock market index](https://scispace.com/papers/return-sign-forecasts-based-on-conditional-risk-evidence-2uy77196e7)

Nel Regno Unito il rischio residuo condizionato batte il rischio paese nel logit direzionale dell’indice. Qui si prevede con la volatilità residua, concetto diverso dal segno del rendimento residuo in ET172.

**[7] Pönkä · 2017**  
[Predicting the direction of US stock markets using industry returns](https://scispace.com/papers/predicting-the-direction-of-us-stock-markets-using-industry-5dzouh47g4)

Nella [tabella 6 della versione di lavoro](https://mpra.ub.uni-muenchen.de/62942/1/MPRA_paper_62942.pdf) il probit dinamico con settore METAL centra il 64,5% contro il 58,6% della regressione sul livello, 1986–2012. Si tratta del rendimento mensile in eccesso del mercato USA, accuratezza grezza. Pochi settori hanno potere predittivo.

**[8] Rapach, Strauss, Tu e Zhou · 2019 · S07**  
[Industry Return Predictability: A Machine Learning Approach](https://scispace.com/papers/industry-return-predictability-a-machine-learning-approach-5e2kjgb2fw)

Con LASSO e rendimenti settoriali ritardati trovano informazioni per la rotazione fra industrie. La misura di redditività di un portafoglio lungo e corto non certifica il verso assoluto.

**[9] Shahrur, Becker e Rosenfeld · 2010**  
[Return Predictability along the Supply Chain: The International Evidence](https://scispace.com/papers/return-predictability-along-the-supply-chain-the-3xzkeixavc)

Su azioni di 22 paesi sviluppati, i settori clienti anticipano quelli fornitori. Motiva un confronto con i legami invertiti e un controllo per shock comuni.

**[10] Gong e Müller · 2026 · S01**  
[On the predictability of ETF returns with technical predictors](https://scispace.com/papers/on-the-predictability-of-etf-returns-with-technical-6313gsn6gg07)

Previsione su ETF azionari internazionali mediante una foresta addestrata su azioni. La variabile è il superamento della mediana trasversale. Il metodo può aiutare L07 anche quando il mercato scende.

**[11] Zhang, He, Jacobsen e Jiang · 2020 · S06**  
[Forecasting stock returns with model uncertainty and parameter instability](https://scispace.com/papers/forecasting-stock-returns-with-model-uncertainty-and-3hv1nyoq99)

Combinare stime e media storica può contenere l’effetto dell’instabilità dei parametri nella previsione dei rendimenti. La combinazione delle probabilità per L04 è un adattamento da verificare.

**[12] Pfister, Bühlmann e Peters · 2017 · preprint**  
[Invariant Causal Prediction for Sequential Data](https://scispace.com/papers/invariant-causal-prediction-for-sequential-data-14uvnupwef)

Invarianza delle relazioni condizionali in dati sequenziali. Sotto ipotesi strutturali permette inferenza causale. Il nostro controllo per regimi è un diagnostico di stabilità, privo delle garanzie di identificazione del loro modello.

**[13] Giacomini e Rossi · 2010**  
[Forecast comparisons in unstable environments](https://scispace.com/papers/forecast-comparisons-in-unstable-environments-52dv5kio5q)

Confronti locali e test di fluttuazione fra previsioni nel tempo. Un vantaggio medio può nascondere lunghi periodi di inversione. Applicazione originaria ai cambi.

**[14] Blaskowitz e Herwartz · 2008 · versione di lavoro**  
[Testing directional forecast value in the presence of serial correlation](https://scispace.com/papers/testing-directional-forecast-value-in-the-presence-of-serial-hnbzz2u9qp)

La dipendenza seriale altera la validità dei test direzionali ordinari. Motiva l’uso di inferenza robusta e ricampionamento a blocchi.

**[15] Hansen · 2005**  
[A Test for Superior Predictive Ability](https://scispace.com/papers/a-test-for-superior-predictive-ability-1fbgz05jht)

Test di capacità predittiva superiore rispetto a un riferimento, con più alternative. Serve un insieme di confronti definito. Il test non rende nuovi i mesi già utilizzati per scegliere il modello.

