# HF05 · Replica e verifiche

[Rapporto](README.md) · [Manifesto dei risultati](results/SHA256SUMS) · [Versione dei calcoli](https://github.com/AM1975MA/Test/commit/3adc9a79b50af5eeac6b8af31e576e0f66a075a0)

## Riproduzione

Usare la stessa struttura di [HF04](../hf_margine/REPLICA.md), mantenendo le cartelle dei quattro esperimenti precedenti con i rispettivi risultati. Gli input privati sono Perseo_Q_Ricerca_20261213.zip con SHA-256 471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424 e Perseo_ETF_test_20261212.zip con SHA-256 a6846e5cf170bd6ec3f5075ea1a22f250fa882f7fa54dbd101680558afef18b2. Linux, Python 3.12 e dipendenze di Q, incluse NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, exchange-calendars 4.13.1, joblib 1.5.3 e Numba 0.63.1. Si riutilizzano i quantili congelati in HF01. Non servono i pesi.

Eseguire da una copia di lavoro nuova. Il comando di replica rigenera il manifesto. Confrontarlo con l’impronta pubblicata.

~~~bash
export PERSEO_Q=/dati/Q
export PERSEO_ARC=/dati/archivio
test -e "$PERSEO_ARC/inputs" || ln -s "$PERSEO_Q/inputs" "$PERSEO_ARC/inputs"
cd research/perseo_20261124/hf_valore
bash run.sh
sha256sum results/SHA256SUMS
python lettore.py
~~~

Una seconda esecuzione integrale in directory pulita ha riprodotto i 61 file di dati byte per byte. SHA-256 del manifesto 30314a734daeb83c12793d0cd93d3258f0ed6dc7b4e03b007fded7e1da53903d. Senza gli input è possibile verificare le tabelle con il comando seguente e creare il lettore con pandas e NumPy.

~~~bash
(cd results && sha256sum --quiet -c SHA256SUMS)
python lettore.py
~~~

## Dati e stime

[HF05](../../../docs/perseo/esperimenti/HF05_20261213.md) è stato registrato prima delle stime. [HF05B](../../../docs/perseo/esperimenti/HF05B_20261213.md) e [HF05C](../../../docs/perseo/esperimenti/HF05C_20261213.md) spiegano risultati già osservati. La verifica del passato resta esplorativa.

- [valore.py](valore.py) verifica le impronte di HF04, la parità delle 2.163 previsioni T2 e delle 156 probabilità per metodo. I dati dei singoli ETF terminano prima della data del piano. Le etichette richiedono rosa completa, aperture e volumi positivi agli estremi. A inizio trimestre si usano solo esiti conclusi prima di quella data. I casi a pesi uguali non definiscono una direzione.
- Per il differenziale d fra il rendimento semplice di H e quello di L e il sovrappeso a = peso di H − 0,5, il valore stimato è a × [(1 − p) G − p Ls]. p è la probabilità di d negativo. G è la media stimata nel ramo d ≥ 0, Ls la media di −d nel ramo d < 0. Il risultato effettivo è a × d. Ogni trimestre da luglio 2022 si stimano due regressioni condizionali e una diretta sul differenziale diviso per la scala storica della coppia. Al termine si ripristinano le unità originarie. Nessun trimestre richiede il ripiego su altri mercati.
- Mercati equiponderati, poi peso uniforme fra esempi dello stesso mercato. Ridge 0,50 con intercetta libera e due indicatori di mercato. Si standardizzano sul passato il margine T2 normalizzato e il suo modulo, correlazione, logaritmo del rapporto fra volatilità, logaritmo della scala storica e peso di H. Alle tre variabili Toto in logaritmi si sottrae la proiezione ponderata sui controlli prima di aggiungerle. Questo separa la parte lineare già spiegata. Le ampiezze negative sono riportate a zero. [Cronologia dei fit](results/fit.csv) · [Coefficienti](results/coeff.csv)
- Le sigle hist, base, direct, vol e mix indicano media storica, probabilità da prezzi con importi storici, stima diretta da prezzi, stima separata da prezzi e stima separata con Toto. direct_mix è la diretta con Toto, prob_only cambia solo p e size_only solo gli importi. Il prefisso pari_ nel conto indica un ritorno temporaneo al 50/50. pari_prob replica HF04 pari_vol.
- [prefissi.py](prefissi.py) ripete gli adattamenti troncando o alterando il futuro con le probabilità di monte congelate. Le 16 verifiche conservano i segnali e differiscono al massimo di 1,18 × 10⁻¹⁷ sulle quantità numeriche. I 126 controlli di cronologia del conto hanno scarto nullo.

## Metrica e conto

[punteggi.py](punteggi.py) usa come guadagno l’errore quadratico del riferimento meno quello del metodo. La riduzione relativa è il guadagno medio diviso per l’errore medio del riferimento. Le bande usano il guadagno assoluto. Bootstrap appaiato di 12.000 repliche, seme 20261212, blocchi circolari di 6 mesi, anche 3 e 12, conservando i buchi e sincronizzando le date. Quantile 95% del massimo assoluto standardizzato. Famiglie separate di 42 confronti previsivi e 51 economici sui log mensili annualizzati. Gli intervalli non si applicano direttamente agli scarti di CAGR. [Criteri previsivi](results/criteri.csv) · [Criteri economici](results/conto_criteri.csv)

[preventivo.py](preventivo.py) osserva lo stato di UNICA prima degli ordini con le ultime chiusure, la cassa e le quantità disponibili. Il costo è la differenza di spesa di entrata rispetto al piano, più una stima del ripristino a prezzi ed esposizione fermi, divisa per il patrimonio. Il beneficio netto del cambio è il valore del sovrappeso con segno opposto per l’esposizione meno tale costo. Il costo stimato è comune a tutte le varianti di valore e rimane congelato negli stress.

[isolati.py](isolati.py) divide la differenza fra i patrimoni per il valore di UNICA all’inizio della finestra. [conto05.py](conto05.py) esegue le varianti con stato autonomo, cassa infruttifera e difese native. C01 applica 15 punti base per lato più una unità per ordine, anche 30 punti base, ritardo di una seduta e combinazione con ulteriori 10 punti base sugli stop. I saldi sono prima delle imposte. I criteri di [HF04](../hf_margine/REPLICA.md) comprendono almeno +0,50 punti di CAGR contro UNICA, tenuta contro F7, negli stress, dal 2023, senza un’azione e senza i tre mesi più favorevoli, rischio e inferenza. Il contributo della rete deve essere positivo anche rispetto a pari_vol.

I 96 percorsi principali hanno 166.464 valorizzazioni e 49.090 ordini simulati. Riconciliazione da importi con segno, costi e quantità con massimo errore patrimoniale 2,92 × 10⁻¹¹ o inferiore. Le 45 verifiche su HF04 coincidono. Le anomalie di apertura, volume e minimo restano visibili in [conto_riconciliazione.csv](results/conto_riconciliazione.csv). I CSV compatti arrotondano i campi monetari dopo i controlli. I codici numerici delle posizioni sono locali alla rispettiva esportazione.

## Diagnosi successive

[attribuzione.py](attribuzione.py) scompone il risultato su otto combinazioni di probabilità, vincite e perdite e 64 combinazioni delle sei date per ogni mercato. In B_incroci il valore mask somma 1 per la probabilità da mix, 2 per il guadagno e 4 per la perdita. I contributi di Shapley mediano gli incrementi su tutti gli ordini di inserimento. Gli effetti logaritmici dei cambi isolati usano il rapporto contemporaneo fra i patrimoni. Il residuo misura la differenza fra il conto completo e la somma dei contributi isolati.

[rettificati.py](rettificati.py) usa copie temporanee, controlla il calendario, ricalcola il conto e le difese con gli stessi segnali. Q2 prudente aggiunge a D2 tredici correzioni N1 e tre sospensioni in Europa. Negli USA riusa il controllo D2 perché non ci sono altre modifiche. I 144 percorsi completi e i sei percorsi TR con la singola data isolata o omessa sono riconciliati. Stesso calendario programmato e stessi pesi di partenza. Le disponibilità delle aperture e le esecuzioni possono cambiare. L’oracolo D2 di UNICA coincide entro 4 × 10⁻¹¹. Le serie originali dei quattro conti sono già nei file conto_nav e conto_eseguiti. Le serie aggiuntive dei due scenari rettificati sono nei file C_nav e C_eseguiti. Il dettaglio di dicembre copre tutte le tre versioni.

La revisione indipendente ha ricostruito le previsioni, i segnali, le bande, le attribuzioni e i conti. Sui 150 percorsi di HF05C lo scarto massimo di CAGR è inferiore a 2,3 × 10⁻¹⁶. Restano i limiti storici di HF01, inclusa la configurazione originale di inferenza, la composizione dei panieri, la possibile sovrapposizione con il preaddestramento e la mancata certificazione di distribuzioni, cambi e disponibilità all’epoca. D2 non riaddestra la rete e non aggiorna le 84 finestre di HF01 potenzialmente interessate.
