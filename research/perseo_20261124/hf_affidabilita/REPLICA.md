# Replicare HF03 e HF03B

[Rapporto](README.md) · [Protocollo iniziale](../../../docs/perseo/esperimenti/HF03_20261213.md) · [Controprove successive](../../../docs/perseo/esperimenti/HF03B_20261213.md) · [Manifesto dei risultati](results/SHA256SUMS)

## Due modi di consultare il lavoro

Il [lettore storico](Perseo_HF03.html) è autonomo. La [generazione](monitor.py) usa soltanto le tabelle pubblicate e la libreria standard di Python. Il lettore mostra 156 decisioni di paniere e 312 coppie di fasce per singolo ETF. Il numero di riga rimanda alla finestra anonima di HF01 e cambia fra mesi. La data di origine e la data di chiusura dell’esito sono distinte. Le previsioni visualizzate sono ricostruzioni storiche. La vista non si collega a mercati, conti o sistemi di esecuzione.

~~~bash
cd research/perseo_20261124/hf_affidabilita
(cd results && sha256sum --quiet -c SHA256SUMS)
python monitor.py
node check_monitor.cjs
~~~

Lo script Node controlla la logica del lettore con un documento simulato, compresi la navigazione sui 52 mesi, i 45 esiti comuni, il ripristino degli esiti nascosti e la posizione delle barre. Non verifica la resa grafica sui diversi dispositivi.

## Replica integrale

Usare una copia di lavoro pulita, mantenendo accanto a questa cartella [HF01](../hf_mensile/REPLICA.md) e [HF02](../hf_incremento/REPLICA.md) con i risultati originali. Servono gli archivi di ricerca autorizzati identificati nella [scheda HF01](../../../docs/perseo/esperimenti/HF01_20261213.md). I dati originali e i pesi delle reti non vengono distribuiti. Linux con Python 3.12 nell’ambiente HF02, compresi NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, exchange-calendars 4.13.1 e joblib 1.5.3. Non occorre rieseguire la rete. Le previsioni HF01 congelate hanno SHA-256 028d12c8f5734751a26179904cfedc8b4b6347c611c48a2dee842fbc307de116.

Eseguire da questa cartella con tmp e results nuove. La procedura genera un manifesto per il nuovo calcolo. Confrontarlo con l’originale della revisione dei risultati. Le piattaforme di calcolo e compressione possono influenzare le ultime cifre o le impronte.

~~~bash
export PERSEO_Q=/dati/Q
export PERSEO_ARC=/dati/archivio
test -e "$PERSEO_ARC/inputs" || ln -s "$PERSEO_Q/inputs" "$PERSEO_ARC/inputs"
bash run.sh
sha256sum results/SHA256SUMS
git diff 1ed0de98e0c234638fead6a2a4abb5bbb47dd583 -- results/SHA256SUMS
~~~

La seconda esecuzione con cartelle vuote ha riprodotto tutti i 51 file byte per byte. L’impronta del manifesto è 5bd52e5086a047dd82b2de91edc5f8848a2a47bb541ecefbdeeea158cffa4e7b.

## Sequenza dei dati e delle stime

1. [Controlli HF01](../hf_mensile/controls.py) ricostruisce F7 e UNICA nei quattro scenari. [Preparazione HF02](../hf_incremento/fit02.py) controlla il manifesto, la corrispondenza delle 2.640 finestre di ingresso e l’allineamento dei dati del piano. I prezzi fino alla vigilia possono essere più recenti della formazione di ORIG. Il controllo prezzi ha accesso alla stessa vigilia della rete. Si usano al massimo 256 chiusure finite e positive. Eventuali discontinuità possono escludere sedute.
2. [Previsioni](previsioni.py) ricostruisce T2 dal secondo trimestre 2021 usando gli esiti completi dal 2020 con termine strettamente precedente al trimestre. Prima stima con 14, 12 e 12 origini per USA, Europa e TR. Il livello è la media fra stima locale e comune. La parte relativa mantiene la penalità 0,10. Sono 23 stime trimestrali. Dal 2022 tutte le 1.869 previsioni T2 coincidono esattamente con HF02.
3. Il secondo stadio apprende esclusivamente dagli errori delle previsioni T2 emesse cronologicamente. Nel primo semestre 2022 sono disponibili solo gli allarmi grezzi. Da luglio 2022 si hanno 14 esiti per paniere, poi 18 stime trimestrali fino a ottobre 2026. La coppia europea del 1° novembre 2021 è già a pesi uguali. I divari orientati sono posti a zero e quel caso è escluso solo dall’addestramento sul fallimento del sovrappeso, con 13 esiti alla prima stima. [Primo stadio](results/fit_first.csv) · [Secondo stadio](results/fit_second.csv)
4. Ogni conto pesa un terzo, poi i mesi e le righe hanno peso uniforme nel proprio gruppo. La regressione ridge usa penalità 0,50, intercetta libera, indicatori USA ed Europa con TR riferimento. Standardizzazione e proiezioni lineari sono ponderate e stimate solo sul passato. La correlazione residua lineare nel training è verificata con prodotti scalari entro 10⁻¹⁰. La componente spiegabile dai controlli viene sottratta ai segnali Toto e il codice verifica l’invarianza dei coefficienti di base. Questo controllo non esclude dipendenze non lineari. Le probabilità sono limitate a [0,1] e le stime di errore assoluto a valori non negativi.
5. Il modello di prezzo usa rendimenti a 21 e 63 osservazioni, volatilità a 5, 10, 21, 42, 63 e sull’intera finestra, media quadratica esponenziale a 63 con decadimento 0,94 e movimenti assoluti medi a 21 e 63. Per il mese si includono le medie sui dieci, dispersione della volatilità a 63, valore assoluto medio e dispersione delle previsioni T2, peso massimo e divario di volatilità fra le due linee. Toto aggiunge media e dispersione delle ampiezze sui dieci, media e divario orientato sui titolari. Per singolo ETF si usano anche previsione T2, suo valore assoluto, posizione e peso. Qui si aggiunge solo l’ampiezza individuale.
6. Gli esiti fra aperture richiedono dati di prezzo e volume positivi e completi agli estremi della rosa. L’orizzonte principale arriva al piano F7 successivo. Sui 52 mesi di previsione del secondo stadio ne risultano validi 51 USA, 52 Europa e 45 TR, di cui 45 comuni. Si ripete il confronto dal 2023 (40 comuni), fino al mese seguente (45) e con esiti D2 rettificati a stime congelate (47). Le rettifiche cambierebbero anche [84 ingressi](../hf_incremento/results/ingressi_D2.csv) della rete. La prova D2 misura solo l’effetto sugli esiti. Si mantengono i tre ripieghi di classifica europei da agosto a ottobre 2026.
7. [Valutazione](valutazione.py) usa otto obiettivi per mese e tre per linea. L’errore relativo sottrae la media dei dieci all’errore con segno prima del valore assoluto. L’eccesso sottrae il valore assoluto del rendimento realizzato all’errore assoluto T2. Si aggregano le perdite prima per data. Nel file principale, gain è la perdita del controllo meno quella del metodo, pct è 100 volte il rapporto fra il guadagno medio e la perdita media del controllo. Le bande lo e hi sono sulla differenza assoluta. Per omit1 e omit3 si ricalcolano numeratore e denominatore sugli stessi mesi residui, tolti quelli di contributo maggiore.

## Fasce predittive e inferenza

La semiampiezza è la scala corrente moltiplicata per il percentile 80 degli errori assoluti T2 passati divisi per la scala storica corrispondente. Si calibra per paniere e trimestre. Il [punteggio di intervallo](https://rdrr.io/cran/scoringutils/man/interval_score.html) è la larghezza più dieci volte la distanza esterna su ciascuna osservazione. Il punteggio diminuisce quando migliora il compromesso tra copertura e precisione.

In HF03 le scale sono costante, volatilità 63, ampiezza Toto e media geometrica delle ultime due. In [HF03B](fasce.py) la scala di confronto è la radice della media dei quadrati delle sei deviazioni storiche e della misura esponenziale. La combinazione è la radice del prodotto fra scala di confronto e ampiezza Toto. Calibrazioni indipendenti per i dieci e per i due titolari. Ogni riga del [file di previsione](results/B_previsioni.csv.xz) conserva le semiampiezze, la previsione T2 e l’ultima data di esito di addestramento. Le colonne below e above misurano le violazioni sotto e sopra la fascia.

[Bootstrap](../hf_mensile/prediction.py) circolare appaiato sull’asse di calendario, preservando i buchi e sincronizzando i mercati. 12.000 repliche con seme 20261212, blocco principale di sei mesi e controlli a tre e dodici. Quantile 95% del massimo assoluto standardizzato. Famiglie distinte di 84 differenze predittive, 45 economiche e 12 successive sulle fasce. Le sensibilità ripetono il calcolo separatamente. Sotto 24 mesi o con varianza nulla si sospende il giudizio. Le bande statistiche misurano l’incertezza del confronto fra metodi. Le fasce all’80% riguardano il possibile rendimento di un ETF.

## Contabilità e controlli di integrità

[Conto](conto03.py) mantiene lo stato maturato dal 2020 con capitale iniziale di 10.000 USD per gli USA e 10.000 EUR per ciascun altro conto. Prezzi storici, cassa a rendimento zero e difese native. La simulazione non certifica dividendi, cambi o negoziabilità storica. Base con 15 punti base per lato più 1 per ordine, stress con 30, ritardo di una seduta, combinazione con ulteriori 10 punti base sugli stop. Risultati prima delle imposte. Finestra principale dal 3 gennaio 2022 al 2 novembre 2026. Confronti anche su tutto lo storico, dal luglio 2022 e dal 2023.

Le due varianti di ogni regola sono alternative. Le riduzioni di esposizione mantengono i pesi relativi, il ritorno al 50/50 richiede entrambe le posizioni. Le decisioni decadono al successivo piano F7. Le bande economiche sono sulla differenza dei log rendimenti mensili annualizzati. Gli scarti di CAGR in conto_confronti sono decimali, da moltiplicare per 100 per ottenere i punti percentuali. Un delta_dd positivo corrisponde a un calo massimo meno profondo. Le maggiori tre contribuzioni di mese in log_no3 sono distinte dalle omissioni di singole decisioni che richiedono una nuova simulazione.

Il criterio economico richiede almeno +0,50 punti di CAGR rispetto a UNICA, nessuna perdita di CAGR rispetto a F7, nessun regresso rispetto a UNICA negli stress, dal 2023 o omettendo una decisione, peggioramento del calo massimo entro un punto, saldo logaritmico positivo senza i tre mesi migliori e vantaggio rispetto alla stessa regola senza rete. Sono necessari anche gli intervalli previsti dal protocollo e il superamento congiunto nei tre panieri.

- [Prefissi predittivi](results/prefissi.csv) con 46 confronti e perturbazioni, scarto massimo 1,67 × 10⁻¹⁶. [Conti](results/conto_prefissi.csv) con 126 controlli temporali, [parità](results/conto_parita.csv) con 24 confronti e [212 omissioni](results/conto_omissioni.csv).
- [Riconciliazione](results/conto_riconciliazione.csv) di 96 percorsi con 49.090 ordini simulati e 166.464 righe giornaliere. Scarto massimo sulla NAV nel controllo interno di 2,91 × 10⁻¹¹. Gli indicatori nativi registrano 98 giornate con blocco, 832 osservazioni su posizioni senza apertura aggiornata, 96 segnalazioni di volume, 96 minimi assenti e 16 minimi superiori all’apertura. Sono somme su percorsi ripetuti, con gli stessi dati anche nei controlli. Le tabelle di conto pubblicano importi arrotondati a sei decimali e identificativi anonimi per mercato.
- [Attribuzione](attribuzione.py) a posteriori per tutte le combinazioni dei cambiamenti di decisione. La maschera zero applica sempre il controllo prezzi, quella completa applica tutte le scelte con Toto. Per ogni data si media il suo contributo marginale sui possibili ordinamenti delle decisioni. La somma restituisce il divario di CAGR fra gli estremi. I 100 sottoinsiemi sono simulazioni dipendenti, senza valore di campione futuro.
- [Verifica dei risultati](verifica.py) e revisione indipendente del progetto. Il revisore ha ricostruito le stime e le bande principali, i 96 percorsi e, per HF03B, le 5.616 semiampiezze, le 36 bande sui tre blocchi e i 100 percorsi. Gli estremi del confronto sui pesi coincidono e lo scarto massimo sui contributi ricostruiti per permutazione è inferiore a 1,5 × 10⁻¹⁶. La revisione usa gli stessi dati e non costituisce una prova prospettica.
