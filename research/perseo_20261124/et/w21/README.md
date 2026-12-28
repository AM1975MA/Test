# W21 · Tarare i sette layer migliora la strategia?

28 dicembre 2026 · Chat ETF «Prova», seguito di W20. [Piano registrato prima degli esiti](https://github.com/AM1975MA/Test/blob/1dd86c7b4de273a8d62130a339650c8bce3c6cad/research/perseo_20261124/et/w21/PIANO.md) · [Codice del conto](https://github.com/AM1975MA/Test/blob/f13b41dcf1ec73020c3759c812d504f53866f2dd/research/perseo_20261124/et/w21/esegui.py) · [Esiti verificati](https://github.com/AM1975MA/Test/blob/6520b32ba748684c2250ee39dc2eba88ba6c4fee/research/perseo_20261124/et/w21/confronti.csv). Ricerca storica esplorativa. Non sono stati inviati ordini.

**Esito sfavorevole su TR per la taratura mensile congiunta.** T somma sette decisioni su parametri interni. D mantiene un voto per coppia diversa e lo stop dinamico di W20. I 13 modelli restano tutti in uso, senza un supervisore che ne selezioni uno. T chiude dietro D in 24 panieri TR su 30. Perde 9,42 punti annui in mediana e il calo massimo peggiora di 2,70 punti, a parità di paniere. Peggiorano anche Sharpe (−0,29) e costi (+244 € nel periodo). T batte D per rendimento e calo massimo insieme solo in 4 panieri. Tenere Ridge 0,1 + UNICA come riferimento e D e XD101 come confronti congelati per le osservazioni future. Nessuna modifica operativa.

## 1. Quali parametri aggiungono valore da soli?

Si confronta il CAGR di ogni conto con quello dello stesso paniere sotto D. La mediana dei 30 scarti nell'area misura l'effetto. La colonna «In T» verifica l'effetto marginale nel conto ricomposto della domanda 2. Un segno positivo indica maggiore crescita. [Confronti e conteggi](confronti.csv) · [Frequenze e margini interni](tarature.csv) · [Attività e attriti](attivita.csv).

| Layer tarato | Solo TR | In T su TR | In T USA | In T EU | TR in T, meglio / pari / peggio |
|---|---:|---:|---:|---:|---:|
| L08 · correzione delle repliche | +0,63 | −0,59 | −0,25 | +0,07 | 14 / 0 / 16 |
| L09 · incentivo a mantenere i due ETF | 0,00 | 0,00 | 0,00 | 0,00 | 4 / 22 / 4 |
| L10 · fascia senza ribilanciamento | 0,00 | 0,00 | 0,00 | 0,00 | 0 / 30 / 0 |
| L11 · riduzione per correlazione | −0,71 | −0,55 | 0,00 | 0,00 | 1 / 10 / 19 |
| L12 · capitale e pesi | −3,32 | −2,13 | +0,94 | +1,11 | 9 / 0 / 21 |
| L13 · distanza dello stop | −5,12 | −3,41 | −0,40 | −1,41 | 7 / 0 / 23 |
| L14 · attesa per il rientro | −0,98 | −0,75 | −0,08 | 0,00 | 2 / 8 / 20 |

- **L13** modifica lo stop del conto dopo le uscite delle proposte. La selezione interna TR sceglie la distanza fissa del 5,5% in 601 mesi-paniere su 1.020. Il passaggio da M13 (T con stop dinamico originale) a T genera 973 stop contro 664 complessivi, con una mediana appaiata di 13 stop in più, 90,70 € di commissioni e attrito proporzionale aggiuntivi, −1,68 punti di volatilità e −0,01 di variazione del calo massimo. Lo svantaggio di CAGR rimane togliendo ciascun mese a turno. I numeri riguardano il cambio della distanza, non la rimozione dello stop.
- **L12** cambia l'allocazione, con 129 cambi di impostazione sulle 30 traiettorie TR. Aggiunto da solo migliora 5 panieri TR e peggiora gli altri 25. Nella ricomposizione aumenta il calo massimo in 26 casi. Sul catalogo TR intero, invece, contribuisce per +6,51 punti a T. Come diagnosi descrittiva, la variante fissa con pesi di D e budget standard (L12_2, D101 di W20) vale 40,10% di CAGR mediano. Rispetto a D migliora il rendimento in 25 casi e peggiora il calo massimo in 29 su 30. XD101 migliora il calo in 24 con una perdita appaiata di 2,93 punti di CAGR. Confronti secondari su uno storico già esaminato.
- **L08** cambia segno fra impiego isolato e composizione su TR. L09 sposta pochissimi conti e la mediana resta nulla. **L10** non supera la soglia interna di 0,02 in nessuna delle 3.162 finestre. Le fasce fisse sono nei risultati e possono cambiare gli ordini. L11 e L14 non evidenziano un beneficio di crescita generalizzato.

## 2. Che cosa resta quando le tarature sono attive insieme?

Ogni mese l'ottimizzazione di ciascun parametro avviene sulla base D, con le altre impostazioni congelate. Si ricompongono poi tutte le scelte in T. M08–M14 riportano solo il parametro indicato al valore di D e conservano le altre sei decisioni. Gli effetti non si sommano. La posizione, la cassa e gli stop attivi proseguono fra mesi. La procedura stima i parametri separatamente. Le scelte interagiscono sul conto. Nessuna ricerca del massimo fra tutte le combinazioni.

| CAGR mediano | TR | USA | EU |
|---|---:|---:|---:|
| R · Ridge 0,1 + UNICA | 17,25% | 8,66% | 15,99% |
| R010 · stessi nomi e capitale Ridge, pesi uguali | 19,21% | 10,71% | 15,91% |
| D · voto per coppia | 33,69% | 24,78% | 14,04% |
| XD101 · budget standard con limite di volatilità | 31,84% | 22,12% | 12,44% |
| T · layer tarati | 25,25% | 22,36% | 12,37% |
| T meno R, mediana degli scarti in punti | +0,67 | +12,38 | −2,33 |
| T meno D, mediana degli scarti in punti | −9,42 | +0,42 | +0,36 |

Le mediane di due colonne di risultati possono provenire da panieri diversi. Il confronto decisionale usa gli scarti entro paniere, quindi anche il segno può cambiare. USA ed EU danno un lieve vantaggio appaiato a T contro D, ma il calo massimo peggiora di 0,19 e 2,40 punti rispettivamente. [Tutte le celle, p10, rischio, Sharpe, ordini e costi](risultati.csv). I codici Lxx_n indicano l'opzione fissa n contando da zero nel piano. Per le celle fisse è riportato lo scenario base. Per i sette layer tarati, le sette rimozioni, T e i quattro riferimenti sono riportati tutti e tre gli scenari.

| Catalogo completo | R | D | XD101 | T | Calo di T |
|---|---:|---:|---:|---:|---:|
| TR | 28,33% | 54,52% | 49,16% | 41,09% | −27,56% |
| USA | 9,56% | 46,56% | 42,28% | 56,58% | −21,51% |
| EU | 21,87% | 27,23% | 25,39% | 25,94% | −8,98% |

Sul catalogo TR intero, T porta il saldo simulato a 26.525 € contro 34.317 € di D e 20.274 € di R. Le perdite dal massimo sono rispettivamente 27,56%, 20,54% e 30,18%. [Cataloghi](cataloghi.csv) · [Saldi mensili dei cataloghi](curve.csv).

## 3. Quanto è stabile il risultato?

- **Esecuzione.** T meno D sui panieri TR vale −9,42 punti alla prima apertura prevista, −6,06 con una seduta di ritardo e −5,60 nello scenario severo. Rispetto a R, +0,67 / −5,72 / +3,42. Lo scenario severo agisce contemporaneamente su ritardo, costi e volumi, per cui può cambiare anche le posizioni. Su TR intero 2 dei 136 acquisti di T nel caso base superano il volume giornaliero del listino di riferimento e 45 superano l'1% del volume mediano precedente. [Volumi](liquidita.csv). La liquidità sul broker rimane da verificare.
- **Periodi.** Escludendo i rendimenti del 2026 T meno D resta a −7,01 punti e T meno R scende a −2,14. Rimuovendo un mese comune alla volta il primo scarto rimane negativo in tutte le 34 prove, da −11,57 a −5,70. Si mantengono le decisioni originarie e si sottrae la durata rimossa. [Periodi](periodi.csv) · [Singoli mesi](mensili.csv).
- **Incertezza.** 10.000 ricampionamenti simultanei di blocchi circolari di 6 mesi, senza ristima. Massimo standardizzato sui 108 contrasti registrati, con 37 scarti privi di variabilità apprezzabile lasciati senza intervallo. Tutti i 71 intervalli stimabili al 95% comprendono zero. Per T meno D sui panieri TR da −27,04 a +8,20 punti. [Intervalli descrittivi](intervalli.csv). Riuso delle stesse 34 date, sovrapposizione di ETF e ricerca pregressa impediscono una conferma indipendente. Esito statistico inconclusivo. Riprendere su date nuove, senza tarature ulteriori su questi esiti.

## Calendario, revisione e replica

Gennaio 2024–ottobre 2026, saldo finale all'apertura del 2 novembre 2026. 93 conti di partenza, 3.162 finestre. Le simulazioni interne espansive partono ad aprile 2022 e si fermano alla prima apertura del mese precedente, ordini del taglio esclusi, almeno 18 sedute prima della decisione. Il criterio è il logaritmo della crescita netta meno il massimo calo logaritmico, con margine di 0,02 per lasciare la regola di D. I segnali a monte dipendono da W19 e W20, con Ridge a 21 sedute, almeno cinque di attesa e 12 gruppi, e S11 su dati maturi. [Controlli temporali](prefissi.txt). Ricalcolati i 13 profili dai piani W19, i 372 trimestri di S11 con esiti oscurati e un campione di 27 verifiche per ciascuna delle due famiglie di piani. Restano aperte la provenienza completa di U109/F7/U76 e le distorsioni del catalogo retrospettivo.

10.000 € TR ed EU e 10.000 $ USA. Quote intere sul 95%, ticket di un'unità, 15 punti base per lato, slittamento aggiuntivo 10 sugli stop. TR nominale con dividendi separati. Esecuzione e dimensionamento alla medesima apertura, ante imposte. Caso severo con ritardo di una seduta, 30 punti base per lato e 50 aggiuntivi sugli stop, tetto dell'1% della mediana delle 20 sedute precedenti sugli acquisti. I costi riportati sommano ticket e quota proporzionale. Lo slittamento è nei prezzi.

- [Controlli](statistica.txt) · [Tarature](verifica.txt) · [Rientri](rientri.txt). Confrontati 6.789 conti esterni, saldi riconciliati entro 3,64 × 10⁻¹¹ e 1.116 repliche dei riferimenti con NAV e ordini identici a W20. Riesame separato delle 22.134 decisioni, del cambio mese e della fascia di ribilanciamento. Il controllo sulle barre conferma 4.937 rientri dopo stop, di cui 1.097 prima della scadenza con conferma valida. Prova tecnica, senza valore di conferma su periodi nuovi.
- Nel pacchetto privato eseguire dalla directory superiore a W21 `sha256sum -c W21/esiti.sha256` e `sha256sum -c W21/privati.sha256`. Per ricalcolare i riepiloghi dalle matrici salvate, `python W21/statistica.py` e `python W21/verifica.py`. Per il PDF eseguire `python W21/rapporto.py` con i font Inter indicati nel file.
- Per una replica da zero dei calcoli W21, estrarre in una directory nuova il solo codice W21 con le impronte, senza privato. Collocare in una cartella separata i quattordici ZIP privati elencati in [input.sha256](input.sha256). Eseguire `bash W21/replica.sh /percorso/archivi`. Linux, Bash, unzip, g++ C++17, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, ReportLab per il PDF. JOBS regola il parallelismo. Seconda esecuzione in directory pulita dagli stessi input, 14 esiti e 95 file privati identici byte per byte. I 93 NPZ comprendono obiettivi, posizioni richieste, configurazioni, curve e ordini simulati. I due CSV privati riportano decisioni e conti individuali. L'archivio privato e le quotazioni non sono sul repository.
