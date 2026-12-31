# Perseo ETF · Cosa rimane della previsione dopo l’acquisto

31 dicembre 2026 · ETF-RD-X3, X3B–E e X4 · ricerca retrospettiva. Decisione per il progetto ETF, chat «Continua con i test».

**Conservare la forza relativa pluriennale come termine di confronto. Non aggiungere al portafoglio il modello estero, la correzione dei limiti o un nuovo filtro automatico.** Il migliore indizio operativo riguarda la prevedibilità dei volumi nei giorni di chiusura USA. Il contributo al capitale rimane da dimostrare. F13 Z resta il riferimento. W di [G4](https://github.com/AM1975MA/Test/blob/e0a98670f7ae9266ff71a9e57a9d584e384d7e13/research/perseo_20261124/et/etf_rd_gruppi/g4/README.md) resta una simulazione. Nessuna modifica ad Alfy, F26 o produzione.

## 1. Da dove viene il segnale

Su ETF e date identici, intervalli di training mensili al massimo di 756 sedute, campioni distanziati di H, ultimo esito separato di 21 sedute, la media storica del rendimento relativo di ciascun ETF supera il Ridge locale in tutte le sei celle come stima puntuale. La componente variabile da sola ha IC tra −0,021 e +0,010 in questi confronti generali. Nessuna delle cinque variabili mostra un contributo positivo con limite simultaneo inferiore sopra zero nelle prove di omissione.

| Area e H | Media storica | Ridge locale | Con indice estero | Con indice e settori |
|---|---:|---:|---:|---:|
| TR 5 | 0,066 | 0,037 | 0,036 | 0,021 |
| TR 21 | 0,099 | 0,071 | 0,072 | 0,067 |
| EU 5 | 0,102 | 0,043 | 0,040 | 0,018 |
| EU 21 | 0,168 | 0,110 | 0,104 | 0,081 |
| USA 5 | 0,053 | 0,030 | 0,025 | 0,025 |
| USA 21 | 0,066 | 0,027 | 0,030 | 0,016 |

Sono correlazioni medie giornaliere di rango, da aprile o maggio 2022 a ottobre 2026. La superiorità della media su B supera la correzione simultanea solo in EU a 5 sedute. TR nel 2022 parziale ha IC della media −0,039 e −0,080. La classificazione macro W17 ha un'unica voce TR, quindi il confronto entro classi è disponibile solo per EU e USA. A 21 sedute in USA l’IC della media scende da 0,066 a 0,020 entro classe.

Il lavoro [ETF Momentum di Li, Teo e Yang](https://ink.library.smu.edu.sg/lkcsb_research/6446), S02 del progetto, motiva il controllo con tre anni di storia. Dal 2023, sulle righe con dati comuni, la correlazione di rango tra media e rendimento triennale arretrato di 21 sedute è **0,954–0,969**. Controllando i ranghi della forza relativa a uno e tre anni, beta e volatilità, l’IC residuo della media va da −0,006 a +0,029. Tutte le bande includono zero con blocchi di 42 e 126 giorni. Quindi contare media e momentum come due conferme distinte sovrastimerebbe l'evidenza.

[Dati X3C](out/diretto.csv) · [Omissioni](out/locale.csv) · [Periodi](out/locale_periodi.csv) · [Controlli sul momentum](out/storia.csv)

## 2. Quanto regge andando indietro

X4 valuta direttamente 756 sedute di rendimento fino a 21 sedute prima del primo giorno del mese. Non richiede la copertura degli ingressi del Ridge. Segnale mensile, liquidità e rappresentanti aggiornati ogni giorno, entrata all’apertura successiva. Le due colonne riportano gli IC del rendimento a 5 e 21 sedute. I divari sono medie lorde a 21 sedute rispetto ai tre quinti centrali, in punti base. Finestre sovrapposte, nessuna annualizzazione.

| Area e periodo | IC 5 | IC 21 | Quinto alto | Quinto basso |
|---|---:|---:|---:|---:|
| USA 2007–19 | 0,051 | 0,074 | +9 | −49 |
| USA 2020–22 | −0,008 | −0,047 | −53 | +91 |
| USA da febbraio 2023 | 0,052 | 0,091 | −7 | −50 |
| EU 2013–19 | 0,042 | 0,049 | +38 | +26 |
| EU 2020–22 | 0,020 | −0,004 | −24 | +68 |
| EU da febbraio 2023 | 0,105 | 0,167 | +92 | −53 |
| TR da febbraio 2023 | 0,084 | 0,124 | +68 | −50 |

Il dato USA a cinque sedute dal 2023 chiarisce il rischio della selezione dei primi. Quinto alto −6 pb rispetto al centro, quinto basso −14 pb. Entrambe le bande comprendono zero. Nel 2020–22 il quinto basso saliva invece di 19 pb rispetto al centro. Un indice positivo sulla graduatoria intera non garantisce rendimento ai primi classificati. In EU recente la coda superiore spicca, ma cambia segno nel 2020–22. **Nessun incremento sul momentum a un anno ha limite inferiore simultaneo positivo** nelle sette combinazioni di area e periodo, a entrambi gli orizzonti. Fermi i test di allocazione.

[Intervalli e confronti](out/storico.csv) · [Singoli anni](out/storico_anni.csv) · [Date e mancanze](out/storico_copertura.csv) · [Fasi](out/storico_fasi.csv)

## 3. Una previsione buona al momento sbagliato

La lettura con SciSpace di [Wallace e Kalev](https://scispace.com/papers/arbitrage-opportunities-in-the-eu-stock-markets-at-the-open-1kq7u3q993?utm_source=chatgpt&utm_medium=tool), [Levy e Lieberman](https://scispace.com/papers/overreaction-of-country-etfs-to-us-market-returns-intraday-3fguet14wy?utm_source=chatgpt&utm_medium=tool) e [Rapach, Strauss e Zhou](https://scispace.com/papers/international-stock-return-predictability-what-is-the-role-5ayv9updpj?utm_source=chatgpt&utm_medium=tool) suggerisce di distinguere gli orari, gli strumenti sottostanti e l'orizzonte. I risultati sui prezzi iniziali o sugli indici nazionali mensili non garantiscono un vantaggio dopo l'apertura locale.

Su TR il modello completo prevede il salto fra chiusura e apertura con IC 0,233. Includere quel salto nella variazione a cinque sedute darebbe 0,0623. Entrando all’apertura si misura 0,0016, con banda da −0,0219 a 0,0251. A 21 sedute si passa da 0,0324 a 0,0004. Aggiungere solo SPY riduce l'errore assoluto di apertura da 50,72 a 46,40 pb. I settori portano l'errore a 47,36 pb, pur migliorando i ranghi. Nelle 220 date TR da dicembre 2025 il completo peggiora dello 0,72% rispetto al locale, in EU del 2,11%. La coincidenza con i [nuovi orari Xetra](https://www.cashmarket.deutsche-boerse.com/cash-en/Stay-Informed/newsroom/focus-news/welcome-to-the-new-deutsche-boerse-4849850) non dimostra causalità. Mancano timestamp delle singole barre. La rosa fissa EU è troppo piccola per la verifica di stabilità.

Il criterio sul salto consente la sola prova sugli ordini esistenti. Su 621 acquisti TR c1 con stima fra 737 richieste, errore 88,59 contro 84,37 pb. Riservare cassa e ampliare il limite dal 2% fino al 4% in base alla previsione cambia il capitale finale TR di **−0,22% e −1,09%** nei due casi ordinari, **+0,13% e +0,09%** sotto stress. Tolti i tre mesi di maggior vantaggio, tutti e quattro i segni sono negativi. I 60 conti simulati includono 12 riferimenti Z replicati esattamente. Capitale 10.000, ritardo del piano una o due sedute, 1 unità fissa più 15 o 30 pb, partecipazione massima 10% o 1% dei volumi nel simulatore. I volumi effettivi giornalieri costituiscono un limite ex post, senza prova della profondità all'apertura.

[Salto](out/effetto_salto.csv) · [Errori e intervalli](out/bande.csv) · [Conti](out/conti.csv) · [Criteri economici](out/soglie_conto.csv)

## 4. Calendario e rischio di esecuzione

[Tannous e Zhang](https://scispace.com/papers/cross-listing-and-trading-on-the-domestic-market-evidence-3wpeq452m3?utm_source=chatgpt&utm_medium=tool) studiano festività asimmetriche su altri strumenti. [Calamia e coautori](https://scispace.com/papers/liquidity-provision-in-etf-markets-the-basket-and-beyond-3u8ecdes40?utm_source=chatgpt&utm_medium=tool) motivano il controllo della liquidità del paniere. In TR il volume normalizzato è inferiore ai giorni abbinati in 41 festività USA su 45. La frazione giornaliera di volume disponibile, troncata alla mediana precedente di 20 sedute, scende da 82,7% a 71,6%. Sulle 20 festività dal 2024 la correzione basata sulle sole festività passate riduce l'errore quadratico medio del 13,5% su TR e del 7,3% su EU. In TR l'effetto resta tra 11,1% e 16,5% omettendo una ricorrenza per volta. Una settimana prima peggiora del 9,0%.

Il risultato TR migliora in 14 date su 20, test dei segni bilaterale p=0,115. Raggruppando per ricorrenza, p=0,125 sotto simmetria. EU ha una banda sul guadagno che comprende zero. In TR c1 solo 13 richieste non stop su cinque date. **Registrare la previsione accanto al rapporto importo/capienza di G4 e confrontarla con gli eseguiti futuri**, senza rinviare automaticamente gli ordini. La priorità è misurare la probabilità di esecuzione e il costo delle quote residue, tenendo ferma la selezione.

[Eventi](out/festivita.csv) · [Previsioni](out/calendario_esito.csv) · [Ordini](out/calendario_ordini.csv) · [Stabilità](out/stabilita.csv)

## 5. Integrità e replica

ADV21 minimo 1 milione di unità locali. W17, una linea per gruppo17 con maggiore ADV. Nessuna nuova deduplicazione a correlazione mobile. TR nominale da EQ17, EU e USA rettificati F29 con controvalore approssimato. I cataloghi, i gruppi, le rettifiche e gli strumenti cessati non sono certificati punto per punto alla data. TR ed EU condividono 139 ISIN. In X3 il volume di 60 barre incoerenti EU e 60 USA è azzerato. Da X3C si eliminano anche i prezzi dai predittori e dagli esiti, inclusi i riferimenti. IC apertura TR 0,233 e a cinque sedute 0,0017 dopo la pulizia. I conti X3 restano sul motore congelato. I risultati condizionano sugli esiti disponibili. Vedere [copertura](out/copertura.csv) e [quarantena](out/quarantena.csv).

Tre serie di 128 simulazioni di rumore, nessun rigetto dopo Holm. Le prove di prefisso ricostruiscono le stime senza osservazioni future. Le bande al 95% correggono per più confronti entro ciascuna famiglia dichiarata, non per l'intero progetto. Le estensioni nascono dalle osservazioni precedenti e usano storia già studiata. Non esiste qui una verifica prospettica indipendente.

Piani fissati prima di ogni passaggio · [X3](https://github.com/AM1975MA/Test/blob/d980ae5380912828802dbea135891621fefed1b0/research/perseo_20261124/et/rd_x3/PIANO.md) · [X3B](https://github.com/AM1975MA/Test/blob/f133201dc262e89468778b220c1fe64a804afa2c/research/perseo_20261124/et/rd_x3/DIAGNOSI.md) · [X3C](https://github.com/AM1975MA/Test/blob/ed4edef66934ffae021e16b5e23e21b4e7d5f550/research/perseo_20261124/et/rd_x3/DIRETTO.md) · [X3D](https://github.com/AM1975MA/Test/blob/65a2bb4404395458ff779ef90d708c75ff68bd73/research/perseo_20261124/et/rd_x3/LOCALE.md) · [X3E](https://github.com/AM1975MA/Test/blob/bbed915b9195ec3966bd33791aae0de45b7c66ad/research/perseo_20261124/et/rd_x3/STORIA.md) · [X4](https://github.com/AM1975MA/Test/blob/aed7fb76115f2717ccf66665645520d9f15f6597/research/perseo_20261124/et/rd_x3/STORICO.md).

In una directory nuova copiare in `x3/` solo codice, piani e manifest di questa cartella. Usare Python 3.12.16 con `python3 -m pip install -r x3/requirements.txt` e `bash x3/run.sh /percorso/archivi`. I sei archivi originari sono elencati con SHA-256 in [files.sha256](files.sha256). Servono Bash, unzip e sha256sum. I file intermedi integrali si rigenerano in `privati/`. Il pacchetto privato include le serie giornaliere, i conti, le richieste e i Parquet per le righe selezionate delle estensioni. Gli indici j seguono l'ordine dei ticker negli archivi F29. Le 41 tabelle CSV aggregate sono state riprodotte e confrontate byte per byte.
