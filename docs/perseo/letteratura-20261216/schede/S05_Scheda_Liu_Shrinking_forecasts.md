# S05 · Shrinking return forecasts

Li Liu, Zhiyuan Pan, Yudong Wang (2022). *The Financial Review*.

**Scheda bibliografica Perseo ETF** · 16 dicembre 2026 · Sintesi e collegamenti. Il testo integrale dell’articolo non è incluso.

- [Pubblicazione · DOI 10.1111/fire.12297](https://doi.org/10.1111/fire.12297)
- [Scheda SciSpace](https://scispace.com/papers/shrinking-return-forecasts-v326ln2k?utm_source=chatgpt&utm_medium=tool)
- [Pagina della rivista](https://onlinelibrary.wiley.com/doi/10.1111/fire.12297)

## Evidenza esaminata

Previsione dell’indice S&P 500. Gli autori avvicinano la stima di un modello a quella di riferimento, con riscontri in simulazione e sull’indice.

**Materiale consultato** · Abstract bibliografico e scheda SciSpace.

## Applicazione a Perseo

La correzione dopo la selezione di un vincitore è un adattamento. Va confrontata con zero e media storica su proposte identiche.

### Priorità 5 · Il cambio ripaga i costi?

Ridurre l’ottimismo che può nascere scegliendo la previsione più alta fra molte.

Sulla migliore proposta lorda della Ridge E01, già fissata per ciascun evento, stimare un unico fattore fra 0 e 1 minimizzando l’errore sui margini lordi delle sole proposte passate selezionate fuori campione e mature. Confrontare con la stessa stima su tutte le proposte, pesando una volta ogni data. Applicare poi il peso della gamba e sottrarre il costo incrementale preventivato.

**Misura proposta** · Misurare la riduzione del MSE del margine sulla proposta congelata rispetto alla stima grezza. Controlli con scarto lordo zero, dimezzamento fisso e media locale. Misurare il vantaggio netto della decisione contro mantenimento, anche sui rifiuti. Ricostruire poi il conto con i costi di esecuzione una sola volta.

**Criterio di arresto** · Se manca storia utilizzabile conservare il piano. Se il fattore stimato su tutti i candidati fa altrettanto bene, manca evidenza di un problema specifico di selezione. Se basta omettere una decisione per invertire il guadagno, nessuna promozione.

Le ipotesi per Perseo richiedono una verifica sui panieri USA, EU e TR. I risultati dello studio e quelli della strategia sono distinti.

[Piano di ricerca e controlli](https://github.com/AM1975MA/Test/blob/b328b0a3290981f9d26ddca37cf326b8e9c5e616/docs/perseo/letteratura-20261216/PREDIZIONE_RANKING_REGRESSIONE.md)
