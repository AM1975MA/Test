# ET93–95 · Il ranking riconosce i grandi vincitori sottopesati?

17 dicembre 2026 · [Perseo_ET93-95.pdf](Perseo_ET93-95.pdf) · [Scheda di prova](../../../../docs/perseo/esperimenti/2026-12-17_ET93-95_v1.md) · [Studi SciSpace](fonti.md)

**Decisione. Conservare i pesi di UNICA.** Nei 42 piani modificati la regola aumenta la quota di 14 forti vincitori e riduce quella di altri 12. Il vantaggio USA e TR non raggiunge il minimo richiesto e scompare con un solo giorno di ritardo. In EU il conto perde 2,19 punti di rendimento annuo composto. La frequenza di scelta del migliore fra i due ETF rimane appena sotto il controllo di sola volatilità. Nessuna modifica alle strategie, E14 rimane candidata, V01 ferma.

## Cronologia e perimetro

- [Protocollo e studi](https://github.com/AM1975MA/Test/commit/21bcb93cfaf235f01d270880057f4239b6cc2bf1) registrati sullo storico di sviluppo già esaminato in [ET87–89](../et87/README.md). [ET90–92](../../../../docs/perseo/esperimenti/2026-12-17_ET90-92_v1.md), registrata in parallelo sullo stesso ramo, si occupa degli allarmi ET87. ET93–95 studia la ripartizione tra le due linee in tutti i piani mensili. Nessun esito di ET90–92 entra nella stima o nella scelta della regola.
- [Previsioni e pesi congelati](https://github.com/AM1975MA/Test/commit/f1ddc246665c6c92f193722e0797f3893340a5f9) prima delle nuove misure. [Parametri](out/parameters.json), [piani](out/plans.csv) e [orologi](out/clock.csv).
- [Calcoli, eseguiti e replica](https://github.com/AM1975MA/Test/commit/a1dfb952a3b133a8242bb2be05e08ee7b2afe9d4). Le prove sono controlli interni di Codex. Nessuna osservazione prospettica, operazione reale o revisione indipendente.

P01 e rettifiche D2. Un rappresentante per famiglia. Storia di stima dal 2020, gennaio 2022 – ottobre 2026 per le scelte, valore del conto dal 3 gennaio 2022 al 2 novembre 2026. Due titolari F7 per primo piano mensile, 174 piani in tutto. Delle 348 posizioni con stima, 340 hanno un esito valido. Mancano il rinnovo mensile dopo ottobre 2026 per USA e TR e la copertura minima TR di novembre e dicembre 2023. Tre mesi EU con recupero P01 da archivio. Rendimenti di prezzo da apertura ad apertura. USD per USA, EUR per EU e Trade Republic (TR). Dati incompleti su distribuzioni, idoneità storica, tempi di pubblicazione, leva, esposizioni e cambio. I risultati restano una simulazione.

## ET93 · Previsione della direzione e dello scarto

[Codice](forecast.py) · [Misure](out/skill.csv) · [Calibrazione](out/calibration.csv) · [Esiti dei titolari](out/holders.csv)

Al primo piano del mese si osservano 64 chiusure precedenti e si rimuove la mediana giornaliera del paniere. Si riprendono da ET87 i minimi di disponibilità e i segnali di volatilità e momentum. Un forte vincitore rende almeno 5 punti più della mediana al rinnovo mensile successivo, un forte perdente almeno 5 punti meno. Uno scarto relativo può avere segno diverso dal rendimento assoluto.

1. Un modello stima l'ampiezza, cioè la probabilità di uno scarto estremo di qualunque segno. Usa volatilità relativa a 63 sedute, rapporto 21/63 e valore assoluto dei momentum normalizzati a 21 e 63.
2. Sui soli estremi maturi, V stima il segno con le due misure di volatilità. M aggiunge il momentum con segno. P aggiunge il saldo fra sedute positive e negative, lo sbilanciamento delle semivarianze e la variazione relativa di maggiore ampiezza normalizzata. La quota positiva e negativa riprende informazione già usata in ET87. Qui entra nella previsione del segno. I controlli semplici sono probabilità fissa del 50% e frequenza storica locale. Si usano regressioni logistiche trimestrali a campione crescente con penalità L2 di 0,10, pari peso per mese, etichette scadute strettamente prima dell'inizio del trimestre. Nessuna soglia ottimizzata per mercato.
3. Il prodotto fra probabilità di estremo e probabilità condizionale positiva dà la probabilità di forte rialzo. Per il ribasso si usa il complemento della probabilità condizionale. La parte residua va alla fascia centrale. La previsione puntuale pesa con queste probabilità gli scarti medi di ciascuna classe nel campione di stima. Il modello non stima una dimensione specifica per ogni singolo rialzo estremo.

### Brier del segno condizionato all'estremo

| Paniere | Posizioni | Estremi su / giù | Mesi informativi | Frequenza | V | M | P |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 114 | 35 / 17 | 42 | 0,23643 | 0,24231 | 0,24271 | 0,24456 |
| EU | 116 | 27 / 6 | 28 | 0,26066 | 0,25782 | 0,26134 | 0,25751 |
| TR | 110 | 36 / 16 | 39 | 0,23760 | 0,26201 | 0,26293 | 0,25601 |

Più basso è meglio. Prevedere 50% dà 0,25000. La media attribuisce un voto a ciascun mese informativo. P migliora su M in Europa e TR ma resta peggiore del 50% in entrambi. In USA P peggiora su M e sulla frequenza. Dal 2024 il Brier P è 0,23549, 0,25050 e 0,24735. Il [confronto comune](out/bands.csv) ha solo 13 mesi informativi su tre panieri contro i 24 minimi. Le stime comuni sono descrittive. Le informazioni non consentono di confermare la previsione del segno.

| Paniere | Brier rialzi P | Brier ribassi P | RMSE zero | RMSE M | RMSE P |
|---|---:|---:|---:|---:|---:|
| USA | 0,21839 | 0,11925 | 12,296 | 12,310 | 12,301 |
| EU | 0,19722 | 0,05226 | 4,517 | 4,535 | 4,524 |
| TR | 0,24592 | 0,12245 | 9,558 | 9,525 | 9,494 |

Qui l'errore delle due code e la radice dell'errore quadratico medio (RMSE, punti mensili) usano tutti i titolari valutabili. P riduce leggermente l'errore di M in ciascun paniere. Solo TR migliora rispetto a prevedere scarto nullo. La regressione aggiunge poco valore pratico.

## ET94 · Ranking e top 2

[Punteggi delle coppie](out/pairs.csv) · [Rosa di dieci](out/ranking.csv) · [Confronto sulle stesse date](out/top2.csv)

Si ordina per probabilità di forte rialzo meno probabilità di forte ribasso. Questa misura di ranking è distinta dalla condizione congiunta di ET95. La sola volatilità V riguarda il modello di direzione. La stima di ampiezza è comune e include il momentum assoluto.

| Paniere | Coppie | Migliore V | Migliore M | Migliore P | P corretto in disaccordo con M | Scarto medio / mediano P |
|---|---:|---:|---:|---:|---:|---:|
| USA | 57 | 32 | 33 | 32 | 7/15 | −0,47 / +1,57 |
| EU | 58 | 29 | 28 | 29 | 4/7 | +0,35 / +0,03 |
| TR | 55 | 32 | 30 | 31 | 4/7 | −0,27 / +0,84 |

Sono 92 scelte corrette di P su 170 (54,1%), 93 di V e 91 di M. Il vantaggio medio del favorito in punti mensili è negativo in due panieri anche dove il numero di successi è superiore alla metà. Le 170 osservazioni condividono mesi ed esposizioni.

| Rosa completa | Mesi | Primi due ORIG | Primi due P | Coppia F7 | Spearman P |
|---|---:|---:|---:|---:|---:|
| USA | 57 | 2,69% | 0,75% | 3,85% | +0,044 |
| EU | 56 | 1,37% | 0,72% | 2,01% | −0,038 |
| TR | 50 | 2,44% | 1,10% | 2,82% | −0,014 |

Medie mensili di prezzo, due pesi uguali, nessun costo. F7 usa i suoi effettivi titolari anche quando sono esterni ai primi dieci. P rimane sotto ORIG e F7 in ciascun paniere. Nessuna sostituzione è stata trasferita al conto.

## ET95 · Chi viene penalizzato

[Contributi per piano](out/fixed.csv) · [Conteggi e sensibilità](out/sacrifices.csv) · [Omissioni](out/episodes.csv)

Si pareggiano i pesi quando il titolare con quota minore supera l'altro sia nella probabilità di forte rialzo sia nella stima del rendimento relativo. La somma dei pesi resta invariata. In assenza di concordanza si conserva UNICA. Nessun cambiamento con quote uguali o una sola linea. Il peso corretto dura fino al primo successivo piano F7 anche inframensile. Stop, rientri e limiti restano attivi.

| Paniere | Piani misurabili con pesi diversi | Grandi vincitori meno / più pesati in origine | Modifiche P | Aumentati / ridotti fra i grandi vincitori | Entrambi | Modifiche con beneficio lordo |
|---|---:|---:|---:|---:|---:|---:|
| USA | 56 | 13 / 22 | 8 | 3 / 1 | 0 | 5 |
| EU | 57 | 14 / 13 | 30 | 10 / 10 | 4 | 12 |
| TR | 54 | 19 / 16 | 4 | 1 / 1 | 1 | 4 |

In 167 coppie valutabili sbilanciate, UNICA assegna meno capitale a 46 forti vincitori ma più capitale ad altri 51. Il filtro ne recupera 14 su 46 e riduce il peso di 12 su 51. In cinque piani modificati i due titolari sono entrambi grandi vincitori. A soglie descrittive di 3 e 8 punti i conteggi aumentati / ridotti sono 19 / 14 e 5 / 5. Dire che un rialzo è stato riconosciuto lascia aperto il costo di finanziarlo riducendo l'altro fondo.

| Paniere | Beneficio lordo dei cambi utili | Costo dei cambi dannosi | Δ medio per modifica | Guadagno aggiunto sui forti vincitori | Guadagno sacrificato sui forti vincitori |
|---|---:|---:|---:|---:|---:|
| USA | 10,73 | 7,99 | +0,34 | 9,96 | 5,51 |
| EU | 10,49 | 15,31 | −0,16 | 17,72 | 17,76 |
| TR | 2,66 | 0,00 | +0,66 | 3,44 | 2,44 |

Somme semplici e media di contributi in punti di capitale a pesi fissi da un rinnovo mensile al seguente. Il contributo del trasferimento è metà della differenza dei pesi per il differenziale dei rendimenti. Le ultime due colonne includono soltanto i singoli titoli che superano la mediana di almeno 5 punti. Non si sommano ai primi due valori. Il conto continuo incorpora anche costi e difese.

- Il **5 luglio 2022** il peso di UNG passa da un terzo alla metà a spese di BNO. Rendimenti +42,23% e −3,23%, differenza sul piano +7,58 punti. Senza questa sola modifica il Δ CAGR USA diventa −1,25.
- Il **4 gennaio 2023** il peso di PALL passa dal 25% alla metà a spese di XRT. Rendimenti −3,24% e +22,04%, differenza sul piano −6,32 punti. Senza questa modifica il Δ CAGR USA sale a +2,31.
- Il **2 marzo 2022** in TR entrambi i titolari battono la mediana di oltre 5 punti. Il vantaggio lordo a pesi fissi è +1,00 punto sul mese ma l'effetto sul differenziale annuo del conto è −0,15 punti. Con calendario e difese il risultato può cambiare segno.

## Conto e resistenza agli stress

[Simulatore](book.py) · [Conti](out/accounts.csv) · [Mesi](out/months.csv) · [Sensibilità](out/sensitivity.csv)

| CAGR | F7 | UNICA | Parità sistematica | M | P | Calo massimo P | Ordini P | Stop / rientri P |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 46,73% | 50,30% | 43,16% | 51,55% | 50,61% | −24,84% | 418 | 56 / 54 |
| EU | 23,79% | 24,36% | 21,53% | 21,41% | 22,18% | −18,83% | 261 | 10 / 11 |
| TR | 42,33% | 43,69% | 42,44% | 43,12% | 44,04% | −26,31% | 399 | 37 / 33 |

La parità sistematica si applica ai primi piani mensili idonei, fino al successivo piano nativo. Il controllo M usa le stesse condizioni di P con probabilità e rendimento stimati da M. La simulazione mantiene la storia pregressa del conto. I saldi al 2022 dipendono da quella storia. La rotazione annua lorda di P vale 29,29, 20,27 e 32,46 volte. Commissioni e costi variabili nominali totali di P pari a 11.746,60 USD, 3.003,46 EUR e 6.010,33 EUR. I 42 interventi cambiano gli eseguiti simulati rispetto all'omissione della singola scelta. Tutti hanno esito mensile misurabile, quindi la rimozione dei casi senza esito è identica alla prova principale.

| Δ CAGR P contro UNICA, punti | Base | Costi doppi | Ritardo | Congiunto | Senza i tre interventi migliori |
|---|---:|---:|---:|---:|---:|
| USA | +0,31 | +0,34 | −0,13 | −0,11 | −2,01 |
| EU | −2,19 | −2,02 | −1,38 | −1,24 | −3,29 |
| TR | +0,36 | +0,32 | −0,21 | −0,23 | −0,15 |

Base 15 punti base per lato più 1 per ordine. Costi variabili a 30 punti base, ritardo di un'apertura e stress con entrambi più 10 punti base sugli stop. Scarti calcolati prima degli arrotondamenti. Ultima colonna con le tre modifiche più favorevoli individuate tramite omissione singola ed eliminate congiuntamente. Rimuovendo invece i tre **mesi** più favorevoli, gli scarti log medi annualizzati sulle osservazioni residue valgono −1,47, −2,80 e −0,07 punti.

**Verdetto.** Nessun paniere raggiunge la soglia base di +0,50 punti. Solo l'Europa ha almeno dieci interventi, ma qui P perde anche contro F7. Le flessioni restano entro la tolleranza di un punto contro UNICA in ogni scenario. Gli intervalli simultanei al 95% degli scarti log annualizzati rispetto a UNICA e F7 includono tutti lo zero sui 58 mesi, con 12.000 repliche di blocchi circolari sincronizzati da 6, 3 e 12 mesi e seme 20261212. Sui 13 mesi informativi comuni per il segno non si pubblicano intervalli. Nessuna prova di un vantaggio robusto.

**Lettura congiunta con ET92.** Il [conto della verifica parallela](https://github.com/AM1975MA/Test/blob/f1d184d717b19112b73e3d929f5dd5aaa38d1549/research/perseo_20261124/et/et90/out/accounts.csv) mostra per la regola extended sui soli allarmi scarti base di −5,72, 0 e +1,69 punti contro UNICA. I [conteggi](https://github.com/AM1975MA/Test/blob/f1d184d717b19112b73e3d929f5dd5aaa38d1549/research/perseo_20261124/et/et90/out/attribution.csv) mostrano negli USA quattro forti vincitori fra i sei titolari rimasti soggetti al taglio. ET95 cambia la ripartizione fra i due ETF, ET92 lascia la quota ridotta in cassa. Sono decisioni diverse sullo stesso storico e non costituiscono conferme indipendenti.

**Prossima ipotesi da registrare.** Su nuovi piani conservare l'intera coppia e prevedere il margine del trasferimento sul capitale, incluso il rendimento sacrificato sull'altro titolo e il costo degli ordini. Vincolare l'orizzonte al successivo evento effettivo senza conoscerne in anticipo la data se non disponibile. Confrontare con margine previsto nullo e nessuna modifica. Evitare altro adattamento di soglie allo storico corrente.

## Replica e controlli

[Misure](score.py) · [Audit](audit.py) · [Controlli](out/controls.csv) · [Impronte del congelamento](locked.sha256) · [Impronte dei 26 risultati](outputs.sha256)

Da una copia del ramo di ricerca verificare gli input derivati e i risultati senza archivi di prezzo.

```bash
cd research/perseo_20261124/et
bash et93/replica.sh
```

Per ricalcolare scegliere una copia di lavoro separata. In questa stessa directory di partenza, ripristinare nella sottocartella `inputs/ETF/` i due archivi privati `Perseo_Q_Ricerca_20261213.zip` e `Perseo_M5_Listwise_Top2_20261211.zip` secondo [ET55](../et55/inputs.sha256). Servono inoltre i file versionati indicati in [inputs.sha256](inputs.sha256) e [ET87](../et87/inputs.sha256). Il motore ET79 verifica le impronte di entrambi gli archivi ed estrae Q in un'area temporanea. La procedura rigenera i file in out.

```bash
bash et93/replica.sh full
python3 et93/report.py Perseo_ET93-95.pdf
```

Replica su Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. PDF con ReportLab 4.4.10 e Inter 400Regular e 700Bold nella directory indicata da INTER_DIR. Verificati in sequenza dati, orologi, stima sul prefisso di storia disponibile, probabilità da coefficienti, scelta dei pesi, punteggi, somma delle quote, saldi, commissioni, eseguiti e massime flessioni. I 24 controlli F7 e UNICA nei quattro scenari riproducono i saldi di ET87 e gli ordini corrispondono. Il ricalcolo completo ha riprodotto i 26 file in out con identiche impronte. L'identità dei byte può dipendere dalle versioni numeriche e dalla compressione.
