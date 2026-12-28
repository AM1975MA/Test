# Perseo ETF · W36, W36B e W36C

28 dicembre 2026 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/88341b280200703351ba5d3c0811783f63358130/research/perseo_20261124/et/w36/PIANO.md) · [Regole fissate prima dei conti](https://github.com/AM1975MA/Test/blob/154b47c04cca23ada10953f3f74886b89489e22a/research/perseo_20261124/et/w36/REGOLE.md) · [Calibrazione W36B](https://github.com/AM1975MA/Test/blob/3e0c4227291460f081e0b2deea02d2b80ab97ce7/research/perseo_20261124/et/w36/PIANO_B.md) · [Dipendenze W36C](https://github.com/AM1975MA/Test/blob/2d0883d40ef1fec9b48155e277dc84cefa295b3e/research/perseo_20261124/et/w36/PIANO_C.md) · [W35](../w35/README.md)

**Decisione.** BP rimane il riferimento. Nessuna delle 19 nuove regole W36 passa i [criteri fissati](verdetto.csv). Per TR la prova più promettente riguarda il rinvio degli acquisti troppo grandi rispetto alla liquidità visibile nella storia giornaliera. Occorrono dati indipendenti e verifiche sulla sede di esecuzione. W36B e W36C sono supplementi formulati dopo aver letto risultati sullo stesso periodo.

## Conti primari

2 gennaio 2020 – ottobre 2026, saldo finale all'apertura del 2 novembre prima degli ordini. CAGR e MaxDD percentuali, poi Calmar. [Dettaglio](cataloghi.csv) e [differenze](scarti.csv). Capitale iniziale 10.000, 95% investibile, quote intere calcolate alla vigilia, 1 per ordine, 15 punti base per lato, 10 aggiuntivi sugli stop. Cassa senza interessi, al lordo delle imposte. TR usa 1.848 ETF in euro nominali con dividendi separati. USA ed EU usano 76 e 159 ETF su serie rettificate in dollari ed euro. Saldi alle aperture.

|Area|BP|RELATIVA|MEDIA_D|INSIEME|
|---|---|---|---|---|
|TR|23,34 / −27,49 / 0,849|25,91 / −23,79 / 1,089|26,00 / −23,91 / 1,087|25,74 / −24,62 / 1,045|
|USA|39,16 / −24,26 / 1,614|37,69 / −22,23 / 1,695|38,85 / −22,23 / 1,748|36,98 / −22,23 / 1,663|
|EU|11,57 / −23,81 / 0,486|11,27 / −23,68 / 0,476|11,00 / −23,48 / 0,468|10,65 / −25,42 / 0,419|

Con capienza del 10% e una seduta di ritardo, INSIEME migliora insieme Calmar e Sortino rispetto a BP in 39/90 metà, rispetto a RELATIVA in 27/90. Solo 8 di queste 27 conservano entrambi i vantaggi dopo ogni [omissione di una revisione](esclusioni.csv). Si omette la modifica, conservando tutte le sedute. In 47 [finestre di 36 mesi](mobili.csv) la prima coppia di vantaggi ricorre 28 volte su TR, 30 su USA e 6 su EU. Le 15 divisioni in due metà per area condividono mercati e strumenti. Le finestre si sovrappongono. I conteggi descrivono stabilità, non frequenze indipendenti.

## Sei domande

1. **Conviene cambiare posizione?** Valore rispetto a mantenere, su cinque sedute con ritorno teorico al titolo iniziale. META, USCITA, ATTESA, RIENTRO e CAMBIO isolano le azioni. PURO seleziona fra i quattro tagli temporanei senza margine aggiuntivo. Su TR 21/55 proposte PURO valutabili rendono più del mantenimento. Media −0,92 punti. [Proposte](proposte.csv) e [azioni](azioni.csv). I conti applicano i pesi fino a nuova revisione o scadenza, costi e stop inclusi.
2. **Quale incertezza?** [Errori sulle posizioni](posizioni.csv) e sui cataloghi a 2/5/10/21 sedute. Sul catalogo TR a cinque sedute l'intervallo centrale nominale dell'80% copre il 79,63%, sulle posizioni di revisione il 59,47%. La frequenza di recupero va confrontata a parità di caduta iniziale.
3. **Quanto margine richiedere?** DINAMICA supera PURO su entrambi i rapporti in 77/90 metà, FISSA in 75. DINAMICA supera FISSA in 46, con 6/30 su TR. CODA e MEDIA_D includono penalità di rischio. [Contributi](contributi.csv).
4. **Serve ridurre il rischio comune?** INSIEME somma il filtro di coppia a MEDIA_D attraverso il minimo dei pesi consentiti. Vince in 23 metà e peggiora in 59. PARI e PROPORZIONE replicano il totale dei pesi programmati, lasciando possibili differenze nei riempimenti.
5. **Come stimare?** Ridge, regressione quantile, rete temporale inizializzata da zero con 10 rendimenti, 12 variabili di contesto, 12 unità tanh, Adam e quattro passaggi per settimana. La media Ridge/rete batte l'errore quadratico a cinque sedute della media passata in 83/90 metà sugli ammissibili e 61 sulle posizioni, a frequenze diverse. [Versioni esterne](modelli.json) riservate a eventuali prove dal 29 dicembre 2026, fuori dal campione disponibile.
6. **Quando rinviare?** Confronto fra volume positivo, ritardo isolato, capienza 10%, entrambi, stress 1% con ritardo e costi 30 + 50 sugli stop. Il volume consuntivo serve solo al riempimento. Se la quantità supera il 10% della mediana delle 20 sedute passate, RELATIVA su TR passa da 25,91% a 26,50% di CAGR con rinvio fino a due sedute e parziale alla scadenza. Con rinuncia scende al 22,64%. Mancano book della sede ed eseguiti del broker.

## Un layer, una domanda

Per ogni modifica identificare quali popolazioni e decisioni cambiano. Ricalibrare le stime dipendenti, mantenere un confronto isolato, trasferire le altre impostazioni del ramo di controllo e infine rivalutare i due rami simmetricamente sul solo passato. Registrare divergenze, costi e componenti mantenute fisse.

W36B corregge intervallo e recupero sulle posizioni attive. A cinque sedute [perdita quantile ed errore di Brier](calibrazione.csv) migliorano nelle 90 metà. Rispetto a MEDIA_D, CORRETTA migliora i due rapporti in 24 metà e li riduce in 61. La medesima larghezza dell'intervallo entra sia nel rischio sia nella soglia.

W36C separa coda, ampiezza nella soglia e recupero. [Confronti](cataloghiC.csv) · [Metà](panieriC.csv) · [Scelte diverse](scelteC.csv) · [Selezione libera](liberaC.csv). Restano fissi ranking BP, dati e modelli comuni sugli ammissibili, calendario e costi. Si ricalibra per ciascuna popolazione attiva prima degli interventi. Al primo giorno di ogni mese dopo i 25 iniziali, scelta sul Calmar più metà Sortino, entrambi limitati a ±5, in 24–36 mesi precedenti con un mese di distacco. I conti conservano capitale, posizioni, ordini e stato degli stop. Gli ordini rinviati seguono la decisione iniziale fino a un nuovo piano o alla scadenza.

Sulla riga tre_libera di TR, Calmar 0,985 senza correzioni, 0,923 con impostazioni trasferite e 1,008 dopo il riesame. Consentire anche la soglia fissa cambia il risultato. Con soglia dinamica imposta la differenza dopo il riesame è −0,030. Non sommare contributi con riferimenti diversi. Il controllo libero fra 312 configurazioni perde CAGR rispetto a BP in tutti i cataloghi.

Fra le 90 metà, con le tre correzioni e soglia a scelta 12 passano dal peggioramento di entrambi i rapporti al miglioramento di entrambi, 7 nella direzione opposta. Dopo il riesame sono 29 i vantaggi congiunti e 53 i peggioramenti. La soglia dinamica contro fissa dà 65 miglioramenti e 20 peggioramenti, ma nei due rami le azioni sono obbligatoriamente abilitate. Permetterle contro disattivarle porta a 22 vantaggi e 63 peggioramenti. Il primo confronto da solo non giustifica l'attivazione.

Con RELATIVA il rinvio aiuta 27/30 metà TR. Su piani rivalutati aiuta 24/30 e il CAGR del TR completo passa da 21,60% a 23,51% mentre il MaxDD passa da −23,98% a −24,16%. Nei soli 57 mesi da febbraio 2022 aiuta 18/30. In EU migliora 19/30 metà sull'intero periodo ma peggiora il catalogo completo. Negli USA non modifica il risultato. Sono simulazioni, non istruzioni operative.

## Verifiche e limiti

Ciascuno dei 93 universi ha un proprio walk forward. Ogni mese W36 utilizza esempi settimanali con ultimo esito a 21 sedute già noto da almeno cinque sedute. Avvio dopo 26 settimane mature. Selezione interna su 13–52 errori emessi e maturati nel passato. [Registro](stime.csv). W36B e W36C rispettano il distacco di cinque sedute per ogni orizzonte di calibrazione. I controlli coprono 13.392 conti W36/B, inclusi 1.860 confronti congelati, e 3.441 percorsi esterni C con troncamento dei dati, ordini e saldi. [Controlli W36](verifiche.csv) · [Controlli W36C](verificheC.csv). Il distacco minimo della selezione di portafoglio C è di 18 sedute.

Nessuna anticipazione rilevata nei controlli. Storico già usato per molte scelte, composizioni retrospettive e tracciabilità parziale U109/F7/U76. Gli [intervalli simultanei](intervalli.csv) riguardano il confronto primario W36 su 10.000 ricampionamenti sincronizzati a blocchi circolari di 6 mesi, sensibilità 3 e 12, senza ristima. Gli intervalli del Calmar dei tre cataloghi includono zero. Le 312 alternative di C aumentano il rischio di selezionare rumore. Il riesame è uno strumento diagnostico, non una conferma indipendente.

## Riproduzione

Linux, Python 3.12 con NumPy, pandas e SciPy, g++17 per i predecessori, unzip e sha256sum. Operare dalla radice estratta dello ZIP privato.

- `bash W36/replica.sh --verifica` verifica impronte e conti principali. `bash W36/replica.sh --statistica` rigenera anche gli intervalli e le sintesi, compreso W36C. Il PDF si genera con `python W36/rapporto.py` usando ReportLab e Inter nel percorso indicato nel sorgente.
- Per rifare stime, conti e confronti partire da una radice nuova con la sola cartella W36 e usare `bash W36/replica.sh /percorso/archivi`. I 26 ZIP pregressi sono identificati in [input.sha256](input.sha256). W35B_episodi documenta l'origine della domanda. Non è un input predittivo.
- Nell'archivio privato, fit conserva stime, log e valutazioni. run conserva pesi, saldi v0–v6 con indici r0–r6 nell'ordine di regole.py. Per i casi primari e i cataloghi completi f e b identificano eseguiti e limiti per conto. Lo scenario 3 è cap_rit, 5 e 6 sono rinvio e rinuncia per INSIEME e RELATIVA. cal contiene W36B. rami contiene valutazioni interne, scelte mensili, serie esterne e ordini dei cataloghi W36C. universi, universiB e universiC contengono le misure di dettaglio.
- In [configurazioni.csv](configurazioni.csv) le righe sono numerate da zero. Base 0/1/2 per BP/TEMPI/RELATIVA, soglia 0/1/2 per fissa/dinamica originale/dinamica ricalibrata. Gli altri interruttori valgono zero o uno. Per la sola attivazione delle azioni il caso fisso usa MEDIA_D, il trasferimento usa la soglia fissa iniziale. Il riferimento del rinvio fisso è RELATIVA senza altre novità. La colonna solo_riesame isola la differenza tra scelta rivalutata e trasferita. Nel repository pubblico compaiono solo codice, impronte e risultati aggregati.
