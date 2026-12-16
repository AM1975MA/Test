# Perseo · La continuità aiuta a scegliere?

**FI01–04, FI01B e FI02B · 16 dicembre 2026** · [Rapporto di quattro pagine](https://chatgpt.com/library?file_id=libfile_fde3_f-046af67c93d481918573709d265af1ec_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Rilettura delle 18 fonti](../../../../docs/perseo/letteratura-20261216/RILETTURA.md) · [Scheda precedente ai risultati](../../../../docs/perseo/esperimenti/2026-12-16_FI01-04_v1.md) · [Verifiche](verifica.md)

**Decisione.** Tenere la selezione di Perseo. Nessuna promozione. Il confronto giornaliero fra tutti gli strumenti peggiora la scelta dei due ETF rispetto alla coppia storica in ciascun paniere. Quando i due nomi sono già fissati, il voto grezzo individua più vincitori del momentum nei tre panieri. I mesi di disaccordo sono pochi e il vantaggio aggiuntivo è inconclusivo. UNICA invariata, E14 candidata, V01 ferma e phase1 sospesa.

## 1. La verifica più vicina all’articolo

[Da, Gurun e Warachka](https://academicweb.nd.edu/~zda/Frog.pdf), equazione 1 e tabella 2A. Gli autori formano cinque gruppi di azioni per rendimento di formazione PRET, poi cinque sottogruppi per continuità all’interno di ognuno. ID è il segno del rendimento cumulato per la differenza tra quota di ribassi e quota di rialzi. Anche un perdente può avere un percorso continuo.

Nel campione azionario dal 1927 la differenza fra strategie estreme a sei mesi vale 8,01 punti. Nei vincitori il confronto fra continui e discreti vale 9,56 − 7,53 = +2,03 punti. Nei perdenti vale 3,62 − 9,60 = −5,98. Circa il 75% del differenziale della strategia deriva dalla gamba corta. Il perimetro di ET64 rispondeva a una domanda diversa, relativa a due titolari, orizzonte mensile e confronti fra giornate.

Ho trasferito il doppio ordinamento ai cataloghi completi, con 12 mesi di formazione e un mese di intervallo. Rendimenti lordi tra prime aperture. Mancano dati CRSP, filtro nominale azionario, delisting e aggiustamenti fattoriali del lavoro originale. È un adattamento. Su 53 origini a sei mesi e 58 a un mese, gennaio 2022 – ottobre 2026, i valori in punti sono i seguenti.

| Continuo meno discontinuo | USA | EU191 | TR |
|---|---:|---:|---:|
| Vincitori a sei mesi | +0,02 | +1,30 | −0,69 |
| Perdenti a sei mesi | −1,06 | −3,33 | −2,31 |
| Vincitori meno perdenti a sei mesi | +1,08 | +4,63 | +1,62 |
| Vincitori a un mese | −0,20 | −0,32 | −0,22 |

La differenza W−L è positiva a sei mesi, ma su TR W è negativo. Negli USA il dato mensile sui soli 53 mesi comuni sale a +0,59. In Europa W a sei mesi vale +4,70 nel catalogo a 159, +1,30 con 191 e −0,21 con un solo nome per famiglia. Il coefficiente di interazione PRET × ID ha il segno negativo atteso in media sui tre mercati. Non elimina il rischio di composizione. Le finestre a sei mesi si sovrappongono. [Classi congelate](out/formation.csv.gz) · [Celle](out/cells.csv.gz) · [Risultati](out/summary01.csv) · [Fasi senza sovrapposizione](out/phases.csv).

**FI01B, aggiunta esplorativa.** Tra le celle estreme dei vincitori resta uno scarto medio iniziale di PRET di 5–11 punti. Confrontando tutte le coppie di famiglie distinte vicine entro cinque punti di PRET e cinque di volatilità annualizzata, stesso quintile e verso, la continuità anticipa la prosecuzione a un mese nel 50,37%, 51,88% e 50,97% dei confronti, con peso uguale ai mesi. Nei soli vincitori positivi l’accuratezza è 48,18%, 54,79% e 49,64%. In EU l’extra lordo di +0,257 punti scende a +0,021 omettendo tre mesi. [Scheda successiva](../../../../docs/perseo/esperimenti/2026-12-16_FI01B_v1.md) · [Risultati](out/peers_summary.csv).

## 2. Ogni ETF contro ogni altro

FI02 calcola le differenze giornaliere su tutte le coppie prima della scelta. BASE utilizza rendimento a 21 e 63 sedute, volatilità, frequenze individuali e differenziale cumulato rapportato alla volatilità relativa. REL aggiunge soltanto la frequenza firmata delle giornate vinte su quelle congiunte a 21 sedute. Stima ridge locale con simmetria fra i due versi. Il livello di 0,5 ha Brier circa 0,25. Meglio un errore minore. Le medie pesano i mesi allo stesso modo.

| Paniere | Mesi | Coppie con esito | Brier BASE | Brier REL | Direzione BASE / REL | Correlazione di rango BASE / REL |
|---|---:|---:|---:|---:|---:|---:|
| USA | 58 | 165.300 | 0,251400 | 0,251343 | 50,45% / 50,49% | 0,0197 / 0,0223 |
| EU | 57 | 744.538 | 0,249645 | 0,249646 | 52,42% / 52,49% | 0,0597 / 0,0633 |
| TR | 55 | 32.244.517 | 0,249751 | 0,249796 | 52,34% / 52,01% | 0,0591 / 0,0567 |

Si sceglie in ordine di probabilità media di vittoria su tutti gli avversari, escludendo la stessa famiglia in testa. Su piani con esiti disponibili, REL cambia 14/58, 15/56 e 12/54 coppie rispetto a BASE. Fra i soli cambi ne migliorano 6, 8 e 7. Le differenze medie fra i rendimenti delle prime due linee equiponderate sono +0,12, +0,22 e +0,69 punti per piano. Senza i tre mesi più favorevoli diventano −0,22, −0,07 e −0,14. Primo criterio predittivo fallito e criterio di robustezza economica fallito. [Sintesi](out/summary02.csv) · [Decisioni prima e dopo la maschera degli esiti](out/decisions.csv).

### FI02B · Voto senza modello

Un punto per ogni avversario superato in più sedute di quante se ne perdano, mezzo in caso di parità. Questo confronto, aggiunto dopo FI02, isola la scelta intuitiva. La differenza media lorda dal rendimento equiponderato della coppia ET35 vale −3,10, −0,54 e −1,98 punti su 58, 56 e 55 piani. Esigendo che anche i due ETF di riferimento siano presenti nella rosa, gli scarti diventano −3,10, −0,57 e −2,33 su 58, 54 e 50 piani. Il voto sui due soli titolari ha invece i seguenti risultati.

| Paniere | Voto diretto | Momentum a 21 | Favorito | Successi voto nei disaccordi col momentum |
|---|---:|---:|---:|---:|
| USA | 40/58 | 37/58 | 36/58 | 6/9 |
| EU | 33/55 | 28/55 | 31/55 | 8/11 |
| TR | 25/50 | 23/50 | 23/50 | 5/8 |

Nei 48 mesi comuni gli intervalli simultanei delle differenze di precisione contro il momentum vanno da −9,13 a +17,46 punti USA, da −12,59 a +29,26 EU e da −12,57 a +20,91 TR. In TR, anche con due previsioni corrette in più, il voto perde 0,28 punti medi rispetto al momentum. L’ampiezza degli errori conta. [Protocollo FI02B](../../../../docs/perseo/esperimenti/2026-12-16_FI02B_v1.md) · [Voti](out/votes.csv.gz) · [Esiti](out/direct_summary.csv) · [Scelte fra tutti gli ETF](out/head.csv) · [Bande](out/direct_bands.csv).

## 3. Affidabilità e stabilità

FI03 verifica se l’accuratezza relativa già maturata sulle altre coppie aiuta sui titolari. Escluse le famiglie dei due piani. FI04 misura con 500 ristime a blocchi la dispersione della stima fra secondo e terzo e la conferma della famiglia del secondo nei primi due quando si ripete la selezione. Quest’ultima si verifica mediamente nel 45%, 31% e 39% delle ristime sulle date valutabili. Non è una probabilità di vincere. L’analisi riguarda l’ordine fra candidati, non il margine netto di una sostituzione F7.

| Beneficio sul Brier, positivo se utile | Mesi comuni | USA | EU | TR |
|---|---:|---:|---:|---:|
| FI03, aggiunta degli esclusi | 41 | −0,00219 | −0,00111 | +0,00133 |
| FI04, aggiunta della dispersione | 49 | +0,01345 | −0,00893 | +0,00279 |
| FI04, aggiunta della conferma | 49 | −0,01135 | −0,01910 | +0,00716 |

[Medie su date proprie](out/summary34.csv) · [Intersezioni](out/intersection.csv) · [27 contrasti, bande e omissioni](out/bands.csv). 12.000 ricampionamenti sincronizzati a blocchi di mesi per configurazione, blocco principale 6 e controlli 3/12. Nessuno dei 27 intervalli principali al 95% esclude zero. A 12 mesi il solo W−L USA a un mese ha limite inferiore +0,049, che scende a −0,372 alla soglia prudente del 98,75%. Le bande non annullano il riuso dello storico.

## Ripresa e replica

Prima di una diversa decisione verificare su osservazioni nuove il voto semplice fra titolari contro momentum e favorito. Conservare tutti i piani e distinguere quelli discordanti. Su TR controllare in particolare i costi degli errori di grande ampiezza. Nessun avvio di conti, ordini o automazioni. Il requisito per aprire la simulazione di conto non è soddisfatto. Le analisi di sostituzione netta, clustering gerarchico, numerosità e trasferimento dalle azioni rimangono separate.

- [Protocollo e fonti](https://github.com/AM1975MA/Test/commit/43081254aae096978873ed7382695b4d8359f9ce) · [Formazioni](https://github.com/AM1975MA/Test/commit/377180e1611ff9ac7fd16d64f985ceaa5e66e670) · [Esiti FI01](https://github.com/AM1975MA/Test/commit/e071bff066ce6621beaec285185037e4b50adf6b) · [Coppie FI01B](https://github.com/AM1975MA/Test/commit/63c686a7c46e0348640e70eb536032f59b4f75f6).
- [Previsioni e scelte](https://github.com/AM1975MA/Test/commit/6c5e3c07ed7e94b0ed895583705fb43214203431) · [Graduatorie](https://github.com/AM1975MA/Test/commit/ffbd60d6398b9c5ae3aebb674479414bd5389ccc) · [Misure](https://github.com/AM1975MA/Test/commit/4afefe614800d944e03a2367171e586eb9c51071) · [Voti FI02B](https://github.com/AM1975MA/Test/commit/0fe41b871dc707a71f57d0d48c74d1b2aa650396) · [Replica](https://github.com/AM1975MA/Test/commit/7ad204ced2877b7f75b7051fd03f448b7970b13f).
- Da questa cartella in una copia privata del ramo eseguire `bash replica.sh /percorso/ETF` con i due ZIP originali in [private.sha256](private.sha256). I prezzi rimangono negli archivi privati. Per verificare solo i risultati pubblicati eseguire `sha256sum -c SHA256SUMS`. Usare `python report.py Perseo_FI01-04.pdf` con ReportLab 4.4.10, Inter e Lora del runtime per il rapporto. Le nove destinazioni del lettore rinviano a fonti e revisioni fisse.
- Nei file di formazione, voto e rango, j è l’indice da zero in ET20, seguito per EU dai 32 nomi ET55. Concatenare i quattro file TR in ordine da 0 a 3. Per recuperare una probabilità fra due nomi usare features e probs in pairs.py, nell’ordine dei titoli ammessi. I file pred riportano i coefficienti a 14 cifre e l’impronta delle probabilità a piena precisione, riprodotta da replica.sh. Per FI04 si usa l’ordine della media lineare senza troncamento come previsto. I giorni nulli contano zero. Le sedute mancanti restano escluse.
