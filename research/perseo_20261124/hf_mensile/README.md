# Perseo HF01 · Previsioni mensili per gli ETF

**13 dicembre 2026 · Ricerca storica**  
**Nessuna delle 15 varianti supera i criteri sui tre panieri.** Il riferimento resta UNICA con la selezione F7. Nessun aggiornamento operativo e nessun ordine.

[Quadro interattivo da scaricare e aprire nel browser](Perseo_HF01.html) · [Dati verificati alla revisione d5c1b35](https://github.com/AM1975MA/Test/tree/d5c1b3572c12971acb9c404f4699fc2b64a9618c/research/perseo_20261124/hf_mensile/results) · [Replica](REPLICA.md) · [Ipotesi registrate prima delle previsioni](https://github.com/AM1975MA/Test/blob/9d2808d30f119fe433f30906e3fa0279a8af5b05/docs/perseo/esperimenti/HF01_20261213.md)

## 1. Scelta diretta

CAGR netto degli attriti simulati dal 3 gennaio 2022 al 2 novembre 2026, prima delle imposte. Conti separati in USD per USA e in EUR per EU e Trade Republic (TR). Ogni mese è consentita una sostituzione al massimo, conservando pesi UNICA, costi, veto e difese del motore. I controlli T2 e R01 sono riprodotti senza nuovi ingressi. I tre principali sono EXAONE Finance 1.0, Datadog Toto 2.0 2,5B e Chronos-2 Synth. La variante diretta congiunta usa la media semplice delle loro mediane previste. Toto 313M verifica l'effetto della dimensione.

| Metodo | USA | EU | TR |
|---|---:|---:|---:|
| F7 | 46,73% | 23,79% | 41,47% |
| UNICA | 50,30% | 24,36% | 42,65% |
| T2 | 50,30% | 24,44% | 42,65% |
| R01 | 30,11% | 8,51% | 23,29% |
| EXAONE Finance | 66,63% | 1,20% | 7,54% |
| Toto 2,5B | 25,53% | 3,06% | 10,99% |
| Chronos-2 Synth | 24,77% | 9,98% | 14,16% |
| Toto 313M | 21,85% | 5,42% | 27,09% |
| Tre principali | 30,31% | 4,29% | 10,98% |

**Perché EXAONE non passa.** Negli USA il vantaggio su UNICA è +16,33 punti annui, con calo massimo del 19,69% contro 24,84%. Gennaio 2022, novembre 2024 e ottobre 2026 spiegano il 95,0% del differenziale logaritmico cumulato. L'intervallo simultaneo sul vantaggio logaritmico annualizzato va da -26,93 a +47,54 punti. In EU e TR i CAGR sono inferiori a UNICA di 23,16 e 35,10 punti. La previsione diretta di EXAONE produce inoltre un errore quadratico medio più elevato negli USA.

## 2. Aggiunta delle previsioni ai modelli esistenti

Ogni cella indica **punti percentuali di CAGR guadagnati o persi** rispetto allo stesso modello senza nuovi ingressi. Per ogni checkpoint si aggiungono mediana e ampiezza q90−q10. La versione congiunta usa le sei variabili dei tre principali più la dispersione delle mediane. Le variabili sono scalate solo sul training. Ventiquattro mesi iniziali dal 2020, venti aggiornamenti trimestrali crescenti dal 2022 e 240 stime complessive. T2 conserva la ridge di titolarità. R01 conserva la perdita strutturata di scelta e produce punteggi relativi.

| Modello e ingressi | USA | EU | TR |
|---|---:|---:|---:|
| T2 + EXAONE Finance | -0,20 | -0,85 | -0,53 |
| T2 + Toto 2,5B | -0,74 | -0,29 | +1,74 |
| T2 + Chronos-2 Synth | -5,41 | -1,14 | +0,67 |
| T2 + Toto 313M | +0,29 | -6,62 | -9,43 |
| T2 + Tre principali | -5,87 | -5,11 | -21,83 |
| R01 + EXAONE Finance | -2,72 | -5,07 | -8,67 |
| R01 + Toto 2,5B | -1,22 | -5,18 | -11,47 |
| R01 + Chronos-2 Synth | -6,68 | -1,32 | +2,11 |
| R01 + Toto 313M | -12,25 | -4,83 | -12,83 |
| R01 + Tre principali | -9,16 | -2,34 | -20,53 |

**T2 con Toto 2,5B su TR.** Il vantaggio di +1,74 punti rispetto a T2 deriva da due cambi, il 2 agosto e il 2 novembre 2022. Omettendo il primo rimangono +0,53 punti, omettendo il secondo +1,20. Dal 2023 non avvengono nuovi cambi. Nello stress congiunto il vantaggio si inverte a −0,19 punti. L’intervallo simultaneo del vantaggio logaritmico annualizzato va da −2,57 a +4,99 punti. Sull'intero mese l'IC passa da 0,071 a 0,146, ma l'intervallo simultaneo sulla differenza va da −0,088 a +0,237. Alla decisione F7 successiva l'IC passa da 0,065 a 0,047. I risultati USA ed EU non confermano il beneficio economico.

## 3. Previsione e cadenza mensile

L'origine è la prima decisione attiva del mese. Ogni modello usa da 104 a 256 chiusure precedenti normalizzate all'ultima, senza valori del giorno di decisione. Sono state prodotte 10.560 previsioni complete di tre quantili su 2.640 coppie titolo-data, incluse le origini di training, senza inversioni dei quantili. La previsione a 21 sedute dalla chiusura è un'approssimazione scelta prima delle stime. Gli esiti realizzati sono fra aperture. Il calendario F7 termina prima della successiva origine mensile in 18 finestre TR. Per questo si riportano separatamente anche gli esiti a mese intero, con gli stessi segnali.

**IC medio di Spearman a mese intero** sui primi dieci nomi ORIG. Più alto è meglio. Mesi validi 57 USA, 58 EU, 51 TR.

| Metodo | USA | EU | TR |
|---|---:|---:|---:|
| ORIG | 0,082 | 0,135 | 0,070 |
| T2 | 0,060 | 0,127 | 0,071 |
| R01 | -0,056 | 0,042 | -0,121 |
| EXAONE Finance | 0,040 | -0,028 | -0,039 |
| Toto 2,5B | 0,096 | 0,002 | 0,002 |
| Chronos-2 Synth | 0,095 | 0,052 | -0,032 |
| Toto 313M | 0,009 | -0,042 | -0,003 |
| Tre principali | 0,068 | -0,021 | -0,025 |
| T2 + Toto 2,5B | 0,068 | 0,121 | 0,146 |

**Variazione del MSE rispetto alla previsione di rendimento nullo**, fino alla decisione F7 successiva. Un valore positivo significa errore peggiore. Ogni mese pesa ugualmente. I punteggi R01 non rappresentano rendimenti.

| Metodo | USA | EU | TR |
|---|---:|---:|---:|
| EXAONE Finance | +34,69% | +34,03% | +42,67% |
| Toto 2,5B | +15,03% | +1,74% | +8,79% |
| Chronos-2 Synth | +9,91% | +2,39% | +9,44% |
| Toto 313M | +12,52% | +2,02% | +7,60% |
| Tre principali | +9,58% | +5,47% | +12,20% |
| T2 | -1,69% | -1,21% | -1,07% |

Nessuna previsione diretta batte lo zero per MSE in alcuno dei tre panieri, anche a mese intero. Il MSE di T2 con Toto 2,5B migliora dello 0,10% su TR, ma peggiora dello 0,64% negli USA e dello 0,16% in EU. Vedere [confronti principali](results/predittive_base.csv) e [bande su tutti i supporti](results/bande_predittive.csv.gz).

## 4. Controlli e incertezza

- La parità dei 24 percorsi F7 e UNICA e dei 12 ripieghi è verificata. I 2.619 punteggi d'azione dei due modelli originari coincidono con gli archivi entro 1,77 × 10⁻¹⁶. Il controllo indipendente su 48 percorsi dei quattro riferimenti riscontra identità di 83.232 righe giornaliere e 25.080 eseguiti. La revisione indipendente ha anche replicato i 120 fit T2, le 870 scelte dirette sullo stato comune, le 684 coppie CAGR–MaxDD e le bande a sei mesi delle due famiglie.
- Quattro scenari per 19 metodi e tre mercati, in totale 228 percorsi. Costi base 15 pb per lato più 1 per ordine, costi alti 30 pb più 1, ritardo aggiuntivo di una seduta, stress congiunto con 10 pb ulteriori sugli stop. 116.331 eseguiti ipotetici, 0 sedute ignote, 0 fuori calendario, 224 segnalazioni di volume, 224 minimi mancanti e 46 minimi sopra l'apertura. I conteggi includono le ripetizioni fra percorsi.
- Errore massimo nella riconciliazione del NAV 5,82 × 10⁻¹¹ in valuta. Controllate 357 perturbazioni dei punteggi futuri e 24 troncamenti di input. Ricalcolate 1.749 omissioni singole. Le omissioni per famiglia comprendono anche le famiglie con una sola decisione. Il controllo dei tre mesi migliori usa il differenziale log cumulato. [Soglie T03](results/criteri.csv) e [differenze](results/confronti.csv).
- Bande simultanee al 95% con massimo degli scarti standardizzati, 12.000 repliche appaiate in blocchi circolari di 6 mesi, sensibilità 3 e 12, seme 20261212. Due famiglie separate. I 243 confronti predittivi su 51 mesi comuni danno 241 bande non degeneri, nessuna con limite inferiore positivo e cinque con limite superiore negativo. Queste ultime riguardano il MSE USA di EXAONE contro zero e media locale, e il beneficio di scelta EU rispetto al piano di EXAONE, della media e di R01 con Toto 2,5B.
- Dei 132 confronti economici su 58 mesi, 2 sono degeneri, 0 hanno limite inferiore positivo e 4 limite superiore negativo. Questi ultimi riguardano EXAONE e R01 con EXAONE nel conto EU contro F7 e UNICA. La soglia economica richiede almeno +0,50 punti di CAGR rispetto a UNICA per ciascun conto, oltre ai vincoli su F7, drawdown, stress, dal 2023, omissioni e inferenza. Il mancato superamento dello schermo non dimostra l'assenza di qualunque effetto.

## 5. Sensibilità separata alle correzioni Xetra D2

Controllo aggiunto dopo la registrazione. A punteggi congelati sono state applicate le 112 correzioni documentate del ciclo Q, 21 EU e 91 TR. Gli esiti validi TR aumentano da 51 a 53. I CAGR simulati su D2 sono i seguenti.

| Metodo | USA | EU | TR |
|---|---:|---:|---:|
| UNICA | 50,30% | 24,36% | 43,69% |
| EXAONE Finance | 66,63% | 1,20% | 6,96% |
| Toto 2,5B | 25,53% | 3,06% | 10,23% |
| Chronos-2 Synth | 24,77% | 9,98% | 15,46% |
| Toto 313M | 21,85% | 5,42% | 28,13% |
| Tre principali | 30,31% | 4,29% | 10,47% |
| T2 + Toto 2,5B | 49,56% | 24,15% | 45,43% |

Il riferimento TR cambia con la fonte. La conclusione sui tre mercati resta invariata. Questo esercizio isola l'effetto dei prezzi su esiti e conto e non ripete l'addestramento su D2. [Metriche D2](results/d2_metriche.csv.gz) e [qualità predittiva D2](results/d2_sintesi.csv).

## Limiti

Ricerca condizionata alla rosa T00 dei dieci ORIG più eventuali titolari esterni. Le 16 origini con titolare non rappresentato e le due con obiettivo non positivo restano nel conto senza sostituzione. Tre ripieghi europei da agosto a ottobre 2026. L’ultima origine senza esito è esclusa dall'accuratezza, mentre il conto arriva fino al 2 novembre. Il confronto usa prezzi storici e non certifica dividendi, cambio, negoziabilità, composizione storica o effettiva disponibilità delle revisioni. I checkpoint sono successivi a parte dello storico e resta possibile la sovrapposizione con il preaddestramento. È una valutazione retrospettiva, priva di conferma prospettica. Per Toto è stato usato Torch CPU 2.10.0, sotto la versione indicata dagli autori. Nessuna promozione V01.
