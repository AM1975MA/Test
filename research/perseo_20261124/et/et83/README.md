# ET83 · Stabilità e persistenza aiutano a difendere il titolare?

16 dicembre 2026 · USA, Europa e Trade Republic (TR). [Perseo_ET83.pdf](https://chatgpt.com/library?file_id=libfile_fde3_f-7bd8bc055e488191a952385007bfa749_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Scheda](../../../../docs/perseo/esperimenti/2026-12-16_ET83_v1.md) · [Controprova di copertura](../../../../docs/perseo/esperimenti/2026-12-16_ET83B_v1.md) · [Decisioni prima degli esiti](out/forecast.csv) · [Esiti per piano](out/events.csv).

**Regola di sostituzione respinta. Affidabilità della graduatoria inconclusiva.** Sui 146 confronti misurabili il filtro accetta 52 cambi. Solo 20 hanno margine positivo. Il mantenimento vince in media nei tre panieri. Nessuna candidatura, UNICA invariata, E14 candidata. Analisi di sviluppo su dati già studiati. Nessun aggiornamento di V01 o della raccolta degli altri esperimenti.

## Che cosa misura la prova

HF07–10 studiavano pesi, incertezza fra titoli e stabilità della crescita. Qui il confronto riguarda un unico sfidante contro il titolare F7 che dovrebbe uscire. Sono fissi il candidato a massimo margine lordo ponderato Ridge di [ET81](../et79/README.md), il peso R01 e il preventivo disponibile all’ingresso. Si rispetta il veto senza secondo tentativo. La scelta avviene prima dell’apertura, la misura all’apertura del primo piano mensile successivo. Lo scarto netto per piano è il rendimento dello sfidante meno quello del titolare, moltiplicato per il peso della posizione, meno il costo incrementale stimato sul capitale. I costi degli ordini simulati sono conteggiati una volta nel conto continuo.

Occorrono almeno due voti favorevoli. G misura la quota di rendimenti positivi su nove intervalli consecutivi di sette sedute. C misura la regolarità della traiettoria con il quadrato della correlazione fra tempo e log prezzo, con segno della pendenza. P è la media del percentile ORIG della famiglia nelle tre rilevazioni mensili precedenti, con almeno due osservazioni. Una parità non dà un voto. Se mancano dati si conserva il titolare. Per la coppia si confronta ciascun segnale medio dei primi due con quello dei successivi otto.

## Il costo delle scelte

| Paniere | Proposte con esito | Cambi vincenti / accettati | Perdite evitate / occasioni perse | Δ vs mantenere | Δ vs accettare tutti | Δ vs mantenere a costo zero | Δ vs mantenere dal 2024 |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 45 | 10/25 | 11 / 9 | −0,59 | −0,36 | −0,60 | −0,58 |
| EU | 55 | 3/11 | 25 / 19 | −0,23 | +1,27 | −0,23 | −0,07 |
| TR | 46 | 7/16 | 15 / 15 | −0,81 | −0,64 | −0,80 | −0,41 |

Scarti in punti percentuali medi su tutte le proposte valutabili, rifiuti inclusi. [Dettagli e sensibilità](out/decisions.csv). Nei soli casi con tre segnali completi gli scarti contro mantenere sono −0,59 su 45 piani USA, −0,29 su 43 EU, −1,16 su 32 TR. Il primo cambio sfavorevole negli USA è IWM verso KRE il 2 febbraio 2022 (−0,26 punti), in EU IBCJ.DE verso EXV9.DE il 1° marzo (−3,92), in TR LU0292109344 verso IE00B3WJKG14 il 4 gennaio (−6,54).

[Copertura](out/coverage.csv) su 174 piani tra gennaio 2022 e ottobre 2026. Mancano titolari nella sezione in 16 casi, peso positivo in due, altri due candidati sono vietati. Delle 154 proposte ammesse, otto escono dalla misura. Ottobre 2026 non ha scadenza per USA e TR. TR ha anche due sezioni con copertura insufficiente e quattro rose incomplete. Dei 55 cambi accettati nei conti, tre non entrano nella misura a scadenza fissa. I 26 rifiuti per informazioni incomplete sui segnali comprendono 12 proposte EU e 14 TR valutabili.

[Intervalli](out/intervals.csv) su 35 mesi comuni, sincronizzati per tutti i sei contrasti economici. Le bande simultanee al 95% con 12.000 ricampionamenti a blocchi di sei mesi comprendono sempre zero. Stessa lettura a tre mesi. A dodici mesi il solo scarto TR contro il mantenimento ha anche il limite superiore negativo. Non si può inferire un danno certo nelle date future.

## Probabilità e classifiche

Brier più basso indica maggiore precisione sulla vittoria netta dello sfidante. Logistica locale ristimata a inizio trimestre, con almeno 12 esiti passati strettamente precedenti alla data di stima. [Coefficienti](out/fit.csv) · [Probabilità individuali](out/probability.csv) · [Riepilogo](out/brier.csv).

| Paniere | Mesi | Frequenza storica | Logistica base | Con i tre segnali | Costante al 50% |
|---|---:|---:|---:|---:|---:|
| USA | 32 | 0,2638 | 0,2755 | 0,2861 | 0,2500 |
| EU | 30 | 0,2424 | 0,2579 | 0,2682 | 0,2500 |
| TR | 19 | 0,2768 | 0,2314 | 0,2488 | 0,2500 |

La base usa margine lordo previsto, costo, posizione e momentum. Il modello esteso peggiora nei tre campioni locali. Soltanto 12 mesi comuni per i nove confronti, ne mancano 12 per la soglia descritta nel protocollo. Le probabilità non determinano le scelte del conto.

La [misura della coppia ORIG](out/pairs.csv) richiede dieci serie complete. Il vincolo di 64 chiusure consecutive lascia 57, 16 e 12 mesi. [ET83B](out/observed_pairs.csv), successivo alla prima lettura, usa le ultime 64 chiusure positive in 80 sedute, ultima entro cinque sedute, senza riempire i vuoti. Usa passi di sette osservazioni. Conferma e rendimento restano distinti.

| Paniere | Mesi recuperati | Coppia sopra gli altri otto con conferma | Senza conferma | Scarto medio con / senza | Con conferma senza i tre migliori |
|---|---:|---:|---:|---:|---:|
| USA | 0 | 16/27 | 19/30 | +2,37 / +1,72 | −0,39 |
| EU | 36 | 16/31 | 14/21 | +0,81 / +1,28 | +0,11 |
| TR | 32 | 12/24 | 9/20 | +2,40 / +0,20 | −0,44 |

Punti lordi per mese. In EU il vantaggio apparente nella frequenza di vittoria su 16 mesi si inverte con 52 mesi. Su TR la media dipende da pochi mesi e la mediana con conferma è −0,02. Sul [confronto dei singoli cambi](out/observed_swap.csv) si aggiungono quattro cambi EU e tre TR. Lo scarto del filtro a peso fisso rispetto a mantenere resta negativo in tutti e tre i panieri. ET83B non modifica il conto.

## Conti simulati D2

| Paniere | Cambi / ordini | CAGR UNICA | Filtro | Δ vs UNICA / F7 | Δ calo massimo¹ | Stress peggiore² | Senza i tre migliori² |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 26 / 454 | 50,30% | 47,56% | −2,74 / +0,84 | +2,59 | −4,84 | −14,00 |
| EU | 11 / 271 | 24,36% | 19,88% | −4,48 / −3,91 | −3,22 | −4,70 | −5,65 |
| TR | 18 / 419 | 43,69% | 35,22% | −8,47 / −7,11 | −1,82 | −8,44 | −9,63 |

¹ Punti contro UNICA, segno positivo se il calo è meno profondo. ² Δ CAGR in punti annui rispetto a UNICA nello stesso scenario. Stress peggiore fra i tre scenari avversi. Base dal 3 gennaio 2022 al 2 novembre 2026, 15 punti base per lato più una unità per ordine. Stress a 30 punti base, ritardo di un’apertura, congiunto con altri 10 punti base sugli stop. Prima delle imposte. Conti separati in USD per USA, EUR per EU e TR.

[142 percorsi](out/accounts.csv) comprendono tre controlli, quattro strategie e 58 omissioni. Primo requisito fallito in ciascun conto, Δ CAGR base sotto +0,50 punti. Negli USA togliere il cambio del 2 novembre 2023 da VO a PALL sposta il differenziale a +2,32 punti. Anche escludendo il solo 2 luglio 2026 si inverte il segno. EU e TR restano sotto UNICA in ogni omissione. Non introdurre eccezioni retroattive.

In account83.py gate e all usano marcatori tecnici di scelta ±1, separati dalle stime economiche. Si controllano gli ID realizzati e si applicano i vincoli del simulatore. Legacy replica il grezzo ET81 con lo stesso avvio dopo la disponibilità della correzione, greedy usa il grezzo disponibile sin dall’inizio. Both richiede maggioranza e margini lordo e netto positivi. Il differenziale annuo di questa variante è −1,98, −3,24 e −5,07 punti. Le differenze di stop, rientri, prezzi, scadenze e costi di percorso impediscono di sommare i margini statici per ottenere il CAGR.

## Tracciabilità e riproduzione

- [Protocollo ET83](https://github.com/AM1975MA/Test/commit/6ab017487ea0519f023cd98119fd1593c147ed18) · [Previsioni](https://github.com/AM1975MA/Test/commit/c38040ba0ec3eb9f02b7ff64088ae618e555f15a) · [Risultati](https://github.com/AM1975MA/Test/commit/6ca5603334c30d2358c4e173a126c6876e35f2e4) · [Protocollo ET83B](https://github.com/AM1975MA/Test/commit/79764d33ded12f06f50d6d4540d3a91f15bab7bd) · [Stime ET83B](https://github.com/AM1975MA/Test/commit/461001b3f9c65c409724ee32f9155b0b5f0e30ed).
- [Prova temporale](out/prefix.csv) con esiti alterati e quattro date di taglio su tre panieri. [36 verifiche](out/controls.csv) di ordini e saldi contro F7, UNICA e grezzo ET81. Controlli interni. Nessuna revisione indipendente.
- [Schemi vuoti per mesi nuovi](future/README.md). Verificare disponibilità e cronologia prima di qualunque emissione. Nessuna raccolta automatica. Rendimenti di prezzo, calendario D2, esposizione, leva, composizione, distribuzioni e orari esterni incompletamente certificati.
- [Impronte](outputs.sha256) dei 32 output riprodotti in un secondo ambiente di lavoro. Per la replica completa in una copia di ricerca, usare i risultati versionati ET79 e il solo archivio privato Perseo_Q_Ricerca_20261213.zip sotto inputs/ETF secondo [ET55](../et55/inputs.sha256). Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Rapporto con ReportLab 4.4.10 e Inter come in ET79. SHA-256 del PDF privato `70d90215c9994bc67fef64f14a281c784ba253960346342c9fb2145461a62e48`.

```bash
cd research/perseo_20261124/et
bash et83/replica.sh
bash et83/replica.sh full
python3 et83/report.py Perseo_ET83.pdf
```
