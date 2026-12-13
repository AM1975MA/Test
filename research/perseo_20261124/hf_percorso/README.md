# Perseo HF06 · A parità di classifica conviene il percorso più regolare?

13 dicembre 2026 · USA, Europa e Trade Republic (TR) · Ricerca storica

**Terrei invariata la scelta di UNICA.** La regolarità passata, da sola, non identifica con sufficiente affidabilità quale dei due ETF renderà di più. La volatilità a 21 sedute aiuta invece a riconoscere il rischio di una flessione nella finestra successiva. Questo segnale merita di essere mostrato accanto alla classifica. Gli ordini che cambierebbero sono ancora troppo pochi per giustificare uno spareggio automatico.

[Scarica il confronto interattivo](Perseo_HF06.html) · [Metodo e replica](REPLICA.md) · [Codice e 66 tabelle](https://github.com/AM1975MA/Test/tree/940fef5797255e145e2b22660ba84779a4bf2c73/research/perseo_20261124/hf_percorso)

## 1. La prova più vicina all’ipotesi

ORIG non assegna la stessa posizione a due ETF. Abbiamo quindi preso ogni coppia consecutiva della Top 10 e, in una seconda analisi, abbiamo richiesto anche una differenza massima di **0,25 punti percentuali fra i rendimenti previsti** dal modello di confronto. È una soglia di ricerca convenzionale, fissata per questa seconda prova dopo aver visto i risultati della prima.

Per regolarità intendiamo vicinanza al trend, flessioni meno profonde e più brevi e movimento distribuito fra molte sedute. Separiamo queste proprietà dall’ampiezza delle oscillazioni e dall’incertezza di Toto 2,5B.

| Fra ETF con previsioni quasi pari | USA | Europa | TR |
|---|---:|---:|---:|
| Coppie / mesi con una coppia idonea | 199 / 50 | 249 / 51 | 272 / 50 |
| Coppie con aperture complete per misurare il calo | 199 | 247 | 250 |
| Vince l’ETF meglio classificato | 48,40% | 49,88% | 45,94% |
| Vince la regola del percorso più regolare | 46,70% | 49,87% | 51,59% |
| Vince la regola della volatilità inferiore | 58,33% | 45,33% | 53,90% |
| Vince la regola della fascia Toto più stretta | 55,80% | 46,89% | 50,31% |

Una vittoria indica il rendimento maggiore fino alla decisione F7 successiva. I mesi hanno peso uguale, anche se contengono numeri diversi di coppie. La qualità della scelta dipende anche dalla dimensione dei guadagni e delle perdite.

| Scarto medio rispetto a scegliere il rango migliore | USA | Europa | TR |
|---|---:|---:|---:|
| Rendimento in più con il percorso più regolare | −0,76 | −0,03 | +0,39 |
| Rendimento in più con la volatilità inferiore | +0,01 | −0,18 | +0,03 |
| Rendimento in più con la fascia Toto più stretta | −0,44 | −0,17 | −0,48 |
| Rendimento in più richiedendo accordo fra regolarità e bassa volatilità | −0,28 | −0,02 | +0,36 |
| Calo evitato con il percorso più regolare | −0,30 | +0,20 | +0,24 |
| **Calo evitato con la volatilità inferiore** | **+0,76** | **+0,26** | **+0,62** |
| Calo evitato con la fascia Toto più stretta | +0,70 | +0,31 | +0,52 |
| Calo evitato richiedendo accordo | +0,30 | +0,17 | +0,37 |

Le cifre sono punti percentuali per finestra sul singolo ETF, prima dei costi. Il calo è la flessione massima da un picco tra le aperture della finestra. Un numero positivo significa che la preferenza riduce quella flessione. In assenza di accordo o in parità resta il rango migliore. Il campione ristretto è descrittivo.

**Esempio USA.** La preferenza per la volatilità inferiore vince molto più spesso della classifica, ma il guadagno medio aggiuntivo è appena 0,01 punti. Un vantaggio più evidente si osserva sulla profondità dei ribassi. La scelta in base alla sola fascia Toto, pur vincendo nel 55,8% dei casi, perde 0,44 punti di rendimento medio rispetto al rango.

[Confronto fra preferenze](results/B_parita.csv) · [Dettaglio per coppia](results/B_preferenze.csv.xz)

## 2. Che cosa aggiunge la forma del percorso al modello

La prova principale riguarda tutte le nove coppie consecutive in 51 mesi comuni fra gennaio 2022 e ottobre 2026. Sono 459 coppie per paniere, con ETF condivisi fra coppie. Calcoliamo le statistiche per mese prima di stimare l’incertezza.

Per ogni ETF ricaviamo dalle chiusure precedenti quattro misure a 21 e 63 variazioni. Le prime due sono normalizzate per la volatilità dell’orizzonte.

- Scostamento quadratico medio in radice dalla retta tra inizio e fine sui logaritmi dei prezzi.
- Profondità quadratica media in radice delle flessioni dal massimo progressivo.
- Quota della finestra occupata dalla più lunga sequenza sotto un massimo.
- Quota del movimento assoluto complessivo concentrata nelle tre sedute più movimentate.

Il punteggio di regolarità è la media degli otto ranghi percentili favorevoli. Separatamente, lasciamo che una regressione stimi quanto conta ciascuna caratteristica, anche quando il suo effetto ha verso opposto alla preferenza iniziale. Il controllo Prezzo include posizione, titolarità e peso di T2, rendimenti e volatilità a 21 e 63. Il modello Percorso aggiunge solo la parte delle otto misure non spiegata linearmente dai controlli nel campione passato.

| Risultato sui 51 mesi comuni | USA | Europa | TR |
|---|---:|---:|---:|
| Vince il più regolare, con mezzo punto alle parità | 50,33% | 50,54% | 51,74% |
| Vince l’ETF di rango migliore | 50,54% | 51,20% | 48,15% |
| Vantaggio del più regolare sul vicino, punti | +0,34 | +0,12 | +0,48 |
| Vantaggio della regolarità sul rango, punti | −0,03 | −0,08 | +0,16 |
| Accuratezza di Prezzo sulle coppie | 45,75% | 53,81% | 50,98% |
| Accuratezza di Percorso sulle coppie | 48,80% | 52,94% | 56,64% |
| Riduzione MSE del differenziale aggiungendo Percorso | **−2,01%** | **−1,11%** | **+1,14%** |
| Riduzione MSE dopo aver controllato anche frequenza dei rialzi ed efficienza | −2,06% | −0,62% | +0,25% |
| Riduzione MSE del differenziale di perdita finale | +1,44% | −5,83% | +1,06% |
| Riduzione MSE del differenziale di rendimento aggiungendo Toto a Percorso | +0,26% | +0,03% | +0,005% |

MSE indica errore quadratico medio. Le riduzioni positive favoriscono l’aggiunta. **Tutti i 33 intervalli simultanei principali al 95% comprendono zero.** Il piccolo vantaggio medio di Toto sul MSE non è stabile nelle verifiche successive. La sua aggiunta migliora l’accuratezza delle coppie di 1,09 punti negli USA, zero altrove.

Il risultato predittivo più interessante è su **TR**. Percorso corregge 82 confronti e ne peggiora 56. Il guadagno di accuratezza di 5,66 punti resta di 4,44 dal 2023, 5,45 con le rettifiche D2 e 6,10 sul mese intero. Il relativo intervallo principale va però da −1,77 a +13,10 punti. Escludendo i tre mesi più favorevoli il guadagno di MSE diventa negativo. Sulla Top 10 intera la correlazione media di rango sale da 0,005 a 0,030, sotto lo 0,070 di ORIG. Il miglioramento rispetto a Prezzo non basta per sostituire la classifica.

Una verifica più severa considera solo vicini con rendimento e volatilità a 21 sedute simili. Restano 107 coppie USA, 170 europee e 149 TR. La preferenza per la maggiore regolarità vince nel 45,99%, 46,08% e 45,45% dei confronti medi mensili e perde rispettivamente 0,13, 0,01 e 0,05 punti contro il rango. Le differenze sono descrittive. Anche usando solo cinque coppie disgiunte per mese, lo scarto di rendimento rispetto alla classifica è negativo in tutti i panieri.

[Stime principali e intervalli](results/principale.csv) · [Confronti e sensibilità](results/confronti.csv) · [Spareggi diretti](results/spareggio.csv) · [Classifica intera](results/graduatoria.csv)

## 3. Il risultato sul rischio regge quando allarghiamo il confronto?

La verifica successiva HF06B confronta anche tutte le coppie vicine senza soglia di previsione. Usiamo 49 mesi comuni per il calo fra aperture, poiché su TR a ottobre 2025 e marzo 2026 nessuna coppia ha tutte le aperture necessarie. Gli intervalli simultanei al 95% riguardano la famiglia separata di 30 confronti esplorativi.

| Calo evitato sul singolo ETF rispetto al rango, punti | USA | Europa | TR |
|---|---:|---:|---:|
| Regolarità | +0,02 | +0,04 | +0,02 |
| Volatilità a 21 sedute inferiore | **+1,60** | +0,33 | **+0,65** |
| Intervallo della volatilità inferiore | da +1,01 a +2,20 | da −0,005 a +0,67 | da +0,18 a +1,12 |
| Fascia Toto più stretta | +1,64 | +0,27 | +0,58 |
| Accordo tra regolarità e bassa volatilità | +0,83 | +0,21 | +0,39 |
| Vantaggio di Toto rispetto alla volatilità | +0,04 | −0,07 | −0,07 |

Per USA e TR la riduzione del calo con bassa volatilità rimane positiva con blocchi di 3, 6 e 12 mesi. In Europa la conclusione dipende dalla lunghezza del blocco. **Confrontando direttamente Toto con la volatilità, tutti gli intervalli includono zero**, sia per il rendimento sia per il calo. I risultati riguardano flessioni tra aperture registrate, non garantiscono eseguibilità o protezione del conto. In Europa 70 delle 457 coppie con aperture complete hanno almeno una seduta senza volume valido nel tratto interno. La sensibilità con volumi positivi è disponibile in B_parita.

[Intervalli della verifica successiva](results/B_bande.csv) · [Copertura dei dati](results/B_parita.csv)

## 4. Dal confronto fra ETF al patrimonio

Le regole mantengono i pesi di UNICA. Possono sostituire un solo ETF con un vicino di classifica fino al prossimo piano F7 se il vantaggio stimato copre il preventivo. Il conto applica costi, vincoli e difese. Lo scarto è espresso in punti di CAGR sulla simulazione dal 3 gennaio 2022 al 2 novembre 2026.

| Variante | USA | Europa | TR |
|---|---:|---:|---:|
| CAGR di UNICA | 50,30% | 24,36% | 42,65% |
| Scarto con Prezzo | −5,20 | 0,00 | −2,07 |
| Scarto con premio fisso per la regolarità | −5,20 | 0,00 | −2,07 |
| Scarto con Percorso | **−17,47** | **+0,67** | **−2,29** |
| Scarto con Percorso e Toto | −17,47 | −0,68 | −2,29 |
| Piani modificati da Percorso su 58 | 9 | 4 | 5 |
| Effetto di Percorso su Prezzo, punti di CAGR | −12,27 | +0,67 | −0,23 |

Il premio fisso non cambia le decisioni di Prezzo. Negli USA tutte le nove sostituzioni di Percorso scendono di una posizione. Senza il cambio del 4 febbraio 2025 lo scarto su UNICA passa da −17,47 a −9,57 punti. In Europa, togliendo il 1° dicembre 2023, il margine di +0,67 diventa −0,69. L’unico cambiamento aggiuntivo di Toto è europeo, il 1° novembre 2024. Passare dal quarto al quinto classificato costa 1,35 punti di CAGR rispetto a Percorso. Su TR i miglioramenti medi su molte coppie si traducono in due soli cambi aggiuntivi rispetto a Prezzo.

**La quasi parità è rara fra le sostituzioni effettivamente possibili.** Delle 202 alternative adiacenti rimangono soltanto cinque entro la soglia di 0,25 punti, una negli USA, una in Europa e tre su TR. Gran parte delle 720 coppie quasi pari della Top 10 non coinvolge un titolare sostituibile. Nella verifica HF06B, attribuendo fino a 25 punti base di preferenza prima dei costi, tutte le varianti insieme modificano il piano in tre date distinte.

| Data | Regole che modificano il piano | Scarto di CAGR su UNICA |
|---|---|---:|
| 4 gennaio 2022, USA | Tutte e quattro, dal primo al secondo posto | −2,02 punti |
| 2 maggio 2022, Europa | Solo volatilità inferiore, dal sesto al quinto | −0,15 punti |
| 2 agosto 2022, TR | Regolarità, volatilità e accordo, dal decimo al nono | +0,52 punti |

Nel caso USA si conserva parte di una posizione già presente, senza acquisto del nuovo candidato in quella seduta. Ogni differenza scompare omettendo la singola decisione. Nessuna delle varianti offre evidenza economica sufficiente.

[Conto principale](results/conto_confronti.csv) · [Decisioni e omissioni](results/B_decisioni.csv) · [Conto a previsioni vicine](results/B_conto_confronti.csv) · [Criteri di ammissione](results/conto_criteri.csv)

## Come userei questa informazione

Affiancherei alla classifica in osservazione la volatilità a 21 sedute e il rischio di flessione rispetto al vicino. Registrerei il punteggio di Percorso separatamente, soprattutto su TR. Per valutarlo su nuove date, la misura decisiva è quanto rischio si evita a parità di rendimento atteso, con quale rinuncia di rendimento realizzato e quante volte cambia un ordine dopo i costi. Conservare ORIG, F7 e UNICA senza cambiare selezione, pesi o esposizione.

[Protocollo precedente alle stime](https://github.com/AM1975MA/Test/commit/777a482b3fb2a50881f2928ad664884fb7fa96ce) · [Protocollo successivo sulla quasi parità](https://github.com/AM1975MA/Test/commit/322f931d9735a880dd61a1052767430c0b7d12c2)
