# Perseo ETF · Kronos come indicatore di regime

**KR13–19 · 1° gennaio 2027 · Esito di ricerca.** Mantenere Z e I150. Quando il paniere previsto a 21 sedute scende, ridurre al 75% le due componenti del piano peggiora il saldo in tutti i 24 confronti fra tre aree, due portafogli e quattro scenari. L’effetto di protezione negli USA rimane un’ipotesi da controllare su dati nuovi.

## Quanto rende il conto e quanto scende

Conti aperti con 10.000 € il 2 aprile 2024. Dal 1° luglio 2024 al 2 novembre 2026 si misura la gestione attiva della quota. La ricchezza iniziale della finestra varia tra mercati per la performance di aprile–giugno. Nelle tabelle i cali sono dal massimo precedente nella finestra attiva e i saldi sono del conto intero. Scenario ordinario c1.

| Area | Saldo Z | Con Kronos | Differenza | Calo Z | Con Kronos | Mesi ridotti |
|---|---:|---:|---:|---:|---:|---:|
| TR | 35.029 € | 28.073 € | −6.956 € | −23,60% | −21,08% | 19/28 |
| USA | 39.130 € | 36.282 € | −2.849 € | −19,95% | −16,25% | 17/28 |
| EU | 14.780 € | 14.038 € | −741 € | −12,95% | −12,95% | 16/28 |

Differenze calcolate prima dell’arrotondamento. Su I150 il saldo passa da 36.232 a 28.732 € in TR, da 36.995 a 34.201 € negli USA e da 14.649 a 13.981 € in EU. Il taglio al 50% sacrifica altro rendimento in tutte le aree su Z c1. I risultati simulati includono le commissioni del modello. Le imposte e i costi di cambio rimangono esclusi.

## Il costo dei falsi allarmi

- **TR.** Kronos riconosce 6 dei 9 mesi negativi di Z, ma anticipa un ribasso in 13 mesi positivi. Il taglio riguarda 7 dei 9 mesi forti. I 19 ordinari passano da −14,22% a −10,44% e i 9 forti da +307,10% a +212,49%. Nel febbraio 2026 Z guadagna il 24,98%, la versione ridotta il 16,69%. Lo stallo massimo scende da 175 a 165 sedute.
- **USA.** Nei 22 mesi ordinari il composto sale dal 17,78% al 19,44%. Nei 6 forti passa dal 185,36% al 160,90%. I tre migliori sono preservati, con +95,40% contro +95,13%. La durata massima sotto il massimo resta 74 sedute. K75 supera il controllo a moltiplicatore medio di 2.841 € e l’inversione di 2.670 € in c1. Entrambi i vantaggi restano positivi negli altri tre scenari su Z. Il saldo c1 si colloca quinto in 28 traslazioni del segnale. Dal dicembre 2025, negli ultimi 11 mesi già esaminati, +117,57% contro +116,40% di Z. Gli intervalli simultanei restano inconcludenti.
- **EU.** Riconosciuti 8 dei 10 mesi negativi con segnale. Altri 8 allarmi sono falsi e colpiscono tutti i tre mesi migliori. Il loro composto cala da +27,95% a +21,19%. Gennaio 2025 resta al piano pieno per assenza del segnale utile. Nessun mese di Z c1 raggiunge il 10% nel periodo.

La frequenza di successo e l’effetto economico rispondono a domande diverse. A 21 sedute, sulle date di origine, il segno del valore in euro del conto Z c1 ha un’accuratezza bilanciata del 54,02% TR, 51,19% USA, 55,79% EU. Sui mesi con segnale si ottiene 49,12%, 57,14% e 66,47%. La misura è la media delle frazioni di rialzi e ribassi riconosciuti. Nel conto contano anche l’ampiezza dei movimenti, gli eseguiti e le posizioni ereditate.

## Protocollo e robustezza

[KR13 · Piano fissato prima del confronto](PIANO.md). KR14 ha ricostruito dal motore X3 e verificato i 24 percorsi di TC10 (saldi e ordini). KR15 ha simulato 240 conti, con 10 regole per ciascuna combinazione area, portafoglio, scenario. Si mantengono gli ETF del piano, la quota indice, le protezioni, i vincoli di negoziazione e le regole di rientro. Il moltiplicatore si applica ai pesi obiettivo attivo e indice, con residuo in liquidità infruttifera. Nessun incremento oltre il piano. I pesi effettivi cambiano per cassa prudenziale, arrotondamenti e ordini ineseguiti.

- Kronos-mini, otto traiettorie per strumento, da 10 a 20 ETF liquidi di X6 per data. Si media il rendimento previsto fra apertura al passo 1 e apertura al passo 22, prima sui percorsi e poi sugli strumenti. Il segnale non legge gli esiti né seleziona per disponibilità delle aperture future. Date allineate sul calendario di ciascuna area. Ultima previsione di fine mese vecchia al massimo cinque sedute. Il piano si applica a partire dall’apertura successiva oppure dopo due sedute. Le origini con parte del calendario replicata a fine serie sono escluse. I confronti sul segno di Z impiegano 119, 117, 115 date sovrapposte, distinte dal campione di KR12 che richiedeva anche tutte le aperture realizzate degli ETF.
- K75, K50 e Inv75 mantengono il 75%, il 50% o il 75% del piano quando il rispettivo segnale è negativo. Per Inv75 il segnale è l’opposto del rendimento medio passato a 21 sedute. Fisso usa sempre l’87,5%. Media usa il moltiplicatore medio giornaliero di K75 noto a posteriori, solo per confronto. I pesi realizzati non sono identici. MetaA e MetaB usano quattro traiettorie ciascuna. Le due metà discordano in 3, 1, 0 mesi con segnale. Ant5 e Ant10 anticipano di 5 o 10 sedute la data di acquisizione del segnale.
- Scenari c1 e c2 con 15 punti base per lato, 10 di scostamento sugli stop e capienza del 10%. Scenari s1 e s2 con 30 e 50 punti base e capienza dell’1%. Il suffisso indica il ritardo in sedute. Un’unità di valuta locale per eseguito, quote intere e vincoli di X3 E/J. Capienza calcolata sul minimo fra mediana passata e volume giornaliero, senza evidenza di esecuzione in asta. Per USA usati i cambi di TC09, con i valori iniziale e finale di quel protocollo. Nessuna liquidazione conclusiva.
- Mesi da prima apertura a prima apertura, forti se Z c1 guadagna almeno il 10%. La composizione dei gruppi è fissa all’interno di ogni area. I rendimenti dei gruppi si compongono moltiplicando i fattori di crescita. Il rendimento da dicembre 2025 parte dalla prima apertura del mese. Volatilità e Sharpe su rendimenti semplici giornalieri con 252 sedute e riferimento zero. Il CAGR usa i giorni di calendario. Lo stallo riparte all’inizio della finestra. Le differenze mensili rispetto alla base includono gli effetti del percorso e non isolano la singola decisione.
- KR16 usa gli stessi blocchi circolari di 2 o 4 mesi per ogni serie e 9.999 ricampionamenti. Intervalli al 95% con massimo degli scarti assoluti standardizzati su 18 confronti (3 aree × 2 basi × 3 riferimenti), in punti base logaritmici medi mensili. Nessun limite inferiore positivo. Le traslazioni ruotano le decisioni tra mesi validi conservando gli altri mesi, con nuova simulazione. Sono controlli a posteriori. Manca una conferma fuori campione.
- KR17–18 verifica esplorativa su 27 mesi fino alla prima apertura di ottobre 2026. Si usano alternativamente l’ultima previsione entro cinque sedute o la media dei moltiplicatori decisi sulle origini degli ultimi 21 giorni di borsa. In entrambi i casi nessuno dei 24 confronti supera il saldo di base. Sono 120 conti inclusi i riferimenti e i controlli. Non sommare queste prove come osservazioni indipendenti.
- KR19 ha riprodotto i 13 CSV in una seconda cartella. I 24 indicatori TradingCalc riguardano le serie di Z e Z con K75 in c1. La verifica del rendimento annualizzato usa la convenzione di 252 sedute di TradingCalc separatamente dal CAGR di calendario.

## Fonti e replica

[Controlli](out/controlli.csv) · [Conti](out/conti.csv) · [Costi e ordini aggregati](out/esecuzione.csv) · [Verifiche contabili](out/audit.csv) · [Criteri](out/criteri.csv) · [Segno](out/direzione.csv) · [Contributi mensili](out/attribuzione.csv) · [Intervalli](out/intervalli.csv) · [Stabilità](out/stabilita.csv) · [Traslazioni](out/traslazioni.csv) · [Frequenza](out/frequenza.csv) · [TradingCalc](out/tradingcalc.csv) · [Replica](replica.txt).

Nel pacchetto privato Perseo_KR18.zip si trovano anche la tabella completa dei mesi, i percorsi giornalieri, gli eseguiti simulati, le previsioni aggregate, le risposte TradingCalc e il rapporto interattivo. Per la riproduzione usare una copia di lavoro, Bash, sha256sum, unzip e Python 3.12 con NumPy 2.3.5, pandas 2.2.3 e PyArrow 25.0.1. I comandi riscrivono i file derivati. Nessun accesso di rete richiesto.

```bash
bash run.sh replay
bash run.sh full /percorso/archivi
```

Il primo comando rigenera otto tabelle e il rapporto dai dati conservati e verifica tutte le tredici tabelle. Il secondo esegue nuovamente tutti i conti usando gli otto archivi le cui impronte sono in origini.sha256 e replica.txt. Usa le risposte TradingCalc archiviate. Per il controllo facoltativo del rapporto usare verifica_html.py con Playwright e Chromium. La replica sul medesimo storico non risolve il limite dei 28 mesi o la selezione retrospettiva. Le serie non permettono di provare l’intera stagnazione del 2022–24. Rivalutare il segnale solo su nuove osservazioni con la stessa regola, confrontando in particolare la riduzione del rischio USA con una quota fissa e il costo dei migliori mesi persi.
