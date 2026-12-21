# ET194 · Tre finaliste per Trade Republic

21 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». [Piano](https://github.com/AM1975MA/Test/blob/7d22884d6829dfe53faab873fcc4720b7367cd69/research/perseo_20261124/et/et194/PIANO.md) · [Rapporto privato](https://chatgpt.com/library?file_id=libfile_fde3_f-f4639f6404888191aa9881480a78d5c3_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Revisione e replica](REVISIONE.md) · [Protocollo proposto](PROTOCOLLO_TR.md).

**Scelta suggerita.** UNICA + O_7 (UO) per prima in simulazione prospettica, X per confrontare il rischio assoluto ed E0013 originale per il rendimento. UNICA resta riferimento. V01 ferma. Lo storico D2 di ET193 è già noto. Nessuna nuova variante o promozione reale.

## 1. Confronti diretti

[Esiti](out/esiti.csv) e [sei coppie](out/diretto.csv) dal 2 gennaio 2024 al 2 novembre 2026. CAGR dopo i costi simulati prima delle imposte. Calo massimo alle aperture e perdite espressi separatamente. X combina DIN, O_7, tetto di crisi e filtro shock di UNICA.

| TR catalogo | CAGR | Calo max | Sharpe | Sortino | Peggior mese | CAGR stress |
|---|---:|---:|---:|---:|---:|---:|
| UNICA | 65,43% | 26,31% | 1,660 | 4,058 | −17,22% | 46,98% |
| UO | 69,71% | 26,31% | 1,684 | 4,278 | −17,22% | 49,20% |
| X | 76,30% | 25,22% | 1,843 | 4,724 | −16,49% | 50,90% |
| E0013 | 89,81% | 27,15% | 1,802 | 4,714 | −20,23% | 58,82% |

Sui 90 TR X batte UO per CAGR in 83 casi e contemporaneamente per CAGR, Sharpe e Sortino in 73. X batte E0013 sulle tre misure in 66 casi. Restano i [filtri ET193](controllo.csv). UO passa catalogo e 32/90, E0013 catalogo e 7/90. X passa 21/90 e fallisce sul catalogo per il residuo senza i tre mesi più favorevoli.

## 2. Finestre annuali

[Finestre a 6, 12 e 24 mesi](out/finestre.csv) · [Dettaglio annuale TR](out/annuali_TR.csv). Vittorie / parità / sconfitte contro UNICA su 23 finestre mensili mobili da 12 mesi. Lo scarto è il log del rapporto tra i capitali finali a parità di capitale iniziale. Sui 90 si prende la mediana degli scarti per finestra.

| Area e universo | UO | X | E0013 |
|---|---:|---:|---:|
| TR catalogo | 18 / 5 / 0 | 13 / 0 / 10 | 15 / 0 / 8 |
| TR 90 | 18 / 5 / 0 | 23 / 0 / 0 | 15 / 0 / 8 |
| USA catalogo | 0 / 0 / 23 | 3 / 0 / 20 | 17 / 0 / 6 |
| USA 90 | 0 / 13 / 10 | 6 / 0 / 17 | 15 / 0 / 8 |
| EU catalogo | 4 / 0 / 19 | 3 / 0 / 20 | 23 / 0 / 0 |
| EU 90 | 0 / 0 / 23 | 3 / 0 / 20 | 21 / 0 / 2 |

I 23 successi mediani di X sui 90 TR corrispondono a soli 18 panieri sempre vincenti contro UNICA. Sul catalogo TR X contro UO vince 12/23, vantaggio relativo mediano +0,05%, e in stress 7/23, −1,25%. UO in stress contro UNICA vince 16, pareggia 5, perde 2. Il controllo a 58 mesi include gli stessi 34, con avvisi aggiuntivi solo dal 2024. UO pareggia in 29 finestre su 47, X vince 21 e perde 26, E0013 vince 39 e perde 8 sul catalogo TR.

## 3. Concentrazione

[Attribuzioni](out/dipendenza.csv). Vantaggi cumulati relativi contro UNICA sul catalogo TR.

| Modello | Totale | Con un ETF neutralizzato nel caso peggiore | Tolti 3 migliori contributi ETF | Tolto il mese migliore | Tolti 3 mesi |
|---|---:|---:|---:|---:|---:|
| UO | +7,51% | +3,30% | −0,20% | +3,07% | +0,13% |
| X | +19,77% | +6,75% | −8,38% | −4,40% | −10,48% |
| E0013 | +47,63% | +24,67% | −0,15% | +17,37% | +2,09% |

Dopo la neutralizzazione singola più sfavorevole per ciascun conto, UO batte UNICA in 39/90 TR, X in 70, E0013 in 46. X contro UO passa da +11,41% a −0,71% sul catalogo. [Diagnosi aggiuntiva](DIAGNOSI.md) successiva alle attribuzioni. Neutralizzando insieme i tre ETF di produttori di metalli preziosi più influenti, uno per candidata contro UNICA, i [CAGR del catalogo](out/insieme.csv) scendono a 33,40% UNICA, 34,94% UO, 40,81% X, 43,82% E0013. Resta altro rischio di settore. Pesi osservati e nessuna riselezione.

## 4. Perdite e rischio relativo

[Assoluto](out/assoluto.csv) · [Relativo](out/relativo.csv). TR catalogo, blocchi di sei mesi, 10.000 anni sintetici, scenario base.

| Strategia | In perdita | Media 5% peggiore | Calo P95 | Sotto UNICA | Sotto UNICA in stress |
|---|---:|---:|---:|---:|---:|
| UNICA | 4,70% | −6,11% | 30,13% | — | — |
| UO | 4,09% | −4,37% | 30,10% | 0,00% | 11,41% |
| X | 3,61% | −3,51% | 27,97% | 33,00% | 37,26% |
| E0013 | 6,19% | −8,82% | 31,86% | 31,45% | 32,71% |

UO pareggia nel 10,27% dei casi e si basa su soli tre interventi storici. Con blocchi di tre mesi resta sotto UNICA nello 0,95% già in base. Con blocchi di dodici mesi nessun modello chiude l’anno sintetico in perdita sul catalogo TR. Il campione non copre tutte le crisi possibili. Con blocchi di sei mesi, in stress, X perde nel 6,61% dei casi contro 9,49% di UO, ma finisce più spesso sotto UNICA. Frequenze storiche condizionate, non probabilità predittive.

## 5. Prova futura

[Potenza indicativa](out/potenza.csv). Con blocchi di sei mesi, perfino su 60 mesi la potenza stimata per rilevare 0,01 log annuo è 10,84% per UO, 2,72% per X e 2,22% per E0013. Nessuno dei due orizzonti esaminati soddisfa l’obiettivo dell’80%. Proporre 36 mesi per validare l’esecuzione, mantenendo separata la conferma statistica. Nessun avvio.
