# ET137 e ET137B · Quanto vale la scelta dei dieci ETF di R?

18 dicembre 2026 · L07 · [Piano](../../../../docs/perseo/esperimenti/2026-12-18_ET137_v1.md) · [Piano B](../../../../docs/perseo/esperimenti/2026-12-18_ET137B_v1.md)

**La composizione resta da validare.** R include ETF con maggiore probabilità prevista di movimenti estremi. Persino il miglior abbinamento possibile con dieci esclusi distinti non raggiunge la copertura richiesta. Il risultato riguarda i controlli disponibili e non prova che R sia inutile.

## ET137 · Gennaio 2024 – ottobre 2026

Primo piano del mese, rappresentanti P01 validi. USD per USA, EUR per EU e Trade Republic. Un rialzo o un ribasso indica almeno 5 punti percentuali sopra o sotto la mediana mensile fra aperture, anche quando il rendimento assoluto ha segno diverso. Il saldo è il numero di rialzi meno ribassi per 100 selezioni. Le differenze sono R meno controllo. Non sono rendimenti.

| Mercato | Mesi completi | Rialzi R / controllo | Ribassi R / controllo | Δ saldo | Banda 95%¹ | Δ rischio previsto² |
|---|---:|---:|---:|---:|---:|---:|
| USA | 33 | 96 / 67 | 71 / 52 | +3,03 | −13,05 a +19,11 | +9,48 pp |
| EU | 34 | 54 / 34 | 55 / 31 | −1,18 | −17,98 a +15,62 | +2,41 pp |
| TR | 27 | 116 / 77 | 95 / 83 | +10,00 | −11,69 a +31,69 | +4,57 pp |

¹ Inviluppo delle bande simultanee sui sei confronti, blocchi di 3, 6 e 12 mesi, 12.000 ricampionamenti per durata. Tutte includono zero. ² Media su 34 piani prima di osservare gli esiti. Rischio qui significa probabilità ET119 di un estremo in una delle due direzioni. Non controlla correlazioni, settore o perdita massima.

| Mercato | Coppie entro 2 pp / valide | Mesi | Δ saldo vicino | Banda 95% | Δ saldo contro tutti gli esclusi³ |
|---|---:|---:|---:|---:|---:|
| USA | 62/330 | 20 | +13,93 | −12,59 a +40,45 | +4,84 |
| EU | 162/340 | 31 | −4,33 | −20,93 a +12,28 | −0,68 |
| TR | 150/323 | 33 | +4,65 | −32,11 a +41,41 | +4,61 |

³ Sui mesi completi della prima tabella. I confronti vicini ammettono mesi parziali e pesano ogni mese allo stesso modo. USA sotto il minimo di 24 mesi. Sul 2022–23 il saldo completo differenziale era +6,25, +10,42 e +12,11. Il cambio di segno europeo merita cautela.

**Ordine separato.** Nei mesi completi il saldo dei primi due rispetto alla media dei dieci varia di −4,55, +3,24 e +7,04 per R, contro +7,58, +7,65 e +12,59 per ORIG interno (I). Lettura descrittiva senza test di superiorità. Resta valido il limite di ET136 sul rango interno.

## ET137B · Limite di copertura

Invece di minimizzare la distanza totale si massimizza il numero di coppie entro 2 pp. Prima degli esiti si possono coprire al massimo 136/340 USA (40,0%), 226/340 EU (66,5%) e 216/340 TR (63,5%). Dieci confronti su dieci in 0, 4 e 1 mesi. Sulle 33, 34 e 33 date con almeno una coppia valida in ET137 rimangono rispettivamente 134/330, 226/340 e 207/330 coppie valide, distribuite su 32, 34 e 33 mesi. Saldi differenziali +15,10, +5,31 e +17,01. Cambiano i nomi confrontabili e il segno europeo. Non estrapolare alla decina. Analisi esplorativa successiva a ET137.

**Prossimo controllo proposto.** Misurare prima degli esiti quanta parte della graduatoria ha esclusi comparabili per posizione. Separare le posizioni senza confronto, poi verificare il saldo sulle fasce coperte in mesi inediti. Nessun aggiornamento degli altri 14 layer o dei portafogli. Limiti di catalogo e prezzi di ET119 invariati.

## Replica e controlli

Da research/perseo_20261124/et eseguire `bash et137/replica.sh` nel checkout di ricerca con Python 3.12.16, pandas 2.2.3, NumPy 2.3.5 e SciPy 1.17.0. Verificati 35 input, 58.030 rappresentanti, 1.740 coppie, chiavi ed esiti validi. Secondo calcolo dei saldi mensili e dell'ordine, verifica della cardinalità mediante scansione ordinata su tutte le 174 date di mercato. Replica locale con impronte identiche. Stessi dati e stesso autore.

[Protocollo](https://github.com/AM1975MA/Test/commit/e5a22b59dc5b2cc8bee7eb49d425f5459d69e2fd) · [Coppie](https://github.com/AM1975MA/Test/commit/771cc032ab6f780052bc54b6646a68f269414293) · [Misure e piano B](https://github.com/AM1975MA/Test/commit/455adad8789c1f717b93f2fc37e4165f1fbbee90) · [Coppie B](https://github.com/AM1975MA/Test/commit/9d05c9a6da4aaa62e9ef8d48291c84d06ab29d45) · [Sintesi](summary.csv) · [Mesi](monthly.csv) · [Bande](bands.csv) · [Copertura](support_monthly.csv)
