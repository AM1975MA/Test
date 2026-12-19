# Perseo · ET160 A–E · 19 dicembre 2026

**Il vantaggio dopo la quinta chiusura si riduce quando si tiene conto della volatilità.** Il segnale più interessante per ulteriori verifiche è l'area delle prime cinque sedute in USA e TR. Nessuna promozione.

[Protocollo](https://github.com/AM1975MA/Test/blob/19f745c151e953acee74dff1fa4f9aca5450b419/docs/perseo/esperimenti/2026-12-19_ET160ABCDE_v1.md) · [Previsioni congelate prima della misura](https://github.com/AM1975MA/Test/blob/f74825f01e324d1af57a4218636aa895565bfdcf/research/perseo_20261124/et/et160/locked.sha256)

## Metodo comune

Tutti gli idonei P01 di ET119, nessuna coppia. Una previsione per ETF, mercato, mese e obiettivo prima dell'apertura di ingresso. Le prime cinque chiusure future sono etichette da prevedere, mai informazioni già disponibili all'ingresso. Input del pilota fino alla precedente chiusura, rendimenti 5, 21, 63 sedute, volatilità 21, drawdown 63 e area passata 21. Standardizzazione e imputazione solo sul training. Stesso boosting a istogrammi di ET159, 40 iterazioni, 7 foglie, minimo 40, tasso 0,06 e L2 pari a 1. Addestramento crescente dal 2022 con fine strettamente precedente al segnale. Per tutte le varianti si attende il rinnovo maturato, anche per gli obiettivi brevi.

102 finestre mensili per 9 varianti. Verificate uguaglianza delle previsioni di controllo A, F, L con ET159 e identità dei calendari. Altri layer, UNICA e regole operative invariati.

| Paniere | ETF distinti | Segnali | Esiti validi | Volatilità mancante tra i validi |
|---|---:|---:|---:|---:|
| USA | 72 | 2.343 | 2.343 | 0 |
| EU | 124 | 3.440 | 3.214 | 197 |
| TR | 1.302 | 30.466 | 25.398 | 3.472 |

Gennaio 2024–settembre 2026. Totale 36.249 segnali, 30.955 validi. Ottobre 2026 separato con 104 esiti su 108 in EU, nessun esito di rinnovo disponibile per i 71 USA e 1.091 TR. I percorsi mancanti possono distorcere il risultato. Storico già usato, investibilità e rettifiche storiche da verificare.

## A–C · Forma dell'integrale

Si usa il logaritmo della chiusura divisa per l'apertura d'ingresso. Medie dei primi 5, 10, 15 giorni, di tutto il mese L, con pesi lineari crescenti o decrescenti normalizzati e sulla seconda metà dopo la parte intera di N/2. Sempre lo stesso ingresso. Controlli A, media dei rendimenti semplici cumulati da ingresso, e F, rendimento al rinnovo. I mesi validi hanno 18–23 sedute.

Area semplice realizzata in percentuale nel 10% superiore delle previsioni. Arrotondamento in alto prima delle esclusioni, senza sostituire i mancanti. Mesi equiponderati. Ultime tre colonne in punti percentuali di rendimento dopo la quinta chiusura oltre il controllo per volatilità.

| Obiettivo | Area USA | Area EU | Area TR | Δ USA | Δ EU | Δ TR |
|---|---:|---:|---:|---:|---:|---:|
| Prime 5 | 1,233 | 0,158 | 0,857 | +0,574 | −0,192 | +0,326 |
| Prime 10 | 1,105 | 0,089 | 0,795 | +0,235 | −0,004 | +0,314 |
| Prime 15 | 1,201 | 0,231 | 0,709 | +0,210 | +0,084 | +0,207 |
| L mensile | 1,086 | 0,252 | 0,813 | +0,265 | +0,003 | +0,358 |
| Crescente | 1,145 | 0,157 | 0,800 | +0,215 | −0,060 | +0,225 |
| Decrescente | 1,356 | 0,270 | 0,691 | +0,246 | −0,057 | +0,195 |
| Seconda metà | 1,086 | 0,160 | 0,748 | +0,229 | −0,026 | +0,143 |
| A | 1,100 | 0,216 | 0,695 | +0,260 | +0,049 | +0,221 |
| F | 1,253 | 0,115 | 0,725 | −0,049 | −0,202 | −0,080 |

Le prime cinque sedute danno il miglior scarto di area e di rendimento finale dopo il controllo in USA (+0,292 e +0,606 punti) e TR (+0,225 e +0,531). EU peggiora (−0,104 e −0,237). La seconda metà non supera L per rendimento successivo alla quinta chiusura nei tre mercati.

## D–E · Persistenza e direzione

Ogni mese si raggruppano tutti gli ETF idonei per decili della volatilità passata. Si riponderano le medie dei validi di ciascuna fascia in base alla quota del decimo selezionato con esito disponibile. Il controllo include anche i selezionati. Le osservazioni con volatilità mancante hanno una classe separata. Il confronto riduce le differenze di volatilità senza eliminarle esattamente.

Confronto primario L, rendimento dalla quinta chiusura all'apertura di rinnovo. Scarti in punti percentuali. Intervalli complessivi al 95% con Bonferroni su tre mercati e bootstrap circolare sincronizzato di 5.000 repliche di tre mesi.

| Paniere | Senza controllo | Con controllo | Intervallo corretto | Mesi favorevoli | Solo volatilità nota |
|---|---:|---:|---|---:|---:|
| USA | +0,301 | +0,265 | −0,320 a +0,852 | 18/33 | +0,265 |
| EU | +0,078 | +0,003 | −0,282 a +0,313 | 14/33 | +0,049 |
| TR | +0,689 | +0,358 | −0,197 a +0,959 | 21/33 | +0,178 |

Sul solo campione con volatilità nota si mantengono le scelte originali, senza rimpiazzare i mancanti. In TR, tra i 3.062 scelti da L, 2.561 hanno esito valido e 2.271 hanno anche volatilità nota. Usando 5, 10, 20 fasce con volatilità nota il vantaggio TR è +0,221, +0,178, +0,137 punti. Il risultato dipende dalla copertura e dalla precisione del confronto.

Su tutti gli esiti validi la previsione delle prime cinque sedute dà accuratezza bilanciata sul segno di A pari a 48,42% USA, 50,31% EU e 51,08% TR. Per L è 48,04%, 48,90%, 50,74%. La tabella quality.csv riporta anche il segno di F e gli errori per singolo obiettivo. Nessuna generalizzazione del vantaggio del decimo superiore all'intero universo.

Tutti e tre gli intervalli principali includono zero. Anche il controllo esplorativo con massimo errore bootstrap standardizzato sugli 81 scarti (nove modelli, tre mercati e tre metriche) include zero in tutti i casi. I valori sono lordi. Nessuna simulazione del conto. Prossima verifica proposta su date nuove, mantenendo fissi prime cinque e L e distinguendo i dati di volatilità disponibili dai mancanti.

## Replica

Dalla directory superiore eseguire bash et160/replica.sh per rigenerare le tabelle e l'HTML dai dati congelati. Per riaddestrare servono i dati privati elencati in inputs.sha256 e bash et160/replica.sh full. Nel file pred.csv.gz il prefisso H indica la previsione. up e down sono i pesi crescenti e decrescenti, half indica la seconda metà. I CSV sono in frazione. top.csv e months.csv riportano le medie selezionate, adj il controllo e all l'intero paniere. comparison.csv identifica con primary i tre confronti principali. known_vol.csv e joint.csv riportano i controlli aggiuntivi.
