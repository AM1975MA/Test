# ET192 · DIN ed E0013 nei tre mercati

21 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». [Piano registrato prima degli esiti](https://github.com/AM1975MA/Test/blob/94cf78df1480e26998ab78f61cfc2ccee0326ddc/research/perseo_20261124/et/et192/PIANO.md) · [Risultati principali](out/principale.csv) · [Controlli e replica](REVISIONE.md).

**Decisione.** Fra le quattro, D è l'unica a superare i filtri di tutti i cataloghi. Su TR C migliora il controllo del calo, B ha i migliori indici mediani di rischio. Mantenere UNICA come riferimento e la lettura settimanale in simulazione. Nessuna promozione operativa. V01 ferma.

## 1. Che cosa abbiamo isolato?

A replica DIN. B applica gli avvisi O_7 alla coppia DIN per cinque sedute al massimo. Le due basi sono state già osservate in ET188. C aggiunge a DIN il tetto di crisi e la difesa dagli shock di UNICA tenendo fermo lo stop adattivo. D modula solo il sovrappeso di E0013 rispetto a E14. L'incremento è moltiplicato per il minore fra uno e il rapporto delle volatilità del secondo e del favorito. Ultime 64 chiusure anteriori al piano, almeno 42 rendimenti appaiati, altrimenti pesi di E14. Sui 90 TR ridotti 1.146 di 2.123 sovrappesi possibili. Due piani con copertura insufficiente. [Interventi](out/azioni.csv).

## 2. Cosa cambia fra i mercati?

Dal 2 gennaio 2024 al 2 novembre 2026. CAGR dopo gli attriti simulati, prima delle imposte. USD per USA, EUR per EU e TR. I cataloghi sono tre conti separati. Per i panieri si usa la mediana di ogni misura sui 90 conti per area. Nessuna ripartizione tra aree.

| Strategia | Catalogo USA | Catalogo EU | Catalogo TR | 90 USA | 90 EU | 90 TR |
|---|---:|---:|---:|---:|---:|---:|
| A · DIN | 63,94% | 25,69% | 72,75% | 38,03% | 19,10% | 52,29% |
| B · DIN + O_7 | 63,44% | 25,43% | 75,61% | 37,77% | 18,41% | 54,08% |
| C · DIN con difese | 62,56% | 24,47% | 73,43% | 36,09% | 18,87% | 54,16% |
| D · E0013 modulata | 80,84% | 31,23% | 86,77% | 47,55% | 20,28% | 47,88% |

| Mediane TR | Calo massimo | Sharpe | Sortino | CAGR stress combinato | Superamenti USA / EU / TR |
|---|---:|---:|---:|---:|---:|
| A | 25,46% | 1,350 | 3,261 | 34,42% | 2 / 6 / 13 |
| B | 25,46% | 1,378 | 3,380 | 34,98% | 2 / 0 / 17 |
| C | 25,01% | 1,370 | 3,305 | 36,03% | 1 / 7 / 19 |
| D | 28,97% | 1,174 | 2,601 | 31,21% | 33 / 30 / 7 |

[Esiti e filtri](out/esiti.csv) · [Confronti diretti](out/differenze.csv) · [Stress](out/stress.csv) · [Terne](out/terne.csv). Sulle 90 terne internazionali per taglia e indice, D batte UNICA per CAGR in tutte le aree in 62 casi, E0013 in 55. Entrambe superano tutti i criteri su due terne, A, B e C su zero. A 58 mesi dal gennaio 2022 D passa ancora i tre cataloghi e una terna. Finestre sovrapposte, stesso storico di sviluppo.

## 3. Cosa privilegiare per TR?

**B rispetto ad A.** Cinque [interventi](out/date_azioni.csv) su 143 letture aggiuntive nel catalogo TR. Gli ordini aumentano da 192 a 210. Nei panieri +1,78 punti di CAGR fra mediane. Migliorano insieme CAGR, Sharpe e Sortino in 80/90 casi. Negli USA e in Europa il CAGR mediano peggiora di 0,26 e 0,69 punti. Sul catalogo TR il calo aggiuntivo massimo rispetto a UNICA resta 3,08 punti nei quattro scenari, oltre il limite di un punto. B soddisfa i cinque filtri comuni in 20/90 TR e migliora anche A in 17 di questi.

**C rispetto ad A.** Su TR +1,87 punti di CAGR mediano e −0,45 punti di calo mediano. Il calo del catalogo scende dal 28,26% al 25,22%. C fallisce sul catalogo TR solo il requisito dei tre mesi contro UNICA. Nel confronto diretto C contro A il vantaggio cumulato relativo mediano sui 90 TR scende da 1,112% a 0,007% senza il contributo di aprile 2025. Diagnosi posteriore, rimuove un contributo mensile e conserva le decisioni successive. [Mesi](out/mesi.csv) · [Concentrazione](out/concentrazione.csv).

**D rispetto a E0013.** D riduce il calo in 87/90 TR e migliora entrambi gli indici in 67. Il CAGR fra mediane diminuisce di 0,38 punti e il calo di 1,47. Sul catalogo TR il CAGR passa da 89,81% a 86,77% e il calo dal 27,15% al 26,85%. Anche Sharpe e Sortino arretrano leggermente. D rimane candidata alla verifica sul catalogo. Non emerge una ragione sufficiente per sostituire E0013. Il controllo UNICA + O_7 supera i criteri su 32/90 TR e sul catalogo TR.

**Incertezza.** Tutte le 126 [bande simultanee](out/bande.csv) al 95% includono zero con blocchi di 3, 6 e 12 mesi. Nessuna superiorità statistica dimostrata. Per distinguere l'apporto delle due modifiche su DIN, eventuale prova futura della combinazione contro A, B e C su mesi nuovi. Controllare prima orizzonte, potenza, costi, strumenti cessati, rendimenti totali ed eseguibilità. Nessun avvio automatico.
