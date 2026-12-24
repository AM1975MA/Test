# Il mercato a due sedute aiuta L04?

**Su Trade Republic il modello distingue meglio rialzi e ribassi dopo una settimana di partecipazione debole. Il vantaggio si perde quando lo si applica ai singoli cluster.** Manteniamo il modello diretto e la graduatoria separata. Nessuna modifica a UNICA, S, F7 o ORIG.

24 dicembre 2026 · [Piano](https://github.com/AM1975MA/Test/blob/edd2d7cc691a3236559a9a19fa251c8e8c5e5294/research/perseo_20261124/et/l04p16/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/blob/cdfbaf3149882a13f3c65c46699e2365fc2ab2b5/research/perseo_20261124/et/l04p16/locked.sha256) · Chat ETF «Ok prova» dopo L04P14. P15 riguarda i falsi allarmi. P15M studia un modello giornaliero congiunto. P16 addestra cinque modelli distinti e misura anche l'effetto sul segno dei gruppi.

## 1. Quali variabili contribuiscono?

Su 147 settimane TR con esito, l'errore di probabilità (Brier) passa da 0,24901 con la frequenza storica dei rialzi a 0,24150 con il modello completo. Un valore più basso è migliore. Il vantaggio di 0,00751 ha una banda al 99% da −0,00264 a +0,01832 con blocchi di tre mesi e da +0,00058 a +0,01531 con blocchi di sei mesi. Solo la seconda esclude zero.

| Modello TR | Brier | Accuratezza bilanciata |
|:---|---:|---:|
| Completo | 0,24150 | 60,49% |
| Senza volatilità | 0,24982 | 61,25% |
| Senza rendimenti | 0,24464 | 54,60% |
| Senza partecipazione | 0,24130 | 55,08% |
| Solo volatilità | 0,23827 | 53,25% |
| Solo rendimenti | 0,24575 | 55,41% |
| Solo partecipazione | 0,25133 | 48,12% |

**La volatilità a 20 sedute dà il maggior contributo osservato alla stima delle probabilità.** Togliendola il Brier peggiora di 0,00832. La sola volatilità, però, individua appena 32 dei 66 ribassi, contro 44 del modello completo. Tra i rendimenti il maggior costo di rimozione è a dieci sedute (+0,00103). Nessuno dei tre blocchi supera entrambi i controlli di incertezza. Le variabili sono correlate e rimuoverle misura il contributo al modello, senza dimostrare un nesso causale.

L'accuratezza bilanciata è la media delle quote di rialzi e ribassi riconosciuti. Nella replica settimanale due parità esatte del 2 agosto e del 27 dicembre 2024 erano state rappresentate in P14 come 0,4999999999999994. Con il conteggio esatto e rialzo per probabilità almeno 50%, il modello riconosce 44 rialzi su 81 e 44 ribassi su 66. Il valore storico P14 è 59,26%. Escludendo le due parità si ottiene 59,92%. Il Brier resta invariato alla precisione riportata.

## 2. Quando emerge il segnale?

La partecipazione misura la quota ponderata di ETF in rialzo nelle ultime cinque sedute. Ogni famiglia ha lo stesso peso. Il regime è osservabile alla chiusura del segnale.

| Settimane TR | N | Rialzi riconosciuti | Ribassi riconosciuti | Accuratezza bilanciata |
|:---|---:|---:|---:|---:|
| Partecipazione ≤ 50% | 53 | 26/36 | 12/17 | 71,41% |
| Partecipazione > 50% | 94 | 18/45 | 32/49 | 52,65% |
| Volatilità ≤ mediana passata | 102 | 22/53 | 39/49 | 60,55% |
| Volatilità > mediana passata | 45 | 22/28 | 5/17 | 53,99% |

**Il 71,41% va letto insieme ai conteggi.** In quelle 53 settimane il mercato sale 36 volte. Prevedere sempre un rialzo indovinerebbe 36 esiti, il modello ne indovina 38. Riconosce 12 ribassi a costo di 10 falsi allarmi. L'accuratezza bilanciata scende a 68,63% con le parità storiche e a 70,59% eliminandole. Senza i gruppi candidati scende al 55,61% su 49 settimane, negli USA è 40,75% su 58 e in EU 59,29% su 63.

Il vantaggio Brier sulla frequenza storica è +0,01653 con partecipazione debole e +0,00242 negli altri casi. La differenza a favore della prima fascia ha banda al 99% da −0,01229 a +0,04357 a tre mesi e da −0,00881 a +0,04580 a sei. In quella fascia il guadagno è negativo nel 2024 e positivo nel 2025 e nel 2026. Anche il contrasto fra i regimi di volatilità è incerto.

### Cinque modelli per giorno di previsione

| Chiusura TR | Esiti | Accuratezza bilanciata | Vantaggio Brier sulla frequenza |
|:---|---:|---:|---:|
| Lunedì | 144 | 49,59% | −0,00032 |
| Martedì | 146 | 49,35% | +0,00088 |
| Mercoledì | 143 | 49,31% | −0,00129 |
| Giovedì | 144 | 49,96% | −0,00523 |
| Venerdì | 142 | 56,45% | +0,00769 |

Il venerdì indica la chiusura che genera il segnale. La misurazione parte dall'apertura seguente. Il modello settimanale originale include anche le settimane che terminano prima del venerdì. Su 133 settimane complete il vantaggio del venerdì sugli altri quattro giorni è +0,00931, con banda a tre mesi da −0,00288 a +0,02071 e a sei da −0,00084 a +0,01929. Il differenziale è negativo negli USA e in EU. Il modello del venerdì, limitato a partecipazione debole, raggiunge 63,70% su 52 date. Questa intersezione è esplorativa.

## 3. Che cosa cambia per i cluster?

Su TR abbiamo 9.127 esiti di gruppo distribuiti su 147 settimane. Il confronto principale sostituisce la stima diretta del segno del gruppo con il mercato dinamico più la media storica relativa. La graduatoria di forza relativa resta separata.

| Previsione TR | Brier | Accuratezza bilanciata | Ribassi riconosciuti | Falsi allarmi |
|:---|---:|---:|---:|---:|
| Diretta | 0,24684 | 54,83% | 2.886 | 2.750 |
| Mercato dinamico | 0,24722 | 54,83% | 3.020 | 2.880 |
| Mercato e forza relativa dinamici | 0,24841 | 54,36% | 2.791 | 2.702 |
| Solo forza relativa dinamica | 0,25336 | 49,30% | 2.555 | 2.950 |

Rispetto al diretto, il mercato dinamico riconosce 552 ribassi nuovi e ne perde 418. Aggiunge 539 falsi allarmi e ne elimina 409. **Il saldo è di 134 ribassi riconosciuti in più e 130 falsi allarmi in più.** Il richiamo dei ribassi passa dal 69,45% al 73,14%, quello dei rialzi dal 40,21% al 36,53%. Le percentuali pesano ogni data allo stesso modo, i conteggi sono grezzi. Il vantaggio Brier è −0,00038 con banda a tre mesi da −0,00414 a +0,00332.

Aggiungere il mercato alla sola forza relativa migliora il Brier di 0,00495, senza superare il diretto. Sommare lo stesso rendimento di mercato a tutti i gruppi della settimana lascia invariati tutti i 9.127 ranghi TR. Il solo mercato assegna un'unica previsione a tutti i gruppi di quella data.

| Catalogo | Vantaggio mercato su frequenza | Vantaggio mercato dinamico su diretto nei gruppi | Panieri favorevoli nei gruppi |
|:---|---:|---:|---:|
| TR | +0,00751 | −0,000378 | 1/90 |
| USA | −0,00716 | −0,002222 | 0/90 |
| EU | −0,00145 | −0,000002 | 49/90 |

I 90 panieri di ogni area si sovrappongono. Si riponderano i gruppi per quota di componenti presenti all'ultimo rinnovo noto, con previsioni del catalogo. Non sono repliche indipendenti.

**Controllo aggiunto dopo aver visto i risultati.** Su TR con partecipazione debole, il mercato supera anche la frequenza storica calcolata solo sulle settimane dello stesso regime (+0,01650). Proprio in queste settimane, tuttavia, il Brier sui gruppi peggiora di 0,00206 rispetto al diretto. Un segnale comune può essere utile per stimare il mercato e perdere informazione sulla direzione dei singoli gruppi.

## Decisione e limiti

Nessuno dei cinque confronti principali supera tutti i criteri del piano. Conservare come ipotesi la previsione settimanale con partecipazione debole. Alla prossima verifica su date successive tenere fissa la soglia del 50%, distinguere le parità e usare anche la frequenza condizionata come controllo. Nessun aggiornamento operativo.

Lo storico EQ17 termina il 2 novembre 2026. Le 148 origini settimanali esterne per area vanno dal 5 gennaio 2024 al 30 ottobre 2026. L'ultima non ha due sedute complete. I modelli Ridge usano finestre espansive, quattro penalità, validazione interna dal 2022 e 34 rinnovi esterni mensili. Per addestramento e calibrazione gli esiti devono chiudersi prima della prima origine del mese. Rendimenti da apertura successiva alla seconda chiusura. Incertezza stimata con 10.000 ricampionamenti mensili appaiati a blocchi circolari di tre e sei mesi. Bande al 99% per i cinque confronti principali, descrittive per gli altri. I confronti precedenti del progetto restano fuori dalla correzione.

Controllati 3.876 rinnovi esterni per variante, area e indice. Una seconda implementazione ha replicato 4.300 previsioni dei modelli per giorno. Verificate 888 previsioni settimanali entro la tolleranza numerica e i 270 confronti dei panieri con P14. Audit locale sullo storico già esaminato. Nessuna validazione prospettica, revisione indipendente, simulazione di costi, ordini o CAGR.
