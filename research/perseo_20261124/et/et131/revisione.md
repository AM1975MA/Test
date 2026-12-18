# ET131 · Controverifica del segno a rischio simile

18 dicembre 2026 · [Protocollo registrato](https://github.com/AM1975MA/Test/commit/146ad79b55ca933f5a88427861d1882d3f676907) · [Controverifica ripetibile](review.py) · [Intervalli](out/intervals.csv)

**Esito.** La nuova previsione di segno P non supera il criterio comune. Il risultato su Trade Republic merita di essere conservato come ipotesi locale. La verifica riguarda soltanto L04. Gli stessi dati erano già stati esaminati in precedenza. Il ricalcolo separato conferma i numeri, lasciando aperta la validazione su nuovi mesi.

## Cosa ho verificato

Prima della valutazione di P ho ricostruito gli abbinamenti cercando le linee vicine in volatilità e confrontando direttamente il rapporto delle due volatilità. I riferimenti coincidono nelle 732 combinazioni di mese, paniere, campione e tolleranza di ET122 per le soglie stretta, principale e larga, e nei 75 mesi-paniere della diagnosi ET130 dal 2024. Per ripetere questa parte dalla cartella di ricerca eseguire `python3 et131/review.py --refs`.

Dopo il deposito delle previsioni, con `python3 et131/review.py --score`, ho ricalcolato le sei variabili sui dati Q anteriori all'apertura. Ho controllato l'idoneità ET87 e la volatilità ET122, proiettato i fattori con la decomposizione ai valori singolari e risolto le regressioni mediante Newton con Hessiana esplicita. Ogni mese informativo ha peso uguale, con scadenza strettamente precedente al trimestre. Su 84.278 terne P, H e D, la massima differenza assoluta di probabilità è inferiore a 8,25 × 10⁻⁹. Ho verificato la probabilità di coppia anche mediante il rapporto delle probabilità relative dei due segni. Coincidono le 600 celle di accuratezza e Brier per P, H, D e N nel campione principale dal 2024.

Ulteriori controlli separati hanno confermato le 15 impronte dei file congelati, 696 impronte degli accoppiamenti anteriori agli esiti per tre tolleranze e soli rappresentanti, 120 registrazioni di stima e 680 Brier individuali sui mesi disponibili dal 2022 per gli stessi quattro modelli. Ho ricostruito le 36 bande per i 12 confronti e tre lunghezze di blocco usando conteggi di ricampionamento per mese, mantenendo le lacune e il calendario comune. Tutte includono zero. Il codice di controllo originale è rimasto invariato.

## Interpretazione del confronto principale dal 2024

| Paniere | Mesi informativi | Coppie discordanti | Ordine corretto N → P | Brier sulla coppia N → P | Brier sui singoli estremi N → P |
|---|---:|---:|---:|---:|---:|
| USA | 25 | 106 | 61,21% → 61,46% | 0,24034 → 0,22764 | 0,23712 → 0,24270 |
| EU | 17 | 77 | 63,01% → 45,45% | 0,24536 → 0,26748 | 0,25588 → 0,25596 |
| TR | 33 | 10.302 | 51,34% → 57,63% | 0,25006 → 0,24067 | 0,23918 → 0,23916 |

- **USA.** L'accuratezza migliora di 0,25 punti, ma perde 9,39 punti rispetto a N omettendo i tre mesi più favorevoli. Peggiora il Brier individuale.
- **EU.** I mesi utili sono meno di 24. P peggiora entrambe le misure di coppia rispetto a N e al neutro. Con soglie più strette il segno del confronto cambia su appena 12 mesi e 36 coppie.
- **TR.** Il vantaggio di 6,29 punti su N scende a 1,38 dopo l'omissione dei tre mesi migliori. La stessa linea compare fino a 53 volte in un mese. Sulle 200 coppie discordanti residue fra famiglie senza riuso selezionate prima dell'esito, P ottiene 57,14% e N 50,37% in 30 mesi. Sulle 990 coppie con una sola partecipazione per linea fra le discordanti, P ottiene 54,78% e N 52,15%. Questa seconda restrizione richiede di conoscere gli esiti e ha solo valore diagnostico.

Il campione di coppia misura l'ordine quando entrambi gli strumenti finiscono in code opposte. Al momento del piano questa condizione futura è ignota. Una migliore graduatoria condizionata non basta per dedurre che gli estremi saranno individuati in tempo o che il rendimento investibile aumenterà.
