# Perseo HF02 · Le reti migliorano le previsioni che ci servono?

13 dicembre 2026 · USA, Europa e Trade Republic · Ricerca mensile

**Lasciare invariati selezione, pesi ed esposizione.** La parte più interessante delle reti è la distanza tra il decimo e il novantesimo percentile delle previsioni. Su 51 mesi comuni ai tre conti aiuta a stimare la dimensione del movimento di un ETF. Il vantaggio diventa fragile quando occorre stabilire quale dei due titolari si muoverà di più. Nessuna evidenza sufficiente per usare la rete negli ordini.

[Protocollo HF02](https://github.com/AM1975MA/Test/blob/44b89af167348a8d52fbab65a6f7bfac2a83e466/docs/perseo/esperimenti/HF02_20261213.md) · [Diagnosi successiva HF02B](https://github.com/AM1975MA/Test/blob/4829f8ab8ff8e7c59d68e9048d2a6d44b27e9dc0/docs/perseo/esperimenti/HF02B_20261213.md) · [Codice e 69 tabelle](https://github.com/AM1975MA/Test/tree/ad1d6956e7c902f7e3cf7cc1eee089de4b45e614/research/perseo_20261124/hf_incremento) · [Guida alla replica](REPLICA.md)

## 1. Quale informazione manca a Perseo?

La selezione ORIG ordina i dieci candidati. T2 usa rango, titolarità e peso per prevedere il rendimento. F7 stabilisce i nomi e le date di decisione, UNICA i pesi di riferimento. Per valutare una rete abbiamo chiesto quanto riduce gli errori che rimangono a parità di informazioni disponibili. Abbiamo usato T2 e un secondo confronto che include anche rendimenti e volatilità a 21 e 63 osservazioni. Per ogni data di stima, la parte dei segnali esterni spiegabile linearmente con questi dati viene rimossa usando solo il passato.

I risultati riguardano il periodo da gennaio 2022 a ottobre 2026, con patrimonio valutato fino al 2 novembre. Il confronto principale usa 51 mesi con esiti disponibili in tutti i panieri. Le finestre valide per i dieci sono 57 negli USA, 58 in Europa e 51 su TR. I conti simulati includono tutti i 58 mesi, anche in assenza di un esito utilizzabile per la previsione.

| Impiego | USA | Europa | TR |
|---|---:|---:|---:|
| Capacità di ordinare gli ETF di ORIG | 0,104 | 0,177 | 0,070 |
| Capacità di ordinare gli ETF di T2 | 0,071 | 0,151 | 0,065 |
| Stessa misura con T2 e dati dei prezzi | 0,028 | 0,160 | 0,005 |
| Stessa misura aggiungendo le tre reti principali | 0,051 | 0,039 | −0,020 |
| Aumento dell'errore sui rendimenti relativi rispetto a T2 | 3,40% | 2,10% | 2,56% |
| Aumento rispetto a T2 con dati dei prezzi | 2,32% | 2,00% | 2,06% |
| Aumento dell'errore sulla media dei dieci rispetto al controllo di prezzo | 51,00% | 12,54% | 23,14% |

Le prime quattro righe riportano la correlazione media di Spearman fra graduatoria prevista e realizzata. Valori più alti sono migliori. Le altre riportano l'aumento dell'errore quadratico medio (MSE). Il blocco completo include le mediane, le ampiezze e le asimmetrie di EXAONE Finance 1.0, Chronos-2 Synth e Toto 2.0 2,5B, più il disaccordo fra le mediane. Toto 313M è testato separatamente.

**Nessuno dei 18 innesti diretti su T2** riduce l'errore sui rendimenti relativi in tutti e tre i panieri. La sola ampiezza di Toto 2,5B migliora leggermente la correlazione di rango con T2 di +0,0024, +0,0005 e +0,0064. L'errore relativo però sale dello 0,92% e dello 0,53% negli USA e in Europa, mentre scende dello 0,23% su TR. Su TR il guadagno di correlazione sale a +0,0618 se si aspetta il mese completo. In 18 finestre TR la decisione F7 arriva prima, talvolta dopo una sola seduta.

Anche fondendo il 75% del rango ORIG con il 25% della correzione basata sull'ampiezza di Toto, il guadagno TR è solo +0,0010 e diventa −0,0039 senza il mese migliore. Il vantaggio osservato sul mese intero di [HF01](../hf_mensile/README.md) non giustifica quindi un cambio di calendario.

[Previsioni sul controllo rafforzato](results/principali_pred.csv) · [Innesto diretto, graduatorie e livello](results/diagnosi.csv) · [Condizioni per metrica](results/criteri_pred.csv)

## 2. La dimensione del movimento è più prevedibile?

Un ETF che guadagna il 6% e uno che perde il 6% hanno lo stesso movimento assoluto. Stimarlo meglio può aiutare nella gestione del rischio, ma per alleggerire serve anche capire quando una perdita diventa più probabile.

| Ingresso aggiunto da solo | USA | Europa | TR |
|---|---:|---:|---:|
| Ampiezza EXAONE Finance | +0,96% | +1,00% | +1,15% |
| Ampiezza Chronos-2 Synth | +1,51% | +1,01% | +0,40% |
| Ampiezza Toto 313M | +1,74% | +2,35% | +1,04% |
| Ampiezza Toto 2,5B | +3,82% | +2,33% | +2,37% |
| Blocco completo delle tre reti principali | +3,73% | +3,23% | +3,75% |

Riduzione del MSE sul valore assoluto del rendimento semplice dei dieci rispetto alla stessa regressione con campi T2, prezzi e volatilità. Il dato riguarda il movimento tra due aperture. Non misura la volatilità durante il mese, il massimo ribasso né il rendimento atteso. Le quattro reti condividono prezzi e date. I quattro segni concordi non sono quattro repliche indipendenti.

La sola ampiezza di Toto 2,5B riduce l'errore in 31, 29 e 25 mesi su 51. Togliendo il mese più favorevole in ciascun conto, rimane un guadagno di 2,83%, 1,41% e 0,86%. Togliendo i tre migliori mesi, rimangono +1,41%, −0,26% e −0,92%. Anche il blocco completo si inverte in USA e TR dopo le tre esclusioni. [Sensibilità per tutte le varianti](results/sensibilita_magnitudine.csv)

**Previsione delle perdite del conto UNICA.** Sullo stesso campione il punteggio di Brier, che premia probabilità più vicine all'esito binario, passa da 0,233 a 0,248 negli USA, da 0,256 a 0,248 in Europa e da 0,252 a 0,287 su TR. In Europa la frequenza storica locale ottiene 0,237, migliore di entrambe. Nessun segnale comune per un filtro dell'esposizione. Con la soglia diagnostica del 50%, il blocco completo intercetta 2 perdite su 18 negli USA, 5 su 17 in Europa e 22 su 28 su TR, generando rispettivamente 4, 14 e 18 falsi allarmi. [Probabilità ed esiti](results/perdite.csv)

L'intervallo centrale grezzo di Toto 2,5B copre l'84,1%, 83,9% e 87,5% delle osservazioni. Le violazioni del limite inferiore nominale del 10% sono il 3,1%, 8,8% e 4,9%. Chronos è più vicino al 10% nei tre panieri e ottiene una perdita quantile leggermente inferiore alla soglia storica anche su TR. Questo confronto descrittivo non dimostra un vantaggio rispetto alla volatilità condizionale. Una soglia a 21 sedute dalla chiusura non coincide esattamente con il rischio tra aperture fino a F7. [Quantili grezzi](results/quantili.csv)

## 3. La prova più severa sui due titolari

La diagnosi HF02B è stata definita dopo aver visto i risultati di HF02. Il controllo include anche cinque misure storiche a diverse scadenze, una stima esponenziale e la volatilità sull'intera finestra. Si aggiunge soltanto l'ampiezza di Toto 2,5B. Una riduzione positiva dell'errore è favorevole.

| Risultato sui 51 mesi comuni | USA | Europa | TR |
|---|---:|---:|---:|
| Riduzione MSE sul movimento assoluto dei dieci | +1,54% | +2,55% | +1,95% |
| Riduzione MSE sulla differenza fra i movimenti dei due titolari | +0,38% | +3,27% | +1,62% |
| Stessa differenza senza il mese migliore | −0,19% | +2,58% | −1,89% |
| Stessa differenza senza i tre migliori mesi | −1,31% | +0,61% | −2,67% |
| ETF più mobile individuato dal controllo | 35/51 | 21/51 | 31/51 |
| ETF più mobile individuato con Toto | 35/51 | 22/51 | 33/51 |
| Giudizi cambiati da Toto | 2 | 3 | 4 |

**Bastano pochissimi giudizi per spiegare il risultato.** Negli USA Toto sbaglia il 4 novembre 2024 una scelta corretta del controllo e corregge il 2 luglio 2026 un suo errore. In Europa corregge due errori e ne introduce uno. Su TR ne corregge tre e ne introduce uno. Allargando la prova ai 55 mesi comuni con entrambi i titolari valutabili, anche quando mancano dati di altri ETF, il beneficio sul differenziale USA scende a −2,00%. Su TR diventa −0,15% con le rettifiche D2 e −1,75% dal 2023.

[Date dei disaccordi](results/B_disaccordi.csv) · [Errori e intervalli](results/B_principali.csv) · [Sensibilità e mesi rimossi](results/B_risultati.csv)

## 4. Quali decisioni cambierebbero?

**Sostituzione di un ETF.** A parità di stato del conto e costi preventivati, le tre reti insieme cambiano la decisione rispetto al modello che usa anche i prezzi in 21, 19 e 26 mesi sui 51 comuni. Il saldo medio per finestra rispetto a quest'ultimo è +14,33, −27,26 e −117,17 punti base. Rispetto al piano UNICA invariato è −74,61, −43,38 e −123,37. Il primo caso contrario in USA è gennaio 2022, con un costo relativo di 9,22 punti percentuali sulla finestra. Le medie includono i mesi senza cambio. Sul solo confronto terzo contro secondo ORIG, al costo di 32 punti base sul conto, il saldo è −22,32, +20,12 e −73,20 punti base. [Scelta semplificata](results/secondo_terzo.csv)

**Percorsi autonomi.** Ripartendo ogni volta dal proprio stato reale simulato, i 58 mesi con il blocco completo producono 33, 24 e 31 sostituzioni. Il CAGR è inferiore a UNICA di 2,71, 10,21 e 20,16 punti. I cali massimi sono −23,79%, −22,57% e −30,84% contro −24,84%, −18,83% e −26,31% di UNICA. Non ci sono i presupposti per sostituzioni automatiche. [Conti](results/principale.csv) · [Verifiche T03](results/criteri.csv)

**Correzione dei pesi.** Nella diagnosi successiva abbiamo spostato al massimo cinque punti di peso relativo dal titolo con movimento atteso maggiore all'altro, conservando i nomi e l'esposizione obiettivo. Si confrontano esattamente la stessa regola con e senza Toto e i pesi UNICA. In ogni conto 57 delle 58 origini consentono due pesi attivi. Sulle 57 occasioni, Toto sposta il peso del primo titolo mediamente di soli 0,36, 0,20 e 0,39 punti in valore assoluto.

| Crescita annua dopo gli attriti simulati | USA | Europa | TR |
|---|---:|---:|---:|
| UNICA | 50,30% | 24,36% | 42,65% |
| Correzione con i soli dati di prezzo | 49,60% | 24,52% | 42,24% |
| Correzione con gli stessi dati e Toto | 49,52% | 24,47% | 42,28% |
| Contributo marginale di Toto, punti annui | −0,078 | −0,053 | +0,040 |
| Variazione del calo massimo attribuibile a Toto, punti favorevoli se positivi | −0,094 | +0,016 | −0,005 |

In Europa il piccolo vantaggio su UNICA deriva dalla regola di peso. Aggiungere Toto lo riduce. Su TR la rete recupera una parte dello svantaggio della regola. I segni persistono nei tre stress e dal 2023. In tutti e sei i confronti con il controllo di prezzo e con UNICA, il saldo logaritmico cumulato diventa o rimane negativo senza i tre mesi più favorevoli. [Pesi e ammissibilità](results/B_ammissibilita.csv) · [Confronti dopo i costi](results/B_confronti_pesi.csv)

## 5. Decisione e limiti

- **Respinti** l'uso del blocco completo per sostituire i titoli, l'uso come filtro di perdita comune e la regola di modifica dei pesi. Nessun cambiamento a ORIG, F7, UNICA o V01.
- **Inconclusiva** l'informazione sulla dimensione del movimento. Nei 432 confronti principali e nei 90 della diagnosi successiva nessun limite inferiore simultaneo al 95% è positivo. Nelle rispettive famiglie a sei mesi tutte le bande includono zero. Le due famiglie sono separate. Non c'è una correzione unica per tutta la ricerca storica.
- **Impiego che merita una verifica futura.** Conservare l'ampiezza Toto come indicatore sperimentale dell'incertezza. Una prova informativa dovrebbe registrare prima dell'apertura la previsione del controllo ricco e quella con Toto per i due titolari. Verificare su date nuove soprattutto i disaccordi, l'errore sulla differenza e l'effetto sul rischio. Uno zero nell'intervallo e pochi disaccordi lasciano aperta la domanda. Nessun automatismo avviato.

Le stime sono retrospettive, su prezzi e con modelli scelti conoscendo altri risultati dello stesso periodo. Mancano certificazione delle versioni storiche, orari di disponibilità, dividendi, cambi e negoziabilità completa. Le correzioni D2 sono applicate solo agli esiti. Cambierebbero anche 84 ingressi delle reti, che abbiamo mantenuto fissi. Le date sovrapposte tra panieri non sono repliche indipendenti. I rendimenti ipotetici sono al lordo delle imposte. Nessuna operazione reale.
