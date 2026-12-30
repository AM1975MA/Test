# F19 · Replica delle stime e delle scelte

Dalla radice di lavoro, dopo avere ripristinato gli ingressi ed eseguito i conti, lanciare con Python e NumPy e asserzioni attive.

```sh
python3 -B f19/revisione/replica.py
python3 -B f19/revisione/ereditato.py
```

Entrambi i programmi limitano i thread numerici a uno. Leggono solo gli archivi privati descritti in [Replica](../REPLICA.md) e scrivono tabelle aggregate in questa cartella. Per un controllo in corso d'opera `python3 -B f19/revisione/replica.py --prova TR` verifica gli archivi di stima già completi di TR. In questa modalità salta conti esterni e scrittura del CSV.

## [Replica di F19](verifica.csv)

La verifica non importa il simulatore, i regressori o le regole del test. Legge il calendario e le barre da sim8, gli eventi preasta, i codici di famiglia, i vantaggi netti e i registri dei conti da sim19. Per ciascuna delle 31 composizioni di ogni area e per ciascuno dei due ritardi ricostruisce quanto segue.

1. Ricava i primi giorni di negoziazione dalle date. Ricalcola le 23 colonne del disegno dai dati di mercato e dallo stato registrato, il differenziale lordo a tre aperture e le tre utilità asimmetriche. Distingue gli eventi con k+10 fuori dallo storico.
2. A ogni inizio mese usa soltanto episodi con esito a k+10 e almeno altre cinque sedute già trascorse. Controlla il conteggio e l'ultima data utile. Seleziona il modello con gli errori delle ultime 48 previsioni interne concluse, dopo le soglie di 12 eventi e 8 previsioni. Ricostruisce i coefficienti Ridge con minimi quadrati su matrice aumentata, lasciando libera l'intercetta. Per l'emivita di 126 sedute pondera ogni riga e il suo bersaglio con la radice del peso.
3. Calcola le correzioni confrontando direttamente ciascuna coppia nuova con tutte le coppie precedenti. Per I usa i residui del modello globale, per F quelli successivi a I. Ogni gamba uguale sullo stesso lato dà un contributo. Una corrispondenza su entrambi i lati conta due volte. I codici negativi restano esclusi. La contrazione aggiunge otto al denominatore.
4. Applica le previsioni replicate alle decisioni effettivamente registrate in R, D, C, I, F, W, A e P, inclusi stress e riavvio del 2024. Verifica il rinvio richiesto in sedute anche quando vale zero. Per P questa prova riguarda la scelta del tempo che precede la regola g.
5. Confronta esiti netti e differenze delle commissioni di rami interni con la traiettoria esterna quando tutta la storia fino alla prima deviazione coincide con Z e nessun altro rinvio interviene nei dieci giorni. Esclude P, ripartenze, stress e duplicati dello stesso rinvio sul medesimo evento. Conta inoltre le coppie adiacenti di durate teoriche 1, 3 e 5 che diventano uguali per un'interruzione anticipata. In tal caso saldo e costo finali devono coincidere.

I massimi sono scarti assoluti. Le colonne delle previsioni contano eventi, una riga di sette obiettivi e tre livelli di previsione per evento. I dati precedenti al 2024 contribuiscono alle stime anche nel riavvio. I conteggi per mercato, paniere e ritardo includono episodi sovrapposti.

## [Stima ereditata da g](ereditato.csv)

La stima monetaria di F17 usata da P ha come esito il movimento all'apertura successiva sul prezzo della vigilia. La verifica ricostruisce l'esito dalle barre e ricalcola sui disegni di F17 i conteggi mensili, la scelta sulle ultime 60 previsioni utili e la prima colonna di coefficienti e previsioni. Copre i 93 abbinamenti fra area e composizione, con almeno 24 esiti per stimare e 12 previsioni mature per selezionare. Prima della selezione vale la media dei quattro stimatori. La seconda uscita binaria di F17 non alimenta la decisione g.

## Limiti

I controlli sono indipendenti nell'implementazione e condividono fonti e ipotesi dell'esperimento. La verifica delle scelte è condizionata agli eventi eleggibili registrati. I vantaggi netti sono controllati su casi isolabili e sulle attese coincidenti, senza rigenerare tutti i rami. I codici di famiglia statici restano un ingresso comune. Le prove non certificano la disponibilità storica delle classificazioni o delle quotazioni. Una conferma economica richiede dati nuovi. I saldi e gli eseguiti sono verificati nel [controllo contabile](../audit/).
