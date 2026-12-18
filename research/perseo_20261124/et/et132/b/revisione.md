# ET133 · Controprova del riordino locale

18 dicembre 2026 · Da `et/` eseguire `python -B et132/review133.py --score`. Il programma senza opzioni controlla stime e classifiche.

**Il candidato M non supera la verifica.** Il suo NDCG@10 medio è inferiore a R nei tre panieri. In USA ed EU aumentano anche i ribassi nei primi dieci rispetto sia a L07 sia a ET90. Le 45 bande simultanee di ET133 comprendono zero.

| Paniere | Mesi dal 2024 | M − L07 | M − ET90 | M − R | Ingressi dai posti 11–20 di ET90 nei primi 10 di M | Rialzi entrati / usciti | Ribassi entrati / usciti |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 32 | +0,028547 | −0,013002 | −0,024123 | 59 | 15 / 15 | 11 / 10 |
| EU | 30 | −0,018927 | +0,014208 | −0,029922 | 65 | 10 / 9 | 9 / 4 |
| TR | 28 | +0,029264 | +0,029264 | −0,014715 | 43 | 18 / 7 | 13 / 15 |

Le tre differenze sono medie mensili di NDCG@10. Gli ingressi e le uscite contano le occorrenze mensili. Su TR i due riferimenti L07 ed ET90 coincidono. Su EU, esclusi i due piani del periodo principale con una chiusura locale successiva alla data `known`, M resta sotto L07 e R e sopra ET90 su 28 mesi.

## Correzione dello spareggio di R

La prima versione sommava i logaritmi dei due ranghi. Per prodotti identici l’arrotondamento poteva introdurre una differenza artificiale. La replica ora ordina in senso crescente la coppia formata dal prodotto intero dei ranghi ORIG ed ET90 e dalla posizione ET90. Le due formule danno lo stesso ordine per prodotti distinti.

Si osservano prodotti a pari merito in 67 dei 174 piani. La correzione cambia 23 posizioni in 11 piani, nove EU e due USA. I componenti dei primi due e dei primi dieci restano invariati. Dal 2024 restano invariati anche i primi cinque come insieme. In cinque piani EU di questo periodo cambia l’ordine interno ai primi dieci. La media NDCG@10 di R nel campione principale EU passa da 0,329768 a 0,330552. Le bande simultanee sono state ricalcolate per tutte le coppie, poiché la soglia è comune ai tre panieri.

## Metodo di verifica

Ho riutilizzato le sei variabili di ET131 con verifica delle impronte archiviate. Ho ricostruito la settima variabile, il calendario di disponibilità e le due stime mediante Newton, con gradiente e matrice hessiana espliciti. Per ogni aggiornamento ho mantenuto solo esiti validi nelle prime venti posizioni originarie ET90 e scadenze anteriori al trimestre. Per le stime attive la norma del gradiente finale è inferiore a 10⁻¹².

- Le 120 stime su 840 coefficienti presentano uno scarto assoluto massimo di 1,41 × 10⁻⁸ rispetto al calcolo principale.
- Coincidono le date, le impronte delle variabili e tutte le 232.120 posizioni per i quattro metodi aggiuntivi. Nessun titolo attraversa il limite dei venti.
- La replica ritrova le 1.360 righe mensili, le 232 sintesi, le 24 righe di sensibilità al calendario, le 1.080 righe dei cambi e le 45 righe delle bande entro 10⁻¹². Per i campioni bootstrap sincronizzati il calcolo usa le frequenze di estrazione dei mesi.

Questa controprova controlla la corretta esecuzione dello studio sullo storico riutilizzato. Rimangono i limiti di disponibilità dei dati già rilevati per ET132.

## ET133B · Diagnosi successiva su R

Da `et/` eseguire `python -B et132/review133.py --diagnostic`. Le 252 righe delle bande per i 28 confronti in tre mercati e tre lunghezze di blocco coincidono entro 10⁻¹². Solo otto bande escludono lo zero, tutte con blocchi di 12 mesi. Per R riguardano il confronto con L07 in USA, P e VOL in EU e ORIG in TR. Nessun vantaggio di R supera il controllo a tutte le lunghezze.

Per verificare le scomposizioni ho enumerato le 1.024 combinazioni binarie possibili nei primi dieci. Lo sconto totale di ciascuna combinazione è distinto alla precisione utilizzata. Incrociando NDCG@10 e numero mensile dei rialzi si recuperano le posizioni dei rialzi nei primi dieci senza consultare i singoli esiti. Sono confermate le 630 differenze mensili e le 21 sintesi, incluse le omissioni per anno. La scelta di approfondire R è successiva alla lettura di ET133 e richiede una verifica su dati nuovi.
