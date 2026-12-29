# Perseo ETF · F10 | Partecipazione al rialzo e rientri settimanali

29 dicembre 2026 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/5fc88e3b6c338fd3be4dbe7350a144794a3e3240/research/perseo_20261124/et/f10/PIANO.md) · [Estensione F10B](https://github.com/AM1975MA/Test/blob/9fb32911b8f0c1e990b45dec25a11e1ebc0f7dfe/research/perseo_20261124/et/f10/PIANO_B.md) · [Attribuzione mensile](https://github.com/AM1975MA/Test/blob/ac12b6ea8c4ea1fbac811a1ff2164af13e0b26d6/research/perseo_20261124/et/f10/DIAGNOSI.md) · [Replica](REPLICA.md)

**Conclusione di ricerca.** Sul catalogo TR, aumentare la quota passiva quando EJ resta indietro migliora il capitale prima del 2024. La variante mensile J recupera parte del 2021. Fra gennaio 2022 e novembre 2023 guadagna però solo il 3,19% cumulato, contro il 6,44% di F09. Il rientro settimanale graduale G protegge meglio i grandi rialzi successivi, con un vantaggio fragile. Il selettore F10 principale F resta sotto J e G per crescita complessiva. Nessun candidato centra tutti i nove obiettivi sul catalogo TR. EJ rimane il riferimento, F09 il controllo diretto. Nessuna modifica operativa.

## Il periodo che il grafico completo nascondeva

Conto TR di 10.000 € avviato il 2 gennaio 2020. Ogni mese è valutato dall'apertura della prima seduta all'apertura della prima seduta successiva. Fine novembre significa quindi 1° dicembre 2023, fine 2023 la prima apertura di gennaio. I dati arrivano a ottobre 2026 incluso, con valutazione il 2 novembre. Il grafico privato `Perseo_F10_log.png` usa le aperture giornaliere su scala logaritmica, con lo stesso criterio nei due pannelli. Mantenere questa scala per i prossimi grafici di capitale.

| Conto | 2020 | 2021 | 2022 | Gen–nov 2023 | Solo dic 2023 | 1 dic 2023 | Fine 2023 |
|---|---:|---:|---:|---:|---:|---:|---:|
| I · S&P 500 tramite SXR8.DE | +5,15% | +35,51% | −11,96% | +15,67% | +3,35% | 14.509 € | 14.995 € |
| H · EJ | +9,52% | +4,96% | −6,78% | +9,55% | +44,67% | 11.739 € | 16.984 € |
| Z · F09 | +13,92% | +19,81% | −5,77% | +12,96% | +45,04% | 14.528 € | 21.072 € |
| F · F10 principale | +13,92% | +27,41% | −7,71% | +10,19% | +45,54% | 14.761 € | 21.484 € |
| J · sostegno mensile | +15,94% | +27,70% | −7,51% | +11,57% | +45,58% | 15.278 € | 22.242 € |
| G · J con rientri graduali | +15,94% | +25,08% | −10,39% | +13,48% | +45,54% | 14.746 € | 21.462 € |

**Il 2021 è l'origine del guadagno recuperato.** Quando il passivo cresce a 63 sedute e batte EJ sia a 21 sia a 63, J porta a inizio mese la quota dell'indice di F09 da zero al 50% o dal 50% al 75%, se il piano non prevede riserva. Restano valide selezione, protezioni e vincoli di esecuzione. Da maggio a dicembre 2021 tutti e otto gli interventi di J sono favorevoli nel confronto a parità di posizioni iniziali. In gennaio 2022 l'aumento della quota costa invece 2,69 punti, a luglio 2023 costa 1,97 punti. Nei primi 47 mesi aiuta 13 volte su 16, con effetto medio di +0,29 punti nei mesi modificati. Sono prove mensili isolate, non sommabili per ottenere il risultato di portafoglio.

**La pausa rimane.** Su TR al 21 aprile 2022 J vale 15.861 €. Al 1° dicembre 2023 è ancora sotto quel livello. J, G e F tornano sopra il rispettivo livello il 4 dicembre, dopo 592 giorni come Z. Per J la prima sequenza dura sette sedute. Il primo recupero seguito da almeno 21 sedute consecutive inizia per J, G, F ed EJ il 14 dicembre, dopo 602 giorni. Z ci riesce già il 4 dicembre. Nell'intero campione le sedute con massimo non recuperato da almeno 63 sedute sono 541 per J, 555 per G, 569 per F, 532 per Z e 751 per EJ.

[Anni](risultati/anni.csv) · [Mesi](risultati/mensili.csv) · [Recuperi](risultati/recuperi.csv) · [Interventi TR](risultati/attribuzione_TR.csv)

## Cinque domande in walk forward annidato

1. **Si impara prima su base settimanale?** Gli otto indicatori usano i conti interni EJ e passivo fino all'apertura della vigilia. Ogni composizione impara separatamente da almeno 26 esempi maturi, con altri cinque giorni di borsa dopo l'ultimo esito a 21 sedute. Prima previsione il 9 novembre 2020. Sulle 93 composizioni si contano 29.016 previsioni, 28.644 valutabili. Su TR la differenza di errore quadratico medio delle probabilità rispetto alla frequenza storica è +0,000444 nei primi anni e −0,008326 dal 2024. Un valore negativo indica un miglioramento.
2. **Il rimbalzo prosegue?** Si cerca un guadagno di EJ superiore al passivo sia a 5 sia a 10 sedute. Prima di dicembre 2023, dei 33 segnali TR solo 5 hanno conferma. Si perdono 25 ripartenze su 30. Dal 2024 le conferme salgono a 35 su 63. Una previsione può arrivare quando il piano è già tutto attivo. [Verifica delle stime](verifica_settimane/README.md).
3. **Conviene tornare all'attivo per gradi?** G sposta 25 punti per segnale utile sino ad azzerare la parte passiva. D rientra immediatamente, R parte da Z. Prima di dicembre 2023 G aiuta in 2 degli 11 mesi modificati rispetto a J, con effetto medio di −0,15 punti. In settembre 2024 guadagna il 16,87% contro il 9,75% ripetendo il mese senza rientro. A novembre il beneficio isolato è +0,33 punti. Escludendo settembre 2024 dai rendimenti già prodotti, il vantaggio annualizzato G meno J passa da +0,93 a −0,32 punti. Questo controllo lascia invariati i piani successivi. [Dipendenza dai mesi](risultati/dipendenza.csv).
4. **Serve penalizzare l'anticipo e il ritardo?** Il selettore mensile F valuta i rendimenti dei conti interni già maturati da almeno cinque sedute. Pesa la storia intera e quella recente, privilegiando condizioni simili. Sottrae gli scarti sfavorevoli rispetto al migliore fra H e Z e aggiunge il costo dei grandi rialzi mancati. Nei primi 13 mesi applica Z. Su 82 mesi assegna 3 volte H, 31 Z, 23 J, 25 G e mai E. La scelta senza penalità N raggiunge il 36,46% di CAGR contro il 36,17% di F e ha 225 € in più prima di dicembre 2023. V, senza i piani settimanali, chiude al 34,91%. Il vantaggio della penalità non emerge. [Scelte](risultati/selettore.csv).
5. **Si salvano i mesi eccezionali di EJ?** E aggiunge a G una previsione di rialzo di EJ di almeno il 10% a 21 sedute. Produce solo un segnale esclusivo su TR, senza effetti sul conto. E coincide con G e il selettore K senza E coincide con F. Nei 13 mesi in cui EJ guadagna almeno il 10% il rapporto tra i fattori di crescita composti di G ed EJ è 99,15%. G resta sotto EJ in 5 mesi su 13. Il rapporto non è la percentuale di segnali indovinati. D raggiunge il 100,51% ma lascia solo 13.544 € prima di dicembre 2023. [Mesi forti](risultati/mesi_forti.csv).

**F10B, estensione dopo aver visto TR.** C permette il rientro graduale solo quando EJ ha battuto l'indice anche sulle 126 sedute precedenti. T impone lo stesso controllo per il rientro immediato. C recupera circa 320 € iniziali rispetto a G, ma cattura meno dei mesi forti. Nessun ulteriore aggiustamento del filtro su questo storico.

## Il risultato complessivo e i suoi limiti

Scenario centrale c1. CAGR geometrico calcolato sui giorni effettivi. Calo massimo sulle aperture. La colonna dal 2024 misura la crescita annua del conto continuo. I riavvii con nuovo capitale sono separati nei CSV.

| TR | Capitale finale | CAGR 82 mesi | Calo massimo | CAGR dal 2024 | Fattore nei mesi forti rispetto a EJ |
|---|---:|---:|---:|---:|---:|
| I | 23.655 € | 13,43% | −30,84% | 17,45% | 17,71% |
| EJ | 68.600 € | 32,55% | −25,13% | 63,66% | 100,00% |
| F09 | 75.649 € | 34,46% | −24,12% | 57,00% | 91,34% |
| F | 82.472 € | 36,17% | −23,79% | 60,75% | 92,30% |
| J | 86.137 € | 37,04% | −23,15% | 61,25% | 92,86% |
| G | 90.218 € | 37,97% | −23,76% | 65,99% | 99,15% |
| C | 84.405 € | 36,63% | −23,70% | 60,89% | 92,93% |

| Area | CAGR F09 | CAGR F | CAGR J | CAGR G | Sottopanieri J sopra F09 fino a nov 2023 | J sopra il passivo nello stesso periodo |
|---|---:|---:|---:|---:|---:|---:|
| TR | 34,46% | 36,17% | 37,04% | 37,97% | 25/30 | 8/30 |
| USA | 44,83% | 44,02% | 42,30% | 42,72% | 17/30 | 7/30 |
| EU | 15,36% | 15,61% | 16,13% | 16,33% | 21/30 | 8/30 |

Su TR il guadagno mediano di J su Z a fine novembre è 832 € nelle metà. G batte J in zero metà su 30 a fine novembre e 7 su 30 sul CAGR completo. Il vantaggio di J rispetto a Z è compatibile con zero. Con blocchi di sei mesi gli intervalli simultanei al 95% della differenza di crescita logaritmica annua in punti sono [−2,90, +5,47] sui primi 47 mesi e [−1,83, +5,63] su 82. I 10.000 ricampionamenti usano gli stessi mesi per tutte le aree. Le prove precedenti restano fuori dalla correzione. Le metà condividono titoli, ogni area condivide il passivo e lo storico era già stato studiato.

**Esecuzione simulata.** 10.000 unità locali, quote intere, budget al 95%, cassa disponibile prima delle vendite, costo fisso unitario e stop inclusi. Imposte escluse. c1 e c2 differiscono per il ritardo di una o due sedute, assumono capienza al 10%, 15 punti base più 10 sugli stop. s1 e s2 usano 1%, 30 più 50. A due sedute il vantaggio di J su Z prima di dicembre scende a 104 €. Nello stress s2 J vale 12.470 € contro 14.495 € del passivo e il CAGR totale scende al 21,47%. Mancano conferme di disponibilità e prezzi effettivi sul broker. Non trattare le simulazioni come rendimenti attesi.

**Controlli.** 4.224 conti nuovi, 7.190.260 saldi e 4.460.334 eseguiti simulati riconciliati. Scarto assoluto massimo inferiore a 8,74 × 10⁻¹¹. Verificate le sequenze troncate a 36, 48 e 72 mesi. Il verificatore dei piani è stato allineato alla convenzione di riempimento dell'ultima apertura di sola valutazione, senza modifiche a ordini o saldi. La diagnosi separata ripete 3.501 mesi a parità di percorso precedente. Questi controlli riguardano il calcolo e la cronologia dei file disponibili. Non verificano retroattivamente l'intero universo storico del broker.

**Ripresa.** Tenere J e G distinti. Evitare di saldare J prima del 2024 a G dopo quella data. La questione aperta è riconoscere una vera ripartenza durante gli stalli senza restituire la partecipazione al mercato. Richiedere evidenza su dati nuovi e controllare il recupero a 21 sedute e la dipendenza da un singolo mese.

[TR](risultati/catalogo_TR.csv) · [USA](risultati/catalogo_USA.csv) · [EU](risultati/catalogo_EU.csv) · [Criteri](risultati/criteri.csv) · [Intervalli](risultati/bande_piano_c1.csv) · [Conti](verifica_conto/README.md) · [Estensione](verifica_conferma/README.md)
