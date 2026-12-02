# U87 · Protezione settimanale appresa sul conto U75

Protocollo del 2 dicembre 2026 fissato prima del calcolo. Genitore U75 con conferma locale, conti d’apertura U86 al 13 novembre 2026. La ricerca precedente ha già esaminato lo stesso storico. Questa prova può documentare una riduzione del drawdown e il prezzo pagato per ottenerla.

## Tempo, dati, capitale

Per USA, EU e TR si usa la prima apertura locale disponibile di ogni settimana ISO. I tre input terminano all’ultima apertura della settimana precedente: log-rendimento del conto sulle ultime 5 e 20 sedute e radice della media dei quadrati delle parti negative degli ultimi 20 log-rendimenti, con zero per i giorni positivi. Il fine settimana separa le informazioni usate dall’esecuzione. Il conto U75 ombra continua a seguire la selezione mensile e la propria regola di riserva mentre l’overlay trattiene liquidità a rendimento zero. Le date provengono dal calendario locale archiviato da U86.

Capitale iniziale 10.000 al 2 gennaio 2020, identico a U86. Una riduzione vende quanto occorre a investire metà del patrimonio post-costi nel conto U75. Un rientro riporta al 100%. Si tratta di quote aggregate del portafoglio U75. I costi interni sono inclusi nel genitore. Ogni movimento aggiuntivo paga 15 pb del controvalore e due ticket da 1, con budget e unità calcolati dalla funzione U74 usata da U86.

## Cosa apprendere

Alla prima apertura della settimana, siano R1 e R2 i rendimenti semplici futuri di U75 sino alle prime aperture delle settimane successive (una e due). Per la quota ceduta il bersaglio di uscita è:

```text
beneficio_uscita = -R2 + min(max(-R1, 0), max(-R2, 0)) - 0,0038
beneficio_rientro = R1
```

Il primo termine misura il rendimento cui si rinuncia in due settimane. Il secondo assegna un peso aggiuntivo alla perdita presente a entrambe le osservazioni; è una preferenza per la protezione, non un incasso. Il costo soglia di 0,38% corrisponde al giro completo di riferimento U86. Il secondo bersaglio confronta acquistare subito con acquistare tra una settimana. Entrambe le alternative pagano un acquisto. Il conto finale addebita il costo effettivo di ciascuna transazione una sola volta.

Una ridge lineare per conto stima i due bersagli. Standardizzazione fit sul solo passato. Penalità fissa 0,25 sulla perdita quadratica media, intercetta libera, nessun taglio agli esiti. Dal 2022 riaddestrare al primo segnale di ogni mese civile di esecuzione. Includere solo osservazioni la cui seconda apertura settimanale futura sia anteriore sia al primo giorno del mese sia al lunedì ISO della previsione corrente. Stessa specifica per tutti, senza ottimizzazione. Il modello non vede il ticker né dati di altri mercati.

Quando si è al 100%, dimezzare se il beneficio di uscita previsto è positivo. Dopo una settimana ripristinare il 100% se il beneficio di rientro previsto è positivo. In ogni caso ripristinare dopo due settimane. Per consentire un confronto con uscite identiche, vietare una nuova uscita sino alla prima settimana successiva alla scadenza originaria.

## Confronti e falsificazione

- Confrontare con U75 inalterato, con le identiche uscite ML ma ricomprando sempre dopo due settimane, e con un controllo semplice che investe il 75% in U75 e riequilibra alla prima apertura della prima settimana decisionale di ogni mese dal 2022. Questo controllo è stabilito prima del test; riportare la sua esposizione effettiva e quella del ML.
- Ripetere tutti i conti col genitore a 30 pb e costi aggiuntivi di 30 pb più quattro ticket. Ripetere separatamente i movimenti dell’overlay ritardando di una seduta locale, senza spostare gli ordini interni U75. Segnali congelati su 15 pb. Confrontare anche il caso con entrambi gli stress.
- Finestra primaria dalla prima apertura del 2022 al 13 novembre 2026. Riportare anche intero storico, dal 2024 e da luglio 2026. Misurare CAGR netto, MaxDD alle aperture, quota media investita, ordini e costi aggiuntivi, numero di uscite e rientri anticipati. Tenere un registro con date, prezzi, quantità, nominali e costi. Per il confronto con U75 misurare l’incertezza del differenziale di rendimento sui mesi con entrambe le aperture di confine, con bootstrap appaiato di blocchi circolari di sei mesi, 2.000 replicazioni, seed 87 e stessi blocchi fra i mercati.
- Il test ha esito favorevole solo se il drawdown migliora di almeno due punti percentuali nei tre panieri dal 2022, il costo in CAGR non supera un punto in alcun paniere e il segno del miglioramento del drawdown resiste ai due stress separatamente. La soglia è una scelta di ricerca, fissata per questa prova. Un esito storico favorevole richiederebbe poi conferma prospettica.
- Ripetere per prefisso troncato al 15 giugno 2023. Devono coincidere previsioni, segnali, ordini e capitale prima e dopo ciascuna apertura del prefisso. Controllare indipendentemente il pareggio di bilancio dei movimenti, il NAV di riferimento, l’ancoraggio al calendario e l’ultima maturazione ammessa al fit.

## Riproduzione

Dalla radice del repository, con Python, NumPy e pandas:

```bash
python research/perseo_20261124/u87_settimanale_ml/studio.py
```

Sorgenti locali verificate nella copia `fe891dc2c549a5d0abaced2235c8ca34364a439f` del ramo di ricerca. SHA-256 di `../u86/results/BASE_U75.csv.gz`: `1d9a342982fe22d8c2890beeab83b9523d95c796f4c328bad1cd40bbbcfff040`. SHA-256 del motore `../u74/studio.py`: `ce8af3ab65924ebb4a4689bf3d1e5055a8ccb4198bec00489a56d3bf28e4bad4`.
