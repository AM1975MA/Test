# Perseo · Controverifica di ET118 ed ET119–121

**17 dicembre 2026 · Esito INCONCLUSIVO sul vantaggio operativo.** Ricalcolo separato sui derivati di [AM1975MA/Test, revisione 0223f282](https://github.com/AM1975MA/Test/tree/0223f282c084a64f26ecc2626fba7410d45e8eaf/research/perseo_20261124/et), secondo le schede [ET118](https://github.com/AM1975MA/Test/blob/0223f282c084a64f26ecc2626fba7410d45e8eaf/docs/perseo/esperimenti/2026-12-17_ET118_v1.md) ed [ET119–121](https://github.com/AM1975MA/Test/blob/0223f282c084a64f26ecc2626fba7410d45e8eaf/docs/perseo/esperimenti/2026-12-17_ET119-121_v1.md). Lo storico è già stato esaminato. Questa verifica riguarda i calcoli sui file congelati. I prezzi originali, le date effettive di pubblicazione e la composizione storica dei cataloghi restano da certificare.

## Controlli

| Controllo | Criterio | Riscontro | Valutazione |
|---|---|---|---|
| Cronologia del modello | Ultimo prezzo prima del piano, fine training e calibrazione prima del trimestre | 174 piani, nessuna violazione nelle date registrate in clock.csv | Superato sulle date interne |
| Identità e metriche | Chiave unica mercato, data, linea. Scarto inferiore a 10⁻¹² | 120.814 righe. AUC, AUC sui segni, AUC per i ribassi, Brier, top 2 e top 10 ricalcolati. Massimo scarto inferiore a 4 × 10⁻¹⁶ sulle celle comparabili | Superato |
| Previsione ET118 | ≥24 mesi comuni. Banda simultanea al 95% esclusa da zero | 35 mesi comuni, nessuno dei 15 confronti esclude zero con blocchi di 6 mesi | Inconclusivo |
| Conto ET118 | Stessi mesi, confronto accoppiato. Banda simultanea al 95% esclusa da zero | 58 mesi, nessuno dei 33 confronti esclude zero con blocchi di 6 mesi | Inconclusivo |
| Ranking ET120 | AUC e precisione tra i primi dieci superiori alla volatilità | Su 50 mesi comuni le bande a 6 mesi di entrambe le differenze comprendono zero in tutti e tre i panieri | Inconclusivo sul contributo aggiuntivo |
| Modello contro ORIG | AUC e precisione ai due tagli, 49 mesi comuni | In TR la differenza di AUC è +0,073 [0,017, 0,129]. Nei primi dieci +10,0 punti percentuali [−0,16, +20,16], nei primi due +8,16 [−15,00, +31,32] | Vantaggio locale nella graduatoria TR, incerto ai tagli |
| Conferma su nuovi mesi | Dati mai usati prima | Nessun nuovo mese indipendente | Nessuna candidatura |

Le bande ET120 sono quelle archiviate in et119/out/intervals.csv. I calcoli ET118 sulle bande, le divergenze e i conteggi ET119–121 sono stati rifatti separatamente.

## Correzione del confronto per data

In et118/measure.py la funzione bands usa tutti i mesi osservabili per stimare ciascun errore. I 35 mesi comuni servono a verificare la numerosità e riportare la media comune. Il ricampionamento originale parte dalla griglia di 58 mesi e ignora le singole celle vuote. Per applicare anche il criterio generale di intersezione ho ricalcolato le bande sulla sola matrice completa di 35 mesi. Neppure una delle 15 differenze di errore esclude zero con blocchi di 3 o 6 osservazioni. A 12, solo ET108 rispetto allo zero in EU peggiora sulla matrice comune. Usando tutte le date disponibili emerge invece ET108 rispetto a ET105 in EU. Il contrasto dipende dalla copertura. I blocchi sull’intersezione attraversano eventuali lacune di calendario.

Sul conto i 58 mesi sono completi. A 3 e 6 mesi nessuna differenza esclude zero. A 12 mesi, in EU, ET108 ed ET111 perdono rispetto a ET105 e dimezzare il trasferimento attenua le due perdite relative. Il segnale dipende dalla lunghezza del blocco. In USA la variante dinamica contro mantenimento con stop mostra +5,25 punti logaritmici annualizzati, −1,80 escludendo i tre mesi più favorevoli secondo bands.csv. L’omissione dei mesi è una diagnostica sui rendimenti già prodotti, diversa dal ricalcolo del conto senza tre ordini.

Sulle 154 proposte, a soglia zero, ET108 e ET111 cambiano rispettivamente 71 e 68 decisioni rispetto a ET105. Passando alla soglia relativa le divergenze con ET105 diventano 49 e 50. La quota dimezzata permette temporaneamente un terzo strumento. Disattivare gli stop elimina anche i blocchi e i rientri generati dagli stop evitati. Le interazioni riguardano questi pacchetti di effetti.

## Quanti estremi entrano e quanti escono

Confronto fra liste di rappresentanti della medesima lunghezza. Ogni saldo indica ingressi meno uscite rispetto a ORIG. Le soglie sono ±5 punti attorno alla mediana mensile dei rappresentanti. Le parentesi riportano gli ingressi e le uscite.

| Paniere | Posti | Mesi con almeno una sostituzione | Saldo rialzi | Saldo ribassi |
|---|---:|---:|---:|---:|
| USA | 10 | 57/57 | +34 (74−40) | +27 (59−32) |
| EU | 10 | 58/58 | +12 (44−32) | +2 (37−35) |
| TR | 10 | 55/55 | +66 (157−91) | +71 (149−78) |
| USA | 2 | 55/57 | +1 (24−23) | +21 (32−11) |
| EU | 2 | 58/58 | −6 (16−22) | +7 (16−9) |
| TR | 2 | 52/55 | +13 (42−29) | +22 (37−15) |

In TR mancano gli esiti di 5 posti del modello e 4 di ORIG fra i primi dieci, di 2 e 0 rispettivamente fra i primi due. Le liste restano quelle formate alla data. I conteggi dei rialzi e dei ribassi escludono gli esiti ignoti. Un maggior numero di ribassi non misura da solo la perdita economica. Occorrono ampiezza, durata, pesi e attriti. Un saldo ai primi due non è un confronto con i nomi effettivamente detenuti.

Fra i 5.811 rialzi relativi, 631 non arrivano a +5% assoluto. Fra i 94 detenuti all’apertura, 8 restano sotto tale soglia. Tra i rialzi detenuti, 7 negli USA, 1 in EU e 20 in TR erano fuori dai primi dieci ORIG. Questi recuperi impediscono di trattare i tagli come una serie di esclusioni definitive. I conteggi sono eventi linea-mese, con possibili duplicazioni economiche e capienza molto diversa fra panieri.

## Verifica riproducibile delle bande ET118

Eseguire nella cartella et della revisione indicata. Il calcolo usa lo stesso indice per tutte le colonne della famiglia.

```python
import numpy as np
import pandas as pd

for file in ("errors", "differences"):
    df = pd.read_csv(f"et118/out/{file}.csv", float_precision="round_trip")
    d = df.set_index(["month", "market"]).unstack().dropna()
    x = d.to_numpy()
    n = len(d)
    mu = x.mean(axis=0)
    for k in (3, 6, 12):
        rng = np.random.default_rng(20261212)
        i = rng.integers(n, size=(12000, -(-n // k), 1)) + np.arange(k)
        i = i.reshape(12000, -1)[:, :n] % n
        y = np.stack([col[i].mean(1) for col in x.T], axis=1)
        sd = y.std(0, ddof=1)
        q = np.quantile((abs(y - mu) / sd).max(1), .95)
        t = pd.DataFrame(dict(mean=mu, lo=mu-q*sd, hi=mu+q*sd), index=d.columns)
        print(file, n, k, t[(t.lo > 0) | (t.hi < 0)])
```

**Controllo mancante.** Per dimostrare che una regola successiva distrugge un vantaggio iniziale servono previsioni con vantaggio locale verificato sullo stesso obiettivo, confronto a parità di rischio e numero di decisioni, poi un’interazione riproducibile in mesi nuovi. L’ipotesi si indebolirebbe se il vantaggio locale sparisse già contro il controllo di volatilità o se restasse identico attraversando regole diverse. La previsione dei forti rialzi su tutto il catalogo e quella dello scarto sfidante–titolare riguardano obiettivi e popolazioni differenti.
