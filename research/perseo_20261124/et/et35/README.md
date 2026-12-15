# Perseo · ET35–39 · Quanto vale cambiare il peso del secondo ETF?

15 dicembre 2026. **Esito inconclusivo sulle previsioni, soglie economiche non superate.** Conservare UNICA come riferimento e E14 come candidata di ricerca. Non avviare V01 né alterare le posizioni. Le prove non riguardano scelte di mercato in tempo reale.

[Protocollo ET35–38](Protocollo.md) depositato in [750a898](https://github.com/AM1975MA/Test/commit/750a898da8b39bf3db76b8af1cfdf225008bfe68) · [Diagnosi EU](ET39.md) · [Riconciliazione post hoc](ET39B.md) · [Influenza della stima post hoc](ET39C.md) · [38 tabelle](out) · [Impronte](SHA256SUMS).

## ET35 · Conti e finestre

D2 dal 2 gennaio 2020 all'apertura del 2 novembre 2026. 10.000 USD per gli USA, 10.000 EUR per ciascun altro conto. Liquidità infruttifera, frazioni, 15 punti base per lato più 1 per ordine, prima delle imposte. Conti separati. Il calo massimo è misurato fra aperture. I due titolari restano in osservazione anche a peso zero e negli scambi di ruolo. Nell'unico piano senza favorito del novembre 2021 EU si mantiene la parità. Nelle date senza piano si resta liquidi. Per le varianti con pesi modificati si limita al 50% l'unico superstite prima della riserva. 20 revisioni aggiuntive TR dal 2022. Freno ET08 e regola E14 attivi solo dal 2022.

### CAGR / calo massimo in percentuale · 58 mesi dal 2022

| Conto | USA | Europa | TR |
|---|---:|---:|---:|
| UNICA | 50,30 / −24,84 | 24,36 / −18,83 | 43,69 / −26,31 |
| E14 | 56,87 / −20,98 | 25,16 / −17,33 | 54,44 / −26,25 |
| 100/0 con memoria e limite comuni | 66,41 / −27,92 | 28,43 / −22,87 | 58,22 / −30,37 |
| 90/10 | 63,35 / −25,67 | 27,13 / −20,65 | 57,79 / −28,77 |
| Continuo | 61,61 / −25,37 | 24,71 / −20,02 | 58,01 / −26,95 |
| Senza segnali | 57,65 / −22,51 | 25,14 / −17,44 | 53,75 / −27,22 |
| Peso medio ex post | 58,56 / −22,56 | 25,55 / −18,24 | 54,47 / −26,94 |

### CAGR / calo massimo in percentuale · 82 mesi

| Conto | USA | Europa | TR |
|---|---:|---:|---:|
| UNICA | 46,48 / −24,84 | 20,86 / −25,91 | 29,68 / −26,31 |
| E14 dal 2022 | 50,98 / −22,64 | 21,41 / −25,91 | 36,47 / −26,25 |
| Continuo dal 2022 | 54,19 / −25,37 | 21,10 / −25,91 | 38,70 / −26,95 |
| Margine dal 2024 | 57,89 / −27,92 | 21,33 / −25,91 | 39,75 / −26,97 |

I primi 24 mesi servono alla stima, con identico percorso per E14 e Continuo. Margine riusa le scelte ET32–34 dalla data originaria imponendo la stessa memoria. Non attribuire al modello la crescita precedente. Con partenza comune dal 2024 il CAGR del continuo vale 88,04%, 28,80% e 87,41% contro 76,99%, 29,39% e 81,01% di E14. Il 2026 è parziale. [Conti](out/accounts.csv) usa start per il primo intervento e year per la base di calcolo. E14 e UNICA usano start 2020 per identificare l'archivio. capital è il saldo dell'intero conto. [Annuali](out/yearly.csv) contiene i rendimenti civili semplici. [Fasi](out/phases.csv) annualizza sulle date effettive anche per periodi parziali, mantenendo la strategia dal 2022.

## ET36–37 · Capacità di previsione

1.230 episodi ricalcolati da stato comune, 82 per conto e per regola. Gli esiti fra piani non sono concatenabili. [Segnali principali](out/signals32.csv) a chiusure anteriori al piano e [previsioni](out/pred.csv). Una regressione Ridge con penalità pari alla numerosità, standardizzazione solo nella stima, esclude il mese precedente e tutti gli esiti non ancora maturati. 69–240 esempi di stima, da 23 a 80 mesi. Il vantaggio di acquistare il 10% del secondo si confronta con il 100/0. In Europa, per piano, ridurre il favorito costa in media 20,33 punti base log e investire nel secondo recupera 12,28 rispetto alla cassa. Il minimo log migliora in media di 6,09 pb. La probabilità empirica di saldo migliore è 23/58. Il modello riduce l'errore sul danno positivo del 4,47% ma peggiora lo scarto firmato del 7,25% e il Brier dello 0,33%.

D è il vantaggio logaritmico 50/50 contro 100/0 più metà dello scarto dei minimi log relativi al piano. Peso secondo pari a metà del rapporto A/(A+B), con A e B secondi momenti previsti delle parti positiva e negativa di D, troncati a zero. Ripiego E14 sul denominatore nullo. Si tratta di una preferenza contro gli errori gravi. I pesi effettivi vengono eseguiti dallo stesso motore, senza interpolare i saldi.

[Previsione](out/skill.csv) e [conti](out/bands.csv) usano due famiglie di 9 e 12 contrasti e bande simultanee bilaterali al 95%, massimo assoluto standardizzato, 12.000 campioni circolari di mesi comuni, blocchi di 6 con sensibilità 3 e 12 e seme 20261215. Tutte le bande comprendono zero a ogni lunghezza. Il beneficio annuo log di Continuo su E14 in EU è −0,36 punti, banda da −2,23 a +1,51. I delta CAGR in punti sono +4,74, −0,45 e +3,57. Il calo massimo peggiora di 4,39, 2,69 e 0,70 punti. Mancano +0,50 su ogni mercato e rischio entro un punto, oltre alla prova statistica. [Stress](out/stress.csv) congiunto a 30 pb, ritardo di una seduta e 10 pb ulteriori sugli stop. Vantaggi di +4,68, −1,04 e +2,79 punti. Nessuna inversione nelle cinque prove alternative rispetto a E14.

## ET38 · Concentrazione

[Attribuzioni](out/by_ticker.csv) con quantità dopo le operazioni, variazione fino alla successiva apertura, correzione degli eseguiti e costi. Per ogni seduta si converte in logaritmi in proporzione al risultato semplice. Somme riconciliate. [Ricalcoli](out/excluded.csv) a previsioni congelate, stesso capitale al 2022 e quota esclusa in cassa da allora. Si rifanno ordini, costi e percorso, senza cambiare la selezione. 304 conti, con esclusioni singole e multiple. Non confondere con gli effetti meccanici in [influence](out/influence.csv). L'assenza di XSD lascia +0,07 punti annui USA. Togliendo IE00BQQP9G91 e IE00BMC38736 restano +0,09 su TR. L'assenza di IBCJ.DE sposta il confronto EU a +1,70 ma riduce entrambi i CAGR, a 22,49% e 20,79%. Elidere i tre mesi più favorevoli dallo scarto log cumulato lascia +3,07, −4,79 e +1,87 punti rispettivamente. Questo taglio è contabile, senza ricalcolo.

## ET39 · Meccanismi europei

* L'Europa beneficia di E14 per 0,80 punti su UNICA, ma reagisce meno a diversi interventi. Già [ET28](../et28/README.md) riportava 95 varianti su 128 sopra UNICA in Europa, 127 negli USA e 128 in TR. In [ET33](../et32/README.md) i segnali peggioravano l'errore sul saldo europeo dell'8,95%. Campione condiviso, prove dipendenti.
* [Opportunità](out/opportunity.csv). La correlazione media dei due ETF nei 63 rendimenti passati è 0,55 in Europa, 0,26 negli USA e 0,41 su TR. La distanza assoluta futura media fra i due log-rendimenti per piano è 4,01, 10,63 e 8,22 punti log rispettivamente. Rango relativo dei due titolari EU contro i dieci ORIG in media 59° e 55° percentile, mezzo punto per parità su ciascun confronto. In quattro piani di TR solo nove esiti della rosa sono osservabili. Le aperture dei due titolari iniziali sono sempre osservate agli estremi dei 58 piani. Il confronto passivo ignora le revisioni intermedie TR, incluse invece nei conti.
* [Tempistica](out/timing.csv). Il peso del secondo è correlato con D per −0,159 in EU, +0,079 in USA e +0,141 su TR. Solo 14 rotazioni superate sulle 57 europee contro 48 e 50. Il controllo fisso al peso medio osservato supera il continuo EU di 0,84 punti. È informazione ex post. Il segno resta negativo nel 2022–23 e dal 2024. [Livelli](out/layers.csv) dal primo piano 2022. Il deficit rispetto a E14 è già −0,64 punti con i soli pesi e lo stesso calendario, −0,27 con tutte le difese tranne stop e rientri, −0,45 nel conto completo e −0,31 rendendo gratuiti gli eseguiti. I livelli sono dipendenti dall'ordine.
* [Piani EU](out/EU.csv). Nel 2024 il secondo pesa 15,76% contro 31,25% di E14. Il CAGR dell'intero periodo europeo sale a 25,84% sostituendo solo giugno, luglio e dicembre 2024 con i pesi di E14, calo massimo −17,82%. Nella prova inversa E14 scende al 24,02%. Luglio è un cambio di ruolo di EXV3.DE. Il 2 agosto entrambe le regole fermano EXV3.DE. Il minimo del calo massimo cade il 5 agosto. Nei sette scambi di ruolo del favorito EU si concentrano −1,34 punti log sui −1,74 totali, compreso luglio. Le attribuzioni si sovrappongono. Nel 2025 e nel 2026 parziale il continuo supera E14 sul rendimento civile.
* [Contributi alla stima](out/donors.csv). In media EU fornisce un terzo degli esempi ma il 13,19% della massa di D², USA il 57,31% e TR il 29,49%. Per ciascuna stima si scompone il saldo A−B prima del troncamento in media storica e correzione per esempio. Questa quota quadratica non è un coefficiente del modello. In luglio 2024 il contributo di gennaio 2022 USA è negativo (−0,000940) per leva negativa su un D molto positivo nella coppia HDV/UNG. Tra le caratteristiche, il rapporto di volatilità è il maggiore contributore negativo alla correzione A−B di luglio. Il valore grezzo di A è −0,000324. Il taglio a zero azzera la quota del secondo. Nel mercato EU si osservano quattro episodi a peso zero.
* [Influenza](out/influence_fit.csv). Su 240 rimozioni singole europee soltanto la rimozione dell'osservazione USA di gennaio 2022 recupera lo scarto da E14 (+0,002 punti annui). Il peso di luglio risale al 12,14%. Il calo massimo rimane −18,90%. Addestrando solo su EU si scende al 23,96%, con EU e TR si arriva al 25,18%. Normalizzare la scala di D per paniere con il solo passato produce 24,85%. Il campione cambia anche per numerosità. I tre mesi e l'esempio americano sono diagnosi successive alla lettura. Non escluderli in produzione.
* Il 1° giugno 2020 mancavano le aperture dei due nuovi strumenti europei. Il ribilanciamento è bloccato nei riferimenti originali. Dal 2022 nessun ribilanciamento bloccato su E14 o Continuo EU, una valorizzazione precedente in ciascuno. Anche tagliando le tre rose di ripiego finali il deficit è 0,50 punti. Nel 2022–26 vi sono otto stop europei del continuo, due su acquisti o incrementi nella stessa giornata. Restano aperte disponibilità storica, qualità delle rettifiche, prezzi eseguibili e ordine intragiornaliero. Nessuna prova autonoma su liquidità, valuta o fiscalità.

## Ricostruzione e replica

Disponibili all'inizio il [protocollo](Protocollo.md) e sette dati preliminari del work Best, senza il relativo codice di calcolo. Prima ricostruzione con giornate congiunte valide, rotazioni 46/17/52. Il controllo con la convenzione di ET32 ha recuperato esattamente tutti i riscontri pubblicati alla precisione disponibile, compresi i due vantaggi, le due esclusioni e le tre rotazioni. Questa è la versione centrale per continuità con Best. Non è possibile certificare l'identità di ogni passaggio con il codice precedente. In tutte le [cinque convenzioni](out/conventions.csv) la differenza di CAGR è negativa in Europa. signals.csv conserva il primo pannello. signals32.csv è il pannello effettivo. Le differenze di log prezzo assenti sono ignorate nelle somme e nelle volatilità individuali, sostituite da zero nella correlazione e nella covarianza Ledoit–Wolf fra i due titolari. Per il peggior quinto si usano giorni comuni. Ultima chiusura disponibile per la distanza dal massimo. Sono state registrate le lacune in [plans](out/plans.csv).

Usare Python 3.12 con le dipendenze e i tre archivi privati identificati da SHA-256 nel [fascicolo ET28](../et28/README.md), nelle stesse posizioni relative. Accanto a et35 mantenere et28 con il codice originale ed et32/out con comune.csv e scelte.csv. Da et35 eseguire

```bash
bash main.sh
sha256sum -c SHA256SUMS
python report.py
```

Per l'ultimo comando serve Node.js 24. Il rapporto è scritto nella directory superiore. I dati dei grafici derivano dalle tabelle. Il testo e le conclusioni descrivono questo campione. Il generatore verifica 54 configurazioni, 58 mesi e le 240 esclusioni, e prepara una vista iniziale statica. Nessuna prova visiva nel browser locale.

Tutte le 38 tabelle hanno lo stesso SHA-256 in due esecuzioni. 2.888 eseguiti e percorsi giornalieri di riferimento riconciliati con ET12, 21 confronti contro ET32, controlli delle date e dei prefissi, equivalenza Ridge con minimi quadrati aumentati e ricostruzione indipendente del capitale con costi e quantità. Non è un audit esterno né una validazione su nuovi mesi. Le differenze del periodo 2022–26 sono retrospettive. La prossima verifica utile richiede esempi indipendenti e misure fissate prima del risultato. Conservare tutti i mesi, incluse le code.
