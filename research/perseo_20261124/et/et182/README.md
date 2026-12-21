# Perseo · ET182 · Come cambia il CAGR mediano su 900 panieri

21 dicembre 2026 · Chat ETF dopo ET181 · [Rapporto interattivo privato](https://chatgpt.com/library?file_id=libfile_fde3_f-a0b51d825ab481919832d6d46913fee9_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Piano](PIANO.md) · [Componenti](DETTAGLIO.md) · [Prima scelta](ESTENSIONE.md) · [Analisi successiva](POST.md) · [Revisione precedente alla verifica](REVISIONE.md)

## 1. Esito delle otto strategie e delle ricomposizioni

Simulazione dal 3 gennaio 2022 all’apertura del 2 novembre 2026. CAGR dei singoli conti in valuta locale, commissioni e attriti inclusi, imposte escluse. Mediana su USA, EU e Trade Republic (TR), con 300 conti per area. Perdita P90 indica il novantesimo percentile delle massime perdite, in valore assoluto, alle aperture locali.

| Strategia | 630 scelta | 270 verifica | 900 complessivi | P10 | Perdita P90 |
|---|---:|---:|---:|---:|---:|
| F7 | 21,79% | 20,97% | 21,57% | 8,28% | 35,07% |
| UNICA | 22,24% | 20,93% | 21,98% | 8,66% | 35,98% |
| E14 | 23,78% | 23,33% | 23,55% | 9,99% | 36,63% |
| E14+C | 23,10% | 22,16% | 22,89% | 9,18% | 35,96% |
| E0013 | 24,85% | 23,77% | 24,68% | 10,28% | 39,93% |
| E0013+C | 23,89% | 22,76% | 23,39% | 9,07% | 39,27% |
| E0414 | 25,47% | 25,03% | 25,37% | 9,37% | 43,79% |
| E0414+C | 23,84% | 22,91% | 23,61% | 8,57% | 43,18% |
| E0444 primaria · MAIN | 27,42% | 26,95% | 27,37% | 12,29% | 44,74% |
| E0244 estesa · EXTRA | **27,58%** | **27,02%** | **27,39%** | **12,39%** | 41,87% |
| E0344 con shock · MAX900 | ex post | ex post | 27,55% | 12,12% | 42,49% |
| E0344 senza shock · POST | ex post | ex post | **28,10%** | 11,90% | 43,24% |

[Distribuzioni](out/sintesi.csv) · [Fasi](out/selezione_verifica.csv) · [Risultati estesi](out/confronti.csv) · [Aree](out/confronti_mercato.csv) · [Nove gruppi](out/confronti_nove.csv) · [Taglie](out/confronti_taglia.csv) · [Controllo integrale](out/integrali.csv) · [Campione finale](out/confronti_fase.csv).

E0244 supera UNICA in 778/900 conti. +5,41 punti fra mediane e +5,86 come mediana dei vantaggi appaiati. I nove gruppi migliorano tutti. La classe modale 20–25% comprende 152 conti E0244, 161 UNICA e 150 POST. Passare dal 40 al 60 e all’80% degli ETF cambia la mediana E0244 dal 19,89 al 26,96 e al 34,30%. La verifica condivide periodi, titoli e segnali con la selezione. Gli storici sono già stati usati per sviluppare la strategia.

E0414 è la prima tra le otto iniziali. Con la concordanza perde 1,77 punti fra mediane, 0,66 punti appaiati. In USA C migliora il catalogo intero del 5,41 ma sui panieri la mediana scende di 2,63 punti. Il contributo appaiato anche senza entrambi VTI e UNG è −1,83 punti. In EU la mediana cala di 0,63 punti e in TR sale di 0,25. Su 1.533 omissioni singole di famiglia, la più critica di E0414 in USA è XSD, −28,94 punti sul controllo integrale. [Previsioni](out/previsione.csv), [episodi](out/episodio_USA.csv), [famiglie](out/famiglia_critica.csv), [associazioni con la presenza dei ticker](out/maggiori_dipendenze.csv).

## 2. Componenti e scelta

[28 verifiche sui 15 componenti](out/layer.csv) · [Singole variazioni](out/variazioni_E0444.csv) · [Ripetizioni sulla primaria](out/variazioni_ricomposta.csv) · [Piani](out/piani.csv) · [Limite di rischio](out/rischio.csv).

La mappa di quattro cifre aggiunge al peso del favorito rispettivamente 0, 25, 50, 75 o 100% del residuo per le cifre da 0 a 4. In ordine si osservano conferma assente o presente e, per ciascuna, volatilità del favorito minore o uguale oppure maggiore di quella del secondo. Meno di 42 osservazioni comuni rientrano nella seconda categoria. Conferma se il favore relativo persiste a 21 e 126 giorni con dato a 63 disponibile. La parità iniziale conserva 50/50.

- Prima griglia di 1.250 configurazioni sul selettore standard. E0444 ottiene il 26,10% sui 630. Rimuovere il vincolo di cluster distinto nel solo ripiego e il tetto di crisi al 66% porta al 27,42%. La [scelta primaria](out/scelta.json) è stata registrata in 161dcaa8536ca39829c237115980d9147f646b23 prima della verifica.
- L’estensione incrocia 625 mappe, C sì/no, vincolo di cluster, ultimo cambio F7 e tetto. La [scelta estesa](out/seconda_scelta.json) è stata fissata in c60f52afb92f96dc78a4c3d082054dccf5cae275 prima della verifica. E0244 assegna 66,67 / 83,33 / 100 / 100% della quota investibile. Restano famiglie, riserva, shock, TRAIL corretto, Freno e rientro adattivo. Il pareggio su mediana e P10 con E0244 mantenendo F7 è deciso per codice. Con lo scambio F7 si arriva al 27,29% sui 900 e su TR al 100% si passa da 47,66 a 60,45%. Nessuna conclusione generale contro F7.
- L’interazione con shock emerge sulla primaria, +0,51 punti togliendolo. Estensione dichiarata in 7814379446f5d1d33304070dec18afaf62af90fa a risultati già letti. **POST** massimizza la mediana nelle 20.000 configurazioni con E0344, 66,67 / 91,67 / 100 / 100%, F7 consentito, senza C, vincolo sul cluster nel ripiego, tetto e shock. I codici possono dare percorsi equivalenti. [Confronti dopo la selezione](out/post.csv) e [per area](out/post_aree.csv).
- Con 30 punti base per lato, ritardo di un’apertura e altri 10 pb sugli stop, la mediana è 15,48% UNICA, 20,38% MAIN, 20,19% EXTRA e 20,57% POST. Il limite di un punto di aggravamento della perdita massima rispetto a UNICA in ognuno dei quattro scenari regge solo per 122/900 EXTRA e 101/900 POST. Delle 778 vittorie di EXTRA, 656 lo superano.

## 3. Misti

[Stesse date](out/misti_comuni.csv) · [Calendari](out/calendario.csv) · [Cambio e costi](out/cambio_comune.csv) · [500 permutazioni](out/permutazioni.csv) · [Duplicati effettivi](out/sovrapposizione.csv).

Su 300 abbinamenti per composizione, ribilanciati al primo giorno comune mensile, E0244 su USA e TR in parti uguali dà il 35,20% mediano, P10 21,30%, perdita P90 32,97%. Con un terzo per area i valori sono 31,49%, 19,43%, 25,40%. Con la stessa ripartizione UNICA dà 24,61%, perdita P90 21,74%. La terza area riduce la coda delle perdite massime. Con tre quote E0444 primaria arriva al 31,59% ed E0344 POST al 31,50%. Il massimo sui conti singoli non implica il massimo sui misti. Il 95% centrale delle mediane dopo 500 rimescolamenti entro taglia per E0244 a tre va da 30,97 a 32,32%. Delle 358.800 giornate abbinate EU e TR, 3.120 condividono un ISIN. Le somiglianze economiche possono essere più ampie.

Gli indici combinano rendimenti di conti distinti a cambio costante e con i rispettivi costi interni. 1.196 date comuni, otto disallineamenti delle prime sedute mensili nelle [misure locali](out/misti.csv). La sensibilità a un cambio USD di −10 e +10% annuo dà 26,96 e 35,76% per EXTRA a tre. Aggiungere 30 pb ai trasferimenti fra conti a cambio fermo dà 31,28%. Rimane aperta la fattibilità di un’unica lista mista con valuta, disponibilità per l’investitore, orari di esecuzione e commissioni verificate.

## Tenuta, limiti e risposte alla revisione

- [Bilanciamento](out/bilanciamento.csv). Per area e taglia 100 repliche stratificate, annidate al 40/60/80% con seme 20261221. Le repliche 1–70 per ogni gruppo servono alla scelta, le altre 30 alla verifica. I cluster di selezione sono quelli disponibili prima della maschera. In TR le etichette settoriali e di cluster sono incomplete. Catalogo retrospettivo, possibili fondi cessati mancanti, rendimenti totali e orari di disponibilità delle fonti da verificare.
- La simulazione ricostruisce 58.200 decisioni. Il selettore standard modifica 36.472 coppie rispetto all’universo intero. I ranghi U76, le priorità U109, i modelli ET119, i coefficienti Freno e le fonti D2 rimangono esterni. Si filtrano le disponibilità, si ricalibra l’ultimo scambio F7 nei casi coperti e si ricalcolano P e V trimestralmente su esiti maturi. F7 conserva il voto dello slot originale. Le omissioni di famiglia filtrano invece le proposte F7 originali. Nel conteggio della concentrazione le parità sono state escluse. hitVnet valuta il segno netto, hitVgross quello lordo. La stima conserva le parità per continuità con ET181. La prima passata con filtro su osservabilità futura è stata scartata e la selezione rifatta per intero. Risolti casi di discontinuità della commissione fissa senza cambiare costi.
- Con stato ereditato dal 2020 il tetto può alterare la ricchezza iniziale. Capitale di partenza 10.000 unità, aliquota simulata 15 pb per lato più 1 per ordine. [96 controlli](out/parita_conti.csv) e [confronto dei motori](out/parita_broker.txt). Ricostruiti 10.800 conti base su dodici regole da 4.437.508 eseguiti, 2.897.789 dal 2022. Errore massimo sul patrimonio 4,08 × 10⁻¹⁰ unità. Replica in cartella nuova fino alla parità con risultati identici per prezzi, maschere, piani standard e conti.
- [Barre D2](out/senza_innesti.csv). Il revisore ha individuato 299 eseguiti TR con riscontro successivo sulla primaria di selezione. Escludendo 21 integrazioni EU e 91 TR e mantenendo fisse le identità delle coppie e i segnali a monte, si ottiene 21,80% UNICA, 26,97% MAIN, 26,95% EXTRA, 27,47% POST. Resta aperto il controllo della disponibilità dei dati a monte.
- [Blocchi](out/blocchi.csv) e [controprove](out/blocchi_post.csv). Su 12.000 campioni temporali comuni a sei mesi, intervallo percentile al 95% della mediana appaiata di EXTRA su UNICA da +0,20 a +12,92 punti. A dodici mesi da −0,07 a +13,48. Banda simultanea sui primi undici confronti da −3,57 a +15,29. Stime condizionate alla selezione, senza correzione per l’intera ricerca. Omettendo i tre mesi di maggior vantaggio di ciascun paniere rimane +0,04 punti logaritmici annualizzati, con il 50,33% di vantaggi positivi. Nella [selezione annua](out/annuale.csv) sulla prima griglia fino al novembre precedente, [2024–26](out/periodo_2024_26.csv) sulle 270, 29,67% contro 30,17% di UNICA.
- **Decisione.** Nessuna promozione. UNICA riferimento, E14 candidata. Seguire E0244, anche con F7, ed E0444 a regole fisse su nuove date. E0344 senza shock rimane un confronto storico. Controllare soprattutto TR, il cambio e la concentrazione sui mesi migliori. Nessun ordine reale.

## Replica

I dati originali e gli ordini con i prezzi restano privati. Il pacchetto Perseo_ET182.zip contiene le maschere, i ticker, le previsioni, i conti, i singoli eseguiti delle dodici regole centrali, i risultati aggregati della griglia, le diagnosi e il codice. Nelle tabelle le percentuali sono normalmente frazioni, i campi con suffisso pp sono punti. Le etichette base, MAIN, EXTRA, MAX900 e POST indicano E0444 standard, primaria, estesa, massimo con shock e massimo complessivo. Gli identificativi di replica da 1 a 100, da 101 a 200 e da 201 a 300 indicano rispettivamente 40, 60 e 80%. Lo zero indica l’universo completo.

Linux, Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, g++ 14, unzip. Con il pacchetto privato estratto, eseguire `python -B et182/verifica.py`. Per ricalcolare i conti, mettere [Perseo_ET173.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-a5c3ea1079fc8191a660461446a061f1_549d1bce98388191a0aeb13709c4eff9&account_id=personal) e [Perseo_ET181.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-98796dee278c819183aae7fb130627b8_549d1bce98388191a0aeb13709c4eff9&account_id=personal) in una cartella. Il primo contiene il catalogo Q e il secondo ET12. Le impronte sono in [PIANO.md](PIANO.md). Eseguire `bash et182/replica.sh /percorso/cartella` da una directory scrivibile. Aggiungere `--parita` per terminare ai 96 controlli. La replica usa una nuova cartella. Il rapporto si genera con `python -B et182/rapporto.py` sui risultati completi.
