# Perseo · ET159 A–E · 19 dicembre 2026

**Il vantaggio dell'integrale semplice rispetto al rendimento finale dipende dal modello e dal mercato.** Cinque dei nove confronti principali favoriscono l'area. Nessuno esclude lo zero. Il boosting sull'area logaritmica merita una verifica separata. Il segno resta difficile da prevedere per l'intero universo.

[Protocollo](https://github.com/AM1975MA/Test/blob/d0c5485829414acbd5c81a9890cfb2b47d03ba25/docs/perseo/esperimenti/2026-12-19_ET159ABCDE_v1.md) · [Impronte delle previsioni prima della misura](https://github.com/AM1975MA/Test/blob/8cf57ae3d294eba1341bf9fe2465cf162732d138/research/perseo_20261124/et/et159/locked.sha256)

## A · Percorsi e copertura

Per ogni ETF del piano P01 di ET119, il rendimento giornaliero cumulato R è la chiusura divisa per l'apertura d'ingresso meno uno. A è la media di R fino alla chiusura precedente il rinnovo. Un rialzo anticipato persistente pesa di più. F è il rendimento fra le due aperture. Il segno di A descrive il saldo delle aree sopra e sotto il prezzo iniziale. Il segno della previsione della media è valutato direttamente, senza interpretarlo come probabilità.

| Paniere | Ticker distinti | Previsioni per variante | Percorsi validi | A positiva | Segno A diverso da F |
|---|---:|---:|---:|---:|---:|
| USA | 72 | 2.343 | 2.343 | 1.476 | 384 |
| EU | 124 | 3.440 | 3.214 | 1.779 | 557 |
| TR | 1.302 | 30.466 | 25.398 | 15.507 | 4.104 |

Gennaio 2024–settembre 2026. Segno positivo contro non positivo. 5.045 divergenze su 30.955 percorsi. I 5.294 percorsi mancanti possono distorcere il risultato, soprattutto in TR. Ottobre 2026 separato con 71 USA e 1.091 TR senza esito disponibile e 104 esiti su 108 EU. In EU il decimo superiore del boosting logaritmico realizza area 2,68% su 10 degli 11 ETF selezionati contro 1,06% del paniere in quel mese. Nessuna conclusione da un solo mese.

## B · Addestramento

Tutti i 37.519 segnali idonei ricevono stime, inclusi quelli di ottobre. Nessuna coppia. Rendimenti a 5, 21, 63 sedute, volatilità logaritmica a 21, scostamento dal massimo a 63 e area passata a 21. Solo chiusure precedenti. Standardizzazione e imputazione alla media sul training, limite a 5 deviazioni standard. Ogni mese e paniere si riutilizzano tutte le osservazioni valide dal 2022 con rinnovo strettamente precedente. Verificate 102 finestre crescenti con campioni iniziali e finali USA 1.633–3.976, EU 2.036–5.161 e TR 12.905–37.357. Nessun aggiornamento degli altri layer. Replicati dati, previsioni Ridge A e F e confronti principali del pilota.

## C · Formulazioni

- A è la media aritmetica di R. L è la media di log(1+R). Le correlazioni osservate tra A e L superano 0,998 in tutti i panieri. Cambiano segno in meno dello 0,14% delle osservazioni per mercato.
- P e N sono le medie delle parti positiva e negativa in modulo, includendo gli zeri. D sottrae le due previsioni indipendenti. Con Ridge, stessi dati e penalità, D coincide con A per linearità. Verificato numericamente. Con gli alberi la scomposizione può cambiare le stime.
- G sottrae ad A metà dello scarto quadratico medio del percorso da una retta stimata con origine all'ingresso. Penalità e soglia fissate prima del confronto. Cambia il segno in circa l'8% dei casi. In tutti e nove gli abbinamenti modello e paniere riduce l'area realizzata rispetto ad A. Questo valuta la specifica penalità scelta.
- F controlla cosa si otterrebbe addestrando il modello sul rendimento finale.

## D · Confronto tra modelli

Ridge (R), boosting a istogrammi (H), Extra Trees (E). Parametri nel protocollo. Area realizzata in percentuale nel 10% superiore, con uguale peso per mese. Prima si selezionano gli ETF in base alla previsione, arrotondando il numero in alto, poi si escludono gli esiti mancanti senza rimpiazzo. Le medie di tutto il paniere sono 0,767% USA, 0,188% EU e 0,512% TR.

| Paniere | Modello | F | A | L | D | G |
|---|---|---:|---:|---:|---:|---:|
| USA | Ridge | 0,926 | 0,829 | 0,680 | 0,829 | 0,153 |
| USA | Boosting | 1,253 | 1,100 | 1,086 | 0,979 | 0,793 |
| USA | Extra Trees | 1,285 | 0,735 | 0,807 | 0,428 | 0,367 |
| EU | Ridge | −0,092 | −0,032 | −0,074 | −0,032 | −0,036 |
| EU | Boosting | 0,115 | 0,216 | 0,252 | 0,027 | −0,107 |
| EU | Extra Trees | 0,072 | 0,208 | 0,128 | 0,128 | −0,011 |
| TR | Ridge | 0,609 | 0,732 | 0,678 | 0,732 | 0,396 |
| TR | Boosting | 0,725 | 0,695 | 0,813 | 0,730 | 0,304 |
| TR | Extra Trees | 0,682 | 0,797 | 0,685 | 0,629 | 0,178 |

## E · Direzione, stabilità e incertezza

Sull'intero campione valido l'accuratezza bilanciata del segno di A per il boosting logaritmico è 48,04% USA, 48,90% EU e 50,74% TR. Per il segno di F è 51,01%, 49,26% e 52,01%. I modelli allenati direttamente su A hanno tutti errore quadratico medio superiore al controllo della media storica cumulativa sul campione completo. Il vantaggio locale sulle previsioni elevate non si estende al segno di ogni ETF.

Il decimo superiore del boosting logaritmico è stato approfondito dopo aver visto i risultati. La colonna dopo 5 misura il rendimento dalla quinta chiusura al rinnovo. I valori sono lordi, in percentuale, modello e intero paniere rispettivamente.

| Mercato | Validità decimo | Area | Finale | Dopo 5 | Mesi con area sopra il paniere |
|---|---:|---:|---:|---:|---:|
| USA | 264/264 | 1,086 / 0,767 | 1,711 / 1,124 | 1,194 / 0,893 | 17/33 |
| EU | 333/355 | 0,252 / 0,188 | 0,955 / 0,817 | 1,087 / 1,010 | 20/33 |
| TR | 2.561/3.062 | 0,813 / 0,512 | 1,804 / 1,010 | 1,526 / 0,838 | 18/33 |

Togliendo il singolo mese con maggiore vantaggio, lo scarto di area in punti percentuali resta +0,186 USA e +0,215 TR, scende a −0,005 EU. In TR lo scarto annuo medio mensile va da −0,146 nel 2024 a +0,469 nel 2025 e +0,674 nei primi nove mesi del 2026. Il vantaggio oltre la quinta seduta in TR compare in 23 mesi su 33.

I nove confronti primari di A contro F usano 5.000 ricampionamenti circolari sincronizzati di tre mesi e correzione Bonferroni. Tutti gli intervalli includono zero. In comparison.csv gli altri intervalli sono descrittivi al 95%. Un controllo aggiuntivo dopo l'esame dei risultati applica il massimo scarto centrato standardizzato del bootstrap a 135 confronti con il paniere (15 varianti per 3 mercati per 3 misure). Nessun intervallo congiunto esclude zero. Restano solo 33 mesi comuni di storico già usato. Investibilità storica e rendimenti totali da verificare. Nessuna simulazione del conto, promozione o modifica a UNICA.

**Ripresa proposta.** Congelare il boosting logaritmico e i controlli A e F della stessa famiglia. Su date nuove verificare se il vantaggio rispetto al paniere resta dopo la quinta seduta e se si conserva a parità di volatilità. Tenere separata la valutazione del segno su tutti gli ETF.

## Replica

Dalla directory superiore eseguire bash et159/replica.sh per rigenerare le tabelle e il confronto HTML dalle previsioni congelate. Con gli input originali del progetto eseguire bash et159/replica.sh full. pred.csv.gz contiene le previsioni con codice modello seguito dalla lettera dell'obiettivo. quality.csv riguarda tutte le osservazioni valide, top.csv e months.csv il decimo superiore e il paniere, errors.csv gli errori rispetto ai singoli target, stability.csv i controlli aggiuntivi. Le colonne in frazione vanno moltiplicate per 100 per ottenere percentuali o punti percentuali.
