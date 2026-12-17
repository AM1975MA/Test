# ET126 · Controverifica delle misure locali

17 dicembre 2026 · [Protocollo ET126](https://github.com/AM1975MA/Test/blob/ee7bb40532474622b1965496f714856911c19c63/docs/perseo/esperimenti/2026-12-17_ET126_v1.md) · [Dati e regole congelate](https://github.com/AM1975MA/Test/commit/6ae2cc756c59f909567ef645bde792b3c221f29b)

**Esito.** Nessuna divergenza materiale nelle misure controllate. La controverifica riguarda il calcolo locale sui pannelli di sviluppo. Non convalida i prezzi esterni o le date di ammissione storica, non estende le conclusioni ai mesi futuri e non certifica un conto composito.

## Riscontri indipendenti

- Ho confrontato 1.145 valori mensili con un secondo calcolo. Ho usato roc_auc_score su ORIG, volatilità ed ET90 esteso, il Brier del segno degli estremi per ET90 sui rappresentanti, i Brier ET99 per ampiezza e rialzo dei titolari e l’errore quadratico ET111 sui differenziali ET111 osservati. Lo scarto assoluto massimo sul file mensile, che arrotonda a 12 cifre significative, è inferiore a 3 × 10⁻⁹ nelle unità delle rispettive misure.
- Ho ricostruito la deviazione standard dei rendimenti giornalieri del portafoglio direttamente dai prezzi di chiusura Q e dalle rettifiche D2. Ho usato come peso di minima varianza la covarianza del secondo rendimento con il differenziale secondo meno primo, divisa per la varianza di tale differenziale e limitata fra zero e uno. Risultano 840 confronti sui cinque pesi in 57, 57 e 54 mesi locali, con scarto massimo inferiore a 5,1 × 10⁻¹⁰ punti base giornalieri.
- Ho ricostruito le perdite dei pesi di ET40 dalla grandezza D e dal peso w del secondo strumento sui 1.914 piani delle undici regole originali. Scarto assoluto massimo inferiore a 2 × 10⁻¹⁶ prima del fattore di scala.
- Il pannello titolari ha 340 rendimenti misurati su 348, tra cui 98 rialzi e 39 ribassi relativi di almeno cinque punti. Nessuna differenza di numerosità dei mesi tra i candidati di uno stesso compito e paniere nel pannello mensile.

## Interpretazione

| Domanda | Mesi comuni | Limite |
|---|---:|---|
| AUC dei rialzi | 49 | Confrontare ORIG e modelli sull’universo comune di rappresentanti. |
| Precisione delle rose | 26 | Per TR solo 27 dei 55 mesi valutabili hanno tutti gli esiti di tutte le rose. Il richiamo esclude anche i mesi senza forti rialzi in uno dei panieri. |
| Segno sui rappresentanti e sui titolari | 55 e 13 | La riduzione a due titolari cambia popolazione ed evidenza disponibile. |
| Importo nei tre scenari | 7 rialzo, 31 centro, 1 ribasso | Evitare di scegliere un vincitore generale nelle code. Esaminare in parallelo i 31 / 23 / 27 mesi con rialzi e i 15 / 6 / 15 con ribassi in USA / EU / TR. |
| Famiglie | 55 per almeno due linee | Negli USA il massimo è due. Le distanze assolute dalla mediana di una coppia sono uguali per costruzione. Per almeno tre linee restano solo EU e TR. |
| Dimensionamento | 53 | Rischio da chiusura a chiusura, inclusa la chiusura del rinnovo. I pesi sono costanti sulla stessa quota investita. Il vantaggio statistico di rischio non indica da solo quale combinazione di rischio e rendimento sia preferibile. |

La Lasso di ET79 assegna punteggi identici. La sua rosa replica il criterio ORIG di spareggio. Un buon rango nella rosa non è quindi evidenza di merito predittivo di Lasso. Il riferimento neutro del segno vale 0,5 e fornisce un Brier pari a 0,25. Il segno va misurato sugli estremi con entrambe le code pertinenti, separandolo dalla probabilità di movimento. Anche l’assenza di variazione della decisione va conservata come esito autonomo.
