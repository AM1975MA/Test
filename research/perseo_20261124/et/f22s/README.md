# F22S · Come capire se conviene sostituire un ETF

30 dicembre 2026 · [Piano depositato prima del calcolo](https://github.com/AM1975MA/Test/blob/19a9435487a7c6e643a37cf410aff81ccbc59776/research/perseo_20261124/et/f22s/PIANO.md) · [F22 e riferimento](../f22/README.md) · [Ipotesi di partenza](https://github.com/AM1975MA/Test/blob/e3bfcf061ef8b9fc77617cd9a667f649c203d140/docs/perseo/REGISTRO.md#lettura-del-registro)

**Decisione.** Nessuna delle quattro famiglie di indicatori della coppia, da sola o insieme alle altre, migliora in modo robusto la stima del beneficio netto di cambiare ETF. F13 Z resta il riferimento. La domanda più utile per il prossimo modello è come riconoscere in anticipo la differenza tra un piccolo guadagno e un rialzo a cui sarebbe costoso rinunciare.

Questo è un controllo predittivo degli episodi di F22. Non avvia F23, non modifica i portafogli e non interviene nella prova separata [Alfy 01L](https://github.com/AM1975MA/Test/blob/f8986b281bdc7c7aa6a701541812830c2590d23e/research/perseo_20261124/et/alfy/l01/PIANO.md). Le date erano già note alla ricerca. Si usa il massimo storico disponibile dei conti di F22, da gennaio 2020 a ottobre 2026. Non si aggiungono date indipendenti.

## Il vantaggio cambia molto fra periodi

A parità di situazione simulata sul conto g, B è il patrimonio del ramo con cambio intero meno quello del ramo che si astiene temporaneamente, diviso per il capitale di vigilia e moltiplicato per 10.000. Esito alla decima apertura successiva. Lo spostamento riguarda il piano attivo e può interessare più strumenti. L'attesa dura al massimo cinque aste con le stesse difese e regole successive. I costi sono già inclusi. Il segno positivo favorisce il cambio. Un punto base (pb) è 0,01% del conto. Sono medie di episodi che possono sovrapporsi e non rendimenti di portafoglio concatenabili.

| TR, una seduta di ritardo | Esiti con previsione | Cambio migliore | B medio | Mediana | Se utile, guadagno medio | Se dannoso, perdita media |
|---|---:|---:|---:|---:|---:|---:|
| Storico intero | 66 | 32 | +29,69 pb | −1,21 pb | +165,25 pb | −97,91 pb |
| 2022–24 | 42 | 20 | +18,28 pb | −1,21 pb | +130,62 pb | −83,85 pb |
| 22 mesi ordinari TR | 25 | 9 | −19,81 pb | −17,30 pb | +112,43 pb | −94,20 pb |
| Fuori dal triennio | 24 | 12 | +49,65 pb | −5,07 pb | +222,98 pb | −123,68 pb |

[Dettaglio delle code](code.csv). Analisi descrittiva aggiunta dopo la prima lettura degli errori. I 22 ordinari vanno da gennaio 2022 a novembre 2023 con esclusione a consuntivo di luglio 2022 in base a H. Le finestre sono assegnate al mese dell'asta, l'esito può cadere nel mese successivo. Omettendo a posteriori i tre maggiori vantaggi rimangono +5,08 pb sull'intero storico e −6,13 nel triennio. Togliendo simmetricamente tre per lato restano +28,13 e +20,38 pb. Il cambio al 50% è la migliore delle tre alternative in 6 casi su 66. La sua differenza mediana rispetto all'interpolazione lineare dei due estremi è −1,88 pb. Questi esiti non individuano anticipatamente i casi favorevoli.

## Quali informazioni hanno migliorato le stime?

I 26 ingressi originari di F22 comprendono già rendimenti a 1, 5, 21 e 63 sedute di ciascun ETF, indice e differenziale, oltre a importi, liquidità, costi e stato. Per ciascun esperimento il confronto aggiunge solo le colonne indicate. Il risultato è la riduzione percentuale dell'errore quadratico medio sul differenziale netto di patrimonio, pari a 100 × (1 − MSE nuovo / MSE riferimento). Un valore positivo è un miglioramento.

| Informazioni aggiunte | TR 82 mesi | TR 2022–24 | TR 22 ordinari | TR 82 mesi, ritardo due | Metà che battono F22 e media su 90 |
|---|---:|---:|---:|---:|---:|
| Movimento relativo normalizzato | +0,23% | −0,15% | +0,41% | −2,28% | 7 |
| Differenziale depurato dall'indice | −0,15% | −0,32% | −0,21% | −1,15% | 9 |
| Continuità e concentrazione | −0,01% | −0,03% | −0,01% | ≈0% | 5 |
| Volatilità relativa e sua variazione | −0,21% | −0,48% | ≈0% | −0,79% | 7 |
| Tutte insieme | −0,21% | −1,03% | +0,03% | −0,37% | 8 |

Salvo indicazione diversa si usa c1. Le metà sono correlate. [Cataloghi e ritardi](cataloghi.csv) · [Panieri](panieri.csv) · [Bande simultanee](bande.csv) · [Controllo dei riferimenti](riscontro.csv).

1. **Scala.** In TR la riduzione di 0,23% ha banda simultanea al 95% da −0,86% a +1,32% con blocchi di sei mesi. Tutte le bande includono zero a 3, 6 e 12 mesi. Su 53 episodi senza sovrapposizione il risultato è −0,26%. L'errore assoluto medio passa da 144,48 a 145,04 pb. Sul cambio a metà l'errore quadratico cresce dello 0,52%. La regola P cambia due decisioni con +4,06 pb medi sui 66 eventi, ma a due sedute perde 7,74 pb rispetto a P.
2. **Residuo.** Riduce lievemente l'errore in USA c1 (+0,07%), peggiora TR ed EU. Il modello non identifica così un vantaggio affidabile dell'esposizione specifica.
3. **Continuità.** Nessuna variazione di decisione P nei tre cataloghi ai due ritardi. Due riassunti del percorso non risolvono la selezione.
4. **Rischio.** L'errore diminuisce in EU c1 (+0,42%), aumenta in TR e USA. Stimare la dispersione per dimensionare il rischio resta una domanda diversa.
5. **Combinazione.** L'errore peggiora nei tre cataloghi c1, in USA dello 0,27% e in EU dell'1,34%. Sulle 30 metà TR migliora in 18 rispetto a F22, ma solo in tre rispetto anche alla media. La regola P cambia 3 scelte su 66 e il vantaggio su P è +8,99 pb medi, che diventano −5,24 pb con due sedute di ritardo. Nessuna ricalibrazione delle soglie P in questa diagnosi.

Su TR c1 dopo l'avvio restano 66 dei 78 episodi originali. La radice dell'errore quadratico medio è 207,29 pb con la media storica degli esiti maturi, 211,95 con F22 e 211,71 con Scala. F22 ha il 4,54% di errore quadratico in più della media. Correlazione fra stima ed esito −0,007. La media da sola riduce l'errore rispetto a F22 in 65 metà su 90, ma l'azione basata sulla media supera P solo in 39. In calma restano 51 dei 58 eventi iniziali. Su questi 51 la correlazione è +0,007 e Scala cambia una scelta, con −0,89 pb medi. Nei 32 casi calmi del triennio F22 riduce l'errore del 10,33% rispetto alla media, ma neppure qui migliora aggiungendo le nuove colonne. La media non è una strategia da adottare.

## Informazione da cercare ora

**Prima priorità.** Misurare quanto è ampio e condiviso il vantaggio del gruppo candidato. Su ogni data ricostruire gruppi di esposizioni distinte, escludendo dal calcolo i due ETF e i loro cloni. Da rendimenti a cinque sedute delle famiglie calcolare la distanza fra il 75° e il 25° percentile e la frazione di strumenti che batte il benchmark in ciascun gruppo. L'indice può restare fermo sia quando tutti sono fermi sia quando gruppi interi prendono direzioni opposte. Usare la dispersione come condizione di opportunità e la differenza di partecipazione come informazione direzionale. Controllare i gruppi poco numerosi. Se si dispone delle composizioni storiche datate, misurare la quota di portafoglio realmente diversa come metà della somma degli scarti assoluti dei pesi sottostanti.

**Seconda priorità.** Cercare contributi distinti dai prezzi dei due ETF. Per settori economicamente legati, misurare la parte del movimento dei settori collegati rimasta senza risposta nel gruppo candidato, stimando legami e ritardi solo sul passato. L04P6 non aveva trovato un anticipatore stabile della maggioranza. La domanda qui riguarda il beneficio relativo di una sostituzione. Con serie datate di quote in circolazione, patrimonio e NAV, separare i flussi inattesi da quelli spiegati da prezzi e arbitraggio. Non usare il volume scambiato come se fosse creazione di quote. Rispettare orari, pubblicazione, valuta, proventi, operazioni sul capitale e revisioni. Dati non verificati per questa prova.

**Apprendimento.** Separare la probabilità di un vantaggio dalla sua dimensione. Se p è la probabilità di guadagnare, G e L le grandezze medie positive di guadagno e perdita, il premio netto atteso è pG − (1−p)L in assenza di pareggi. In presenza di pareggi usare le probabilità positive e negative distinte. Confrontare ciascuna quota contro l'attesa, trattenendo una stima diretta regolarizzata come controllo. Stimare separatamente il beneficio iniziale e la continuazione fra la quinta e la ventunesima seduta, oltre alla differenza di profondità e durata sotto i massimi. In un campione piccolo, condividere informazione tra famiglie e ridurre verso la media le stime meno precise. Valutare contributo fuori campione, costo delle occasioni perse e perdita massima a parità di rischio, capitale e numero di cambi. I dati della sezione precedente sono descrittivi e non fissano una soglia di ingresso.

**Riferimenti di ricerca.** [S01 Gong e Müller](https://portal.fis.tum.de/en/publications/on-the-predictability-of-etf-returns-with-technical-predictors/) sul trasferimento di segnali tecnici, [S07 Rapach e altri](https://ink.library.smu.edu.sg/lkcsb_research/7672/) per i ritardi tra settori, [S15 Brown e altri](https://doi.org/10.1093/rof/rfaa027) per l'arbitraggio, [S16 Xu e altri](https://doi.org/10.1111/fima.12396) per i flussi inattesi. I mercati, le finestre e gli obiettivi degli studi differiscono da quelli di Perseo. Queste ipotesi non sono risultati di F22S.

## Replica e controlli

Dalla radice della [replica F22](../f22/REPLICA.md) con f22, sim22, sim8, sim3 e f22s. Perseo_F22.zip privato ha impronta SHA-256 599b0deb842da4765f49e033fd6aeac517d26a8c4122db9a9a66d759c245b28b. Dall'archivio usare sim22 e f22, per sim8 e sim3 seguire il ripristino degli ingressi F22. Python 3.12, NumPy e pandas. I dati restano privati.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c f22s/origini.sha256
grep -E '_fit.npz$' f22/privati.sha256 | grep ' sim22/' | sha256sum --quiet -c -
python3 f22s/diagnosi.py
python3 f22s/controllo.py
python3 f22s/asimmetria.py
```

[Implementazione](diagnosi.py) con 186 campioni distinti (3 aree × 31 composizioni × 2 ritardi), 12 esiti iniziali minimi etichettati e 5 sedute di separazione, selezione mensile interna alle sole previsioni mature, prefissi 24, 36, 47, 48, 60 e 72. [Riscontro separato](controllo.py) delle medie storiche, dei rami e degli errori di base su 36 combinazioni, senza importare lo stimatore. [Lettura successiva](asimmetria.py) di segni ed estremi. Lo stesso autore ha eseguito i controlli. La contabilità e la disponibilità degli strumenti ereditano i limiti di F22. Le bande usano perdite appaiate già emesse e non ricostruiscono una storia di stime su ciascun campione. Una grafica patrimoniale nuova richiederebbe una simulazione dei conti completi. Rimangono valide le curve logaritmiche di F22.
