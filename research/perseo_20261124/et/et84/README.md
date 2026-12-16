# ET84–86 · Il rendimento di fondi simili aiuta a cambiare ETF?

**16 dicembre 2026 · La variante non supera i criteri di candidatura.** UNICA resta il riferimento, E14 candidata e V01 ferma. [Perseo_ET83-86.pdf](https://chatgpt.com/library?file_id=libfile_fde3_f-97da7ad097fc819193bf383054d71a8b_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Prova di mantenimento ET83](../et83/README.md) · [Scheda ET84–86](../../../../docs/perseo/esperimenti/2026-12-16_ET84-86_v1.md) · [Scheda successiva ET86B](../../../../docs/perseo/esperimenti/2026-12-16_ET86B_v1.md)

La prima condizione fallisce già nella regressione. Il modello migliora l’errore sui dieci fondi solo negli USA. Il ranking cambia una sola coppia rispetto alle 166 coppie ORIG valutabili. Per il conto si può sostituire un titolare F7 anche quando quel titolare è fuori dai primi dieci. Le due decisioni vanno lette separatamente.

## ET84 · Scarto dalla media del paniere

Ricerca su 58 primi piani mensili per mercato da gennaio 2022 a ottobre 2026. Storia dal 2020, ultima valorizzazione 2 novembre 2026. ETF USA in USD, EU e Trade Republic (TR) in EUR. [Copertura](out/coverage.csv) · [Stime bloccate](out/forecast.csv) · [Coefficienti](out/models.csv) · [Errori](out/loss.csv).

La regressione estende la Ridge E01 con il rendimento dei vicini e la componente residua. Su 64 chiusure anteriori si formano i vicini nelle prime 42 variazioni, si misurano i segnali nelle successive 21. Dai tre ai cinque fondi con correlazione di almeno 0,60. In assenza di copertura i due campi di rango centrato valgono zero. In media sono coperti 7,97, 7,47 e 7,66 fondi sui dieci. Le stime trimestrali usano soltanto etichette scadute prima del trimestre. Gli otto coefficienti del controllo ricalcolato coincidono con ET79 entro 1e−11. Il file delle previsioni contiene i dieci e i titolari anche esterni, il training usa tutte le famiglie idonee.

| Paniere | Mesi | Riduzione MSE vs E01 | vs zero | vs media storica | vs E01 sui primi due | vs E01 sui successivi otto |
|---|---:|---:|---:|---:|---:|---:|
| USA | 57 | +0,301% | +1,233% | +2,334% | +0,496% | +0,201% |
| EU | 58 | −0,165% | −0,614% | −2,025% | +0,620% | −0,366% |
| TR | 55 | −0,138% | +0,416% | −0,463% | −0,191% | −0,110% |

Le riduzioni sono percentuali dell’errore medio del rispettivo controllo. Ogni data pesa uno. La media storica usa lo scarto del ticker nel paniere con almeno 12 esiti disponibili, altrimenti zero.

## ET85 · Ordine, decisione e probabilità

[Ranking](out/ranking.csv) sui dieci esiti completi. Spearman medio ORIG → E01 → esteso pari a 0,082 → −0,001 → 0,090 negli USA, 0,135 → 0,051 → 0,053 in EU e 0,070 → 0,105 → 0,141 su TR. Il primo e il secondo si invertono 30, 29 e 27 volte rispetto a ORIG. Precisione dei due invariata al 25,4%, 31,0% e 18,6%. L’unico cambio di nomi è in EU il 3 settembre 2024, S7XE.DE al posto di IBCL.DE accanto a XREA.DE, −0,576 punti sul rendimento della coppia equiponderata.

[Scelte](out/decisions.csv) · [Piani valutabili](out/events.csv) · [26 esclusioni](out/excluded.csv). Si sceglie un solo sfidante prima del veto e si accetta solo con vantaggio stimato positivo sia lordo sia dopo il preventivo. Il confronto a peso fisso usa il rendimento fino al rinnovo mensile seguente. Riportiamo in punti percentuali lo scarto medio su tutti i piani valutabili, includendo il mantenimento in caso di veto. Gli ultimi due importi sono somme descrittive degli esiti rifiutati e ammissibili. Non sono rendimenti composti.

| Paniere | Piani | Vincenti / accolti | vs tenere | vs accettare sempre | vs E01 | Perdite evitate | Opportunità perse |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 45 | 12 / 29 | −0,615 | +0,204 | +0,078 | 19,00 | 9,82 |
| EU | 56 | 16 / 44 | −1,318 | +0,230 | −0,189 | 18,74 | 5,88 |
| TR | 47 | 18 / 38 | +0,244 | +0,046 | +0,252 | 3,20 | 1,04 |

Il rendimento lordo medio dei soli cambi accolti vale −0,960, −1,667 e +0,344 punti. Il costo aggiuntivo stimato vale −0,006, +0,011 e +0,043. La distanza media dalla migliore azione ammissibile a posteriori, mantenimento incluso, è di 7,75, 4,13 e 4,94 punti su tutte le date valutabili. Questo massimo è irrealizzabile in anticipo.

Per la probabilità di vincere il cambio netto si usano gli errori delle sole proposte ammissibili mature. Sui 32, 41 e 34 casi disponibili il Brier è 0,2684, 0,2751 e 0,2677 contro 0,2618, 0,2810 e 0,2625 della frequenza locale. La previsione costante del 50% ottiene 0,2500 in ogni conto. La probabilità non guida la politica di cambio.

## ET86 · Conti simulati e attribuzione

[Crescita, calo massimo, oneri e omissioni](out/accounts.csv) · [Rendimenti log mensili](out/months.csv). 15 punti base per lato più 1 per ordine, prima delle imposte. Stessi vincoli di ET81, identità sostituibile, peso e difese di riferimento. I preventivi sono ricalcolati sul percorso di ciascun conto. Il simulatore addebita una sola volta gli oneri sugli eseguiti. Le tre colonne di stress indicano scarti di CAGR in punti annui rispetto a UNICA nello stesso scenario.

| Paniere | CAGR UNICA | CAGR F7 | CAGR cambio E01 | CAGR esteso | MaxDD esteso | Δ a 30 pb | Δ con ritardo | Δ congiunto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 50,30% | 46,73% | 46,91% | 43,86% | −19,36% | −6,14 | −9,17 | −8,83 |
| EU | 24,36% | 23,79% | 9,17% | 6,85% | −22,69% | −17,06 | −16,64 | −16,17 |
| TR | 43,69% | 42,33% | 37,33% | 37,28% | −28,38% | −6,74 | −3,55 | −4,05 |

Nel conto esteso i cambi sono 31, 45 e 42 su 58 piani, con 420, 265 e 423 ordini complessivi nel periodo base. Togliendo uno alla volta tutti i 118 cambi, nessuna omissione porta il conto sopra UNICA. Senza i tre interventi più favorevoli per mercato restano −16,04, −20,81 e −15,44 punti annui. Anche togliendo i tre mesi più favorevoli lo scarto log medio rimane negativo in ciascun conto.

Su 20, 28 e 22 cambi accolti con vicini osservabili, contributo medio dei gruppi e residuo in punti lordi ponderati pari a −0,840 e −0,613 negli USA, −0,052 e −1,261 in EU, −0,188 e −0,691 in TR. La copertura seleziona un sottoinsieme, soprattutto in TR. Con rischio simile il titolare supera in media le alternative di 0,61, 2,16 e 1,61 punti su 37, 51 e 44 piani. Il gruppo U91 specifico lascia solo 17 confronti EU e nessuno USA o TR. Su quei 17, da +2,49 punti a rischio simile si passa a −0,42 aggiungendo il gruppo. Disponibilità storica dei gruppi incompleta. Nessuna attribuzione settoriale dimostrata.

## ET86B · Diagnosi successiva

[Raccordo](out/diagnostic.csv) · [Confronti per data](out/bridge.csv) · [Ricalcolo ET83](out/gate83.csv). L’azione finale a stato comune differisce dalla politica E01 solo in 4, 4 e 8 date. Sulle sole date discordanti lo scarto è +0,87, −2,64 e +1,48 punti. Il miglior cambio di ciascun mercato esiste già nel controllo. Il 2 aprile 2026 in TR il differenziale ponderato sul piano è +24,89 punti. Senza quel caso la media di TR passa da +0,244 a −0,292 punti. Omettendo la decisione lungo il conto il divario di CAGR da UNICA passa da −6,40 a −11,06 punti.

Il confronto del singolo piano non ricostruisce il conto. In TR, 18 rinnovi hanno una decisione nativa intermedia. Dei −22,02 punti logaritmici complessivi contro UNICA, −8,91 riguardano i 47 periodi valutabili e −13,11 gli altri 11. Sono differenze fra traiettorie con memoria delle scelte precedenti. La somma coincide con il rapporto dei patrimoni finali normalizzati. Il ricalcolo dei preventivi modifica un’azione USA e una EU, nessuna TR.

## Incertezza, verifiche e replica

[Bande](out/bands.csv) · [Sensibilità](out/sensitivity.csv). Le quattro famiglie hanno rispettivamente 55, 35, 25 e 58 mesi comuni. Tutti gli intervalli simultanei al 95% con blocchi di sei mesi includono zero, anche con tre. A dodici mesi gli scarti log contro UNICA e F7 in EU sono sfavorevoli con limite superiore negativo. Sui 35 mesi comuni il margine del cambio è negativo nei tre panieri. Lo storico di sviluppo non consente conferme prospettiche. Rendimento di prezzo, disponibilità e composizione storica, cambio, copertura, distribuzioni e leva da certificare. I controlli interni non costituiscono revisione indipendente.

[Controlli temporali](out/prefix.csv) · [Ordini e costi](out/checks.csv) · [Mantenimento forzato](out/hold_checks.csv). 169 percorsi ET86 compresi gli scenari e le omissioni. Riconciliati 24 controlli F7 e UNICA, replicati anche i 12 conti E01 con doppia soglia di ET83. In altri 12 controlli il mantenimento forzato riproduce UNICA entro 6 × 10⁻¹¹ unità monetarie. Seconda esecuzione integrale con 28 impronte identiche. Le prove numeriche usano i dati di progetto. Le fonti S03 e S07–10 motivano le ipotesi e non convalidano questo modello.

- [Registrazione](https://github.com/AM1975MA/Test/commit/6baef5feb0566f7177f80bc709b4f2abbf9ad3f8) · [Stime e scelte](https://github.com/AM1975MA/Test/commit/359bc44d9b9a6bd257f31f5d01cc3f3f6ab26978) · [Risultati](https://github.com/AM1975MA/Test/commit/76abb87889cc4c3d69e22a345b5fe8dc6132abf0) · [Controllo ET86B](https://github.com/AM1975MA/Test/commit/4d138b38f4b01fc5a16541b5ac722dc206c514a0)
- Dalla cartella `research/perseo_20261124/et` eseguire `bash et84/replica.sh` per verificare le tabelle archiviate. Per il ricalcolo completo, in una copia, collocare gli archivi privati Q e M5 in `inputs/ETF` secondo [ET55](../et55/inputs.sha256), poi eseguire `bash et84/replica.sh full`. Le quotazioni originali restano private.
- Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0. Il rapporto si genera con `python3 et84/report.py Perseo_ET83-86.pdf`, ReportLab e font Inter indicati da INTER_DIR. [Ingressi](inputs.sha256) · [Previsioni](locked.sha256) · [Risultati](outputs.sha256). Il PDF in Library ha SHA-256 `b604c7426067288e9e9427e8550cf42a11f92fd6bcd52a378515078e7eb69e5b`. Il testo e le tre pagine renderizzate coincidono con il PDF generato localmente.
