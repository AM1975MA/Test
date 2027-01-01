# G9 · Il costo di cambiare ETF e quello di perdere il rialzo

Perseo ETF · 1 gennaio 2027 · [Piano registrato](PIANO.md) · [Origine G8](../g8/README.md) · [Prove precedenti](../g3/PIANO.md)

**Decisione.** Tenere F13 Z come riferimento. Nessuna promozione. G9 migliora alcune decisioni nei mesi ordinari di TR, ma sovrastima il danno del cambio e sottostima quello di mancare il rialzo. Come conferma di RQ preserva i 13 forti rispetto a Z solo in uno dei sei scenari. Il risultato più istruttivo è che le 27 sedute apparentemente recuperate rispetto a RQ scompaiono con una tolleranza dello 0,1% sul massimo. La durata del blocco principale resta di 348 sedute.

## Conti completi

Dal 2 gennaio 2020 all’apertura del 2 novembre 2026, 82 mesi. TR, 10.000 € iniziali, una seduta di ritardo, limite di partecipazione del 10%, costi base inclusi prima delle imposte. Rendimenti composti. I saldi comprendono le quote non liquidate. [Conti](conti.csv) · [Singoli anni](anni.csv) · [Casi omessi](rimozioni.csv)

| Regola | Saldo finale | Calo massimo | 2022–24 | 22 ordinari | 13 forti | Altri 69 | Stallo nel triennio |
|---|---:|---:|---:|---:|---:|---:|---:|
| Z | 96.850 € | −23,80% | +145,90% | −5,25% | +803,19% | +7,23% | 319 |
| RQ di G8 | 103.457 € | −23,77% | +161,01% | +0,45% | +806,24% | +14,16% | 317 |
| G9 | 94.926 € | −23,67% | +139,63% | +2,13% | +765,57% | +9,67% | 433 |
| F, consenso di RQ e G9 | 103.610 € | −23,77% | +161,55% | +0,62% | +805,66% | +14,40% | 290 |

Il calendario è fissato da G8. I 13 forti sono i mesi identificati a posteriori in cui H su TR c1 rende almeno il 10%. I 22 ordinari sono i mesi non forti da gennaio 2022 a novembre 2023 incluso. I 69 sono il complemento dei 13 negli 82. Le finestre si sovrappongono. La classificazione non entra in addestramento. TC10 e TC11 hanno finestre e ipotesi distinte.

## Il modello distingue i due errori?

Per ogni sostituzione di H ammessa da Z confrontiamo due conti uguali fino all’apertura di esecuzione. Uno cambia subito. L’altro mantiene fino a cinque sedute l’uscente già posseduto, senza incrementarlo. Stop, cassa, indice, quote intere e riaggancio al piano restano attivi. Per entrambi si prende il patrimonio dopo 21 intervalli di apertura. Il costo è il divario logaritmico tra la scelta migliore e quella sbagliata, in punti base del patrimonio. Un punto base vale lo 0,01%.

- C è il danno se si cambia quando sarebbe stato meglio attendere.
- E è il danno se si attende e Z guadagna almeno il 10% nei 21 intervalli battendo l’attesa.
- O comprende le altre perdite causate dall’attesa. La regola G9 attende se C previsto supera O previsto più il doppio di E previsto. Il raddoppio è una scelta prudenziale fissata prima dei test. F richiede anche il consenso di RQ.

Il segnale è stimato con regressioni Ridge separate su 13 variabili di forza e costo e tre di stato del conto Z. La previsione di E combina frequenza e gravità passata stabilizzata. Per ogni data si mediano quattro simulazioni di costo normale, mantenendo una sola osservazione. L’esito deve essere completamente noto prima della decisione, inclusa la seconda seduta di ritardo. Validazione interna per la penalità e previsione esterna progressiva separate per paniere e mercato. Fino a 12 casi di formazione e 4 validazioni complete si esegue Z. Verifiche ai tagli di 36, 48, 72 mesi. Le ultime proposte incomplete non sono conteggiate come pareggi.

| Area | Occasioni mature | Dopo avvio | C osservato / stimato | E osservato / stimato | Riduzione errore quadratico C / E rispetto alla media storica |
|---|---:|---:|---:|---:|---:|
| TR | 92 su 93 | 74 | 29,47 / 57,11 pb | 23,85 / 7,66 pb | −0,18% / −2,12% |
| USA | 74 su 75 | 56 | 66,60 / 83,92 pb | 31,32 / 21,81 pb | −10,67% / +0,11% |
| EU | 68 su 69 | 50 | 33,25 / 56,67 pb | 2,25 / 2,63 pb | −36,73% / +8,91% |

[Esiti](esiti.csv) · [Errori](errori.csv) · [Qualità sulle metà](errori_meta.csv) · [Scelte](scelte.csv)

La previsione C peggiora rispetto alla media in tutte e tre le aree. Il segnale positivo su E in EU è fragile, con soli due episodi di perdita eccezionale fra i 68 esiti completi di c1. Su TR la probabilità media stimata di danno eccezionale è 4,92%, contro una frequenza osservata del 9,46% sui quattro scenari dopo l’avvio.

Nei 22 mesi ordinari TR c1 il costo medio rispetto alla migliore scelta a posteriori passa da 44,07 pb per occasione con Z a 19,87 con G9. Su tutto il triennio sale da 38,23 a 44,49 pb. G9 suggerisce 23 rinvii sui 47 cambi del triennio. Solo 11 risultano convenienti a 21 sedute. Questi costi locali non si sommano ai rendimenti dei conti, perché le finestre possono sovrapporsi e le successive posizioni variano.

Il controllo S conta E una volta e N lo ignora. Su TR c1, il saldo vale 93.936 € con S, 85.546 € con N e 94.926 € con G9. Il doppio peso su E migliora il saldo rispetto a S, ma non le 433 sedute di stallo. Il controllo D stima direttamente il vantaggio, P usa le sole medie e M esclude le variabili di stallo. M ottiene −2,61% nei 22 e 360 sedute di stallo. Il modello completo migliora i 22 ma prolunga la stagnazione.

## Perché il grafico può trarre in inganno

[Analisi del calendario](stallo.csv) · [Tolleranze sul massimo](soglie.csv) · [Controlli di avvio](conferma.csv) · [Profondità](distanza.csv)

| TR c1 | 2022 | 2023 | 2024 | Totale | Con tolleranza 0,1% | Durata massima sotto il picco | Distanza media dal massimo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Z | 119 | 173 | 27 | 319 | 291 | 350 | 5,85% |
| RQ | 119 | 171 | 27 | 317 | 290 | 348 | 5,76% |
| G9 | 119 | 236 | 78 | 433 | 433 | 417 | 7,55% |
| F | 119 | 171 | 0 | 290 | 290 | 348 | 5,75% |

Lo stallo conta ogni seduta che cade da almeno 63 sedute sotto il massimo storico. Il criterio con tolleranza azzera il contatore quando il conto si riavvicina al massimo entro la distanza indicata. Il periodo principale parte dal massimo del 21 aprile 2022. RQ e F restano sotto fino al 28 agosto 2023 incluso. Né la durata né lo stallo dei primi due anni migliorano passando da RQ a F.

F conferma nove degli undici rinvii di RQ. Uno dei due scarti dipende dal periodo di avvio nel 2021 e uno dalla previsione negativa del 10 maggio 2023. Eliminando separatamente l’uno o l’altro si ottengono comunque 290 sedute. Il solo effetto aggiuntivo della previsione a parità di avvio è di 9,39 € nel conto c1. Nelle 27 sedute di differenza rispetto a RQ il calo medio dal picco passa da 3,095% a 3,070%. Basta una piccola differenza per azzerare il contatore. Il calo medio su tutte le sedute del triennio è più informativo in questo caso.

Senza gli interventi del 4 aprile e 4 luglio 2022 che avevano suggerito la regola di G8, F torna a −3,92% nei 22 ordinari e a 317 sedute. Con interventi solo dal 2023 torna a −4,20%. Questi sono controlli a decisioni restanti fisse, gli esiti passati rimangono disponibili alle stime. Senza i tre migliori mesi differenziali nei 22, il vantaggio di F su Z è +0,17 punti in c1 e −0,40 in c2.

## Stress e trasferibilità

| TR | Saldo Z / F | 22 ordinari Z / F | 13 forti Z / F | Stallo Z / F |
|---|---:|---:|---:|---:|
| c1 | 96.850 / 103.610 € | −5,25 / +0,62% | +803,19 / +805,66% | 319 / 290 |
| c2 | 76.884 / 80.576 € | +0,04 / +5,62% | +595,15 / +593,48% | 355 / 355 |
| v1 | 60.372 / 61.234 € | −6,17 / −4,05% | +560,61 / +555,05% | 360 / 357 |
| v2 | 46.277 / 46.529 € | −3,42 / −1,49% | +397,00 / +394,82% | 367 / 364 |
| s1 | 50.808 / 51.419 € | −11,02 / −8,99% | +567,58 / +561,43% | 432 / 430 |
| s2 | 38.226 / 38.543 € | −8,67 / −6,70% | +396,55 / +393,80% | 432 / 429 |

Il numero indica il ritardo in sedute. c usa il 10% e v l’1% del minore tra volume finale della giornata e mediana delle 20 sedute precedenti. Il primo è noto solo dopo l’apertura ed è usato esclusivamente come vincolo simulato. Costo 1 unità più 15 pb per lato, scarto stop 10 pb. Lo stress s usa l’1%, 1 più 30 pb e 50 pb sugli stop. Nessuna prova del book storico. In c1 TR per F, 7 prove di liquidazione su 82 lasciano quote residue dopo cinque aperture.

In USA c1 i saldi di Z, G9, F sono 101.528, 95.208 e 102.869 USD. In EU sono 25.424, 21.694 e 25.317 €. In entrambi i mercati F coincide con RQ sui cataloghi interi, con uno e due rinvii rispettivamente. F migliora il saldo rispetto a Z in 8 metà TR, 6 USA e 11 EU su 30 per area in c1. In una sola metà TR migliora saldo, 22 mesi e stallo senza sacrificare i 13. Le 15 coppie complementari per mercato condividono la stessa storia. [Metà](meta.csv) · [Controlli sui filtri](conferma_meta.csv)

In TR c1 il differenziale mensile logaritmico di F rispetto a Z è +8,23 pb, con banda simultanea al 95% da −13,63 a +30,08 pb. Rispetto a RQ la media è +0,18 pb, intervallo da −0,75 a +1,11. Si usano 4.999 ricampionamenti circolari di blocchi di sei mesi con sensibilità tre e dodici, congiunti per aree, modelli e scenari della famiglia principale. Nessuna correzione per l’intero programma Perseo. [Bande](bande.csv)

## Quanto si può ottenere modificando il momento del cambio

Un errore da 443,28 pb cade in un mese forte di H ma Z non raggiunge il +10% nella specifica finestra di 21 sedute. La variante esplorativa T include fra i danni gravi anche quei rinvii che lasciano il patrimonio di almeno il 3% sotto Z. Riduce i rinvii da 30 a 19 su TR c1. Il saldo sale a 100.478 €, i 22 a +2,24%, i 13 restano a +765,49% e lo stallo a 382 sedute. Il consenso V dà lo stesso risultato sul catalogo TR intero. [Piano](CODA.md) · [Conti](coda.csv) · [Omissioni](omissioni.csv)

Sono stati provati tutti i 47 rinvii singoli e tutte le 1.081 coppie del triennio su Z, sei scenari, 6.768 conti. Persino scegliendo dopo il fatto, il massimo recupero nei 22 con due rinvii è di 6,09 punti in c1 e 4,68 in c2. Nessuno arriva a 10. Una sola coppia in c1 riduce di 40 sedute lo stallo e nessuna in c2. Queste conclusioni valgono per uno o due interventi di durata massima cinque sedute sul piano Z.

A titolo esclusivamente diagnostico, rinviando tutti i 21 cambi del triennio che sappiamo a posteriori vantaggiosi a 21 sedute in c1, lo stallo c1 cala da 319 a 292. I 22 salirebbero a +7,31% e i 13 a +836,31%. Questa prova usa il futuro, non è un’ottimizzazione globale e non descrive un metodo negoziabile. [Protocollo](STALLO.md) · [Combinazioni](possibilita.csv) · [Uso del futuro](futuro.csv)

## Gli oneri spiegano una parte consistente del risultato

Prima verifica a pesi invariati con restituzione figurativa delle spese nei rendimenti giornalieri. Z passerebbe da −5,25% a +2,94% nei 22, F da +0,62% a +8,98%. Poi sono stati simulati nuovamente tutti gli ordini dalla prima seduta con segnali congelati e ricalcolo di quantità, cassa e stop. In questa seconda prova i risultati TR c1 sono i seguenti.

| Onere per eseguito | Z nei 22 | F nei 22 | F nei 13 | Stallo F | Saldo F |
|---|---:|---:|---:|---:|---:|
| 1 € e 15 pb | −5,25% | +0,62% | +805,66% | 290 | 103.610 € |
| Solo 15 pb | −3,25% | +2,54% | +811,21% | 287 | 109.055 € |
| 1 € e 7,5 pb | −2,17% | +3,68% | +830,74% | 279 | 116.677 € |
| Nessun onere esplicito | +2,84% | +8,54% | +856,69% | 264 | 136.202 € |

Il dimezzamento dell’onere variabile migliora i 22 di F in tutte le 30 metà TR con guadagno mediano di 2,23 punti. La mediana dei rendimenti resta −11,81%. Nei 22 F base conta 316 eseguiti e 1.247 € di oneri complessivi, Z ne conta 320 e 1.234 €. Il miglioramento di F su Z non è riconducibile a una minore spesa nominale. Gli scenari di costo sono ipotesi per valutare la sensibilità, non quotazioni ottenibili. Restano scarto sugli stop e limiti di volume. [Riaccredito](frizioni.csv) · [Ricalcolo dinamico](ricalcolo.csv) · [Metà](ricalcolo_meta.csv)

## Controlli e prossima decisione

In c1 TR né G9 né F soddisfano insieme la riduzione di almeno 40 sedute, il recupero di 10 punti nei 22 e la conservazione dei 13. Anche il controllo a due sedute fallisce. Finestre ripetutamente studiate, nessun nuovo periodo indipendente. G9 non viene adottato. RQ resta un confronto esplorativo. Prima di ulteriori prove sulle soglie valutare quanto valore si perde durante le molte sedute in cui le posizioni restano invariate e quanto si paga per i piccoli riaggiustamenti. Per una verifica reale occorrono dati di esecuzione per quantità e ora.

Il protocollo iniziale copre 5.022 conti, compresi i riferimenti. Seguono le diagnosi G9E–I, che riutilizzano la stessa storia. [G9E](CODA.md) · [G9F](ATTRIBUZIONE.md) · [G9G](STALLO.md) · [G9H](FRIZIONI.md) · [G9I](RICALCOLO.md). Confrontati con G8 tutti i 1.116 esiti di Z e RQ per universo e scenario. Controllo dei due motori sui nuovi conti principali interi, ricalcolo separato di [198 curve](verifica.csv) e verifiche aritmetiche delle etichette nei 93 universi. TradingCalc su 24 serie anonime di rendimenti giornalieri ha riconciliato rendimento geometrico a 252 sedute, volatilità, Sharpe e massimo calo entro 3 × 10⁻¹⁵. Il test statistico non valida le previsioni. [G9](controllo_tc.csv) · [F](controllo_f.csv).

Per riprodurre le prove, estrarre in una cartella pulita g9/ e le risposte g9priv/tc/out*.json e g9priv/tcf/out*.json dal fascicolo privato. Eseguire `bash g9/run.sh /percorso/archivi` con i [14 archivi privati](ingressi.sha256) già esistenti, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, matplotlib 3.10.8, unzip, sha256sum e g++ con C++17. Lo script usa le risposte archiviate senza inviare dati. I comandi sono stati eseguiti per fasi. Il controllo finale sulle [tabelle](tabelle.sha256) richiede lo stesso ambiente numerico. I [percorsi](percorsi.sha256) e i dettagli di evento sono nel fascicolo privato. La simulazione non modifica il conto reale.
