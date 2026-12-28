# W23 · Confronto dopo l’isolamento dello stop

28 dicembre 2026 · Chat ETF «prosegui» dopo [W21-N](../w21n/README.md). [Piano anteriore ai nuovi risultati economici](https://github.com/AM1975MA/Test/blob/e285ad9da83bfaa35a4ad5669bf0eed9ca677717/research/perseo_20261124/et/w23/PIANO.md) · [Diagnosi aggiunta dopo il primo confronto](DIAGNOSI.md) · [Controlli](verifica.txt) · [Statistiche](statistica.txt).

**Decisione.** Tenere Ridge 0,1 + UNICA come riferimento di ricerca. D ottiene il CAGR più alto su TR e USA. XD101 contiene il calo rispetto a D. In EU prevale Ridge 50/50 fra i tre modelli richiesti. La graduatoria TR è sensibile al 2026 e alla simulazione degli ordini. Nessun aggiornamento operativo. Le 34 mensilità da gennaio 2024 a ottobre 2026 erano già state studiate. Zero nuovi mesi prospettici completi.

## 1. Quanto cambia il risultato correggendo il difetto di W21-N?

[Conti](risultati.csv) · [Differenze appaiate](confronti.csv) · [Cataloghi completi](cataloghi.csv) · [Saldi mensili dei cataloghi](curve.csv). Ogni cella indica CAGR e massimo drawdown mediani in percentuale, per i 30 panieri di ciascuna area nello scenario base. Le mediane dei due indicatori possono provenire da panieri diversi.

| Area | D isolato | XD101 isolato | Ridge 50/50 | Ridge 0,1 + UNICA |
|---|---:|---:|---:|---:|
| TR | 32,34 / −21,28 | 29,82 / −19,60 | 19,21 / −23,16 | 17,25 / −22,84 |
| USA | 22,02 / −25,83 | 19,03 / −22,54 | 10,71 / −17,86 | 8,66 / −21,97 |
| EU | 14,03 / −14,56 | 12,44 / −13,08 | 15,91 / −12,08 | 15,99 / −11,81 |

Gli scarti sotto sono mediane delle differenze di CAGR entro lo stesso paniere, in punti percentuali annui. Le frequenze tra parentesi indicano in quanti panieri il modello corretto supera Ridge 50/50. Le 15 partizioni di famiglie in due metà si sovrappongono fra loro. Le 30 osservazioni di ogni area condividono le date.

| Area | D rispetto a D originale | XD101 rispetto a XD101 originale | D rispetto a Ridge 50/50 | XD101 rispetto a Ridge 50/50 |
|---|---:|---:|---:|---:|
| TR | −0,99 | −0,82 | +10,82 (25/30) | +7,49 (22/30) |
| USA | −1,75 | −2,63 | +12,34 (26/30) | +8,04 (23/30) |
| EU | 0,00 | 0,00 | −3,37 (7/30) | −6,20 (6/30) |

Su TR il CAGR peggiora rispetto alla versione originale in 21 panieri per D e in 20 per XD101. XD101 rispetto a D sacrifica 2,95 punti annui ma migliora il calo massimo di 1,99 punti, con calo più contenuto in 27 panieri. D rispetto a Ridge 50/50 peggiora il drawdown appaiato di 1,18 punti, anche se il confronto tra le due mediane separate suggerirebbe il contrario. Su USA D peggiora il drawdown appaiato di 5,38 punti.

Nei tre cataloghi interi la correzione principale riproduce i conti originali. Nel catalogo TR, da 10.000 € iniziali, D chiude a 34.317 € (CAGR 54,52%), XD101 a 31.049 € (49,16%), Ridge 50/50 a 18.531 € (24,32%). È un caso distinto dai panieri. I [volumi](volumi_TR.csv) di riferimento sono inferiori alla quantità acquistata in 2 ordini su 123 per D e 2 su 152 per XD101. Mancano quotazioni eseguibili e riscontri del broker.

## 2. Come si propaga la correzione?

[Controllo dello stop](stima.py) · [Conti](conti23.py) · [Propagazione](propagazione.csv) · [Esposizione](esposizione.csv). Nei CSV D e XD101 senza suffisso sono i controlli storici. Il suffisso I identifica le versioni principali corrette. R010 indica Ridge 50/50 con uguale ripartizione tra i due strumenti quando presenti, a budget invariato. R indica il riferimento Ridge 0,1 + UNICA.

- Le 56 attivazioni discordanti TR e 76 USA di W21-N sulle stesse posizioni sono state riconciliate, comprese le verifiche EU. Ricalcolando le posizioni, le uscite per stop nello scenario base diminuiscono in totale di 32 su TR, 42 su USA e una su EU per ciascuna variante. I numeri dei due modelli non vanno sommati.
- A parità di vecchie proposte, correggere il solo stop nei conti finali (D_EXT, X_EXT) spiega uno scarto mediano di −0,97 e −0,96 punti annui su TR. Il passaggio alle proposte ricalcolate ha mediana zero. Il ricalcolo finale dell’esposizione rispetto a X_SCALA_OLD vale −0,03 punti. Queste mediane non sono additive.
- Su TR si modificano 369 esiti storici di S11 oltre la tolleranza di 10⁻¹², 10 decisioni e 42 coppie giornaliere di D contando i panieri. Cambiano 752 dei 1.020 coefficienti mensili XD101. La media passa da 0,7731 a 0,7682. Su EU i singoli esiti locali di addestramento restano uguali, ma le decisioni S11 cambiano cinque volte per effetto della stima congiunta fra aree.

## 3. Che cosa è isolato?

- Il freno mensile ET12 usa solo gli eventi dei titoli della metà assegnata in ciascuna delle tre aree, con prima ammissione ed esito a cinque sedute anteriori all’inizio del mese. Ristimati pesi, standardizzazione e classificatore. 58 mesi da gennaio 2022 × 31 gruppi × due criteri di ammissione. Tutte le 3.596 stime hanno superato le condizioni minime, con almeno 335 esempi e 76 date. Escluse le righe della metà complementare. Sul catalogo completo i parametri I coincidono con gli originali.
- I conserva le prime ammissioni archiviate. A ricalcola la prima posizione obiettivo positiva H_UNICA locale e amplia il campione di barre. Per D_A e XD101_A i CAGR mediani TR sono 32,27% e 30,70%, USA 21,35% e 19,03%, EU 14,03% e 12,45%. Su TR la mediana delle differenze rispetto a I è zero per entrambi, con singoli panieri diversi. A cambia anche la popolazione degli eventi.
- Walk-forward annidato su 3.060 finestre dei panieri e 102 dei cataloghi. Ridge usa 127 chiusure anteriori, esito a 21 sedute, almeno cinque ulteriori sedute di attesa. S11 usa esiti conclusi prima del trimestre. 744 verifiche con oscuramento delle etichette immature e calcolo indipendente. Ricostruiti i 13 percorsi. XD101 limita l’esposizione con il rapporto tra volatilità interne di R e D101, al massimo uno. Le finestre di dodici mesi si chiudono alla prima apertura del mese precedente, ordini di tale apertura esclusi, almeno 18 sedute prima della decisione.
- [Verifica separata](verifica.py) su 186 controlli a posizioni fisse, 9.486 coefficienti, 9.486 prefissi interni e 12.648 esterni inclusi i saldi finali. 3.069 conti, inclusi controlli, diagnosi e scenari. Nei 708.158 eseguiti simulati nessuno strumento fuori paniere. Tutti i 1.116 controlli W21 riproducono il conto originale. Scarto massimo nella ricostruzione del patrimonio inferiore a 4 × 10⁻¹¹.
- Restano condivisi il contesto di mercato, i segnali U109, F7 e U76 e la stima fra aree nella stessa metà. L’universo è retrospettivo. Gli accertamenti sui tempi e sulle maschere del ricalcolo non provano la disponibilità originaria di tutte le fonti. La scelta dei modelli ha già beneficiato dello storico.

## 4. Quanto regge il vantaggio su TR?

[Periodi](periodi.csv) · [Scarti mensili](mensili.csv) · [Incrocio degli scenari](incrocio.csv). Conti continui con saldo all’apertura del 2 novembre 2026 prima degli ordini. 10.000 EUR per TR ed EU, 10.000 USD per USA. Quote intere sul 95%, ticket 1, 15 punti base per lato, 10 extra sugli stop. TR nominale con dividendi separati, ante imposte. Nello scenario severo i vincoli modificano anche il percorso delle posizioni.

| Differenze appaiate rispetto a Ridge 50/50, punti annui | D | XD101 |
|---|---:|---:|
| 34 mesi, apertura | +10,82 | +7,49 |
| 34 mesi, ritardo di una seduta | +2,60 | +0,65 |
| 34 mesi, ritardo, 30 pb per lato, 50 pb extra sugli stop e acquisti entro l’1% del volume mediano precedente a 20 sedute | +4,80 | +4,96 |
| 2024–2025, apertura | +0,54 | +0,22 |
| 2024–2025, ritardo di una seduta, verifica a posteriori | −4,79 | −4,47 |

Nell’ultima riga D supera Ridge 50/50 in 14 panieri e XD101 in 10, mentre sul catalogo TR intero entrambi restano sopra (+5,79 e +7,39 punti). A parità di condizioni su USA gli scarti mediani sono +8,47 e +6,27 punti, su EU −6,42 e −6,59. Il controllo combinato è descrittivo e successivo all’esame dei due fattori separati. Alla normale apertura su TR gli scarti di rendimento di periodo sono −12,50 e −13,37 punti nel 2024, +11,32 e +11,91 nel 2025, +28,30 e +14,75 nei primi dieci mesi del 2026. Nessuna singola omissione mensile annulla il vantaggio sui 34 mesi a parità di percorsi.

[Intervalli](intervalli.csv) · [Calcolo](statistica.py). Diecimila ricampionamenti circolari di blocchi di sei mesi, sincronizzati su aree e panieri senza ristima. Intervalli simultanei descrittivi al 95% con massimo standardizzato per famiglia. Tutti i 34 intervalli principali stimabili su 42 includono zero, come i 16 su 24 della famiglia supplementare. Varianza degenere per i restanti. Su TR D rispetto a Ridge 50/50 va da −23,91 a +45,56 punti e XD101 da −24,52 a +39,50. La storia breve e la dipendenza fra prove limitano la precisione.

## Replica e ripresa

Usare una cartella nuova contenente W23 e una directory separata con i 16 ZIP privati di [input.sha256](input.sha256). Dalla cartella superiore eseguire `bash W23/replica.sh /percorso/archivi`. Solo per un ambiente già preparato come W21-N si può aggiungere `--preparato`. Ambiente verificato Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, g++ C++17, unzip. Due esecuzioni con tre e cinque processi hanno prodotto le stesse 13 impronte pubbliche e 193 private. Per verificare direttamente il pacchetto estratto usare `sha256sum -c W23/esiti.sha256 W23/privati.sha256`. Per il PDF usare `python W23/rapporto.py` con ReportLab e Inter. Nel repository solo codice, aggregati e impronte. Nel pacchetto privato anche coefficienti, curve e registri individuali.

Il primo intervallo candidato di W21-N resta dal 4 gennaio all’apertura del 1° febbraio 2027, previa conferma delle sedute, ricostruzione del periodo intermedio e registrazione verificabile delle decisioni prima degli esiti. Tenere separati i modelli originari e quelli corretti. Nessun ordine reale o esecuzione automatica.
