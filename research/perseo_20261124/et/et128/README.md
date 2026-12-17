# Perseo ET128 · Stop adattivi e costo delle uscite anticipate

18 dicembre 2026 · [Protocollo registrato](../../../../docs/perseo/esperimenti/2026-12-18_ET128_v1.md) · [Rapporto da scaricare](Perseo_ET128.html) · [147 conti](Perseo_ET128_conti.csv) · [Ipotesi di partenza](../et127/README.md)

**Conservare la soglia basata sulla volatilità per ulteriori verifiche, soprattutto su TR.** A piani invariati UNICA ha meno stop, costi medi inferiori e un CAGR più alto in tutti i panieri. La media dei tre mesi peggiori si aggrava in USA e TR. Togliendo i tre mesi più favorevoli alla differenza, il vantaggio logaritmico di questa regola rispetto al 5,5% sulla selezione UNICA diventa negativo in tutti e tre. Nessuna delle 42 differenze prespecificate supera il controllo simultaneo. Nessuna modifica di produzione.

## Il conto con le scelte di UNICA

| Soglia | CAGR USA | CAGR EU | CAGR TR | Calo max USA | Calo max EU | Calo max TR |
|---|---:|---:|---:|---:|---:|---:|
| Fissa 5,5% | 50,30% | 24,36% | 43,69% | −24,84% | −18,83% | −26,31% |
| Volatilità | 52,51% | 24,61% | 50,23% | −20,98% | −18,83% | −26,25% |
| Quantile | 56,60% | 24,35% | 44,16% | −23,81% | −18,83% | −26,16% |
| Fissa 8% | 50,75% | 21,25% | 46,20% | −22,82% | −19,77% | −24,35% |
| Stop rapido disattivato | 50,58% | 23,01% | 46,37% | −24,60% | −19,77% | −25,62% |

La volatilità riduce gli stop da 56 a 19 negli USA, da 10 a 8 in EU e da 37 a 16 in TR. Le commissioni medie mensili in punti base passano da 39,29 a 30,77, da 28,52 a 28,37 e da 44,79 a 39,32. Il capitale investito medio cresce da 87,33% a 91,41%, da 89,87% a 90,20% e da 92,64% a 95,53%. In TR i tre mesi peggiori passano in media da −12,48% a −14,22%. Su UNICA USA il quantile supera lo schermo economico descrittivo, ma il vantaggio locale cambia segno omettendo i tre eventi più favorevoli. Non scegliere retrospettivamente una regola diversa per mercato.

## La sola uscita sullo stesso evento

| UNICA con soglia di volatilità | USA | EU | TR |
|---|---:|---:|---:|
| Scatti del fisso con esito a cinque sedute | 55/56 | 10/10 | 35/37 |
| Vendite che si sarebbero evitate | 38 | 2 | 21 |
| Casi in cui attendere ha aiutato / penalizzato | 19 / 19 | 2 / 0 | 14 / 7 |
| Contributo medio delle vendite evitate, pb | +48,64 | +74,95 | +151,06 |
| Contributo di vendite a prezzi inferiori, pb | −48,22 | −9,78 | −46,72 |
| Variazione media rispetto al 5,5%, pb | +0,42 | +65,17 | +104,34 |

I valori sono in punti base della posizione all’apertura. Entrambi i contributi sono divisi per tutti gli eventi valutabili. Su TR il fisso perde in media 174,99 pb rispetto a mantenere fino alla quinta apertura successiva. La volatilità perde 70,65 pb. L’adattamento riduce il danno su queste date. Questo giudizio è distinto dall’utilità dello stop nel conto completo. Il numero di vendite evitate sull’insieme comune differisce dalla variazione di stop dei conti perché cambiano esposizione, rientri ed eventi successivi.

Per ogni posizione detenuta dopo il ribilanciamento e prima dello stop fisso si usa la stessa quantità. Il differenziale netto è il prezzo di vendita meno il prezzo alla quinta apertura, al netto di una vendita simulata, diviso per il prezzo all’apertura iniziale. Se non si vende il differenziale è zero. Non si aggiungono altri ordini. Eventi sovrapposti, anche oltre il rinnovo. Si escludono gli esiti senza apertura osservata. [Tutti gli eventi aggregati](out/events.csv) · [Variazioni per data](out/changes.csv) · [Sensibilità](out/sensitivity.csv)

## Quanto dipende dai layer a monte e a valle

PO usa la rosa di dieci di ET90 e ORIG per i due posti. Il confronto primario usa metà della quota per ciascuno. I controlli usano PO a minima varianza, OO con rosa e selettore ORIG e VO con rosa di volatilità e selettore ORIG. Le scelte e i pesi obiettivo coincidono tra le politiche di uscita dello stesso piano. Possono cambiare l’investito effettivo e la sequenza degli ordini.

- **PO su TR.** Il passaggio dal fisso alla volatilità porta il CAGR dal 52,45% al 76,69%, il calo massimo da −38,99% a −37,67%, la volatilità dal 37,74% al 45,04%. Gli stop passano da 120 a 20 e i costi mensili da 66,42 a 41,91 pb. Senza stop rapido il CAGR è 77,73%. Sui 116 eventi valutabili il differenziale di uscita è +128,55 pb, ancora +62,76 pb togliendo i tre più favorevoli. Il solo filtro di volatilità VO guadagna anch’esso 25,44 punti di CAGR passando allo stop di volatilità.
- **Rientro.** Con LOCK1 il CAGR di PO su TR passa dal 40,67% al 69,15%. SHOCK_DEPTH resta più alto in valore assoluto. Con UNICA TR il fisso e la volatilità con LOCK1 ottengono rispettivamente 40,76% e 44,27%. Non emerge un’interazione statisticamente stabile.
- **Ritardo.** Con esecuzione ritardata di una seduta il calo massimo di PO su TR raggiunge −48,89%, peggio di 11,60 punti rispetto al fisso nello stesso scenario. UNICA TR supera il margine di deterioramento di un punto nello stress congiunto. [Schermo per piano](out/screen.csv)
- **Rischio a posteriori.** Portando i rendimenti giornalieri di PO con stop di volatilità alla volatilità del PO fisso, il CAGR TR diventa 63,34% contro 52,45%. Alla volatilità di UNICA diventa 42,11% contro 43,69%. Per UNICA stessa la soglia di volatilità a rischio pareggiato ottiene 49,01% / 24,56% / 47,20% in USA / EU / TR. Il controllo aggiuntivo mantiene a rendimento zero la parte non investita e presuppone ripartizione giornaliera senza nuove commissioni. Usa la volatilità dell’intero periodo ed è solo descrittivo. [Tutte le coppie](out/matched.csv)

## Regole e controlli

Stato ereditato dal 2020 con capitale originario di 10.000 USD per USA o EUR per EU e TR. Da gennaio 2022 a ottobre 2026 con valutazione alla prima apertura di novembre. Una barriera giornaliera viene calcolata sotto l’ultima chiusura del motore. In caso di scatto si simula la vendita al minore fra apertura e barriera. Stop di volatilità dalla precedente regola U93, tre deviazioni standard dei log rendimenti delle ultime 63 sedute, almeno 50 valide. Seconda regola al quantile empirico 97,5% del ribasso dalla chiusura precedente al minimo, 126 sedute precedenti con almeno 100 valide. Entrambe limitate a 5,5–12%, ripiego al 5,5%. Controllo dei prefissi e ricalcolo diretto a date campionate. Le impronte delle distanze sono state depositate prima dell’analisi.

Per paniere, 25 conti base, 6 con rientro alternativo e 18 sotto stress. Commissioni di 15 pb per lato più 1 per ordine, stress con quota proporzionale raddoppiata, ritardo di una seduta o entrambi più 10 pb sugli stop. I vincoli di negoziazione e gli altri controlli di rischio restano attivi anche senza stop rapido. I conteggi dei rientri possono includere un’uscita precedente alla finestra. Riconciliazione di ordini e saldi con 39 percorsi ET127 e controllo della replica tramite SHA-256. Le quotazioni e gli eseguiti sono simulati, disponibilità storica e slittamento reale rimangono limiti del campione.

[Intervalli](out/bands.csv) simultanei al 95% sulle 42 differenze mensili logaritmiche, 12.000 ricampionamenti circolari di 6 mesi, sensibilità 3 e 12. I confronti includono le differenze di vantaggio fra rientri e fra piani. Il sottoperiodo dal 2024 è incluso nei 58 mesi. Nessuna validazione prospettica.

## Replica

[Registrazione](https://github.com/AM1975MA/Test/commit/2b81930b3dc064edf860d8e01c013364112f34ce) · [Soglie congelate](https://github.com/AM1975MA/Test/commit/2e25684a0f626179101bb30b4a5850ea3951ac51) · [Risultati](https://github.com/AM1975MA/Test/commit/86fd325f788b3c0662d243912c369f81900e29e8). Dalla cartella research/perseo_20261124/et ripristinare i pacchetti privati Q e M5 secondo [impronte](inputs.sha256), con le versioni di [ET126](../et126/environment.txt). I file ET127 di controllo sono verificati da [check_inputs.sha256](check_inputs.sha256). Gli archivi originali rimangono privati.

```bash
bash et128/replica.sh
python3 et128/report.py
```
