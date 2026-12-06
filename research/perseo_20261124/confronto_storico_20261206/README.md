# Perseo e ETF Trader V2 · Raccordo dei rendimenti storici

Il precedente rapporto U107 usava come «migliore base attiva» i soli portafogli che acquistano il primo decile del ranking. U90 aveva già raggiunto risultati più elevati. Anche dopo i vincoli geografici U91, il conto nativo di Perseo supera U107 in tutti e tre i panieri sullo stesso calendario.

## Confronto sui 78 mesi coperti anche da ETF Trader V2

Dal **2 gennaio 2020 al 1º luglio 2026**. CAGR sulle stesse date, calcolato sul rapporto fra i patrimoni registrati e annualizzato per giorni effettivi. Le colonne conservano universo, ordini e costi propri di ciascun conto. Il confronto misura il divario storico complessivo. I portafogli USA usano la propria valuta di conto e quelli europei e TR le rispettive serie locali.

| Paniere | Perseo U90, cataloghi storici | Controllo nativo U93 sui panieri U91 | Candidata europea U94 sul paniere U91 | U107 con soglia |
|---|---:|---:|---:|---:|
| USA | 49,68% | 18,85% | — | 14,12% |
| Europa | 25,72% | 7,53% | 15,02% | 2,60% |
| Trade Republic | 34,46% | 22,69% | — | 8,55% |

La curva salvata **ETF Trader V2, universo di 149 ETF**, alla colonna V2 del confronto V2/V3, rende **35,75%** sulle stesse date. Per l’intera serie disponibile, dal 1º febbraio 2017 al 1º luglio 2026, il CAGR ribasato sul primo NAV registrato è **34,20%**. Si tratta della specifica curva a 149 ETF. Il documento ufficiale della candidata congelata Stage19 riporta invece una **media di CAGR del 24,897%** sui panieri di validazione del 2017–2026 e **30,557%** sul 2023–2026 già esaminato. Le due aggregazioni misurano quantità diverse. [Definizione e risultati della candidata ETF Trainer V2](https://github.com/AM1975MA/Etf_trader/blob/f254103cd4bbc14c8d7c98b105bdadc7a0cea9e0/docs/ETF_TRAINER_V2.md)

## Confronto Perseo sugli 82 mesi completi di U107

Dal 2 gennaio 2020 al **2 novembre 2026**. Il rapporto storico U90 arriva undici giorni più avanti, al 13 novembre, e riporta rispettivamente 47,35%, 24,65% e 32,01%. La tabella usa il taglio anticipato uguale a U107.

| Paniere | U90 storico | U93 controllo geografico | U94 candidata europea | U107 con soglia |
|---|---:|---:|---:|---:|
| USA | 47,49% | 20,39% | — | 11,87% |
| Europa | 24,80% | 8,04% | 14,33% | 2,60% |
| Trade Republic | 31,83% | 18,43% | — | 6,65% |

### Perché il confronto cambia il giudizio

- **Mandato.** Con U91 il catalogo USA passa da 149 a 76 linee, l’europeo da 165 a 159 e il TR da 1.846 a 1.848. Il ricalcolo geografico cambia i candidati prima del ranking. In Europa, nell’attribuzione U94 dell’intero conto U90 fino al 2 novembre, 30.511,62 euro sono imputati agli ETF oggi esclusi, su 35.451,58 euro di guadagno netto. I costi sono contabilizzati separatamente. Il confronto U93–U107 continua a mostrare una perdita di rendimento anche applicando il mandato attuale. [U91](../u91/README.md) · [Attribuzione U94](../u94/results/attribuzione_u90_eu.csv)
- **Quanti ETF vengono finanziati.** U90 concentra il capitale su una coppia, assegna normalmente due terzi e un terzo secondo il momentum e applica riserva e protezioni. U107 finanzia l’intero miglior decile a pesi uguali. Negli 82 mesi si tratta sempre di 8 posizioni USA, da 9 a 12 europee e da 39 a 111 su TR. U79 aveva già isolato, nel vecchio universo e sul medesimo ranking locale, la differenza lorda fra i primi dieci e i primi due. Negli USA il CAGR saliva dal 24,64% al 45,17%, in Europa dal 12,62% al 23,31%, su TR dall’8,99% al 15,82%. Per TR la coppia costruita con il trasferimento USA arrivava al 29,77%. Questo quantifica la concentrazione sul vecchio ranking. Trasferire quegli incrementi al nuovo ranking richiederebbe una prova separata. [U79](../u79/README.md) · [Portafoglio U90](../U90_PROMOZIONE.md)
- **Riferimento di ricerca.** Per il CAGR di Perseo il confronto diretto è il conto nativo a due posizioni con panieri U91, riserva, stop e rientri. Il controllo pubblicato U93 è 20,39% USA, 8,04% Europa e 18,43% TR. In Europa si affianca la candidata U94 al 14,33%. U90 sui vecchi cataloghi e ETF Trader V2 servono a misurare il divario storico. U100–U107 documentano gli esperimenti sul decile. Il confronto del CAGR va rieseguito sul medesimo conto nativo quando si propone una nuova selezione. [Base del progetto](../BASE_PROGETTO_ETF.md) · [Conto U93](../u93/README.md) · [Candidata U94](../u94/README.md)

### Riproduzione

Per U90 si usa la NAV alle aperture di MOMENTUM_2020 con 15 pb per lato, una unità monetaria per ordine e nessun ritardo aggiunto. U93 e U94 usano i rendimenti mensili dei conti nativi con 15 pb, ticket fisso e scenario standard. Per U107 si compongono i rendimenti mensili archiviati dopo commissioni proporzionali dello 0,15% per lato. I conti hanno quindi anche convenzioni di costo diverse. Per ETF Trader V2 si legge la sola colonna V2 della curva giornaliera salvata. Il confronto non riesegue l’addestramento dei modelli né aggiunge al conto V2 costi diversi da quelli incorporati nella serie.

Il file originale è etf_trader_v2_v3_149etf_NAV_giornaliero.csv, SHA-256 f0ae89302c6b775df379fd11bb3902a6cad352a0c67a2427326e8baa8362564e. Lo script verifica date, continuità dei rendimenti e unicità delle osservazioni. I CAGR annualizzati sui periodi parziali sono accompagnati dal rendimento cumulato e dal numero di mesi. I valori annuali usano l’anno di inizio dell’intervallo.

```bash
P=research/perseo_20261124/confronto_storico_20261206
python "$P/confronta.py" "$NAV_V2" "$P"
```

[Tabella completa](confronto.csv) · [Risultati annuali](annuali.csv) · [Rapporto U90 originale](../u90/RAPPORTO.md)
