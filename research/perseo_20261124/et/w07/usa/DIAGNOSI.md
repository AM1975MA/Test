# Verifiche integrative U90 · USA ed EU

Prove diagnostiche successive all’esame dei primi scarti del simulatore. Da eseguire dalla radice con i dati già preparati per W07, cartella adm con USA.npz ed EU.npz e archivio F7 di W06 sotto input/ETF. I confronti con gli ordini avvengono soltanto dopo la simulazione. Tutti gli importi sono simulati.

* `python usa/alternativa.py` applica WeightRule nativo al nastro di esposizioni U87 sui giorni di ribilanciamento e conserva la posizione se la coppia e il favorito rimangono identici. Ciò elimina la discordanza in EU del 2 gennaio 2024. Rimangono 34 scarti dal 19 agosto 2026.
* `python usa/alt2.py` considera il numero di superstiti nella sola coppia, escludendo il benchmark esterno. Restano 8 scarti su 535 in EU dal 16 ottobre 2026. È necessario distinguere l’uscita di uno strumento dalla proposta originaria dal blocco temporaneo dopo uno stop.
* `cd usa && python shock.py` documenta i gap a livello della coppia. L’11 giugno 2020 il gap USA a pesi uguali era −3,409% con l’80,54% dei fondi sotto −1%. Con i pesi 2/3 e 1/3 il gap scende in valore assoluto a −2,871%, entro la soglia del 3,2%. Il nastro a pesi uguali impone una contrazione che non sarebbe scattata con l’altra allocazione.
* `python usa/alt3.py` verifica la sensibilità in USA con un confronto delle soglie sui gap della seduta precedente e tre sedute di coda. Il primo scarto slitta dal 16 giugno al 25 settembre 2020, ma 608 righe del confronto restano discordanti. In EU escludere l’aggiustamento del superstite quando il benchmark è presente e il totale non supera 1/4 peggiora il riscontro a 18 scarti. Nessuna di queste approssimazioni sostituisce il replay nativo.

I dati d’ingresso del motore nativo U47 anteriori alle riduzioni di esposizione e alle esclusioni restano necessari. Il nastro U87 è a valle di questi passaggi. Le correzioni sono diagnostiche e non sono una nuova regola economica.
