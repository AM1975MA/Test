# F05 · Verifica distinta di movimenti e selezione

29 dicembre 2026 · Le 744 traiettorie H e BP del controllo B con uno e due giorni di ritardo coincidono con F04 per ogni movimento e saldo. Nei 7.635 conti principali, inclusi i raccordi W11, sono stati ricalcolati 9.321.125 saldi e 3.800.813 movimenti. Lo scarto massimo fra saldi è inferiore a un miliardesimo di unità monetaria. Gli stessi controlli coprono 348 casi di sensibilità, 383.904 saldi e 130.243 movimenti, comprese ripetizioni delle impostazioni centrali. Confermati i contributi degli ETF nelle configurazioni standard di sensibilità.

L'estensione F05B comprende altri 2.232 conti, 3.870.288 saldi e 1.933.670 movimenti. Il confronto della combinazione PR con la diagnosi soloPR sulle traiettorie H e BP dei cataloghi a una seduta dà gli stessi saldi e movimenti. [TR](coppie_TR.csv) · [USA](coppie_USA.csv) · [EU](coppie_EU.csv). La tabella seguente riguarda la prova principale, raccordi W11 inclusi.

| Area | Saldi | Movimenti | Stop immediati | Dopo acquisto nella seduta | Nuova posizione già oltre barriera all'apertura |
|---|---:|---:|---:|---:|---:|
| [TR](verifica_TR.csv) | 3.121.405 | 1.589.311 | 67.172 | 19.589 | 4.252 |
| [USA](verifica_USA.csv) | 3.079.600 | 884.442 | 85.216 | 24.985 | 6.265 |
| [EU](verifica_EU.csv) | 3.120.120 | 1.327.060 | 29.344 | 8.045 | 1.595 |

L'ultima colonna è un sottoinsieme della precedente. Riguarda gli acquisti partiti da zero per i quali si ipotizza anche una vendita per stop al prezzo d'apertura con slittamento. Il dato giornaliero non dimostra l'eseguibilità delle due operazioni. I numeri sommano casi simulati sui medesimi dati e le quantità includono anche esecuzioni parziali. Una posizione senza apertura richiede un valore riportato per il saldo. Una posizione ancora aperta su una barra con apertura e volume ma senza minimo lascia incerto se lo stop fosse scattato.

Sulla prova principale, le sedute-titolo in posizione senza apertura osservata sono 3.969, di cui 219 sui cataloghi interi. Dopo le operazioni si contano 206 esposizioni su barre con apertura e volume ma prive di minimo, di cui 0 sui cataloghi interi. Per F05B i conteggi sono rispettivamente 2.034 e 64. Le quantità della simulazione sono intere con commissioni e prezzi a precisione piena. In una metà TR con PR, stress a una seduta, il margine minimo ricalcolato ai limiti è inferiore a 0,00001 €. Non si può escludere un rifiuto con regole di arrotondamento diverse, riserve aggiuntive o prezzi vincolati dal passo di quotazione.

Dalle 2.418 curve interne ho ritrovato tutte le 12.648 scelte mensili L e A. Il termine usato per calcolare il saldo e il calo era almeno 18 sedute prima delle decisioni. Riscontri [TR](scelte_TR.csv), [USA](scelte_USA.csv), [EU](scelte_EU.csv). Sensibilità [TR](sens_TR.csv), [USA](sens_USA.csv), [EU](sens_EU.csv).

La [batteria sintetica](sintetici.py) controlla quantità decise alla vigilia, limite di prezzo, cassa prima delle vendite, ripartizione tra acquisti concorrenti, riattivazione e annullamento delle richieste, piccoli aggiustamenti, conferme di rientro e uscite rinviate. Controlla la precedenza dello stop urgente rispetto a un riacquisto, il limite aggregato per acquisto e stop nella stessa seduta e l'invarianza degli ordini modificando il prezzo terminale. Le prove sono indipendenti dai dati di mercato.

## Che cosa misura la verifica

Il [ricalcolo dei saldi](riconcilia.py) usa barre nominali TR, serie rettificate USA ed EU e movimenti simulati, senza importare il motore F05. Le quote si ricostruiscono in ordine cronologico per strumento, mantenendo ciascun saldo sino alla successiva apertura negoziata. La cassa deriva dai flussi effettivi. I dividendi maturati restano separati. Le commissioni sono confrontate per movimento. I limiti di volume si applicano alla somma delle quantità assolute per titolo e giorno includendo gli stop. Il margine di cassa prima delle vendite valuta le quantità eseguite al limite massimo di acquisto più commissioni. Non comprende quantità richieste e rimaste ineseguite. V consente il riuso della cassa e si controlla quindi solo la disponibilità durante il regolamento simulato.

Per gli stop immediati verifico che il prezzo coincida con l'apertura o la barriera, al netto dello slittamento. Per i selettori L, A, LIB e GRA controllo la compatibilità con almeno una delle due barriere ammissibili. Per le vendite differite verifico il prezzo di apertura con slittamento. La prova non ricostruisce da capo ogni intenzione di ordine, attivazione dello stop o ordine in coda. Nel protocollo S lo stop è un segnale che rinvia la vendita. Il campo stop dei movimenti, che conta solo gli stop con esecuzione immediata, rimane quindi nullo.

Il [ricalcolo della selezione](interni.py) tronca ogni curva interna all'apertura del mese precedente, poi ricava di nuovo capitale, calo, penalità e scelta. Il controllo riguarda la regola di selezione sui percorsi F05 già simulati. La disponibilità originaria di tutte le fonti e degli strumenti resta da provare.

## Replica

Usare Python 3.12 con asserzioni attive, NumPy e pandas. Se REV è questa cartella e P quella di F05, W è la radice dei conti F03, T la radice tmp04 contenente rev1/esiti e rev2/esiti, R la cartella dei nuovi risultati individuali e O una cartella di uscita separata.

```bash
python3 -B "$REV/sintetici.py" "$P/motore.py"
for area in TR USA EU
do
  python3 -B "$REV/riconcilia.py" "$W" "$T" "$R" "$O" "$area"
  python3 -B "$REV/riconcilia.py" "$W" "$T" "$R" "$O" "$area" --sens
  python3 -B "$REV/riconcilia.py" "$W" "$T" "$R" "$O" "$area" --coppie
  python3 -B "$REV/interni.py" "$R" "$O" "$area"
done
```
