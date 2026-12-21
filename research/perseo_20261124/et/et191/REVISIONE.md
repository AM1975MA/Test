# ET191 · Controllo indipendente e replica

21 dicembre 2026. [Piano prima del calcolo](https://github.com/AM1975MA/Test/blob/0e33811f5dcc0bddc0f53b56bf76769bbba09b54/research/perseo_20261124/et/et191/PIANO.md) · [Codice](https://github.com/AM1975MA/Test/commit/411bc8efb266b9576669a7ef5aa9263f11a72a4b) · [Risultati](https://github.com/AM1975MA/Test/commit/c4e9cba06521e8025c8e7dd6801989a4d557080a).

## Perimetro

Riutilizzati i tre file conti di Perseo_ET190.zip, SHA-256 nel piano, singole impronte in INPUT.txt. 91 universi per area, 8 strategie e 4 esecuzioni. 8.736 percorsi, verificati per positività, date, variazioni logaritmiche contro ET190, calo massimo e CAGR a piena precisione per entrambe le finestre. Dal 3 gennaio 2022 o dal 2 gennaio 2024 al 2 novembre 2026, posizioni ereditate. 30 panieri ciascuno al 40, 60 e 80%, oltre al catalogo. Non si ricalcolano gli ordini. I dati sottostanti e gli ordini restano nel pacchetto privato ET190.

## Riproduzione

Estrarre Perseo_ET191.zip ed eseguire dalla radice con Python 3.12, NumPy 2.3.5 e pandas 2.2.3. Usando Test servono i tre file tmp190/conti_{USA,EU,TR}.npz dall'archivio privato accanto alla cartella et191. Lo script usa filtri190.csv.gz per il riepilogo dei criteri economici. Le righe di esempio TR71, TR171 e TR271 sono escluse dagli aggregati.

~~~sh
sha256sum -c et191/SHA256SUMS
sh et191/replica.sh
~~~

Il primo comando riguarda il pacchetto privato. Verificato il secondo passaggio completo. Rapporto HTML e quattro tabelle di uscita riprodotti byte per byte. Controllate via JavaScript le 480 viste di otto righe. Nessuna verifica grafica del browser in questa sessione.

## Doppio calcolo

Il revisore ha usato differenze del patrimonio divise per valore iniziale e campioni mensili espliciti. Il programma principale usa rapporti fra valori e molteplicità mensili. Scarti massimi fra file dopo arrotondamento inferiori a 6 × 10⁻¹² su 3.840 righe di misure e 3.840 di confronti, inferiori a 5 × 10⁻¹¹ su 288 bande. Riconciliate 240 righe di CAGR e cali con ET190. I due programmi usano i medesimi dati. La verifica riguarda il calcolo, non la validità futura.

## Incertezza

Blocchi circolari di mesi sincronizzati. In ogni campione si ricalcolano le otto strategie e gli otto scarti, separatamente per due indici e sei popolazioni. Intervallo simultaneo = scarto osservato ± deviazione bootstrap per contrasto × quantile empirico superiore al 95% del massimo scarto assoluto standardizzato rispetto all'osservato. La mediana dei panieri richiede tutti i rapporti definiti. Per ogni lunghezza si escludono da tutti i confronti i calendari incompleti.

| Mesi per blocco | Calendari validi / 4.000 | Sortino individuali indefiniti | Calendari validi con almeno un conto con una o due perdite | Critico | Bande che escludono zero |
|---|---:|---:|---:|---:|---:|
| 6 | 3.991 | 112 | 381 | 5,441 | 0/96 |
| 3 | 3.989 | 42 | 428 | 5,591 | 0/96 |
| 12 | 3.991 | 245 | 206 | 4,746 | 0/96 |

Le colonne p025 e p975 sono percentili marginali, inf95 e sup95 i limiti simultanei. Nessun denominatore nullo nei dati osservati. Esiti sensibili alla coda negativa, storico riutilizzato e finestre sovrapposte. Giudizio di superiorità inconclusivo. V01 ferma.
