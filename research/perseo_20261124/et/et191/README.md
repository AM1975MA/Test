# ET191 · Che cosa resta del rendimento dopo aver considerato il rischio?

21 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». [Piano](PIANO.md) · [Tabella principale](out/principale.csv) · [Bande](out/bande.csv) · [Replica e verifica](REVISIONE.md) · [Criteri precedenti](../et190/README.md).

## 1. Come riprendere la ricerca?

In ogni chat ETF aprire Smart Wiki e controllare [stato](../../../../docs/perseo/STATO.md) e [registro](../../../../docs/perseo/REGISTRO.md). Consultare solo il componente e la prova pertinenti. Sette pagine preesistenti e Markdown v174 conservati nel pacchetto privato Perseo_Wiki_archivio_ET190.zip con indice per ID. [Registro integrale fino a ET190](https://github.com/AM1975MA/Test/blob/a7c6b78a20b98de3e2465d5606d1c4a493b08d99/docs/perseo/REGISTRO.md). La sintesi sostituisce le ripetizioni, i verbali restano datati.

## 2. Chi migliora il rendimento per unità di rischio?

**DIN guida sui 90 panieri TR. Sul catalogo prevalgono E0414 per Sharpe ed E0013 per Sortino. UNICA resta il riferimento.** Rianalisi dei percorsi di ET190 fra il 2 gennaio 2024 e il 2 novembre 2026, 34 mesi, tasso e soglia zero, prima delle imposte. Indici annualizzati. Mediane dei rapporti dei singoli conti. Calo massimo alle aperture in valore assoluto. L'ultima colonna conta le vittorie su entrambi gli indici rispetto a UNICA nello stesso paniere.

| Strategia | Sharpe 90 TR | Sortino 90 TR | Sharpe catalogo TR | Sortino catalogo TR | CAGR 90 | Calo 90 | Entrambi |
|---|---:|---:|---:|---:|---:|---:|---:|
| DIN | 1,350 | 3,261 | 1,781 | 4,558 | 52,29% | 25,46% | 68/90 |
| F7 | 1,244 | 3,002 | 1,666 | 4,042 | 42,53% | 25,96% | 62/90 |
| UNICA + O_7 | 1,227 | 3,005 | 1,684 | 4,278 | 43,12% | 26,32% | 70/90 |
| S11 | 1,226 | 2,694 | 1,800 | 4,655 | 55,84% | 29,54% | 37/90 |
| UNICA | 1,215 | 2,973 | 1,660 | 4,058 | 42,29% | 26,32% | — |
| E14 | 1,202 | 2,582 | 1,815 | 4,623 | 46,58% | 26,97% | 40/90 |
| E0013 | 1,160 | 2,505 | 1,802 | 4,714 | 48,26% | 30,43% | 34/90 |
| E0414 | 1,119 | 2,271 | 1,858 | 4,695 | 46,78% | 33,27% | 23/90 |

**DIN.** Sharpe migliore in 77 panieri TR su 90 e Sortino in 69. Scarti tra mediane +0,134 e +0,288, mediane degli scarti appaiati +0,198 e +0,519. Mesi negativi mediani 10 contro 13. Volatilità 34,48% contro 33,46% e deviazione sotto soglia 14,51% contro 13,90%. Il rendimento più elevato compensa il maggiore rischio. Sul catalogo il calo aggiuntivo arriva a 3,08 punti nei quattro scenari, oltre il punto concesso in ET190. Solo 13/90 passano tutti i filtri.

**Concentrazione.** S11 ha il CAGR mediano maggiore e volatilità 43,66%. E0013 è l'unica a superare i tre cataloghi secondo ET190. Contro E14 sui 90 TR, +1,68 punti di CAGR e +3,46 di calo tra mediane. Vince per CAGR in 73 panieri, per Sharpe in 16 e per Sortino in 30, per entrambi in 15. Su USA ed EU peggiorano entrambi gli indici mediani rispetto a E14. E0414 è distinta da E14.

**O_7.** Su UNICA migliora di +0,012 e +0,032 gli indici mediani TR. Il margine diminuisce in USA ed EU fino a diventare negativo. Passa i filtri economici in 32/90 TR. Tre interventi in 143 letture aggiuntive sul catalogo TR. Senza quello del 17 agosto 2026 lo scarto fra CAGR mediani passa da +0,83 a −0,63 punti in [ET189](../et189/README.md).

**Mercati separati.** Nei 90 USA guidano E14 per Sharpe (1,389) ed E0414 per Sortino (3,315). In Europa DIN guida entrambi (1,322 e 2,545). Sui cataloghi USA ed EU S11 guida entrambi, ma supera i limiti di rischio di ET190. USA in USD, EU e TR in EUR. Solo TR è destinazione futura.

## 3. Quanto è solido il risultato?

Sui 90 TR DIN resta in testa nelle 32 combinazioni di due periodi, quattro esecuzioni e quattro impostazioni di frequenza e tasso. È prima in ciascuna taglia nel caso principale. A 58 mesi scende a 1,000 e 2,215. Nel catalogo a 34 mesi il ritardo sposta il primato a DIN e S11. Ogni controllo riutilizza le stesse date in tutto o in parte.

**Tutte le 96 bande simultanee al 95% comprendono zero** con ciascuna delle tre lunghezze. Per DIN meno UNICA sui 90 TR a sei mesi, Sharpe da −0,629 a +0,898 e Sortino da −2,744 a +3,320. Sono stime imprecise, insufficienti per affermare superiorità o equivalenza. I panieri condividono titoli e mesi. Nessuna correzione per l'intera storia della ricerca.

**Decisione.** Osservare DIN per l'efficienza del rischio e O_7 per il riesame settimanale facoltativo. Confrontare la concentrazione di E0013 con E14. Proposte per un futuro protocollo, senza avvii. Servono osservazioni nuove, tracciate in anticipo, con idoneità, cessati, rendimenti totali, spread, valuta ed eseguibilità verificati. Nessuna modifica operativa.

## Metodo

Rendimento semplice del patrimonio D2 fra prime aperture locali consecutive, meno la soglia per periodo. Sharpe = media degli eccessi divisa per deviazione standard campionaria. Sortino = stessa media divisa per la radice della media dei quadrati delle parti negative, includendo gli zeri. Annualizzazione per radice di 12 o 252, approssimativa in presenza di dipendenza temporale. Soglia e tasso nulli per la liquidità simulata, controlli al 2% e 4% annuo effettivo convertiti su base mensile. Non sono tassi osservati. [Sharpe](https://web.stanford.edu/~wfsharpe/art/sr/sr.htm) · [Deviazione sotto soglia, metodo full](https://search.r-project.org/CRAN/refmans/PerformanceAnalytics/help/SemiDeviation.html).

[Indici e sensibilità](out/indici.csv.gz) · [Confronti appaiati](out/confronti.csv.gz) · [Filtri ET190](filtri190.csv.gz). G indica gli intervalli fra aperture giornaliere, M i mesi. “sotto” conta le osservazioni sotto soglia. “vol” e “down” sono le deviazioni annualizzate. “delta” confronta mediane, “appaiato” indica la mediana delle differenze. Valori economici in frazioni.
