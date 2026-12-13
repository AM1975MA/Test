# Riprodurre HF04 e HF04B

[Rapporto](README.md) · [Protocollo principale](../../../docs/perseo/esperimenti/HF04_20261213.md) · [Diagnosi successiva](../../../docs/perseo/esperimenti/HF04B_20261213.md) · [Manifesto dei risultati](results/SHA256SUMS)

## Ambiente e input

La base congelata è [HF03](https://github.com/AM1975MA/Test/tree/a874212d3d4de05c6f1fd879e9f2f3e0e68e5098/research/perseo_20261124/hf_affidabilita). Occorrono nella stessa cartella superiore hf_mensile, hf_incremento e hf_affidabilita con i risultati originali. Servono le due estrazioni degli archivi personali autorizzati nella [scheda HF01](../../../docs/perseo/esperimenti/HF01_20261213.md). Gli SHA-256 dei pacchetti Q e ETF test sono rispettivamente 471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424 e a6846e5cf170bd6ec3f5075ea1a22f250fa882f7fa54dbd101680558afef18b2. Entrambi verificati. La replica usa le previsioni della rete conservate in HF01, di cui controlla l’impronta. I pesi delle reti, i prezzi originali e gli identificativi privati non sono inclusi.

Linux e Python 3.12 con le dipendenze del file requirements.txt di Q, incluse NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, exchange-calendars 4.13.1 e joblib 1.5.3. In questa esecuzione è disponibile anche Numba 0.63.1. Matplotlib per la sola figura. Partire da una copia pulita del progetto e usare tmp e results nuove. La fase HF04B controlla le esatte impronte dei due CSV registrati nel protocollo successivo. Differenze di piattaforma o di serializzazione vanno verificate prima di riutilizzare i risultati.

~~~bash
export PERSEO_Q=/dati/Q
export PERSEO_ARC=/dati/archivio
test -e "$PERSEO_ARC/inputs" || ln -s "$PERSEO_Q/inputs" "$PERSEO_ARC/inputs"
cd research/perseo_20261124/hf_margine
bash run.sh
sha256sum results/SHA256SUMS
git diff 1f05338df490a1811552423af20c661dd1f1f482 -- results/SHA256SUMS
python grafico.py
~~~

Una replica in cartelle nuove, prima la parte principale e poi il completamento HF04B, ha restituito i 61 file di dati identici byte per byte. L’impronta del manifesto è 7f1783c4a4cecbb7064c64614ce6c88b2708882117f16bc0b95bf8f4b2a54c74. Il grafico è generato separatamente dal CSV principale. Si può verificare il contenuto pubblicato senza gli archivi eseguendo nella cartella results il comando seguente.

~~~bash
sha256sum --quiet -c SHA256SUMS
~~~

## Cronologia e costruzione delle previsioni

- [margine.py](margine.py) usa [la costruzione dati di HF03](../hf_affidabilita/previsioni.py). Abbiamo riprodotto esattamente tutte le 2.163 previsioni T2 delle rose dal secondo trimestre 2021 e le probabilità di riferimento di HF03 su 156 origini. Per ogni paniere si escludono dalle etichette le rose con prezzi o volumi mancanti agli estremi. La coppia europea già a pesi uguali nel novembre 2021 non ha direzione di sovrappeso. I 200 casi di coppia con direzione dal 2021 includono le origini di addestramento. L’indice di riga rimanda alle finestre anonime di HF01.
- Prima della decisione ricaviamo la correlazione dai 63 rendimenti semplici calcolati sulle ultime 64 chiusure comuni finite e positive. Tutte le coppie raggiungono 64 prezzi e nessuna richiede la convenzione di riserva. La correlazione viene limitata entro ±0,99. La scala di ogni linea è la radice della media dei quadrati delle volatilità a 5, 10, 21, 42, 63 osservazioni e sull’intera finestra più l’RMS esponenziale a 63, moltiplicata per radice di 21. Si aggiunge la scala mista tramite media geometrica con la distanza fra i quantili 90 e 10 di Toto divisa per 2,563103. La scala della coppia è √(XH² + XL² − 2ρ XH XL). Il fattore a 21 sedute fissa una convenzione di scala. Le finestre fino al prossimo piano possono essere più brevi.
- La previsione T2 è costruita a ogni origine applicando parametri stimati a inizio trimestre. Il secondo stadio usa esclusivamente esiti terminati prima del trimestre. 18 stime da luglio 2022, inizialmente con 14, 13 e 14 esiti per USA, Europa e TR. Un terzo del peso per conto, poi pesi uguali per mese. I controlli di prezzo di HF03 includono rendimenti, volatilità, previsioni T2 e dati del piano. Le nuove coppie di variabili sono il margine con segno e il suo modulo, poi gli stessi divisi per la scala storica e infine per la scala mista. Per ogni blocco si standardizzano i campi sul training, si rimuove la proiezione lineare ponderata sui precedenti e si verifica l’invarianza dei coefficienti precedenti con ridge 0,50 e intercetta libera. Il residuo lineare non garantisce indipendenza statistica. Probabilità limitate a [0,1].
- Nei CSV, hist è la frequenza locale, old il controllo HF03 basato sui prezzi, hf03 il precedente modello con Toto, raw aggiunge il margine al controllo prezzi, vol aggiunge la normalizzazione storica e mix anche il contributo specifico di Toto. Le probabilità emp_vol ed emp_mix contano i residui passati standardizzati sotto il confine che porterebbe il divario sotto zero. Si somma mezzo caso al numeratore e uno al denominatore. Le fasce, centrate sulla differenza T2, moltiplicano la scala attuale per il percentile 80 degli errori assoluti divisi per la scala alla loro origine, stimato localmente.
- [prefissi.py](prefissi.py) ripete gli adattamenti troncando la serie e alterando separatamente i dati futuri ai tagli annuali, al primo fit e alle date di controllo del progetto. I 46 confronti hanno uno scarto massimo di 2,23 × 10⁻¹⁶ o inferiore. Le reti a monte rimangono congelate.

## Esiti e inferenza

[Punteggi](punteggi.py) riassume la probabilità di errore con il Brier, media dei quadrati della differenza tra probabilità ed evento. Il [punteggio della fascia all’80%](https://rdrr.io/cran/scoringutils/man/interval_score.html) è la larghezza più dieci volte la distanza esterna. Il guadagno è la perdita del controllo meno quella del metodo. La percentuale è il guadagno diviso per la perdita media del controllo per 100. Le bande sono riferite al guadagno assoluto. Con omit1 e omit3 si tolgono i mesi col maggiore contributo da entrambe le serie prima di ricalcolare il rapporto. La tabella sovrappeso.csv è una scomposizione descrittiva della media lorda nei gruppi già definiti.

Griglia temporale che conserva i buchi, 45 mesi validi comuni sui 52 di stima, 51, 52 e 45 validi separatamente. Le alternative usano gli stessi pronostici dal 2023 (40 comuni), a mese intero (45) e su esiti D2 rettificati (47). D2 lascia congelati gli ingressi della rete anche se 84 finestre di HF01 ne risentirebbero. [Bootstrap appaiato](../hf_mensile/prediction.py) di 12.000 repliche con blocchi circolari di 6 mesi, anche 3 e 12, seme 20261212. Quantile 95% del massimo assoluto standardizzato con calendario sincronizzato fra conti e confronti. Famiglie distinte di 36 differenze di previsione, 51 sul conto e 27 successive sui pesi graduali. Niente inferenza con meno di 24 mesi o varianza nulla. Le correzioni coprono i confronti delle singole famiglie, senza annullare la selezione sullo storico già studiato.

## Dal piano agli ordini simulati

[Conto HF04](conto04.py) usa il motore C01 e il percorso di [HF03](../hf_affidabilita/conto03.py). Nel nome delle varianti, pari_vvol e pari_vmix richiedono anche l’assenso del controllo di prezzo precedente. La scelta vale fino al piano successivo. I criteri di [HF03](../hf_affidabilita/REPLICA.md) comprendono almeno +0,50 punti di CAGR contro UNICA, nessuna perdita contro F7, tenuta negli stress, dal 2023 e dopo la singola omissione, calo massimo peggiore di non oltre un punto, saldo log positivo senza i tre mesi più favorevoli e requisiti di inferenza. Il contributo della rete deve essere positivo anche contro la stessa regola senza rete.

[HF04B](graduato.py) applica una sola trasformazione continua già registrata. La quota relativa iniziale w diventa 0,5 + (w−0,5)(1−p) e viene applicata alla massa congiunta delle due linee. Il 3 dicembre 2024 negli USA, il 2 settembre 2025 in Europa e il 3 febbraio 2026 su TR, il conto ha una sola gamba attiva. In questi casi resta invariato. Nel file B_pesi.csv la quota native pari a 1 indica il 100% della componente attiva, corrispondente al 50% del capitale in quei casi. Le 45 finestre comuni comprendono 44 piani effettivamente modificabili per conto. Il contributo lordo teorico per finestra fra due regole graduali è la differenza di peso relativo moltiplicata per il divario realizzato. Vale zero senza due posizioni. Le somme di questi effetti non sono rendimenti composti.

Si parte da 10.000 USD negli USA e 10.000 EUR per ciascun altro conto nel 2020, stato ereditato nel 2022, cassa a rendimento zero. Per lato 15 punti base più 1 per ordine, stress con 30 punti base, ritardo di una seduta, combinazione con ulteriori 10 punti base sugli stop. Periodo principale dal 3 gennaio 2022 al 2 novembre 2026. CAGR e massimi ribassi sono decimali nei CSV. Un delta_dd positivo corrisponde a un ribasso meno profondo. Le bande del conto riguardano scarti dei rendimenti logaritmici mensili annualizzati. Gli ordini e i conti pubblicati sono anonimizzati e arrotondati a sei decimali.

| Controllo | HF04 | HF04B |
|---|---:|---:|
| Percorsi inclusi i riferimenti ripetuti | 96 | 60 |
| Eseguiti simulati | 49.090 | 30.952 |
| Valorizzazioni | 166.464 | 104.040 |
| Controlli temporali del conto | 126 | 72 |
| Massimo scarto di riconciliazione del patrimonio | 2,91 × 10⁻¹¹ | 2,91 × 10⁻¹¹ |

HF04 include 237 omissioni individuali. Il file conto_marginali.csv contiene la sola intestazione perché non esistono decisioni discordanti fra V e M. HF04B è una diagnosi senza omissioni individuali, esclusa dalla promozione. I contatori di controllo aggregati sui percorsi ripetuti indicano rispettivamente 98 e 62 giornate con blocco, 832 e 520 osservazioni di posizioni senza apertura aggiornata, 96 e 60 segnalazioni di volume, altrettanti minimi assenti e 16 e 10 minimi superiori all’apertura. Restano i limiti relativi a composizione storica, cambi, distribuzioni, negoziabilità, date di revisione dei prezzi e preaddestramento di Toto descritti in HF01–03.

[Controlli finali](verifica.py) e revisione indipendente. Il revisore ha ricostruito le 2.163 previsioni T2, le 1.248 probabilità, le 468 semiampiezze, i 1.044 segnali e le bande statistiche. Ha confrontato eseguiti e serie di patrimonio, rieseguito i 36 percorsi modificati di HF04B e verificato le 135 differenze lorde fra pesi. I controlli sono svolti sugli stessi archivi e non costituiscono una validazione futura.
