# Perseo · ET67–69 e diagnosi ET69B

16 dicembre 2026 · [Rapporto di tre pagine](Perseo_ET67-69.pdf) · [Protocollo principale](https://github.com/AM1975MA/Test/commit/55e008fd225086795f84adaf7992c433e3c2d8cf) · [Protocollo della diagnosi](https://github.com/AM1975MA/Test/commit/f3d4e44587947df9d9723969b76da4425f042370)

**Verdetto.** Nessuna promozione. UNICA resta invariata, E14 candidata. Prevedere il guadagno netto fino al primo cambio corregge un errore nella misura del vantaggio. Sullo storico disponibile non dimostra una capacità affidabile di individuare i mesi in cui cambiare i pesi.

## Quanto rende il cambio di peso?

Crescita annua composta simulata sui 58 piani da gennaio 2022 a ottobre 2026, saldo finale al 2 novembre. Il conto parte con 10.000 unità a gennaio 2020, segue E14 fino al 2022 e prosegue autonomamente. Costi di 15 punti base per lato più 1 per ordine, prima delle imposte. Le differenze sono calcolate prima dell’arrotondamento.

| Paniere | E14 | MESE | NETTO | Scarto NETTO su E14 | Interventi NETTO | Interventi favorevoli |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| USA | 56,87% | 49,36% | 56,87% | 0,00 pp | 0 | – |
| Europa | 25,16% | 25,16% | 25,16% | 0,00 pp | 0 | – |
| Trade Republic | 54,44% | 51,90% | 55,34% | +0,89 pp | 12 | 5 |

[Conti autonomi](out/accounts.csv) · [Interventi](out/actions.csv) · [Dettaglio](out/detail.csv) · [Criteri di valutazione](out/gates.csv)

Su TR, NETTO conserva 12 delle 36 proposte di MESE. Prevede in media +1,01 punti per intervento. Il risultato netto medio sul singolo piano da uno stato E14 comune è +0,48 punti e scende a −0,38 escludendo novembre 2023. I 24 interventi scartati hanno media −0,69, anche se 13 erano favorevoli. In USA le sette proposte eliminate hanno media −3,45. In Europa entrambe le regole conservano E14.

## ET67 · Perché il mese intero ingannava

[Esiti appaiati](https://github.com/AM1975MA/Test/commit/1875bca52870802c8dc5f6ab76f95386f4a4150e) · [Scomposizione](out/bridge.csv) · [Calendario](out/episodes.csv) · [Controlli temporali](out/cut_checks.csv)

Nei nove casi TR in cui la precedente regola STABILE interveniva e la coppia o l’ordine dei titolari cambiava in anticipo, la posizione durava in media 3,9 sedute su 21,3. Rispetto al 50/50, il vantaggio teorico mensile di +2,79 punti si riduce a −0,03 lordi al primo cambio e a −0,10 con difese, esposizione effettiva, ordini e costi. I nove casi si possono individuare solo a posteriori. In un confronto diverso, portando sempre il secondo ETF al 75% contro E14 in tutti i 58 mesi TR, i tre valori sono +0,71, −0,18 e −0,31 punti.

All’inizio di ogni piano si parte dallo stesso conto E14. Si misura il differenziale di patrimonio all’apertura della prima sostituzione, inversione dei ruoli o piano seguente, prima dei nuovi ordini. Si divide per il capitale iniziale del piano e si moltiplica per 100. Il conto continuo include anche le operazioni successive. La data futura del cambio entra solo nella misura dell’esito.

## ET68 · Che cosa ha imparato il modello?

[Previsioni depositate prima del confronto](https://github.com/AM1975MA/Test/commit/b0d0f5bbf474b2587bba887f98cb6048d6a84ea9) · [Metriche](out/scores.csv) · [Decisioni](out/decisions.csv) · [Stime](out/predictions.csv)

Stesse otto variabili REL e stessa azione per quattro obiettivi. MESE usa il differenziale lordo teorico sul mese, ORIZZONTE quello fino al primo cambio, NETTO l’effetto netto fino a quel momento e PIANO l’effetto netto fino a fine piano con ritorno a E14. PIANO e NETTO producono qui le stesse scelte. La variante NETTO assegna il 75% al secondo ETF solo se il vantaggio previsto è positivo, la probabilità supera il 50% ed entrambe le condizioni si ripetono in almeno 375 delle 500 ristime a blocchi di sei mesi. In tutti gli altri casi conserva E14.

Per ciascuno degli 82 piani per paniere si rispettano i tempi dei segnali. Nei 58 mesi di valutazione si stima ogni mese su dati precedenti, lasciando fuori il mese appena concluso e tutti i piani ancora aperti all’inizio del mese. Mancano due aperture europee per i bersagli teorici a maggio e giugno 2020, escluse dai quattro addestramenti. Nessuna esclusione nel periodo di valutazione.

| Paniere | Segno corretto | Brier NETTO | Brier MESE | Errore quadratico NETTO | Errore se si prevede zero |
| --- | ---: | ---: | ---: | ---: | ---: |
| USA | 55,17% | 0,2486 | 0,2582 | 50,17 | 51,13 |
| Europa | 58,62% | 0,2465 | 0,2401 | 7,13 | 6,72 |
| TR | 48,28% | 0,2612 | 0,2665 | 18,77 | 18,58 |

Un errore minore è preferibile. Prevedere sempre il 50% dà un Brier di 0,25. Su TR, NETTO migliora entrambi gli errori rispetto a MESE, ma resta peggiore delle due previsioni costanti. L’esito di segno positivo significa che l’intervento batte E14 nel piano. La percentuale di segni corretti è calcolata prima del filtro di intervento.

## ET69 · Robustezza

[Conti e inferenza](https://github.com/AM1975MA/Test/commit/6bf02a029bb4a7d9dd9ec97176477731f2fab098) · [Intervalli](out/intervals.csv) · [Contributi](out/contributions.csv) · [Sorteggi per episodio](out/random.csv)

Su TR il differenziale di CAGR rispetto a E14 è +0,85 punti con costi raddoppiati, +2,66 con una seduta di ritardo e +2,55 nello stress congiunto. Con costi doppi il calo massimo passa da −26,45% a −29,62%. Il peggioramento di 3,17 punti supera il limite di 1 punto.

Con blocchi di sei mesi, il differenziale di crescita logaritmica annua TR su E14 è +0,58 punti, con intervallo simultaneo al 95% da −4,33 a +5,48. Togliendo i tre migliori mesi di calendario diventa −2,62. Le famiglie di 18 confronti previsivi e 15 economici usano 12.000 ricampionamenti appaiati per lunghezza. Tre confronti riguardano serie identiche. Tutti gli altri includono zero con blocchi di 3, 6 e 12 mesi.

In 242 su 1.000 selezioni casuali di 12 mesi sui 58 piani TR, il beneficio medio da stati appaiati raggiunge o supera quello di NETTO. Lo stesso vale per 13 dei 57 slittamenti circolari. Queste prove misurano il singolo episodio.

## ET69B · Il vantaggio dipende da pochi mesi?

[Diagnosi aggiuntiva](https://github.com/AM1975MA/Test/commit/669e27303f1153826dfffa49f9b25ff26473a0cc) · [Scelte omesse](out/omissions.csv) · [Mille conti](out/random_accounts.csv) · [Ogni simulazione](out/sensitivity.csv)

Controllo deciso dopo i risultati principali e registrato prima di calcolarlo. Sul conto continuo TR si omette un solo intervento, ripristinando E14 per quel piano e mantenendo le altre decisioni. Il vantaggio annuo diventa −0,97 punti omettendo novembre 2022, −1,74 omettendo novembre 2023 e −0,18 omettendo aprile 2025.

Su 1.000 conti che scelgono casualmente 12 mesi tra i 36 proposti da MESE, 304 raggiungono o superano il CAGR di NETTO e 303 ottengono anche un calo massimo uguale o migliore. Mediana 53,44%, percentili 5 e 95 pari a 47,98% e 59,12%. I conti condividono lo storico e le proposte di partenza. Questa frequenza descrive il confronto condizionato e non stima la probabilità di successo futuro.

## Controlli e riproduzione

La revisione indipendente di ET67–69 ha ricostruito 246 date, 984 percorsi appaiati, 696 previsioni e le 116.000 ristime con conteggi e decisioni coincidenti. Ha controllato i 132 percorsi principali, 396 riepiloghi e 60.598 ordini. La diagnosi successiva ET69B è verificata con gli script del ramo, separatamente dalla revisione. Da una directory pulita con i tre archivi originali la replica ha prodotto 96 file identici per SHA-256, comprese le 71 tabelle compresse. Il deposito contiene ordini simulati e valori del conto, senza quotazioni originali.

Da `research/perseo_20261124/et`, verifica senza gli archivi privati con le dipendenze del ramo presenti.

```bash
(cd et67 && sha256sum -c SHA256SUMS)
OPENBLAS_NUM_THREADS=1 python et67/verify.py
```

Per replicare da zero, ripristinare in `inputs/ETF/` i file privati `Perseo_ET12_ET14_Ricerca.zip`, `Perseo_ET20_Ricerca.zip` e `Perseo_Q_Ricerca_20261213.zip` con le [impronte ET55](../et55/inputs.sha256). Lo script controlla le dipendenze ET64 e usa la preparazione AD03. Eseguire in una copia pulita, perché la replica rigenera le tabelle.

```bash
bash et67/replica.sh
```

Ambiente usato per la replica con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17 e scikit-learn 1.8. Per impaginare il PDF, eseguire `python et67/report.py` con ReportLab 4.4.10 e i font Inter e Merriweather sotto `FONT_ROOT` come indicato nello script.

## Ripresa

La ricerca è retrospettiva. I [piani futuri](out/future.csv) e i [relativi esiti](out/future_results.csv) sono schemi vuoti per dati nuovi. Nessuna esecuzione automatica, nessun ordine reale. Eventuale prossima domanda da registrare separatamente prima del test su mesi nuovi. Si riesce a prevedere la probabilità che la coppia o il suo ordine cambino prima del piano successivo, meglio della frequenza storica del paniere? Anche una previsione accurata richiederebbe una verifica distinta del beneficio netto.
