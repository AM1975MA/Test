# Perseo ETF · W39 · Quando conviene cambiare ETF?

28 dicembre 2026 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/fb480a036761683801568e40d2e8a92696817889/research/perseo_20261124/et/w39/PIANO.md) · [Estensione esplorativa W39B](https://github.com/AM1975MA/Test/blob/80c6ad4e27bc5bb0084a9746545f7f10014a78b3/research/perseo_20261124/et/w39/PIANO_B.md) · [W38](../w38/README.md)

**BP resta il riferimento.** Separare le stime in base al possesso noto dell’ETF avvantaggia il conto TR rispetto alla stima unica. Rispetto a RELATIVA, il piano su cui si interviene, il sistema completo peggiora il Calmar in tutti e tre i cataloghi. Nessuno dei sette [controlli di promozione](verdetto.csv) è superato.

## Risultati sui cataloghi completi

Dal 2 gennaio 2020 a tutto ottobre 2026, saldo finale all’apertura del 2 novembre prima degli ordini. Ogni cella indica CAGR, MaxDD alle aperture e Calmar. I rendimenti simulati includono i costi modellati e sono al lordo delle imposte.

| Area | BP | RELATIVA | STATO, prova primaria | NUOVI, esplorativa |
|---|---|---|---|---|
| TR | 23,34% / −27,49% / 0,849 | 25,91% / −23,79% / 1,089 | 23,44% / −23,97% / 0,978 | 27,41% / −23,63% / 1,160 |
| USA | 39,16% / −24,26% / 1,614 | 37,69% / −22,23% / 1,695 | 35,54% / −22,30% / 1,594 | 37,38% / −22,23% / 1,681 |
| EU | 11,57% / −23,81% / 0,486 | 11,27% / −23,68% / 0,476 | 10,63% / −23,64% / 0,450 | 12,19% / −23,67% / 0,515 |

[Conti W39](cataloghi.csv) · [Conti W39B](cataloghiB.csv) · [Per anno](per_anno.csv) · [Finestre mobili](mobili.csv) · [Prove sui costi e sull’esecuzione](stress.csv)

## Una domanda per intervento

Alla revisione t si usa la posizione del singolo conto alla chiusura t−1. L’ordine centrale arriva a t+1. Nei tre cataloghi, in 117 casi del piano RELATIVA il possesso varia nel frattempo. Lo stato successivo serve solo al controllo. Si considerano i pesi positivi della coppia BP con previsione disponibile e alternativa ammissibile. Si ammette una modifica per revisione, fino al prossimo riesame o per cinque sedute.

1. **Vendita V.** Conviene liquidare temporaneamente una posizione? Su TR i sette interventi di STATO perdono in media 65,70 punti base del conto a otto sedute rispetto all’omissione della singola scelta.
2. **Ingresso E.** Quando il titolo è assente, conviene acquistare l’alternativa? Su TR i 23 interventi guadagnano in media 87,82 punti base. Questa misura locale comprende gli effetti sulle decisioni successive e non si può sommare tra revisioni sovrapposte.
3. **Cambio C.** Se il titolo è già in conto, la rotazione si ripaga? Su TR le 12 proposte perdono in media 69,18 punti base, di cui 19,57 di spese incrementali. Si osservano dieci acquisti dell’alternativa.
4. **Liquidità L.** Conviene rinviare un ingresso? Nel sistema completo un solo segnale in EU e nessuno su TR o USA. Isolando la facoltà di attendere, migliorano insieme Calmar e Sortino in 34 metà, peggiorano in 33 e restano invariati in 23. Evidenza insufficiente.
5. **Dipendenze.** Confrontati esposizione BP o RELATIVA, ordinamento esterno, stop, rientro e soglia. Il piano primario supera RELATIVA su entrambi i rapporti in 18 metà su 90 e peggiora in 64. Riaprendo separatamente le impostazioni di entrambi i rami, i conteggi diventano 26 e 61. La coppia BP resta l’ancora.

[Diagnosi](decisioni.csv) · [Interventi isolati, rimossi e con nuova selezione](panieri_intero.csv) · [Avvio](avvio.csv) · [Omissioni](omissioni.csv)

## W39B · Ipotesi per gli ingressi

L’estensione nasce dopo i primi risultati. Consentire solo E e L migliora entrambi i rapporti rispetto a STATO in 71 metà su 90, rispetto a RELATIVA in 31, con 49 peggiori, 7 invariate e 3 discordi. Le mediane appaiate di Calmar per area restano negative. In EU il vantaggio del catalogo scompare in tre dei quattro scenari alternativi di esecuzione.

Su TR la sola scelta E e NUOVI danno lo stesso esito. SOLO_E produce 24 segnali, 20 acquisti dell’alternativa e 16 effetti positivi a otto sedute. Togliendo a turno gli interventi di un anno, il Calmar minimo è 1,105, contro 1,089 di RELATIVA. Il vantaggio resiste anche escludendo una proposta, un mese o una delle 17 alternative alla volta. Le sedute rimangono nel conto. SOLO_E migliora entrambi i rapporti in 10 metà TR e li peggiora in 20. La concentrazione sul catalogo completo richiede una verifica su date successive.

[Metà per ramo](panieriB.csv) · [Sensibilità](sensibilitaB.csv) · [Omissioni singole](omissioniB.csv) · [Anno e alternativa](blocchi.csv) · [Minimi](minimi.csv)

## Verifica e limiti

Per ciascuno dei 93 universi il ciclo interno mensile seleziona il modello su previsioni storiche già maturate a otto sedute, con altre cinque sedute di distacco. Il confronto dei piani usa fino a 36 mesi ed esclude il mese più recente. Il conto esterno prosegue senza azzerare posizioni o liquidità. Le 15 divisioni in due per area condividono titoli e date.

Nei passaggi controllati non emergono anticipazioni. Coincidono 930 impronte di conti W38 e 463.376 esiti sovrapposti. Verificati anche i prefissi a 48 mesi. Per gli ordini dettagliati della soglia a 20 punti base si usa la replica di controllo a pari disponibilità, verificata per impronta. Gli intervalli simultanei al 95% della differenza di Calmar tra STATO e RELATIVA includono zero in tutti e tre i cataloghi. Il ricampionamento appaiato riguarda i percorsi a decisioni già calcolate. Non corregge la ricerca ripetuta sullo storico. Restano gli universi ricostruiti, la tracciabilità parziale di U109, F7 e U76 e l’assenza di book ed eseguiti TR.

[Verifiche](controlli.csv) · [Intervalli](intervalli.csv) · [Specifiche](PIANO.md) · [Codice](codice.sha256)

## Replica

Il repository contiene codice e dati aggregati. Nell’archivio privato sono presenti anche le traiettorie e le stime necessarie per ripetere l’analisi. Eseguire i comandi dalla directory che contiene W39, dopo aver estratto lo ZIP privato in una directory nuova.

```bash
bash W39/replica.sh --statistica
python W39/rapporto.py
```

Per ripetere anche le simulazioni, usare `bash W39/replica.sh /percorso/archivi` con i 29 [input precedenti](input.sha256) conservati separatamente. La verifica rapida è `bash W39/replica.sh --verifica`. Ambiente della prova con Python 3.12.16, NumPy 2.3.5 e pandas 2.2.3. Per rigenerare il PDF occorrono ReportLab 4.4.10 e i caratteri Inter nei percorsi indicati in [rapporto.py](rapporto.py).
