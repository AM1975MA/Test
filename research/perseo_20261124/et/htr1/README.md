# Perseo ETF · HTR1

1 gennaio 2027 · Origine di H e liquidità su Trade Republic · Ricerca storica

**Si può ricostruire il piano H dai dati conservati. Rimane aperta la possibilità di attuarlo ai prezzi e nelle quantità del simulatore.** In Z, il riferimento sperimentale, il conto da 10.000 € arriva a 96.850,35 €. La cassa alla data finale è 12.072,54 €. Dopo cinque aperture di vendite simulate rimane esposto il 21,94% del valore di quel momento. Mantenere F13 Z nella ricerca e I150 come confronto per la quota indice. Nessuna modifica a RD-01.

[Piano iniziale](PIANO.md) · [Origine e verifica aggiuntiva](ORIGINE.md) · [Ordini e piano del supplemento](CONTROLLI.md) · [G7, passaggi da H a Z](https://github.com/AM1975MA/Test/blob/2ff41cbc7f61e8541d5e07089fd60351647ddf77/research/perseo_20261124/et/etf_rd_gruppi/g7/README.md)

## 1 · Da quali dati arriva H

H è il piano che alimenta i passaggi successivi T, F e Z. Il calcolo storico combina tre voti sulla stessa coppia D (0000, 0013 e 0414) e un quarto su NO_CLUSTER (0344) che usa S11, stimato insieme sulle tre aree. I voti condividono informazioni. Il numero di ETF di questa versione resta congelato per consentire il confronto.

| Passaggio | Verifica svolta | Limite |
|---|---|---|
| OLC108 → U92 → F29 | Per TR coincidono i cinque campi giornalieri e gli assi di 1.848 serie su 1.979 date. Due linee senza serie utile. | Copia Xetra del 15 novembre 2026. Catalogo italiano consultato il 3 dicembre. Sono successivi alla finestra. |
| U90 → W09 | Stesse chiavi e valori per 654 movimenti MOMENTUM_2020 e 648 U75 precedenti al 2 novembre 2026. | Il confronto parte dagli archivi dei movimenti. HTR1 non rigenera U44. Il controllo precedente F03 copre il tratto comune fino a giugno 2026. |
| W06 e W07 → U76 → W19 | Su TR 151.372 righe in 82 mesi, 100.471 ranghi letti e nessuna divergenza. | Restano in uso componenti dei punteggi e maschere di universo conservate. |
| U94 e U109 | Stesso ordine per le 105 coppie attive su TR. Le 71 fino al 14 giugno 2024 coincidono. Superati dieci tagli con ultima giornata oscurata e due perturbazioni estreme. | I tagli cercano dipendenze dai dati successivi in questi passaggi. Restano fissi alcuni ingressi a monte. |
| M4–M6 → F7 → ET12 | Tre tagli. Su TR 30 proposte, 19 calibrate e quattro cambi previsti. Primo cambio il 2 agosto 2023. Coincidono i 106 eventi, compreso quello inattivo. | Date interne antecedenti per 106/106. Il registro F04 non contiene ricevute complete per nessuno dei 106 eventi. |
| F04 → W19 e S11 → F06 → G7 | Ricalcolati i piani da F04. Identici i tre file F06, 409 matrici per area. In G7 coincidono nomi e pesi in 161.262 stati compresi i terminali. | Tre universi completi e 90 sottoinsiemi sovrapposti. Per USA ed EU si riusano anche ingressi intermedi. |

Precisazione sui periodi. [F03](https://github.com/AM1975MA/Test/blob/e1935f7f0228bf373513d9e2702c21098f37e8b3/research/perseo_20261124/et/f03/dati/LEGGIMI.md) aveva già verificato U44 con il codice U47 e il raccordo con W09 a 15 punti base su 4.947 giornate di proposta nelle tre aree fino a giugno 2026. HTR1 riparte dai movimenti conservati. Le 654 righe TR MOMENTUM_2020 precedono il 2 novembre. Le 659 di [W09](https://github.com/AM1975MA/Test/blob/a6b29150fb194ce9f83e257ce3e388c43eba08b8/research/perseo_20261124/et/w09/README.md) includono le cinque del 2 novembre e i due archivi hanno altre quattro righe successive. Mancano ancora le versioni datate degli ingressi, anche dove il calcolo è replicato.

**La correzione europea arriva fino a TR.** Le cinque coppie cambiate nel calendario EU lasciano invariate le coppie TR. Attraverso S11 cambiano però i pesi di H sul catalogo TR intero in 58 dei 1.742 stati, tra il 3 gennaio 2025 e il 2 marzo 2026, fino a 25 punti percentuali per titolo. Il primo scarto di patrimonio a una seduta cade il 7 gennaio 2025. Nella prova aggiuntiva con il calendario precedente, chiamata H0, il saldo è 67.381,42 €. Con H è 68.599,74 €, una differenza di 1.218,32 €. L’attribuzione riguarda H. Per Z si sono mantenuti i piani G7 originali.

## 2 · Quanto cambia il conto con la liquidità

Catalogo TR intero, 82 mesi dal 2 gennaio 2020 all’apertura del 2 novembre 2026. Per ogni eseguito 1 € più 15 punti base sul controvalore e altri 10 punti base di slittamento sugli stop e sulle vendite urgenti. Imposte escluse. Il limite è una percentuale del minore fra la mediana delle 20 sedute precedenti e il volume finale del giorno, al netto delle quantità già utilizzate. Il secondo dato si conosce a consuntivo. Un ritardo di una o due sedute indica l’intervallo fra piano ed esecuzione simulata.

| Ritardo | Limite | Saldo H | Saldo Z | Uscite incomplete H | Uscite incomplete Z |
|---|---:|---:|---:|---:|---:|
| 1 seduta | 10% | 68.599,74 € | 96.850,35 € | 8/82 | 7/82 |
| 1 seduta | 1% | 50.783,91 € | 60.371,72 € | 39/82 | 33/82 |
| 2 sedute | 10% | 57.097,17 € | 76.884,38 € | 7/82 | 7/82 |
| 2 sedute | 1% | 39.478,72 € | 46.277,09 € | 41/82 | 34/82 |

Le uscite incomplete contano quante delle 82 prove mensili, ciascuna con cinque aperture di vendita, lasciano quote residue. Sono scenari alternativi. Nel caso base di Z abbassare il limite dal 10% all’1% riduce il saldo di 36.478,63 € a parità di spese e ritardo. Nessuna delle due soglie è stata misurata sul broker.

Su sei percorsi già disponibili in G7 coincidono tutti i 7.966 eseguiti e i valori giornalieri rientrano nella tolleranza di 0,00000002 €. Comprendono H e Z al 10% e Z all’1%, entrambi i ritardi. Gli altri sei percorsi sono H all’1% e i quattro controlli H0. Tutti e dodici superano la ricostruzione delle disponibilità, delle posizioni e dei diritti.

## 3 · Dove si fermano le richieste

Z, una seduta e 10%. Su 777 intenzioni di acquisto, 40 si fermano prima di generare una richiesta, 36 per volumi pregressi e quattro per budget. Una richiesta equivale a un tentativo del simulatore. Lo stesso ordine economico può produrre più tentativi.

| Tipo | Richieste | Complete | Parziali | Senza scambio | Ridotte dal volume finale |
|---|---:|---:|---:|---:|---:|
| Acquisto | 737 | 630 | 59 | 48 | 66 |
| Vendita anche urgente | 365 | 240 | 122 | 3 | 71 |
| Stop | 32 | 29 | 2 | 1 | 2 |
| Totale | 1.134 | 899 | 183 | 52 | 139 |

Dei 48 acquisti mancati, 41 superano la soglia del 2% sopra la chiusura di riferimento e sette hanno capienza nulla. Il volume consuntivo riduce ulteriormente 139 richieste, dieci delle quali fino a zero. La colonna si sovrappone alle precedenti.

**1.082 eseguiti simulati su 95 strumenti**, 4.837.861,93 € cumulati in acquisto e vendita, 8.338,79 € di commissioni e costi proporzionali. Lo slittamento è già nei prezzi. Per 461 eseguiti la quantità supera l’1% del volume giornaliero, pari al 53,37% del controvalore. Raggruppando per strumento e seduta si arriva al 53,82%.

Le barre valide coprono il 99,91% del capitale investito sommato sulle sedute e tutti gli eseguiti. Le soglie grezze sono interne alle barre. Uno stop scende sotto il minimo dopo lo slittamento, per 14,64 € sulla quantità. **Conferme TR disponibili per la verifica, 0 su 1.082 e 0 € documentati.** La mancanza di conferme lascia indeterminata la quota eseguibile. Una barra giornaliera Xetra non certifica l’idoneità storica su TR, la sede, il momento, il prezzo o la profondità del mercato per l’ordine. Vedere [sedi di negoziazione TR](https://support.traderepublic.com/it-it/925) e [condizioni di esecuzione TR](https://support.traderepublic.com/it-it/901). Le indicazioni del broker servono a interpretare il limite documentale.

## 4 · ETF-HTR1G · Le cinque differenze e il saldo liquidabile

Il confronto fra EQ17 e OLC108 conferma direttamente apertura, massimo, minimo, chiusura e volume per 1.077 eseguiti su 1.082. Gli altri cinque, 24.047,57 € su quattro strumenti il 5 e il 6 dicembre 2023, usano le correzioni D2. Il volume originario è nullo. La copia del Financial Times concorda con D2 sui volumi e dista al massimo 0,005 € sui prezzi. Il campo di controllo successivo riporta il 7 dicembre. Manca una prova della disponibilità al momento dell’ordine.

Due verifiche aggiuntive, decise dopo il riscontro, mantengono piani e valutazioni fissi. Impedendo le esecuzioni solo sulle cinque barre, il percorso ricalcolato chiude a 99.448,55 € (+2.598,20 €). Estendendo il divieto alle 17.981 combinazioni strumento e giorno con volume positivo in EQ17 e assente o nullo in F29, chiude a 96.679,76 € (−170,59 €). In entrambi i casi il primo scarto cade il 6 dicembre 2023. Questi importi includono le conseguenze sul percorso successivo. Il saldo base resta invariato.

**Il 2 novembre è una valorizzazione.** Prima di ogni vendita il totale di 96.850,35 € comprende 12.072,54 € di cassa, 690,77 € di diritti e 84.087,04 € in quote. L’ultimo stop è ancora parzialmente aperto. I due precedenti stop incompleti avevano richiesto due e una seduta ulteriori.

| Prova di vendita | Cassa | Diritti | Quote residue | Valore totale |
|---|---:|---:|---:|---:|
| Da 27 ottobre a 2 novembre, scenario alternativo G7 | 68.654,86 € | 690,77 € | 28.103,17 € | 97.448,79 € |
| Dal 2 al 6 novembre, cinque aperture dal saldo finale | 73.147,84 € | 690,77 € | 20.753,20 € | 94.591,81 € |
| Dal 2 al 12 novembre, nove aperture dal saldo finale | 85.967,35 € | 690,77 € | 9.340,65 € | 95.998,77 € |

La prima riga parte da un portafoglio precedente. Le altre due usano le consistenze terminali, nessun acquisto e vendite al 10% con mediana aggiornata, oneri e slittamento urgente. La nona apertura è un’estensione descrittiva fino all’ultima data comune osservata. Restano quote per il 9,73% del totale. Sono scenari su prezzi d’archivio. I residui sono attività ancora esposte al mercato. Gli arrotondamenti possono creare uno scarto di un centesimo.

## 5 · Quale prova manca

Congelare prima di ogni osservazione il piano con gli orari di disponibilità delle fonti. Per ogni tentativo simulato registrare ISIN, sede, orario con fuso, quantità desiderata e richiesta, prezzo limite o stop, miglior denaro e lettera, quantità visibile, fonte e ora della rilevazione. Proseguire fino alla chiusura o annotare il residuo ancora aperto. Distinguere le mancate osservazioni dai rifiuti effettivamente documentati. Valutare la copertura per controvalore, il tempo di uscita e la cassa disponibile. Se mancano dati del broker, tenere separata la simulazione prospettica dalle conferme reali. Nessun ordine inviato.

## Replica e riferimenti

**ETF-HTR1R · Verifica di riproducibilità.** Da una cartella vuota con gli stessi 31 archivi e lo stesso ambiente di calcolo si ottengono 42 CSV identici byte per byte, 17 di risultato, 20 privati e cinque controlli intermedi. Il controllo comprende tutte le [12 impronte dei risultati pubblici](risultati.sha256). Conferma la replica sul campione storico. La verifica delle esecuzioni del broker resta separata.

Da una cartella nuova collocare il codice, ingressi.sha256 e risultati.sha256 in una sottocartella codice. In una sottocartella sorella verify predisporre i 31 archivi privati attendibili secondo ingressi.sha256, mantenendo OLC108 nella radice di verify e gli altri file in verify/ETF. Da codice eseguire `bash replica.sh`. Sono necessari gli originali privati, inclusi i programmi e i dati serializzati storici. Ambiente usato con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, Bash, unzip, sha256sum e g++ C++17. Un solo thread per BLAS. Il confronto delle impronte richiede lo stesso ambiente di calcolo e serializzazione.

In risultati, replica e confronto verificano i piani, date e prefissi_TR la cronologia, conti e richieste il simulatore, controlli le fonti e la capienza, integrazioni e smobilizzo i due approfondimenti. I registri per strumento e le tracce degli ordini restano privati.
