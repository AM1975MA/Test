# TC13 · Il rientro in Z, picco per picco

1 gennaio 2027 · Perseo ETF · Ricerca retrospettiva. **Conservare Z e I150.** Si può eliminare il controllo all’ottava seduta. Nei 22 mesi esaminati, le varianti selezionate preservano tutti i picchi osservabili a due sedute rispetto a Z solo intervenendo anche sulla quantità reinvestita. TR rinuncia a quasi tutto il vantaggio ordinario di TC12. USA dipende da due interventi e dal ritardo. EU ha un solo evento nel calendario a due sedute. Nessun candidato è confermato su dati nuovi.

[Protocollo iniziale](PIANO.md) · [Estensione sulla debolezza](ESTENSIONE.md) · [Esecuzione dopo il rientro](ESECUZIONE.md) · [Confronti economici](out/confronto.csv) · [Singoli picchi](out/picchi.csv) · [21 età](out/tenuta_sintesi.csv) · [Controlli](replica.txt)

## Confronto a due sedute

I valori di ciascuna coppia sono Z e TC13E. Gli ordinari comprendono tutti i mesi fuori dall’insieme dei picchi. Le percentuali sono composte sui mesi del gruppo, senza annualizzazione. Saldi in euro da 10.000 € il 2 aprile 2024 al 2 novembre 2026. Gli interventi iniziano a gennaio 2025 e terminano a ottobre 2026.

| Area e scenario | Saldi | Ordinari | Picchi | Preservati | Ordinari sotto Z |
|---|---:|---:|---:|---:|---:|
| TR c2 | 26.654 → 26.906 | −18,07% → −17,95% | +162,35% → +164,48% | 7/7 | 4/15 |
| TR s2 | 22.310 → 22.904 | −21,84% → −20,31% | +147,92% → +149,64% | 7/7 | 5/15 |
| USA c2 | 31.576 → 36.144 | +10,26% → +21,73% | +160,82% → +170,42% | 6/6 | 5/16 |
| USA s2 | 27.541 → 31.370 | +3,73% → +13,96% | +152,10% → +161,37% | 6/6 | 5/16 |
| EU c2* | 14.693 → 14.905 | +51,24% → +53,21% | +11,00% → +11,16% | 1/1 | 4/21 |
| EU s2* | 12.595 → 12.690 | +37,15% → +38,17% | +10,21% → +10,22% | 1/1 | 2/21 |

*TR e USA usano i mesi almeno al +10% di Z c1. In EU nessun evento nel calendario principale, dunque il test resta indeterminato. Solo per la diagnosi EU si separa febbraio 2026, l’unico al +10% di Z c2 e s2. Nel calendario fisso tutti i 22 mesi EU sono ordinari, in c2 +67,88% per Z e +70,30% per TC13E. Le soglie servono al rendiconto. In TR agosto 2026 resta nel calendario principale benché Z c2 renda +9,88%.*

## Come funzionano le due varianti

Le regole sono state valutate nei tre mercati. La scelta delle due da esaminare più a fondo è successiva alla lettura dei risultati. Nessuna delle due è una regola universale.

- **TR ed EU.** Se la continuità ponderata di Z a 21 sedute e la forza a 5 sono entrambe non positive alla vigilia, cambiare solo il secondo ETF quando possibile. Per tornare, contare quante delle ultime cinque chiusure dopo la scelta hanno almeno due fra continuità positiva, forza di Z a 5 positiva e vantaggio a 5 sull’alternativa. Ogni nuova conferma fino a tre ripristina un terzo, senza retrocedere. In TR il rientro completo è stato disposto dopo 13, 9 e 4 segnali. In EU dopo 18 e 5. Codice F_A Progressivo_debole.
- **USA.** Se la continuità è non positiva passare alla coppia PC, i due ETF con maggiore continuità nel quinto a maggiore probabilità di movimento estremo. Rientrare dopo due letture positive nelle ultime tre chiusure successive alla scelta. In ambedue gli interventi, aprile 2025 e aprile 2026, rientro dopo tre segnali. Codice F_PC Conferma.
- **Esecuzione TC13E.** Al più tardi disporre il ritorno due segnali prima della fine del mese. Solo dal primo ritorno e mentre si segue di nuovo Z, dimensionare le quantità obiettivo al 96% anziché al 95% del capitale di riferimento, per difetto. Durante la sostituzione resta il 95%. Il 96% si applica ai pesi del piano e non fissa l’investito effettivo. Stessi limiti di cassa, ordini interi, stop, volumi e margine di prezzo. La minore riserva aumenta l’esposizione potenziale. È una modifica esplorativa, separata dalla scelta della data.

## Quanto del risultato dipende dal rientro

**Senza modificare il dimensionamento**, [112 combinazioni per area](out/riepilogo.csv) includono 100 incroci tra ingressi e rientri, compresi i controlli, e 12 durate ulteriori. Con c2 ne migliorano saldo e ordinari preservando il composto 24 in TR e 15 in USA. Nessuna preserva ogni picco migliorando entrambi. Stessi calendari, alcune regole coincidono. In TR il passaggio da F8M alla scala di tre quote 6, 8, 10 riduce lo scarto peggiore da −0,1384 a −0,1248 punti, ma perde 1,21 punti ordinari. Nessuna prova che basti distribuire il rientro su più date. La diagnosi che anticipa una quota di un segnale usa il futuro soltanto per misurare sensibilità ed è esclusa dai candidati.

**Posizioni residue.** In TR F8M in c2 i tre picchi inferiori sono mesi senza un nuovo cambio. In maggio 2026 la differenza di rendimento è −0,1384 punti. Le posizioni di partenza valutate per l’intero mese valgono −0,1336 punti, le operazioni −0,0124 e le spese +0,0076. La scomposizione è contabile. Non separa causalmente ciascun ordine precedente. In attribuzione.csv il campo gap è in punti base e le differenze di contributo sono in punti percentuali.

**Stessa esecuzione per Z.** Si applica il 96% anche a Z negli stessi intervalli, senza cambiare ETF. Dei 252,64 € di vantaggio in TR c2 restano 17,23 € e quattro picchi su sette sono inferiori a questo controllo. In USA restano 4.326,16 € e due picchi su sei sono inferiori. In EU restano 197,40 € e si conserva febbraio 2026. Sulle 42 combinazioni di scenario ed età della rosa, tutelati tutti i picchi contro Z così modificato in TR 0/42, USA 5/42 ed EU 42/42. Contro Z originario, per i tre casi scelti migliorano saldo e ordinari preservando i singoli picchi in 42/42 ciascuno, con la riserva sul calendario EU.

**Ordinari rispetto a TC12.** Il confronto più severo richiede anche il composto ordinario di F8M con identico ingresso. In c2 TR −17,95% contro −17,38% con il solo secondo ETF e −2,49% con F_PC di TC12. In USA +21,73% contro +12,68%. In EU +53,21% contro +54,48% escludendo febbraio. Nei 42 confronti restano 0 successi in TR, 39 in USA e 3 in EU con quest’ultimo calendario. Si tratta di 21 età tra 0 e 20 sedute a date di decisione immutate, incrociate con c2 e s2. I risultati si sovrappongono.

**Dipendenza da aprile e dal ritardo.** In USA ad aprile 2025 la variante guadagna +8,89% contro −1,42% di Z c2. Senza quel mese nel calcolo dei 16 ordinari rimangono +11,79% e +11,85%. Questa esclusione ricompone i rendimenti osservati senza simulare un percorso diverso. Ad aprile 2026 +29,46% contro +25,56%. A una seduta in c1, il saldo USA passa da 39.130 € di Z a 34.469 € e due picchi arretrano. In s1 da 34.279 € a 29.877 €, con tre picchi inferiori. In TR c1 si preservano i sette picchi ma gli ordinari perdono 0,57 punti. In EU c1 manca un mese al +10%. In c2 il calo massimo USA aumenta in valore assoluto dal 21,38% al 21,58%.

**Robustezza.** A 9.000 e 11.000 € iniziali con selezione di vigilia, i tre casi mantengono il test contro Z a due sedute, con la stessa limitazione EU. A 9.000 € in TR c2 si scende di 85,71 € sotto Z con esecuzione abbinata. Le [bande simultanee](out/bande_E.csv) dei differenziali logaritmici medi giornalieri rispetto a Z a due sedute includono lo zero, sia con blocchi di 42 sia di 126 sedute. Sono 4.999 ricampionamenti circolari della famiglia finale per area, senza correggere per tutte le scelte precedenti. Nessuna evidenza indipendente di superiorità.

## Metodo, limiti e replica

Simulazione con dati congelati di TC11 e TC12. Prezzi di apertura, disponibilità e capienza ricostruite, dividendi e cambio del motore originale. In c1 e c2, ritardo di una e due sedute, 1 unità locale di fisso, 15 punti base per lato, limite ai volumi 10%, scarto stop 10 punti base. In s1 e s2 parametri variabili 30 punti base, 1%, 50 punti base. Prima di fiscalità, oneri di cambio e liquidazione. Gli scenari non sono percorsi indipendenti. La selezione retrospettiva, l’esiguità dei segnali e la correlazione TR–EU limitano l’interpretazione.

L’archivio privato include le tabelle complete, i piani della griglia, gli eseguiti principali, le verifiche di TC12 necessarie, i risultati TradingCalc e i programmi. Per la replica integrale servono anche i sette archivi elencati con impronte in t11/archivi.sha256. Estrarre il pacchetto in cartella vuota. Eseguire dalla radice con Linux e Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0 e pyarrow 25.0.1.

```bash
sha256sum --quiet -c CONTENUTI.sha256
bash t13/replica.sh /percorso/archivi
python3 t13/rapporto.py Perseo_TC13.html
```

Per esaminare le tabelle o il rapporto non servono gli archivi di mercato. Le risposte TradingCalc archiviate permettono il controllo aritmetico senza chiamate esterne. File completi di lavoro e dati dei conti rimangono nel pacchetto privato. In Test sono conservati codice, impronte, controlli e risultati di sintesi. Il controllo futuro più informativo è registrare i prossimi rientri e confrontare Z originario, Z con riserva al 4% nelle stesse finestre e la variante, a entrambi i ritardi senza riottimizzare la data.
