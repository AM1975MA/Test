# E0414 e S11 sono indispensabili?

**Su TR il selettore conserva quasi lo stesso risultato anche senza entrambe.** Negli USA il vantaggio è più consistente, con un costo in termini di rischio. In Europa dipende dal periodo. W12 non dimostra una superiorità strutturale generalizzabile.

Perseo ETF · W12 · 27 dicembre 2026 · Simulazioni dal 2 gennaio 2024 all’apertura del 2 novembre 2026. Le 34 decisioni coprono gennaio 2024–ottobre 2026. Il capitale iniziale è 10.000 € per TR ed EU e 10.000 $ per USA.

## 1. Cosa succede se una strategia manca

A ogni decisione mensile ho rimosso le alternative escluse prima di scegliere la migliore fra quelle rimaste. La tabella mostra il rendimento annuo composto (CAGR) con la penalità graduale di W11.

| Alternative disponibili | TR | USA | EU |
|:--|--:|--:|--:|
| Tutte e 13 | 79,25% | 87,74% | 22,93% |
| Senza E0414 storica | 77,34% | 87,74% | 23,70% |
| Senza S11 | 79,25% | 80,67% | 20,70% |
| Senza le due storiche | 79,72% | 66,67% | 21,41% |
| Senza tutte le E0414 | 77,34% | 87,74% | 24,10% |
| **Senza tutte le E0414 e S11** | **79,72%** | **66,67%** | **21,80%** |
| Ridge 0,1 + UNICA fisso | 28,33% | 9,56% | 21,87% |

E0414 compare in quattro versioni, tre con ranking Ridge locale e una con la selezione storica. S11 compare una volta. In Europa la versione locale R10_E0414 viene scelta sette volte se si rimuovono soltanto le due storiche. Nel seguito “senza entrambe” esclude tutte e cinque le alternative.

## 2. Su TR E0013 prende il posto di E0414

La griglia completa sceglie E0414 storica 30 volte, E0013 due, S11 una e Ridge 1 + UNICA una. Senza entrambe, **E0013 storica vince 33 volte su 34**. Cambiano 31 scelte, ma il capitale finale passa solo da 52.271 a 52.655 €. Il massimo calo tra aperture scende dal 26,12% al 25,87%.

| Rendimenti cumulati, completo / senza entrambe | TR | USA | EU |
|:--|--:|--:|--:|
| Giugno 2025 – luglio 2026 | 283,62 / 286,26% | 198,41 / 149,78% | 69,61 / 61,26% |
| Altri 20 mesi | 36,26 / 36,32% | 99,69 / 70,26% | 5,82 / 8,44% |

La fase eccezionale compare in entrambi i conti. Nel precedente W11 il veto sul rischio aveva escluso contemporaneamente tutte e quattro le strategie storiche. Attribuire il divario alla sola E0414 sarebbe stato fuorviante. Le strategie storiche E0414, S11, E0013 e UNICA partono dalle stesse coppie ordinate in 43 piani TR, 34 USA e 34 EU. Pesi, protezioni e operazioni possono differire. Per esempio, E0414 e S11 coincidono per identificativi attivi e pesi in 424 sedute TR su 720.

**Controllo supplementare, deciso dopo il primo risultato.** Ho tolto anche tutte le E0013, mantenendo solo le varianti UNICA. Poi ho tolto anche UNICA storica, conservando i tre ranking Ridge locali. A ogni passaggio il selettore ha rifatto la scelta con i soli dati già disponibili.

| CAGR del selettore graduale | TR | USA | EU |
|:--|--:|--:|--:|
| Senza E0414 e S11 | 79,72% | 66,67% | 21,80% |
| Rimangono le quattro UNICA | 57,27% | 57,59% | 19,37% |
| Rimangono le tre UNICA locali | 25,37% | 9,56% | 21,87% |
| Tutte le nove varianti locali di W11 | 25,63% | 9,56% | 15,04% |

Il risultato TR dipende molto dalla disponibilità della selezione storica degli ETF e dalle regole di gestione che vi si applicano. Le differenze fra righe includono cambi di percorso, pesi e tempi di esecuzione. Non sono contributi indipendenti da sommare.

## 3. Il vantaggio cambia con l’anno e la fase

| Periodo | TR completo / senza | USA completo / senza | EU completo / senza |
|:--|--:|--:|--:|
| 2024 | 51,13 / 51,71% | 8,96 / 10,60% | 8,17 / 0,19% |
| 2025 | 59,62 / 57,62% | 194,96 / 113,07% | 14,51 / 24,02% |
| Gen–ott 2026 | 116,67 / 120,20% | 85,41 / 80,46% | 44,90 / 40,73% |
| Escluso il 2025 | 227,46 / 234,05% | 102,03 / 99,60% | 56,75 / 41,00% |

Sono rendimenti cumulati dei mesi indicati. Escludere un periodo significa togliere gli stessi rendimenti dai due conti già simulati, mantenendo le scelte originali. Nel confronto USA il 2025 spiega il **96,4% del vantaggio logaritmico complessivo** (32,52 su 33,73 punti). Fuori dai 14 mesi di W11 il vantaggio USA resta positivo, +99,69% contro +70,26%. Le due finestre si sovrappongono solo in parte.

Per evitare di definire a posteriori le fasi favorevoli ho classificato i mesi usando le 63 sedute terminate alla vigilia della prima apertura. La tabella indica il vantaggio mensile medio del conto completo in punti logaritmici e fra parentesi il numero di mesi. Un valore negativo favorisce la doppia esclusione.

| Situazione alla vigilia | TR | USA | EU |
|:--|--:|--:|--:|
| Indice in rialzo | −0,03 (28) | +0,42 (29) | +0,17 (29) |
| Indice stabile o in calo | +0,00 (6) | +4,30 (5) | −0,47 (5) |
| Almeno metà degli ETF in rialzo | +0,01 (29) | +1,07 (29) | +0,18 (27) |
| Meno della metà in rialzo | −0,20 (5) | +0,55 (5) | −0,31 (7) |

Gli indici di riferimento del progetto sono IE00B5BMR087 per TR, SPY per USA ed EXSA.DE per EU. La partecipazione usa gli strumenti con osservazioni a entrambi gli estremi. Il vantaggio USA compare anche dopo fasi deboli. Cinque mesi sono troppo pochi per concludere che le strategie funzionino bene nelle crisi. Le tre aree condividono parte delle esposizioni e delle date.

## 4. Quanto valgono le regole a parità di coppie

Tenere una regola fissa per tutti i mesi isola una domanda diversa da quella del selettore. Qui si confrontano le regole storiche sulle stesse coppie iniziali. La colonna finale riporta il numero di mesi in cui E0414 e S11 hanno rispettivamente battuto E0013.

| Area | UNICA storica | E0013 | E0414 | S11 | Mesi vinti su 34 |
|:--|--:|--:|--:|--:|--:|
| TR | 59,94% | 82,60% | 85,60% | 84,99% | 16 / 17 |
| USA | 61,60% | 77,08% | 92,43% | 103,75% | 21 / 23 |
| EU | 26,12% | 29,01% | 29,25% | 34,51% | 20 / 20 |

**Negli USA le due regole fisse battono E0013 in ciascuno dei tre periodi annuali**, anche se il vantaggio del selettore si concentra nel 2025. Le due osservazioni sono compatibili. Il selettore completo sceglie Ridge in cinque dei primi sei mesi negli USA e cambia il confronto quando si restringe la griglia. Togliendo a ciascun confronto i suoi tre mesi migliori, entrambe le regole fisse restano davanti a E0013 negli USA. Su TR entrambe passano dietro, in EU resta davanti solo S11. I controlli fissi sono diagnostici e non provano che all’inizio si sarebbe saputo quale scegliere.

## 5. Rischio, attriti e incertezza

| Misura, completo / senza entrambe | TR | USA | EU |
|:--|--:|--:|--:|
| Massima perdita base | 26,12 / 25,87% | 29,20 / 21,11% | 20,59 / 17,81% |
| CAGR con una seduta di ritardo | 56,81 / 58,81% | 85,59 / 59,03% | 19,23 / 18,65% |
| CAGR sotto stress combinato | 37,95 / 40,50% | 75,87 / 51,15% | 16,43 / 11,76% |
| Massima perdita sotto stress | 27,49 / 23,78% | 30,30 / 23,38% | 12,03 / 18,17% |
| Vantaggio base in punti di CAGR | −0,46 | +21,07 | +1,13 |
| Banda simultanea indicativa 95% | −9,21 a +8,28 | −15,79 a +57,93 | −12,99 a +15,24 |

Negli USA togliere solo S11 costa 7,06 punti di CAGR. Togliere solo E0414 non cambia alcuna scelta. Togliendole entrambe, E0414 non può più sostituire S11. Questo spiega perché gli effetti singoli non si sommano. In EU il vantaggio cambia segno fuori dalla finestra di W11. Su TR tre combinazioni di ETF e seduta per ciascuno dei due conti base superano il volume giornaliero Xetra. Mancano quotazioni sincronizzate ed eseguiti Trade Republic.

**Decisione.** Conservare Ridge 0,1 + UNICA come riferimento. Su TR la prossima domanda è quali scelte di ETF della filiera storica e quali regole di E0013 spieghino il divario, a parità di calendario e di coppie. Per confermare la superiorità servono date nuove e dati di esecuzione.

## 6. Metodo e replica

La selezione walk-forward annidata riparte dalla griglia W10 senza le 112 integrazioni Q. Per ogni mese e mercato, i 13 conti interni iniziano ad aprile 2022 e terminano alla prima apertura del mese precedente, usata solo per valorizzare. Le esclusioni precedono la classifica. Il graduale moltiplica il capitale interno per il minore tra 1 e il rapporto fra il capitale residuo dopo il massimo calo della candidata e quello di Ridge, entrambi espressi in frazioni del picco. I controlli usano il solo capitale o il veto di W10. Il conto esterno resta continuo. Le fasi non intervengono nella scelta. Le 13 strategie sono state progettate su dati già studiati. L’annidamento ripete la selezione fra quelle alternative e non può rendere inedita la ricerca che le ha prodotte.

La prova principale comprende 1.326 valutazioni interne, 1.836 selezioni e 483 conti in sette scenari. Il supplemento aggiunge 306 selezioni e 63 conti. Le scadenze dei fit Ridge distano almeno 17 sedute dall’esecuzione. Le 12 stime trimestrali S11 usano esiti maturi entro il mese precedente. Il controllo sulle date della filiera storica rileva otto disallineamenti di calendario EU dal 2020, quattro nel periodo esterno. Il filtro dei piani interessati li esclude dalle sostituzioni F7. La verifica su prefissi e la riconciliazione contabile sono descritte nel verbale.

Quote intere, riserva 5%, un’unità monetaria per ordine, 15 punti base per lato e 10 aggiuntivi sugli stop. Prezzi Xetra nominali e dividendi lordi separati su TR, prezzi rettificati in USA ed EU. Il modello dimensiona all’apertura di esecuzione, un’ipotesi favorevole. Nessuna imposta o liquidazione finale. Lo stress combinato mantiene le scelte mensili, ritarda di una seduta, usa 30 punti base per lato e 50 sugli stop e limita gli acquisti all’1% del volume mediano delle 20 sedute precedenti.

Le bande usano 10.000 ricampionamenti circolari appaiati a blocchi di sei mesi con seme 12026 e massimo scarto standardizzato sui 15 confronti. In tre casi le traiettorie coincidono. Le altre 12 bande includono zero. Si ricampionano i rendimenti delle traiettorie osservate senza ripetere la selezione. I 34 mesi includono solo cinque blocchi completi disgiunti. Lo storico era già stato esplorato. Restano aperte la disponibilità degli strumenti cessati, le abilitazioni storiche TR e la ricostruzione delle scelte originarie di ricerca.

Ripristinare W09 e W10 secondo le rispettive procedure, affiancare W11 e W12 e lanciare `bash W12/replica.sh` dalla radice. I CSV usano il punto decimale. DD è la perdita positiva in percentuale nei conti e in frazione nelle valutazioni interne. I logaritmi mensili sono naturali. Per rigenerare il rapporto HTML è necessario Pandoc. Il pacchetto privato include scelte, curve e ordini simulati. Il repository conserva codice, riepiloghi e impronte.

[Piano iniziale](https://github.com/AM1975MA/Test/blob/db4de11fe63f37843d68aae02749f5ebc2f2ccf2/research/perseo_20261124/et/w12/PIANO.md) · [Diagnosi supplementare](https://github.com/AM1975MA/Test/blob/0a43dde516bb020100114eb680faeaa53191e4de/research/perseo_20261124/et/w12/DIAGNOSI.md) · [Origine W11](https://github.com/AM1975MA/Test/blob/e022cc92b66c88a97659ba268298bd34beffbc76/research/perseo_20261124/et/w11/README.md)
