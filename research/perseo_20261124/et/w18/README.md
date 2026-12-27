# Perseo ETF · W18 e W18B · Quanto resta cambiando gli ETF?

27 dicembre 2026 · Chat ETF «Prova su nuovi etf. Scarica i dati» e «Prosegui ma prova anche solo sugli etf nuovi». Gennaio 2024–ottobre 2026, 34 mesi di simulazione sullo stesso periodo già studiato.

**Sul paniere TR di soli ETF nuovi il selettore graduale rende il 20,33% annuo e quello per solo capitale il 24,07%.** La sostituzione con soglia più severa conserva il 79,03% annuo di W11 a fronte del 79,25% iniziale. In quel conto l’80,43% del controvalore investito resta sugli ETF originari, e i segnali sono ancora quelli del catalogo completo.

[Piano W18](https://github.com/AM1975MA/Test/blob/8a12aca680388b82ac9cb7329962a696290f3e5a/research/perseo_20261124/et/w18/PIANO.md) · [Controlli aggiuntivi](https://github.com/AM1975MA/Test/blob/666d30e73ab5ba5119e72b470784327fee02054c/research/perseo_20261124/et/w18/INTEGRAZIONE.md) · [Piano W18B dopo la richiesta sui soli nuovi](https://github.com/AM1975MA/Test/blob/4e4941053b8da9cad756367917282729fa21439b/research/perseo_20261124/et/w18/SOLO_NUOVI.md) · [W17](../w17/README.md)

## 1. Quali ETF sono nuovi?

Ho escluso i simboli e gli ISIN disponibili dei tre cataloghi W17. Ho usato il [listino italiano di Trade Republic](https://assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf), U64 e OLC108, il campione USA del piano, le sedi da [justETF](https://www.justetf.com/) e i dati giornalieri di [Yahoo Finance](https://finance.yahoo.com/). Tra 891 candidati ho ottenuto 608 serie e ne ho mantenute 573. In TR ho scartato 29 strumenti per tipo e 6 serie prive di barre valide. Sono ammesse anche 27 ulteriori linee EUR recuperate nella fase di acquisizione, incluse quotazioni recenti. Le selezioni mensili richiedono dati storici sufficienti. [Copertura](copertura.csv).

| Gruppo | Candidati | Serie ottenute | In archivio | Eleggibili mensili per Ridge nel test | Acquistati dal graduale W18B |
|---|---:|---:|---:|---:|---:|
| TR | 556 | 278 | 243 | 30–84 | 27 |
| TR, esclusi indici già noti e incerti | sottoinsieme | | 112 | 15–37 | 19 |
| USA | 170 | 168 | 168 | 168 | 41 |
| Europa fuori lista TR | 165 | 162 | 162 | 73–134 | 33 |

La novità è relativa a W17. Alcuni strumenti erano censiti in ricerche più ampie. Per i nomi USA il controllo si basa sul simbolo e 72 strumenti storici hanno ISIN mancante. L’esclusione TR più severa rimuove 120 ETF con la stessa etichetta normalizzata dell’indice e 11 senza etichetta utile. Restano possibili titoli sottostanti e temi comuni. I cataloghi sono retrospettivi, con rischio di selezione e sopravvivenza. Il listino non verifica accesso e liquidità storici sul broker.

## 2. Cosa accade con le sole serie nuove anche per l’addestramento?

**W18B** ricalcola ogni mese il ranking di ciascun gruppo. Per separare del tutto le quotazioni, ho mantenuto i nove percorsi Ridge di W10 e il criterio di selezione di W11. Mancano per questi ISIN i segnali originali U109/F7 e i quattro percorsi che li richiedono. Ho escluso i segnali comuni del catalogo originario e usato il gruppo stesso per il rientro. Questa è una prova autonoma della parte ricostruibile del metodo. [Risultati completi](solo_conti.csv) · [Differenze](solo_confronti.csv) · [Rendimenti logaritmici mensili](solo_mesi.csv).

| CAGR in valuta locale | Graduale | Solo capitale | Ridge 0,1 + UNICA | Due migliori del semestre | Differenza graduale meno semestre, punti e intervallo 95% |
|---|---:|---:|---:|---:|---:|
| TR | 20,33% | 24,07% | 20,84% | 10,24% | +10,09 [−7,62, +27,00] |
| TR, indici diversi | 9,11% | 9,11% | 13,39% | 1,31% | +7,80 [−7,85, +20,22] |
| USA | 28,57% | 26,45% | 10,88% | 7,59% | +20,98 [−12,25, +52,29] |
| Europa | 21,85% | 21,13% | 30,02% | 2,44% | +19,41 [−9,65, +59,84] |

Il graduale sceglie il conto che ha accumulato più capitale dopo una penalizzazione per il calo massimo eccedente quello di Ridge 0,1 + UNICA. Solo capitale elimina tale penalizzazione. Su TR i saldi coincidono fino al termine del 2025. A luglio 2026 solo capitale perde l’8,44% e il graduale il 15,82%. Nel 2026 fino a ottobre rendono il 33,90% e il 22,75%. Il vantaggio annuo di solo capitale è 3,75 punti con intervallo da −2,14 a +12,84. Su TR i cali massimi sono −14,87% e −17,57%. Con 30 punti base per lato i CAGR scendono al 19,76% e al 16,26%. Con una seduta di ritardo salgono al 26,61% e al 24,35%. Sono scenari separati.

La stima con finestra crescente usa nove caratteristiche su 127 chiusure, almeno 100 rendimenti validi e una chiusura alla vigilia. L’obiettivo è il rango del rendimento successivo a 21 sedute, con almeno cinque sedute di separazione e 12 mesi validi prima di stimare. Penalità Ridge 0,1, 0,01 e 1, incrociate con UNICA, E0013 ed E0414. Conti di selezione interni da aprile 2022, saldo e calo massimo disponibili fino alla prima apertura del mese precedente. Due migliori del semestre usa i rendimenti sui sei mesi conclusi e UNICA. Stop comune al 5,5%. Il gruppo esclusivo è stato definito dopo W18 e prima di osservare questi risultati W18B.

## 3. Quanto si conserva trasferendo i segnali storici?

**W18** conserva in partenza i segnali storici. Le coppie di sostituti minimizzano l’errore di replica centrato, con dati disponibili prima della scelta, 253 sedute e almeno 26 intervalli congiunti a cinque sedute. In assenza di un sostituto idoneo le versioni selettive mantengono lo strumento iniziale. [Conti](conti.csv) · [Abbinamenti](replica.csv) · [Differenze](confronti.csv).

| TR con segnali storici | Nuovi acquistati | Quota investita sui nuovi | CAGR | Saldo | Calo massimo |
|---|---:|---:|---:|---:|---:|
| W11 graduale | 0 | 0% | 79,25% | 52.271 € | −26,12% |
| Correlazione ≥ 0,90 ed errore relativo ≤ 0,45 | 8 | 19,57% | 79,03% | 52.090 € | −26,23% |
| Correlazione ≥ 0,75 ed errore relativo ≤ 0,75 | 19 | 50,98% | 59,74% | 37.707 € | −26,77% |
| Sostituzione totale, compresi abbinamenti deboli | 33 | 100% | 6,67% | 12.009 € | −29,50% |

La quota divide il controvalore giornaliero cumulato delle posizioni nuove per quello di tutte le posizioni. Con la soglia più severa, un ETF coreano su un indice già presente contribuisce per circa 12.297 € sui 42.090 € di utile. È il suo contributo contabile. Ripristinando il solo ETF coreano iniziale, il CAGR è 75,58%. Con un giorno di ritardo il 79,03% diventa 53,61%, con costi di 30 punti base diventa 71,83%. [Attribuzione](attribuzione.csv).

Forzando tutto sui nuovi nomi, la correlazione mediana delle coppie TR è 0,77 e passano la soglia più severa solo 18 assegnazioni su 70. Il 6,67% è inferiore al 18,07% del semestre con la stessa gestione. USA ed EU ottengono rispettivamente 44,06% contro 3,08% e 27,04% contro 0,86%. Il trasferimento dei segnali TR alla seduta USA successiva dà 49,63% in dollari contro −3,61%. I 13 percorsi ricalcolati sui nuovi ETF TR, che mantengono segnali esterni del vecchio catalogo, danno 22,80% con graduale e 28,22% con solo capitale. Questi risultati dipendono da informazioni esterne al gruppo W18B.

## 4. Quanto conta la fortuna?

Il graduale W18B supera i due migliori del semestre in tutti e quattro i gruppi, su TR in 19 mesi su 34 e in 15 finestre mobili di dodici mesi su 23. Gli intervalli delle quattro differenze comprendono zero e i gruppi condividono periodi ed esposizioni. Su TR il graduale è anche 0,51 punti sotto Ridge fisso. Intervalli descrittivi da 10.000 ricampionamenti appaiati di blocchi circolari di sei mesi, con date sincronizzate, senza riaddestramento. Gli intervalli simultanei correggono per i confronti nella rispettiva tabella. La ripetizione delle ricerche precedenti rimane fuori dal calcolo. Questi numeri non stimano la probabilità che la strategia sia frutto del caso.

W11 originale su TR supera il semestre di 44,03 punti annui, intervallo da −0,23 a +111,15. Togliendo a posteriori i tre mesi a maggior rendimento assoluto positivo il CAGR dei 31 rimasti è 46,12%. Escludendo insieme i due indici di produttori e minatori d’oro e quello di semiconduttori col maggior contributo, ottengo 37,46% mantenendo la scelta mensile del modello e −2,18% rifacendola. Cambiano 33 scelte su 34. Questa diagnosi a posteriori conserva segnali a monte. [Mesi](concentrazione.csv) · [Esclusioni](esclusioni.csv). Conservare la W11 originale per verifiche su date future. Nessuna promozione operativa.

## 5. Conti, limiti e replica

Prima apertura del 2 gennaio 2024 fino alla valorizzazione all’apertura del 2 novembre 2026. Capitale 10.000 € o 10.000 USD per gli USA. Quantità intere sul 95%, ticket di un’unità monetaria e 15 punti base per lato, altri 10 sugli stop. TR con prezzi nominali e dividendi separati, EU e USA rettificati. Prima delle imposte. Calo massimo alle aperture, Sharpe su rendimenti giornalieri con tasso zero. Dimensionamento al prezzo di apertura, validità della barra giornaliera e volumi osservati a posteriori rendono ottimistica la simulazione di esecuzione. Due dei 172 ordini del graduale TR W18B e quattro dei 159 della sostituzione severa superano il volume giornaliero della sede di riferimento. [Volumi](volumi.csv).

Confrontate 160 aperture e 160 minimi originali sui 44 ETF TR ricaricati dalla stessa fonte. Scarto relativo massimo 2,3 × 10⁻¹⁶ per eccesso. Tra le serie nuove nove movimenti giornalieri rettificati oltre il 25% in valore assoluto, una discrepanza nelle distribuzioni USA. Conservate le barre formalmente valide. Scartate quelle incoerenti o prive di volume. Sei controlli storici dei rendimenti mensili W17 riprodotti. Verifiche interne su 153 conti, 1.683 interruzioni alle date mensili e 27 curve. [Controlli](verifica.txt) · [Riepilogo figure](grafici.csv).

- **Solo nuovi, replica autosufficiente.** Estrarre Perseo_W18.zip e usare dalla cartella che contiene W18 il comando `bash W18/isolata.sh`. Ricrea i quattro CSV W18B in una directory temporanea, con sole date, nomi, prezzi, dati di borsa e classificazione dei nuovi ETF. Verifica le impronte e cancella solo la directory temporanea. Prova eseguita con quattro impronte coincidenti.
- **Lettura.** Nel pacchetto privato, W18/privato/curve_giornaliere.csv contiene le curve dei grafici con separatore punto e virgola. W18/privato/anagrafica.csv contiene la copertura per strumento, raw le serie scaricate e solo gli ordini e i conti W18B. Il PDF statico ha quattro pagine autonome e quattro dedicate al trasferimento.
- **Controlli storici W18.** Predisporre la [replica W17](../w17/README.md) con i [dodici archivi originali](../w17/input.sha256) in ../inputs rispetto alla directory di lavoro. Estrarvi W18 e lanciare `bash W18/replica.sh` dalla radice con W17 e W18 affiancate. L’opzione `completo` ripete anche le esclusioni. I file grezzi privati provengono da fonti.sh, scarica.py, integra.py ed espandi.py. Utilizzare le copie incluse per riprodurre questo campione. I cataloghi e i prezzi online possono cambiare.
- **Ambiente.** Linux, Python 3.12 con NumPy, pandas, SciPy e g++. Per il percorso completo servono anche le dipendenze W17, Matplotlib, ReportLab e una cartella /mnt/data scrivibile per i grafici. [Impronte CSV](esiti.sha256). Dati giornalieri e ordini restano privati.
