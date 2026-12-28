# W27 · Controllo indipendente del pannello

[Piano anteriore ai risultati](https://github.com/AM1975MA/Test/blob/32123121f09e00370bc0f7e49f25985df874b558/research/perseo_20261124/et/w27/PIANO.md) · [Dati e versioni](../input.sha256) · [Codice](dati.py) · [Conteggi](dati.csv)

Dalla radice della replica eseguire `python -B W27/revisione/dati.py`. Il programma ricostruisce calendari, idoneità dalle sole chiusure precedenti, rendimenti semplici tramite rapporti dei prezzi, volatilità, famiglie, memoria su tre mesi di calendario, accelerazioni, partecipazione e dispersione. Non importa il codice della stima. Le 15 partizioni per area sono complementari, ogni famiglia appartiene per intero a una sola metà di ogni coppia.

Su 49.379 chiavi uniche di area, paniere, settore e mese, corrispondono i calendari e le 13 misure numeriche confrontate con W27. Lo scarto assoluto massimo è 1,78 × 10⁻¹³. Concordano anche il segno delle due etichette, il segno del rendimento passato e i conteggi delle famiglie. Le quattro misure comuni ricontrollate su W26 hanno scarto massimo 1,14 × 10⁻¹³. La forza relativa dipende dall’esclusione applicata a ciascun addestramento ed esula da questo controllo.

- Nei 34 mesi esterni, 10.887 cali nelle metà e 404 nei tre cataloghi interi, prima dei requisiti di taratura. I panieri condividono periodi e strumenti. Sei esiti mensili USA sono pari a zero nei panieri e rientrano tra i mancati recuperi.
- I rendimenti mensili esterni sono disponibili per ogni calo. A cinque sedute mancano quattro esiti TR del settore immobiliare, nei panieri 04A e 14A a luglio e settembre 2026. La stessa famiglia è l’unica presente, senza una linea con entrambe le aperture valide. L’assenza di aperture idonee il 4 dicembre 2023 interessa la stima TR.
- In TR, tra i 4.280 cali esterni dei panieri, a 297 rendimenti mensili e 404 a cinque sedute manca almeno una famiglia pur essendone disponibile un’altra. La composizione effettivamente misurata può variare con l’orizzonte. Nei panieri USA ed EU, rispettivamente 1.516 su 3.393 e 1.633 su 3.214 cali esterni hanno una sola famiglia e non consentono confronti interni al settore.

La corrispondenza è tecnica e condizionata alla versione degli archivi. Disponibilità storica dei cataloghi, revisioni dei dati e orari di diffusione non sono documentati punto per punto. Per una verifica prospettica conservare alla data le composizioni, le barre con orario di disponibilità e le previsioni congelate.
