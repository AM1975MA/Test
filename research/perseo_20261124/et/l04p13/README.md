# L04P13 · Un ETF anticipa il resto del gruppo?

24 dicembre 2026 · [Piano preregistrato](https://github.com/AM1975MA/Test/blob/74b3e70bebaa01ee9f4e544a497cedcf18871f5d/research/perseo_20261124/et/l04p13/PIANO.md) · [Codice di stima](https://github.com/AM1975MA/Test/tree/afbdcd7299134f4c9fc3bf1b524b9c7dc7504c84/research/perseo_20261124/et/l04p13)

**Non integrare il criterio in L04.** Su Trade Republic manca una prova che la famiglia selezionata anticipi il gruppo. A 20 sedute le probabilità migliorano in media, ma il modello dà quasi sempre la stessa risposta. L04P12 sceglieva le famiglie con la PCA. Qui le sceglie il ritardo osservato in due blocchi. I destinatari cambiano tra le prove, quindi si confrontano i modelli solo all'interno di L04P13.

## 1. L'anticipo persiste?

Dalle 148 settimane di gennaio 2024–ottobre 2026, TR ha 9.672 osservazioni gruppo-settimana con almeno quattro famiglie. Di queste 9.607 hanno almeno due candidati valutabili e 3.051 superano il filtro (31,5% del totale). USA 193 su 712 in 109 settimane attive, EU 628 su 1.359 in 148. L'assenza di un leader comporta astensione. I confronti sono condizionati alla selezione. Non rappresentano tutti gli ETF del catalogo.

La tabella misura la differenza tra il prodotto dei residui standardizzati del leader oggi e del resto domani e due controlli. Il primo scambia i ruoli, il secondo media le altre famiglie valutabili come potenziali leader. Valori positivi favoriscono l'ipotesi. Le unità sono adimensionali. Le parentesi riportano bande esplorative al 99% con blocchi di sei mesi.

| TR, seduta successiva | Contro rapporto inverso | Contro altre famiglie |
|---|---:|---:|
| Chiusura–chiusura | −0,0025 [−0,0456, +0,0339] | −0,0053 [−0,0446, +0,0260] |
| Dopo l'apertura | −0,0111 [−0,0593, +0,0313] | +0,0001 [−0,0257, +0,0204] |

Nessuna evidenza solida di recupero del gruppo né di inversione del leader dopo l'apertura. Negli USA emerge un indizio da chiusura a chiusura contro le altre famiglie (+0,1170). Il confronto inverso comprende zero con blocchi di tre mesi. Dopo l'apertura entrambi comprendono zero. In EU nessuna conferma robusta. Il file diagnosis.csv distingue cc (chiusure), oc (da apertura) e gap (differenza fra i prodotti, contributo preapertura stimato). Non è un rendimento. La stima del mercato usa le linee disponibili per ciascun intervallo.

## 2. Migliora il segno da apertura successiva?

B è il modello con mercato e resto del gruppo. G aggiunge i divari grezzi. T aggiunge le informazioni temporali. L'accuratezza bilanciata (BA) è la media dei richiami per rialzi e ribassi alla soglia 0,50. Il guadagno Brier è l'errore quadratico medio G meno quello T, positivo se T migliora. Dati del catalogo TR, con la stessa popolazione nei tre modelli. Ultima colonna riferita solo alla sensibilità sui panieri.

| Sedute | Validi | BA B | BA G | BA T | Guadagno Brier | Banda 99% a 6 mesi | Panieri positivi |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2.979 | 52,80% | 52,56% | 52,40% | +0,000091 | [−0,000250, +0,000473] | 65/90 |
| 2 | 2.888 | 54,50% | 53,65% | 52,63% | −0,000252 | [−0,000568, +0,000015] | 2/90 |
| 5 | 2.668 | 49,28% | 49,49% | 50,22% | +0,000075 | [−0,001272, +0,001583] | 42/90 |
| 10 | 2.400 | 50,13% | 50,13% | 49,68% | +0,000344 | [−0,000313, +0,000968] | 82/90 |
| 20 | 2.060 | 50,00% | 49,95% | 49,95% | +0,001172 | [−0,000408, +0,002402] | 86/90 |

**Controllo a 20 sedute.** Su 2.060 osservazioni valide in 144 settimane T prevede 2.059 rialzi e un ribasso. Nessuno degli 808 ribassi è identificato. I conteggi sono semplici, le metriche assegnano pari peso alle settimane. Brier G 0,23797 e T 0,23680. AUC da 0,5030 a 0,5314. Il vantaggio resta positivo togliendo ciascun anno e supera spesso la permutazione entro data (p nominale 0,010 su 200 permutazioni). Entrambe le bande temporali includono zero. Scomposizione descrittiva successiva al piano in breakdown.csv mediante identità della media dei quadrati. Del guadagno +0,001172, +0,000623 riguarda la media settimanale degli errori e +0,000549 la dispersione entro settimana. Questi risultati non dimostrano capacità di selezione.

## 3. Tiene fuori TR e al netto del mercato?

A 20 sedute USA −0,001780 (6/90) ed EU +0,000786 (60/90). Nessun orizzonte soddisfa i criteri congiunti. Sul segno rispetto al mercato, TR a 20 sedute peggiora di 0,001738 contro G, con entrambe le bande del guadagno sotto zero (sei mesi da −0,003185 a −0,000457). Confronto secondario. Questa evidenza sconsiglia di usare il segnale per riordinare gli ETF. Il vantaggio assoluto non stabilisce un meccanismo causale.

I 90 panieri per area usano gli stessi segnali e bersagli del catalogo con l'ultima rosa P10 disponibile. Ogni osservazione pesa in proporzione alla quota dei destinatari presenti e richiede almeno una linea leader presente. Le rose si sovrappongono. Queste sono sensibilità, non 90 repliche indipendenti né portafogli ricalcolati. Nessun CAGR, ordine o modifica a UNICA, S, F7, ORIG. Riaprire solo con nuova evidenza temporale, per esempio dati sincronizzati di apertura e chiusura su nuove date, prima di modificare soglie.

## Metodo, controlli e replica

- Pannelli EQ17 di TR, USA ed EU. Prezzi e volumi positivi, filtro sui log-rendimenti giornalieri oltre 0,35 in valore assoluto per le serie storiche. Cluster mensili complete linkage su 126 sedute precedenti, almeno 110 valide, correlazioni minime 0,80 e 0,995 per famiglie. Ogni settimana servono 30 rendimenti recenti completi. Famiglie statistiche definite per correlazione, con peso uguale, senza garanzia sull'identità economica dei sottostanti.
- Due finestre di 126 sedute concluse prima del mese. Almeno 100 coppie valide in ciascuna. Regressione sul mercato escluso l'intero gruppo originario, media del resto su almeno due famiglie disponibili. Correlazione diretta positiva e superiore all'inversa in entrambe, massimo del peggiore scarto. Pesi e coefficienti stimati con dati passati sulle linee ancora valide. Famiglia leader integralmente esclusa dai destinatari. Modello B con rendimenti a 1/5/10/20, volatilità del resto a 20 e log del numero famiglie. T aggiunge residui di leader e resto a 1 e 5, scarto minimo e interazioni al modello G.
- Ridge annidato, storico dal 2020 (TR da marzo), validazione dal 2022, rinnovo mensile, soli esiti maturi. Esclusi esiti nulli, mancanti o non maturi. Nessun riempimento di prezzi. Il controllo storico di disponibilità può selezionare gruppi più liquidi. Previsioni congelate prima della valutazione. Bootstrap circolare mensile a blocchi di 3 e 6 mesi, 10.000 repliche, livello 99% per i cinque orizzonti del primario. In bands.csv gain = G−T, gainbase = B−T, rawbase = B−G. y assoluto, res relativo. I controlli secondari non correggono tutte le esplorazioni passate.
- Audit locale sui limiti di train e validazione, famiglie ricostruite per tutte le 3.872 osservazioni esterne selezionate e 16.858 rendimenti ricalcolati. Storico retrospettivo già esplorato. Manca una verifica indipendente su dati nuovi.

Dalla cartella che contiene p13, estrarre pannelli/*.npz da Perseo_EQ17_dati.zip e priv2/*.npz da Perseo_L04P10.zip. Le impronte sono in input.sha256 e prior.sha256. Gli archivi originali rimangono privati. Conservare una copia di locked.sha256 per confronto prima di rigenerare. Dipendenze in versions.txt.

```bash
python p13/run.py
python p13/score.py
sha256sum -c p13/locked.sha256
PYTHONPATH=p13 python -c "import score; score.score()"
python p13/audit.py
python p13/diagnosis.py
python p13/check.py
```
