[Indice](README.md)

# Perseo · Quando una previsione cambia la decisione

**Quale ordine cambia e quanto vale dopo i costi?** Nelle prove F7–F27 questa domanda distingue i progressi nella previsione dai miglioramenti del portafoglio.
Un modello può riconoscere più vincitori, aumentare anche le perdite oppure lasciare immutate tutte le operazioni.

## Il riferimento e la concentrazione del risultato

[F7 CAL_MEAN_DD0](https://github.com/AM1975MA/Test/blob/460fd271ddede8930e1cfe09e22acfc2114bca19/PERSEO_F7_PROMOZIONE_20261211.md) è il riferimento storico di ricerca.
[U109](https://github.com/AM1975MA/Test/blob/1012d7663081c5d8263b20129a056f034ae6beb5/research/perseo_20261124/u109/README.md) è il controllo, con varianti già scelte a posteriori per mercato.
Il confronto copre 82 cicli dal 2 gennaio 2020 all’apertura del 2 novembre 2026.
Il CAGR è il rendimento annuo composto dopo i costi simulati e prima delle imposte. TR indica Trade Republic.

| Conto | USA | Europa | TR |
|---|---|---|---|
| [CAGR U109](https://github.com/AM1975MA/Test/blob/1012d7663081c5d8263b20129a056f034ae6beb5/research/perseo_20261124/u109/risultati/robustezza.csv) | 44,53% | 19,85% | 25,57% |
| [CAGR F7](https://github.com/AM1975MA/Test/blob/7e9e4d705d7fa0bc64c1d708226e6f28dbddd4e8/research/perseo_20261124/forensic_sintesi_f7/CHECKPOINT_COMPLETATO.md) | 44,53% | 19,85% | 28,29% |
| [Massima perdita dal picco di F7 alle aperture](https://github.com/AM1975MA/Test/blob/7e9e4d705d7fa0bc64c1d708226e6f28dbddd4e8/research/perseo_20261124/forensic_sintesi_f7/CHECKPOINT_COMPLETATO.md) | −27,79% | −27,12% | −25,96% |
| [Sostituzioni di F7 rispetto a U109](https://github.com/AM1975MA/Test/blob/7e9e4d705d7fa0bc64c1d708226e6f28dbddd4e8/research/perseo_20261124/forensic_sintesi_f7/CHECKPOINT_COMPLETATO.md) | 0 | 0 | 4 |

Su TR il vantaggio di F7 resiste sia a 30 punti base per lato sia al ritardo di un’apertura.
Escludendo i tre mesi di maggior vantaggio, il differenziale annualizzato sui mesi rimasti scende a −0,54 punti percentuali.
Questa esclusione misura la concentrazione del risultato. Tutti i [216 intervalli simultanei](https://github.com/AM1975MA/Test/blob/7e9e4d705d7fa0bc64c1d708226e6f28dbddd4e8/research/perseo_20261124/forensic_sintesi_f7/CHECKPOINT_COMPLETATO.md) comprendono zero.

Il [protocollo F7](https://github.com/AM1975MA/Test/blob/7e9e4d705d7fa0bc64c1d708226e6f28dbddd4e8/research/perseo_20261124/forensic_sintesi_f7/PROTOCOLLO.md) corregge il margine previsto usando gli errori delle proposte selezionate in passato con esito già noto.
Richiede un margine corretto positivo e una frequenza di successo regolarizzata superiore al 50%.
Quella frequenza descrive il passato delle proposte. La probabilità di successo del singolo ordine rimane da validare.
DD0 vincola il peggioramento previsto della perdita dal picco della coppia nel ciclo. La perdita effettiva del conto può superare la stima.

## Tre modi in cui previsione e rendimento divergono

**Più vincitori e più perdenti.** Nel [decile equiponderato USA di U103](https://github.com/AM1975MA/Test/blob/95eca2cadd9139de3684c7d8e9dead52786ed4e1/research/perseo_20261124/u103/README.md) ciascun modello seleziona 656 posizioni ETF-mese.
Rispetto a U100, le scelte nel miglior decile passano da 96 a 155 e quelle nel peggiore da 84 a 151, come mostrano i [conteggi mensili](https://github.com/AM1975MA/Test/blob/95eca2cadd9139de3684c7d8e9dead52786ed4e1/research/perseo_20261124/u103/risultati/code_USA.csv).
La quota di vincitori intercettati sale dal 14,63% al 23,63%, mentre il [CAGR netto](https://github.com/AM1975MA/Test/blob/95eca2cadd9139de3684c7d8e9dead52786ed4e1/research/perseo_20261124/u103/risultati/sintesi.csv) scende dal 10,74% all’8,17%.
Qui il portafoglio detiene l’intero decile. Il confronto isola il cambio di obiettivo, con pesi e calendario invariati.

**Probabilità più accurate, ordini identici.** In [F9](https://github.com/AM1975MA/Test/blob/9ca856d75a743cc55676c4ededc08fad2c917ce3/research/perseo_20261124/dinamica_f9/CHECKPOINT_COMPLETATO.md) la persistenza dei ranghi riduce l’errore di Brier sul miglior decile dello 0,92% negli USA, dell’1,02% in Europa e dello 0,61% su TR.
Il Brier misura l’errore quadratico delle probabilità. I tre miglioramenti relativi hanno intervalli simultanei positivi, mentre l’errore quadratico sul rendimento aumenta in tutti i mercati.
Con otto candidati dinamici in più nella lista, [F9.1](https://github.com/AM1975MA/Test/blob/9ca856d75a743cc55676c4ededc08fad2c917ce3/research/perseo_20261124/dinamica_f9/CHECKPOINT_COMPLETATO.md) ripete le quattro sostituzioni TR di F7 e lascia invariati USA ed Europa.

**Migliore graduatoria media, meno vincitori in testa.** Su 71 date europee [F24 statico](https://github.com/AM1975MA/Test/blob/ffe57a20faa89dcfa1d29a2ae68cedb8c7d1f1bb/PERSEO_F24_F27_EU_20261212.md) porta la correlazione di rango da 0,0261 a 0,0557 rispetto a U40.
La quota dei dieci migliori ETF futuri presenti fra i primi venti scende dal 42,11% al 18,31%.
Il CAGR del 20,06% contro il 19,85% di F7 deriva da tre sostituzioni nel 2020.
Su 69 mesi tutte e quattro le varianti F24B peggiorano sia la copertura dei vincitori sia il rendimento dei primi due. La prova si arresta prima della simulazione del conto.

## Che cosa hanno già provato i decisori

| Prova | Risultato osservato | Implicazione per Perseo |
|---|---|---|
| [F8](https://github.com/AM1975MA/Test/blob/3ed57472fa8fed857a55e0c8dd705516db79795c/research/perseo_20261124/forensic_sorgente_f8/CHECKPOINT_COMPLETATO.md) | La conferma obbligatoria del rango blocca tutti e quattro i cambi TR e riporta il CAGR al 25,57%. | Misurare il valore delle proposte respinte da un veto. |
| [F13–F15](https://github.com/AM1975MA/Test/blob/460fd271ddede8930e1cfe09e22acfc2114bca19/PERSEO_F7_PROMOZIONE_20261211.md) | La prima simulazione F14 su TR filtrava i candidati in base alla disponibilità futura dell’esito. Dopo la correzione, la regressione ridge rende il 28,00% annuo. | Stabilire chi può essere scelto prima di osservare gli esiti. |
| [F16–F17](https://github.com/AM1975MA/Test/blob/3c541b42f4ed3c12519a1bca2b0a53c646e75178/PERSEO_F16_F17_DECISORE_STATO_20261211.md) | F16 ridge raggiunge il 48,55% negli USA e il 24,35% su TR. In F17 i segni dei vantaggi rilevanti concordano nel 99–100% dei casi tra stima semplificata e replica a stato identico. | Una buona ricostruzione dell’esito storico lascia aperta la difficoltà di prevederlo. |
| [F18–F19](https://github.com/AM1975MA/Test/blob/4c9dda37fcd93f17a1b717ab6d52c28c82af8b7d/PERSEO_F18_F19_DURATA_INCERTEZZA_20261211.md) e [F20](https://github.com/AM1975MA/Test/blob/d0cb1f6c51c67d4e3ffdec17f0e564da10fdb07d/PERSEO_F20_FORENSIC_EU_20261212.md) | Le prove sulla durata di 5, 21 o 63 sedute, sulla penalità per l’incertezza e sul valore di una proroga non individuano una regola che superi i criteri in tutti i mercati. | Verificare che alla scadenza la simulazione segua la regola effettiva. F18 ipotizzava il ritorno a F7. |
| [F23](https://github.com/AM1975MA/Test/blob/ad7a73188590991a6af9a45383bcddcd551227f3/PERSEO_F21_F23_EU_20261212.md) | In Europa la soglia di probabilità sulla sostituzione del secondo ETF produce il 16,04% annuo contro il 19,85% di F7. | Valutare entità di guadagni e perdite insieme alla frequenza di successo. |
| [F25–F26](https://github.com/AM1975MA/Test/blob/ffe57a20faa89dcfa1d29a2ae68cedb8c7d1f1bb/PERSEO_F24_F27_EU_20261212.md) | In Europa le due varianti F25 rendono il 19,75% e il 10,65%. Sostituire in F26 il titolo più debole secondo la fonte rende il 16,97%. | Confrontare ciascuna sostituzione con il mantenimento della coppia. |

## Il calendario europeo cambia chi può essere scelto

[U76](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/u76/selection.py#L109-L117) controlla l’ultima riga del calendario aggregato. Una sede locale chiusa quel giorno può far sparire ETF con una chiusura locale valida.
In [cinque formazioni di gennaio](https://github.com/AM1975MA/Test/blob/d0cb1f6c51c67d4e3ffdec17f0e564da10fdb07d/PERSEO_F20_FORENSIC_EU_20261212.md) restano in graduatoria appena 5–7 ETF.
[F21](https://github.com/AM1975MA/Test/blob/ad7a73188590991a6af9a45383bcddcd551227f3/PERSEO_F21_F23_EU_20261212.md) recupera 663 osservazioni e conserva tutti gli 11.309 punteggi originali.
Il confronto a parità di ricostruzione dei gruppi porta il CAGR europeo dal 19,22% del controllo al 17,96% dopo la correzione.
Il 19,85% di F7 resta il riferimento storico. La verifica completa della correzione da U76 a U109 è ancora aperta.

Per ogni quotazione occorre distinguere l’ultima seduta locale prevista, l’ora in cui il dato era disponibile e la prima apertura negoziabile.
[F22](https://github.com/AM1975MA/Test/blob/ad7a73188590991a6af9a45383bcddcd551227f3/PERSEO_F21_F23_EU_20261212.md) e [F27](https://github.com/AM1975MA/Test/blob/ffe57a20faa89dcfa1d29a2ae68cedb8c7d1f1bb/PERSEO_F24_F27_EU_20261212.md) mostrano perché serve anche lo storico delle operazioni societarie.
Per NGAS.MI mancano massimi o minimi utilizzabili in 33 finestre su 75. Il solo rendimento fra due aperture non permette di verificare gli stop intragiornalieri.

## Come valutare la prossima modifica

1. **Prima della scelta**, registrare stato del conto, strumenti ammissibili, punteggi disponibili, proposta e alternativa di mantenimento. Ripetere la decisione dopo aver tagliato i dati alla stessa data.
2. **Alla scelta**, contare gli ordini effettivamente diversi. Distinguere le variazioni di titolo, peso e data. Se gli ordini coincidono, il miglioramento resta circoscritto alla previsione.
3. **A esito maturato**, confrontare le due azioni dallo stesso stato iniziale applicando costi e protezioni. Seguire poi ciascuna regola sul proprio conto per misurare gli effetti sulle decisioni successive.
4. **Sul periodo completo**, confrontare differenze mensili appaiate, perdita dal picco, costi, ritardo e concentrazione. Ricampionare blocchi comuni di mesi per preservare la dipendenza fra le prove.
5. **Per la conferma prospettica**, congelare le regole prima della prima decisione inedita. Anche le otto sedute successive al 2 novembre, fino al [12 novembre 2026](https://github.com/AM1975MA/Test/blob/1012d7663081c5d8263b20129a056f034ae6beb5/research/perseo_20261124/u109/README.md), erano già state esaminate.
