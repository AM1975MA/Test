# Perseo · ET186 · Dati e riproduzione

Il rapporto HTML privato è autonomo. La cartella et186 contiene il codice e gli aggregati. tmp186 ed extra186 conservano gli eseguiti e le matrici individuali per la verifica locale. I cinque archivi di origine restano separati in Library. Nessun dato individuale viene caricato sul ramo di ricerca.

## Esecuzione

Linux con Bash, sha256sum, unzip, g++ 14.2 con C++17, Python 3.12, NumPy 2.3.5, pandas 2.2.3 e zstandard 0.25.0. Per il solo rapporto serve anche Pandoc 3.1.11.1. Eseguire i comandi dalla radice estratta, lasciando spazio per la nuova copia. La prima modalità controlla le impronte e i principali esiti senza gli archivi precedenti.

```bash
bash et186/replica.sh
python -B et186/rapporto.py verifica.html
```

Per ricalcolare i dati di base fornire la cartella con Perseo_ET173.zip, Perseo_ET181.zip, Perseo_ET182.zip, Perseo_ET184.zip e Perseo_ET185.zip. Il comando verifica le cinque impronte, ricrea lo stato ET182, utilizza le scelte ET184 e i segnali salvati di ET185, poi ricostruisce ET186. Per il controllo aggiuntivo usare la cartella appena creata che contiene et182, et186 e tmp186.

```bash
bash et186/replica.sh /percorso/archivi
bash et186/replica_extra.sh /percorso/nuova_replica/replica_et182.XXXXXXXX
```

Su GitHub sono presenti il codice e gli aggregati. Il controllo byte per byte delle matrici individuali si attiva quando i file privati sono presenti accanto alla cartella et186. La navigazione del rapporto usa collegamenti alle prove, i numeri e i grafici sono incorporati.

## Dizionario

- Rendimenti, perdite e scarti sono frazioni di unità. Le perdite sono positive. La verifica usa le ultime 30 repliche di ciascuna delle tre taglie 40, 60 e 80%. Il codice 0 nella taglia raggruppa le taglie. La replica 0 rappresenta invece il catalogo intero. I 301 indici per mercato comprendono quel conto e i 300 panieri. Le 210 repliche di sviluppo per mercato precedono le 90 di verifica entro ciascuna taglia.
- conti.npz contiene y per replica, area (USA, EU, TR), regola indicata da pol, scenario e indicatore. Le prime 75 colonne seguono ET185. Da zero, 0 e 1 sono CAGR e perdita a 58 mesi, 9–14 CAGR, perdita, ordini, rotazione annua, costi e stop a 34 mesi, 17–74 rendimenti logaritmici mensili. Il campione principale usa le colonne 41–74. Le colonne 75–80 contano difese, opportunità, interventi fuori piano, attivazioni con ordini, avvisi prima dei vincoli e giorni con ordini.
- percorsi contiene NAV, date e attività dal 2024. L'ultima apertura è di sola valutazione. Nell'attività il primo numero è 0 in assenza di modifica, −1 per una difesa o l'indice ETF più uno per un sovrappeso. Seguono ordini e stop. Nei file ordini gli indici day e id rimandano alle chiavi indice di ET185. Le quantità sono firmate. Gli eseguiti primari privati conservati si riferiscono allo scenario base. Gli stress si ricostruiscono con il codice.
- input contiene caratteristiche X e U, etichette Y, indici ETF id, prima violazione earliest, pesi w del primo titolo sui piani, sedute ks e rendimenti dei titoli a cinque sedute. pred contiene previsioni per rischio, primo, secondo ed esterno, poi soglie, prevalenze storiche, avvisi e lato. Solo i dati fino alla chiusura precedente entrano nelle caratteristiche. Le date del calendario sono locali. I valori mancanti non attivano ordini. La direzione per la coppia richiede un massimo unico.
- I quattro scenari sono base (15 punti base per lato più una unità monetaria a ordine), cost (30 punti base per lato), lag (ritardo di una seduta), joint (raddoppio del costo variabile, ritardo e altri 10 punti base sugli stop). Una modifica all'obiettivo può non avere un eseguito immediato. In W su TR tutte le 960 ne hanno almeno uno.
- diffMed indica la differenza tra mediane e medDiff la mediana delle differenze a parità di conto. P90 è il novantesimo percentile delle perdite massime. Le colonne lo95 e hi95 sono le bande simultanee. Gli scarti di errore negativi sono favorevoli. Le omissioni mantengono le decisioni già prese e riducono la durata. Le finestre sono sovrapposte.
- Gli archivi diagnosi dell'estensione riportano replica, regola S, X, X_R o X_O, scenario e indicatore, con le prime 75 colonne in comune, poi numero totale di modifiche, difese, opportunità, fuori piano e con ordini. Il campo mod degli eseguiti di diagnostica usa l'ordine delle quattro regole. Lo scenario si trova nel vettore parallelo. Le traiettorie e le modifiche giornaliere salvate sono quelle base.
