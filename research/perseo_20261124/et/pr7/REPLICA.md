# PR7 · Replica e verifiche

Ripartire da una replica verificata di [PR6](../pr6/REPLICA.md) nella stessa radice, con i suoi archivi originali. Nel progetto privato ETF estrarre Perseo_PR7_replica.zip che contiene pr7 e priv7. Eseguire i comandi in una copia di lavoro. Le versioni dei prezzi, dei piani e delle risposte TradingCalc sono vincolate dalle impronte.

```bash
sha256sum --quiet -c priv7.sha256
bash pr7/replica.sh
python3 pr7/pdf.py Perseo_PR7_TR.pdf
```

Per il PDF servono ReportLab e i due caratteri indicati in PR6. Il PDF è riproducibile anche separatamente con i risultati di PR7 e priv6/calcolo.npz. La seconda esecuzione è partita in una radice già rigenerata per PR6 e senza esiti PR7, con richieste e risposte archiviate. Tutti i 18 CSV aggregati coincidono per impronta.

- [quando.py](quando.py) ripartisce il divario fra saldo intero F e saldo di ciascuna metà M tramite la media logaritmica (F−M)/log(F/M), moltiplicata per la differenza dei log-rendimenti mensili. Poi media i contributi sui 30 casi. Ripartizione simmetrica e additiva. La neutralizzazione pone a zero i mesi scelti ex post senza rigenerare gli ordini.
- [nome.py](nome.py) ripartisce il profitto giornaliero per ETF a partire da giacenze, variazione di prezzo, dividendi, differenze di prezzo in esecuzione e commissioni. Converte in contributi logaritmici proporzionali e usa la stessa media logaritmica. Le componenti possono compensarsi. Controllo dell’identità per giorno, mese e saldo. Il file privato dei nomi contiene solo riferimenti di simulazione.
- [incroci.py](incroci.py) usa le matrici originali per tutti i controlli esterni alla coppia attiva. In caso di nome mancante conserva le posizioni disponibili e inserisce un altro titolo proposto dalla metà, in ordine di piano o inverso. Se i candidati finiscono la quota rimane liquida. I percorsi di protezione ed esecuzione sono simulati nuovamente. Il controllo gratuito azzera costi e scarto aggiuntivo. La differenza sui saldi fra simulazioni dipende dalla capitalizzazione.
- [conferma.py](conferma.py) conta le proposte con peso positivo per ETF nelle metà ammesse. A parità di budget giornaliero la riduzione proporzionale controlla l’effetto dell’esposizione. [simili.py](simili.py) e [controllo.py](controllo.py) verificano i vincoli del supplemento. I 63 rendimenti sono da apertura ad apertura, con dividendi. Vengono ricontrollati anche i tagli temporali e l’ammissibilità su tutti gli acquisti. Una correlazione alta non implica replica dello stesso indice.
- Le bande sono stime di sensibilità appaiate su 4.999 ricampionamenti circolari di blocchi di sei mesi con seme 20270102, usando le stesse date per tutti i conti. Si confrontano i rapporti fra patrimoni medi finali. Le famiglie simultanee al 95% comprendono i 12 confronti di conferma e proporzionale, e separatamente i nove confronti delle tre varianti supplementari a tre ritardi. Le colonne p025 e p975 sono percentili singoli. Nessuna correzione per l’intero storico di ricerca.
- [verifiche.py](verifiche.py) ricostruisce le richieste TradingCalc e controlla i risultati salvati per i 1.741 intervalli giornalieri a due sedute. Confronta rendimento annualizzato, volatilità, massimo calo e Sharpe semplice annualizzato. Le chiamate originali sono otto. Le repliche usano le risposte locali. [Metriche](out/tc.csv) · [Conti verificati](out/riscontri.csv).
