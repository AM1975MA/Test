# L04P15M · Il mercato a due sedute

**Il vantaggio settimanale di TR non si estende alle previsioni giornaliere.** Nel walk forward annidato, il modello con giorno della settimana, volatilità e partecipazione perde rispetto alla frequenza storica dei rialzi su TR, USA ed EU. Nessuno dei cinque confronti primari supera il criterio fissato. Manteniamo L04, S, F7, ORIG e UNICA invariati.

24 dicembre 2026 · [Piano](https://github.com/AM1975MA/Test/blob/90027aa042faf2e3c6f9423c3f49ec122483815f/research/perseo_20261124/et/l04p15m/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/blob/e30a71e27ac0ae57e3b26292ed9753e365ce07a4/research/perseo_20261124/et/l04p15m/locked.sha256) · [Origine L04P14](https://github.com/AM1975MA/Test/blob/ec651111b82d7e6c0c39b4549e38e3f334b42ae2/research/perseo_20261124/et/l04p14/README.md)

## 1. Che cosa resta del segnale settimanale?

Il giorno è quello in cui si osserva la chiusura. Una previsione del venerdì riguarda normalmente il movimento dall’apertura del lunedì alla chiusura del martedì. Si seguono le sedute effettive di ciascun catalogo. Il salto tra il segnale e l’apertura resta escluso.

| Area | Date mature | BA | Ribassi riconosciuti | Falsi allarmi | Brier completo | Brier frequenza |
|:---|---:|---:|---:|---:|---:|---:|
| TR | 719 | 49,45% | 3 su 324 | 8 | 0,249249 | 0,248323 |
| USA | 710 | 50,00% | 0 su 304 | 0 | 0,246438 | 0,245519 |
| EU | 718 | 48,72% | 5 su 327 | 16 | 0,249118 | 0,248547 |

La BA è la media delle percentuali di rialzi e ribassi identificati. Il Brier misura l’errore quadratico delle probabilità, quindi un valore minore è migliore. **Su TR il modello chiama un ribasso solo 11 volte.** Il 54,24% di segni corretti (390 su 719) resta sotto il 54,94% che si otterrebbe indicando sempre rialzo. Anche la capacità di ordinare i giorni per probabilità di rialzo è debole, con AUC di 0,452 su TR, 0,472 negli USA e 0,478 in EU.

### Le stesse 147 date TR

| Addestramento | Variabili | BA | Brier | Ribassi riconosciuti |
|:---|:---|---:|---:|---:|
| Settimanale L04P14 originale | Rendimenti, volatilità e partecipazione | 59,26% | 0,241501 | 44 su 66 |
| Settimanale con parità esatta | Stesse variabili | 60,49% | 0,241501 | 44 su 66 |
| Giornaliero | Stesse variabili | 47,05% | 0,250668 | 1 su 66 |
| Giornaliero completo | Anche giorno della settimana | 48,77% | 0,250250 | 0 su 66 |

La differenza resta anche mantenendo le stesse date di valutazione e le stesse variabili. Cambiano la composizione del campione di apprendimento, la data mensile di rinnovo, la penalizzazione scelta e la calibrazione. Su TR la variante settimanale senza calendario sceglie la penalità 0,1 in 18 mesi su 34, quella giornaliera mai. Il modello giornaliero completo sceglie la penalità massima di 10 in **34 mesi su 34 in ogni area**. Le previsioni rimangono vicine alla media. La prova non separa il peso di ciascuno di questi meccanismi.

Il vantaggio Brier settimanale TR contro la frequenza settimanale è +0,007506. La banda al 99% va da −0,003033 a +0,018270 con blocchi di tre mesi e da +0,000634 a +0,014765 con sei. Il vantaggio contro il giornaliero a pari variabili è +0,009166 e anche qui la banda a tre mesi comprende zero. Negli USA e in EU il settimanale perde contro la frequenza di 0,007158 e 0,001453.

**Verifica numerica.** Tutte le 888 probabilità di L04P14 coincidono entro 10⁻¹². Il 2 agosto e il 27 dicembre 2024 su TR la somma cumulativa dei pesi di L04P14 produce 0,4999999999999994. Il conteggio esatto restituisce 0,50 e assegna entrambi i rialzi alla classe corretta. Con lo stesso trattamento delle parità le BA settimanali USA ed EU passano dal 46,06% e 54,07% al 46,65% e 53,17%. Brier invariato alla precisione esposta. I risultati pubblicati in L04P14 restano distinti.

## 2. Quanto aggiunge ogni variabile?

Ogni riga confronta il modello completo con una variante riaddestrata sulle stesse origini. Un valore positivo indica una riduzione dell’errore Brier grazie all’aggiunta indicata. I valori sono differenze di punteggio, senza unità monetarie.

| Aggiunta o confronto | TR | USA | EU | TR senza candidati |
|:---|---:|---:|---:|---:|
| Completo contro frequenza | −0,000927 | −0,000919 | −0,000571 | −0,001164 |
| Tre fattori oltre ai rendimenti | +0,000548 | +0,000254 | −0,000184 | −0,000048 |
| Giorno | +0,000443 | +0,000623 | −0,000282 | −0,000092 |
| Volatilità | +0,000138 | +0,000042 | +0,000067 | +0,000107 |
| Partecipazione | −0,000129 | −0,000038 | +0,000056 | −0,000041 |

**Solo la volatilità mantiene il segno positivo** nei tre cataloghi, su TR esclusi i gruppi candidati e omettendo un anno TR alla volta. Il contributo rimane piccolo e compatibile con zero. Il giorno perde il vantaggio su TR escludendo il 2025. Togliendo la partecipazione su TR si riconoscono 7 ribassi anziché 3 con gli stessi 8 falsi allarmi.

| Confronto TR | Banda 99% a 3 mesi | Banda 99% a 6 mesi |
|:---|:---|:---|
| Frequenza | −0,001968 … +0,000395 | −0,001971 … +0,000567 |
| Soli rendimenti | −0,000424 … +0,001943 | −0,000448 … +0,002244 |
| Giorno | −0,000658 … +0,001932 | −0,000651 … +0,002269 |
| Volatilità | −0,000083 … +0,000406 | −0,000084 … +0,000423 |
| Partecipazione | −0,000478 … +0,000230 | −0,000385 … +0,000118 |

Le interazioni fra i tre fattori portano il Brier TR a 0,249072. Il classificatore diretto sul segno ottiene 0,248537 e BA 50,49%, con 4 ribassi riconosciuti e 1 falso allarme. Entrambi restano dietro alla frequenza anche negli USA e in EU.

## 3. Quando cambia il risultato?

| Giorno del segnale TR | Date | Rialzi osservati | BA | Vantaggio Brier sulla frequenza |
|:---|---:|---:|---:|---:|
| Lunedì | 144 | 52,08% | 50,06% | −0,000395 |
| Martedì | 146 | 58,22% | 47,65% | −0,000859 |
| Mercoledì | 143 | 50,35% | 50,01% | +0,000205 |
| Giovedì | 144 | 59,72% | 50,86% | −0,001163 |
| Venerdì | 142 | 54,23% | 48,70% | −0,002435 |

Il venerdì il modello giornaliero TR perde più che negli altri giorni, dove lo scarto medio è −0,000556. La differenza fra venerdì e altri giorni è −0,001879. La banda al 99% include zero a tre mesi e lo esclude a sei. In tutte le aree il venerdì il modello perde contro la frequenza. Le 147 origini settimanali TR comprendono anche cinque chiusure anticipate rispetto al venerdì.

| Frequenza osservata dei rialzi | TR | USA | EU |
|:---|---:|---:|---:|
| Volatilità fino alla mediana storica | 55,31% | 54,64% | 53,38% |
| Volatilità sopra la mediana | 54,09% | 71,70% | 58,87% |
| Partecipazione a 5 sedute fino al 50% | 60,00% | 56,04% | 51,69% |
| Partecipazione a 5 sedute sopra il 50% | 51,89% | 57,89% | 56,40% |

**Partecipazione TR.** Quando al massimo metà del peso delle famiglie è in rialzo a cinque sedute, il mercato sale nelle due sedute successive 162 volte su 270. Con partecipazione maggiore sale 233 volte su 449. Il divario di +8,11 punti percentuali a favore della fascia debole è descrittivo. La banda al 99% a sei mesi va da −1,05 a +15,47 punti. USA ed EU mostrano il segno opposto. In tutte e quattro le combinazioni di volatilità e partecipazione TR il modello completo perde contro la frequenza.

**Volatilità USA.** Il divario grezzo è di +17,06 punti tra alta e bassa volatilità (76 rialzi su 106 contro 330 su 604). Le bande descrittive al 99% escludono zero, ma il modello in alta volatilità stima in media il 53,93% e perde 0,003219 di Brier rispetto alla frequenza storica. L’effetto osservato manca su TR. Le differenze di frequenza tra regimi sono analisi aggiuntive, senza correzione per la ricerca fra sottogruppi.

### Confronto sulle stesse date di L04P16

La verifica aggiuntiva riprende le [53 settimane TR a partecipazione debole di L04P16](https://github.com/AM1975MA/Test/blob/67276586a2cbc1f2e11367f55c22438c5d5426d5/research/perseo_20261124/et/l04p16/README.md). Stessi esiti e parità trattate come rialzo.

| Campione di addestramento | Rialzi riconosciuti | Ribassi riconosciuti | BA | Brier |
|:---|---:|---:|---:|---:|
| Settimanale | 26 su 36 | 12 su 17 | 71,41% | 0,226931 |
| Giornaliero, stesse variabili | 31 su 36 | 1 su 17 | 46,00% | 0,245158 |
| Giornaliero, anche calendario | 34 su 36 | 0 su 17 | 47,22% | 0,243709 |

Il modello settimanale indovina 38 esiti su 53, solo due in più del rialzo costante. Nei cinque modelli distinti di L04P16, quello del venerdì raggiunge il 56,45% di BA contro il 48,70% del modello congiunto sulle stesse 142 date. Il vantaggio del venerdì sugli altri giorni in L04P16 ha bande che comprendono zero e cambia segno negli USA e in EU. Il contrasto fra i due addestramenti è esplorativo e usa lo stesso storico.

### Robustezza e limiti

- **Date alternate.** Le due sequenze senza sovrapposizione interna producono su TR scarti di −0,001549 e −0,000303 contro la frequenza. Entrambe perdono anche in USA ed EU. Su TR il solo 2025 ha scarto positivo (+0,000169).
- **Rose storiche.** Il completo batte la frequenza in 0 su 90 rose in ciascuna area. L’aggiunta della volatilità riduce invece l’errore in 90 su 90 per area. Le rose si sovrappongono e condividono la previsione del catalogo. Si ricalcola il segno dell’indice entro l’ultima rosa disponibile a ogni data, con 718 date TR, 709 USA e 718 EU. Non sono repliche indipendenti.
- **Decisione.** Nessun filtro sul giorno o sulla partecipazione. Tenere la volatilità come variabile da verificare. Per riaprire l’ipotesi settimanale servono date nuove e confronto con la frequenza, con regola di parità esplicita e indice senza i gruppi candidati. Nessun ordine o effetto su CAGR e drawdown misurato.

## Metodo e riproducibilità

Il codice L04P15 è già assegnato alla diagnosi dei falsi allarmi. L04P15M distingue la richiesta sul mercato. La prova usa un solo modello giornaliero per area e variante, distinto dai modelli separati per giorno di L04P16. È una verifica storica sul campione EQ17 già studiato.

Un voto per data e area. Famiglie di ETF ricostruite mensilmente sulle 126 sedute precedenti con le regole L04P14. Almeno 110 osservazioni valide, 30 rendimenti recenti completi, peso uguale per famiglia e poi per componente. Per ogni ETF si calcola il logaritmo del rapporto fra chiusura t+2 e apertura t+1. Il bersaglio è la media ponderata di questi rendimenti. Si richiede almeno l’80% del peso valido. La copertura minima dei tre cataloghi sugli esiti maturi supera il 95%. Il controllo esclude i gruppi candidati dallo stesso universo e non è un indice di terzi.

Rendimenti a 1, 5, 10 e 20 sedute, cinque indicatori del giorno del segnale, deviazione standard dei rendimenti giornalieri del mercato su 20 sedute, quote di partecipazione a 5 e 20. Mediana della volatilità stimata sul solo train mensile. Parità della quota a 5 sedute nella fascia inferiore, con arrotondamento a 12 decimali per le sole fasce.

Addestramento espansivo dal 2020, previsioni interne dal 2022, 34 rinnovi esterni da gennaio 2024 a ottobre 2026. Segnali dal 2 gennaio 2024 al 30 ottobre 2026. Ultima origine valutabile il 29 ottobre, dati al 2 novembre. A ogni rinnovo entrano solo esiti chiusi prima della prima origine. Normalizzazione sul train, penalità Ridge 0,01 / 0,1 / 1 / 10 scelta sugli errori interni maturi, probabilità dai residui interni. Il classificatore diretto usa il Brier. Soglia di rialzo ≥ 0,50. Verifiche con un secondo calcolo Ridge via SVD su 43.000 probabilità e ricalcolo di 4.294 esiti dai prezzi.

Bootstrap circolare appaiato e sincronizzato su 34 mesi, 10.000 repliche per lunghezza. Bande al 99% per ciascuno dei cinque confronti primari TR, copertura familiare nominale almeno 95% per lunghezza. Nelle sole analisi secondarie si scartano le estrazioni che non contengono il sottogruppo, con conteggi nei CSV. Le prove su sottogruppi, le parità e le differenze dirette fra frequenze osservate sono diagnostiche. Le aree possono condividere esposizioni e date.

Nel pacchetto privato sono inclusi piano, codice, dati aggregati, previsioni, controlli, risultati e istruzioni di replica. I pannelli di prezzo e le rose originali restano negli archivi EQ17 e L04P10.
