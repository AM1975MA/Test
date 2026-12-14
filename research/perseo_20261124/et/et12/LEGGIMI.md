# Riprodurre ET12, ET13, ET14 ed ET14-E

Il punto di ingresso per la lettura è [Perseo_ET12_ET14.md](Perseo_ET12_ET14.md). Il [protocollo](Protocollo.md) contiene le ipotesi principali. Le prove definite dopo la lettura dei risultati sono contrassegnate nell'[estensione](Estensione.md). Per uso privato di ricerca. Il pacchetto non invia ordini e non scarica prezzi.

## Riproduzione

Nella cartella et12 estratta, su Linux con Python 3.12.16 e le versioni elencate in requirements.txt, usare un ambiente dedicato. Il primo e l'ultimo comando controllano le impronte di tutti i file del pacchetto. Lo script sovrascrive i risultati e il rapporto nella copia di lavoro. Per verificare solo i risultati già salvati usare `python3 -B code/verifica.py` con le stesse dipendenze.

```sh
sha256sum -c SHA256SUMS
python3 -m venv ../ambiente-et12
. ../ambiente-et12/bin/activate
python3 -m pip install -r requirements.txt
sh replica.sh
sha256sum -c SHA256SUMS
```

Per gli input e l'analisi non serve una connessione una volta installate le dipendenze. I calcoli usano fino a sei processi e un solo thread per le librerie numeriche. Le due repliche nello stesso ambiente coincidono byte per byte. Differenze di piattaforma o librerie di algebra lineare possono influire sugli ultimi decimali. L'impronta SHA-256 di Protocollo.md è c329cbfccb83b0f48c1edb09950926f31df7491f0a989a9140bf2a75d7677ea7. La scheda è stata salvata localmente prima dei calcoli, senza preregistrazione esterna.

## Materiale e sequenza

- **dati/** contiene i piani congelati, i confronti estratti da ET11 e le tre griglie D2, storico e severo. I piani sono input del test, che non riaddestra il ranking ORIG. Le revisioni limitate ai dati passati restano condizionate alla correttezza degli archivi. Le ultime aperture del 2 novembre 2026 valorizzano il patrimonio terminale.
- **code/** contiene il motore contabile, la stima mensile del Freno, la ricostruzione delle sospensioni e dei pesi, le simulazioni, gli intervalli, i controlli e il generatore Markdown. Il codice del motore deriva dalle prove precedenti. Le nuove regole sono in segnali.py ed estensione.py. Lo script replica.sh fissa l'ordine di esecuzione.
- **results/** contiene i file seguenti. I CSV compressi con gzip si leggono direttamente con pandas. Le frazioni di rendimento sono decimali, quindi 0,01 = 1%. La colonna market distingue USA, EU e TR. I valori monetari seguono la valuta del conto anche se alcuni nomi interni ereditati contengono eur. Gli ordini e i conti giornalieri mantengono lo stato dal 2020. Riassunti e crescita iniziano il 3 gennaio 2022.

| File o prefisso | Cosa verificare |
|---|---|
| D2, storico, severo | Stime mensili, parametri, segnali condizionati e tocchi delle barriere per griglia |
| conti, scarti, criteri | CAGR, calo massimo mdd, peggior giorno worst1, media della coda es5, ordini e controlli F36 preliminari |
| serie, ordini, mesi, annuali | Patrimonio prima degli eseguiti di apertura, movimenti con segno e costo, log rendimenti mensili lr e rendimenti composti annuali return |
| repliche, prefissi, prefissi_extra, verifica | Scarti rispetto a ET11, prove a storia troncata e ricostruzione dei percorsi dagli ordini |
| segnali_trail, episodi, sintesi_episodi | Segnale interno, attesa, stato alla revisione, vendita, recupero e attribuzione. Per 12 episodi distinti usare reference UNICA e scenario base |
| scenari_episodi, ordini_episodi | Sei percorsi per sospensione e movimenti in base nelle finestre attorno all'evento. Alcuni percorsi coincidono |
| stabilita, esiti_stabilita, pesi_modificati | Prevalenza del favorito nei dodici blocchi e differenziali successivi. La categoria piani comprende mensili e intermedi |
| intervalli, concentrazione | Famiglia primaria. Le colonne costanti non ricevono intervalli artificiali |
| fasi, serie_fasi, ordini_fasi | Confronti appaiati per fase. Il campo reference indica lo stop del controllo. Il campo code distingue confronto e combinata |
| confronto_intero | delta_unica misura le tre correzioni con Freno rispetto a UNICA. diff_cagr è il solo contributo aggiuntivo sul Freno |
| extra_mesi, extra_annuali, extra_intervalli, extra_concentrazione | Famiglia esplorativa. Il campo trim_log è una somma logaritmica cumulata, senza i tre mesi più favorevoli |
| omissioni, omissioni_totali | Ripristino singolo dei pesi a parità di stop, poi delle scelte sui pesi o sullo stop del conto completo |
| protezione, ritardi | Cambiamenti isolati del minimo e del saldo per sospensione. La seconda tabella distingue posizione detenuta e titolo già venduto nelle cinque fasi |

## Chiavi e convenzioni

- UNICA mantiene lo stop al 5,5%. ET07 allarga la distanza in condizioni ordinarie. F8 indica il conto ET07 con Freno ET08. Il suffisso _F8 applica lo stesso schema. Misto unisce Conferma e Stabile. Extra ed Extra_F8 riguardano le tre correzioni dell'estensione. Senza parte dal 2022. NoTrail è il controllo storico dal 2020.
- base usa 15 punti base per lato più 1 per ordine. cost porta la parte proporzionale a 30. lag sposta i segnali di una seduta. joint applica il ritardo, 30 punti base e un ulteriore attrito di 10 punti base sugli stop. Il prezzo degli stop incorpora l'attrito previsto. Non dedurre nuovamente i costi.
- La fase 0 conserva il calendario ordinario. Le fasi 1–4 spostano l'origine delle revisioni ogni cinque sedute a partire dal 2022 e mantengono i cambi della coppia. Le prove condividono prezzi ed episodi.
- Nei risultati per episodio, trail misura la sospensione ordinaria meno l'assenza di quella sospensione. suspension usa il peso di piano per l'altro titolo. resize isola l'effetto rimanente del passaggio al 50%. Un saldo positivo indica un vantaggio. In protezione, change misura la correzione meno il controllo originale sullo stesso intervallo. La misura low_5 confronta i minimi relativi alle aperture.
- Il capitale normalizzato parte da 10.000 alla data iniziale di valutazione. Il conto effettivamente simulato eredita lo stato precedente. Il CAGR usa i giorni di calendario divisi per 365,2425. Calo massimo e rischio giornaliero sono calcolati sulle aperture.
