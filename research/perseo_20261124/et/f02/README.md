# F02 · Qlib, primi due ETF e liquidità

28 dicembre 2026 · Perseo ETF · [Piano registrato](https://github.com/AM1975MA/Test/blob/941337c24c5f80d5c4fc43a53e0f81bc2d59f270/research/perseo_20261124/et/f02/PIANO.md) · [F01](../f01/README.md) · [Protocollo dettagliato](PIANO.md)

**BP resta il riferimento.** Il modello che ordina meglio tutto il catalogo TR seleziona una coppia meno redditizia. La scelta del primo ETF ha forza diversa fra aree. Il vantaggio della liquidità in EU si perde ricalibrando la gestione sui due lati. La sensibilità al momento di esecuzione rende prematuro cambiare il rientro.

## Risultati sui conti

CAGR e MaxDD percentuali dal 2 gennaio 2020 all’apertura del 2 novembre 2026 prima degli ordini. I conti comprendono tutti gli 82 mesi, inclusi avvio e liquidità. Le prime cinque righe hanno gestione BP fissa. Le ultime due hanno gestione ricalcolata separatamente a ogni passo.

| Metodo | TR | USA | EU |
|---|---:|---:|---:|
| BP, Ridge | 23,34 / −27,49 | 39,16 / −24,26 | 11,57 / −23,81 |
| LightGBM | 16,74 / −20,28 | 22,41 / −21,43 | 12,45 / −22,63 |
| LightGBM + Alpha | 20,55 / −20,08 | 33,99 / −22,84 | 10,85 / −22,63 |
| Scelta adattiva del primo | 18,57 / −25,15 | 41,58 / −21,70 | 15,55 / −22,63 |
| Ridge con liquidità condizionata | 21,91 / −27,49 | 39,16 / −24,26 | 13,84 / −23,81 |
| Ridge ricalibrato | 21,00 / −21,48 | 36,32 / −24,28 | 10,50 / −22,63 |
| LightGBM + Alpha ricalibrato | 17,50 / −20,08 | 33,01 / −22,81 | 9,93 / −22,63 |

[Conti](cataloghi.csv) · [Anni](annuali.csv) · [Periodi](periodi.csv) · [Differenze appaiate](confronti.csv) · [Sensibilità](stress.csv)

## Sei domande

1. **Qlib riproduce BP?** Sì. Su 6.386 revisioni con stima valida, zero scambi d’ordine nelle tre Ridge. I saldi BP coincidono nei 93 universi. Le quattro proposte esterne restano comuni. [Replica](replica.csv) · [Riscontro di conto](verifica.csv)
2. **Gli alberi migliorano la graduatoria utile?** Su TR il Rank IC medio cresce da 0,056 a 0,084. Il rendimento lordo medio dei primi due, a 21 sedute, scende dal 3,07% allo 0,33% sulle 61 date comuni. Nessuna delle 30 metà TR migliora sulla coppia. Le finestre locali si possono sovrapporre. [Ranking](ranking.csv) · [Metà](rank_meta.csv)
3. **Le informazioni aggiuntive aiutano?** Con le nove variabili aggiuntive gli alberi su USA passano all’1,69% sulla coppia, contro 1,53% di Ridge. Lo scarto rispetto a Ridge cambia segno eliminando il mese migliore. Su TR, Calmar degli alberi arricchiti pari a 1,023 contro 0,849 di BP. Con la gestione di Ridge trasferita si passa a 1,010 contro 0,978. Con ricalibrazione autonoma si arriva a 0,872 contro 0,978. [Formule](alpha.csv)
4. **Dove cambiare modello?** Prima del voto si tiene fermo l’altro titolo Ridge, si elimina il duplicato e si sceglie in base ai ranghi maturi. La prova in sequenza condiziona la seconda scelta alla prima. Dopo il voto i pesi possono cambiare l’ordine. Dopo il riesame migliorano insieme Calmar e Sortino in 41/90 metà per il primo, 39/90 per il secondo, 34/90 per entrambi. [Scelte per ruolo](ruoli.csv)
5. **Quando lasciare libera la seconda quota?** Per ogni configurazione si confrontano due conti continui con e senza il secondo titolo finale. Se la media interna delle differenze mensili nette è non positiva, il secondo peso va a zero. Il primo resta invariato a livello di segnale. Su Ridge fisso il filtro interviene in 6/57 mesi TR, 0/57 USA, 31/57 EU. In EU il guadagno di 2,28 punti di CAGR si trasforma in −0,17 punti dopo ricalibrazione. I contributi locali non si sommano al CAGR. [Liquidità](liquidita.csv)
6. **Quali regole di gestione resistono?** Con Ridge e riesame di entrambi i lati migliorano i due rapporti in 56/90 metà con pesi pari, 31 con esposizione al 75%, 24 con stop più stretto, 58 con rientro ritardato. Quest’ultimo su TR cambia da +1,84 a −5,29 punti di CAGR anticipando l’esecuzione di una seduta su entrambi i conti. Questi confronti hanno ciascuno un proprio controllo. [Gestione](gestione_cataloghi.csv) · [Stress per regola](stress_layer.csv)

## Calendario, costi e verifiche

- TR in EUR con prezzi nominali e dividendi separati, USA in USD ed EU in EUR su serie rettificate. Cataloghi di 1.848, 76 e 159 strumenti. Per area si riusano le 15 partizioni in due metà di F01. Sono prove di sensibilità dipendenti. Stima e selezione separate in ognuno dei 93 universi.
- La previsione usa la chiusura precedente all’istruzione t. La stima richiede 12 date mature, orizzonte di 21 sedute e ulteriori 5 di distacco, minimo osservato 17 dopo la maturazione. Per i ruoli si prendono fino a 36 date pregresse e almeno 12 esiti comuni. Il voto di ranking entra solo quando disponibile. L’ultima previsione richiederebbe la chiusura del 2 novembre per la verifica locale. È esclusa da quelle statistiche, senza accorciare i conti.
- Dopo 25 mesi iniziali, scelta mensile interna su 24–36 mesi già simulati in ordine temporale escludendo il più recente. Criterio Calmar più metà Sortino, ciascuno limitato a ±5. A ogni revisione esterna il conto conserva cassa, titoli e stato degli stop. Per ogni ramo si ricostruiscono proposte, voti, pesi e banda. Le distanze di stop per titolo e mese indipendenti dalla graduatoria provengono da W31.
- Capitale 10.000 in valuta locale, 95% investibile, interi, costo di 1 per ordine, 15 punti base per lato, 10 aggiuntivi sugli stop. Ordini centrali a t+1 con limite di volume del 10%. Cassa infruttifera e imposte escluse. Stress vol10 all’apertura t, vol1 a t+1 con 1% e costi di 30 più 50 punti base sugli stop. Le scelte interne restano quelle centrali per gli stress di esecuzione. La prova mesi_tolti esclude sei mesi centrali dalle finestre interne.
- [Prefissi](prefissi.csv) senza prezzi dal 2024, 3.023.424 punteggi identici. Verifiche su coppie future, appartenenza, saldi, ordini e [integrità](integrita.csv) del filtro con 8.911 casi a un solo titolo. Nessuna anticipazione rilevata nei passaggi controllati. Restano la ricostruzione storica dei cataloghi, la provenienza parziale di U109, F7 e U76, il riuso delle stesse date e la mancanza di denaro, lettera ed eseguiti TR. Le simulazioni non certificano la negoziabilità sul broker.
- [White e Hansen](multipli.csv) sui differenziali di rendimento mensile netto rispetto a BP, 4.999 ricampionamenti con blocchi medi di 3, 6 e 12 mesi. Nessun catalogo né metà supera entrambi al 5% nelle tre specifiche. Tutti i 564 [intervalli simultanei](intervalli.csv) al 95% includono zero, 47 confronti per tre aree, due livelli e due rapporti, ricampionamento appaiato a blocchi di sei mesi. [PSR e DSR](probabilita.csv) · [PBO e CPCV](pbo.csv). Le divisioni combinatorie sono diagnostiche. I dati prospettici W21-N restano separati.

## Lettura dei codici e replica

R e L indicano Ridge e LightGBM. Il suffisso A aggiunge MA, STD e SUMP di Alpha158 su 10, 30 e 60 sedute. PRIMO, SECONDO e DUE indicano i selettori per posizione. MIX sceglie fra i quattro modelli nella finestra interna. C ammette la coppia, K omette sempre il secondo, G decide in base al contributo netto. F usa gestione BP, T trasferisce le scelte di R_C_R, R ricalibra ciascun ramo. R_C_F coincide con BP.

Per i confronti isolati W, E, S, D indicano pesi pari, esposizione ridotta, stop ×0,85 e rientro +1. Lo zero impone la versione ordinaria e l’uno la variante, riaprendo le altre tre regole. T trasferisce la gestione del lato zero e cambia solo la regola in esame. Indice della griglia da 0 a 335 dato da `48m + 16k + 8w + 4e + 2s + d` negli ordini R, RA, L, LA, PRIMO, SECONDO, DUE e C, K, G. Ai 336 percorsi si aggiungono 90 metodi operativi. I duplicati sono raggruppati per i test della famiglia.

[Qlib 0.9.7](https://pypi.org/project/pyqlib/0.9.7/) è la versione disponibile per questa prova. [prevedi.py](prevedi.py) usa DatasetH, Reweighter, LinearModel e LGBModel con LightGBM 4.6.0. Alpha158DL fornisce le formule, calcolate localmente su finestre valide. Solo la registrazione delle perdite è locale al posto del registro di esperimenti. Il conto è il motore Perseo W31. [Versioni principali](ambiente.txt) su Linux, Python 3.12.16, pyqlib installato senza risoluzione automatica delle dipendenze, mlflow-skinny. Per il PDF servono Inter_400Regular e Inter_700Bold nei percorsi di rapporto.py.

Dalla radice estratta del pacchetto privato Perseo_F02.zip, in una copia di lavoro, eseguire i comandi separatamente.

```bash
bash F02/replica.sh --verifica
bash F02/replica.sh --statistica
python F02/rapporto.py
bash F02/replica.sh /percorso/archivi
```

La prima modalità controlla impronte, identità BP, finestre della liquidità e raccordo degli intervalli. La seconda ripete le statistiche dai percorsi compressi. Il ricalcolo integrale da prezzi richiede una radice nuova, g++, unzip e i 21 archivi storici di [input.sha256](input.sha256), già custoditi separatamente. La rigenerazione degli stress specifici di gestione richiede il motore storico. Il file bp.csv è il riferimento congelato di F01. I dati di dettaglio restano nel pacchetto privato. Per leggere percorsi e ordini usare la funzione leggi di comune.py e i limiti lim per ciascun metodo operativo.
