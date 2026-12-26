from pathlib import Path
import numpy as np,pandas as pd,html
B=Path('W07')
t=pd.concat([pd.read_csv(B/(p+'risultati.csv')) for p in ['','cal_']])
assert len(t)==864
def fmt(x):return f'{x:.2f}'.replace('.',',')+'%'
def row(case='csv',m='TR',k='E0414',sc='base',n=34):
 q=t.query("versione==@case and area==@m and modello==@k and scenario==@sc and mesi==@n")
 assert len(q)==1
 return q.iloc[0]
def table(head,lines):
 return '\n'.join('| '+' | '.join(v)+' |' for v in [head,['---']+['---:']*(len(head)-1)]+lines)
def result(x):return fmt(x.CAGR)+' / −'+fmt(x.DD)
titles={'csv':'Precisione CSV','piena':'Precisione piena','stabile':'Spareggio fisso','mese':'Gruppi per mese','doppio':'Spareggio e gruppi per mese'}
models=['UNICA','E0013','E0414','S11']
tab=table(['Strategia','TR','USA','EU'],[[k]+[result(row(m=m,k=k)) for m in ['TR','USA','EU']] for k in models])
sens=table(['Variante TR','34 mesi','58 mesi','82 mesi','34 mesi in stress'],[[name]+[fmt(row(c,n=n).CAGR) for n in [34,58,82]]+[fmt(row(c,sc='joint').CAGR)] for c,name in titles.items()])
cost=table(['Conto TR','CAGR','Calo massimo'],[[name,fmt(row(sc=s).CAGR),'−'+fmt(row(sc=s).DD)] for name,s in [('Base','base'),('Costi variabili doppi','cost'),('Una seduta di ritardo','lag'),('Stress congiunto','joint')]])
md=f"""# W07 · Quanto resta dei rendimenti di U109?

Perseo ETF · 26 dicembre 2026 · Simulazioni dal 2 gennaio 2020 all’apertura del 2 novembre 2026.

**La replica storica conserva i rendimenti ET190 sui tre cataloghi.** Su TR il CAGR di E0414 è 92,93% negli ultimi 34 mesi e 40,74% sugli 82 mesi. Cambiando insieme spareggio e calendario si ottengono 92,46% e 40,60%. Una seduta di ritardo incide molto di più. La ricostruzione delle decisioni resta parziale.

## 1 · Da gennaio 2024 a ottobre 2026

CAGR e massimo calo alle aperture. Ogni conto eredita capitale e posizioni dalla simulazione iniziata nel 2020 con 10.000 euro su TR ed EU e 10.000 dollari negli USA. Le regole E entrano nel 2022. Nel 2024 E0414 su TR parte da 16.052,90 € e chiude a 103.354,47 €.

{tab}

Sono stati simulati 288 conti, compresi i controlli, con 23.616 osservazioni mensili. Nel confronto con l’archivio, la ricostruzione alla precisione dei CSV rispetta la soglia di 0,01 punti su CAGR e calo in tutte le 144 misure per finestra, modello, area e scenario. Differenza massima giornaliera di patrimonio inferiore a un milionesimo nelle valute dei conti.

## 2 · Due decisioni da fissare prima delle prossime date

**Spareggio.** Sui 105 piani TR, compresi 23 aggiornamenti inframensili, gli ordini rigenerati a 14 cifre significative conservano tutte le coppie. Il 6 agosto 2024 si inverte il loro ordine. A precisione piena coincidono 95 ordinamenti e 104 coppie. Ordinando per codice a parità di peso arrotondato a 12 decimali coincidono 93 ordinamenti e 104 coppie. La composizione cambia l’11 febbraio 2025. Per USA ed EU tornano 82 coppie per area anche in ordine. Il ricalcolo troncato al 14 giugno 2024 conferma 179 piani per ciascuna delle versioni CSV e a spareggio fisso, a monte dei quali restano dati archiviati.

**Calendario.** A gennaio 2023, settembre 2024 e settembre 2025 la prima seduta della graduatoria locale precede di un giorno quella comune in TR ed EU. U87 cerca una corrispondenza esatta. Il 2 settembre 2025 TR rimangono due candidati regionali anziché 948. Collegando l’ultima graduatoria disponibile del mese cambiano tre coppie regionali TR e due EU. Solo una modifica arriva a U109, il 3 settembre 2025 su TR. Questo controllo è esplorativo e non dimostra l’uso di prezzi futuri.

{sens}

Si mantiene il conto ET190 con la stessa gestione della volatilità. I periodi di 58 e 82 mesi iniziano rispettivamente a gennaio 2022 e gennaio 2020. A parità di variante, l’effetto sulle altre aree è nullo per i quattro modelli nel periodo di 34 mesi. La versione con entrambe le modifiche resta un controllo di sensibilità. Lo scarto di −0,47 punti su TR supera la tolleranza di replica.

## 3 · Perché il rendimento può cambiare molto

{cost}

La base ET190 usa quote frazionarie, 15 punti base per lato più 1 per ordine e nessun tetto dell’1% sui volumi. Lo stress congiunto applica 30 punti base, ritardo di una seduta e 10 punti base supplementari sul prezzo degli stop. Le differenze interagiscono. Non ci sono eseguiti Trade Republic verificati.

Nei 34 mesi recenti E0414 su TR ha 23 mesi positivi. Il migliore vale +28,13% e il peggiore −20,77%. Azzerando a posteriori i tre mesi migliori e mantenendo la durata, il CAGR scende al 50,01%. È una misura di concentrazione. Da gennaio 2020 a dicembre 2023 il percorso rende il 12,56% annuo con le regole E attive solo dal 2022.

## 4 · Quanto è stata ricostruita la catena

**Punteggi e ammissioni.** Applicati 594 predittori annuali U19 alle caratteristiche archiviate e verificati 44 insiemi di addestramento e 982.032 rendimenti obiettivo. Ristimata la calibrazione contestuale. Le ultime tre formazioni TR ed EU dipendono da componenti salvate. Negli USA la ricostruzione parte dalle predizioni di base, con sei ristime contestuali annuali. Ricalcolando insieme punteggi e ammissioni, 177.120 righe candidate, 127.936 ammesse, zero differenze di rango o fra i primi dieci. Le 246 decisioni regionali U91 coincidono con i piani U75 come input. Le dichiarazioni di disponibilità e i controlli di maturazione valgono per i passaggi verificati.

**Portafoglio che alimenta U109.** Coincidono 659 movimenti TR di U90, inclusi gli stop. Il segnale di preferenza a 63 sedute coincide anche in USA ed EU per 82 mesi per area. Sui movimenti U90 il simulatore derivato da TR genera 711 ordini contro 706 negli USA e 541 contro 535 in EU. Alcuni rientri dopo uno stop dipendono dai pesi precedenti. Il primo scarto USA risale al 16 giugno 2020. La migliore diagnosi EU lascia 8 scarti su 535. In USA le differenze intermedie non cambiano le coppie finali. In EU il ramo usato da U109 parte dalle rotazioni e dagli omologhi archiviati.

**Conto e limiti.** I piani prima di F7 sono stati rigenerati. Il controllo economico conserva le quattro sostituzioni F7 sui piani originari corrispondenti, gli input di protezione e il calendario ET190. I pesi, le riserve, la gestione delle posizioni e il segnale di inversione S11 sono ricalcolati. Lo storico è già stato studiato. La prova verifica la replica, senza una nuova selezione delle strategie su dati indipendenti.

## 5 · Decisione

Conservare separatamente il percorso ET190 e il controllo Ridge 0,1 con UNICA. Nessuna modifica operativa. La priorità successiva è ricostruire gli stati e le proposte U44/U47 prima degli stop, i segnali U75 e le versioni storiche dei dati. Registrare su date nuove scelte, orario e prezzi per le quantità effettive prima di giudicare la ripetibilità.

## Riproduzione

Nel pacchetto privato, leggere W07/replica.sh e i manifesti delle fonti. Le cartelle usa, adm e scores contengono i controlli dei singoli passaggi. Risultati nelle tabelle risultati.csv e cal_risultati.csv. I file nav e ordini in formato NPZ conservano i percorsi giornalieri e le operazioni simulate. Le prove aggiuntive sul calendario hanno prefisso cal_. Le serie di prezzo e i modelli originari richiedono gli archivi privati indicati nei manifesti.
"""
(B/'README.md').write_text(md)
import re
def rich(s):return re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',html.escape(s))
content=[]
for part in md.split('\n\n'):
 if part.startswith('# '):content.append('<header>PERSEO &nbsp; / &nbsp; RICERCA ETF &nbsp; &nbsp; · &nbsp; W07</header><h1>'+rich(part[8:])+'</h1>')
 elif part.startswith('## '):content.append('<h2>'+rich(part[3:])+'</h2>')
 elif part.startswith('|'):
  content.append('<section><table>')
  for j,line in enumerate(part.splitlines()):
   if j==1:continue
   tag='th' if not j else 'td'
   content.append('<tr>'+''.join(f'<{tag}>'+rich(x.strip())+f'</{tag}>' for x in line.split('|')[1:-1])+'</tr>')
  content.append('</table></section>')
 else:content.append('<p>'+rich(part)+'</p>')
style="""*{box-sizing:border-box}body{margin:auto;padding:28px 4%;max-width:950px;color:#152e40;background:#fff;font:17px/1.53 system-ui,sans-serif}header{color:#006d65;font-size:13px;font-weight:750;letter-spacing:1px;border-top:5px solid;padding-top:20px}h1{font-size:clamp(28px,5vw,43px);line-height:1.13;margin:20px 0 8px}h1+p{font-size:14px;color:#516678}h1+p+p{border-left:4px solid #007467;background:#edf8f5;padding:16px 19px;font-size:19px}h2{font-size:23px;margin-top:35px;line-height:1.25;color:#075e61}section{overflow:auto}table{width:100%;font-size:15px;border-spacing:0;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:10px;border-bottom:1px solid #cdd9db}td{white-space:nowrap}th:first-child,td:first-child{text-align:left;font-weight:bold;white-space:normal}th{background:#183c50;color:white}tr:nth-child(even){background:#f3f7fa}tr:nth-child(4){color:#005d58;background:#e2f5ef;font-weight:bold}@media(max-width:620px){body{font-size:16px}th,td{font-size:12px;padding:7px 4px;white-space:normal;overflow-wrap:anywhere}th{overflow-wrap:anywhere}table{table-layout:fixed}h2{font-size:20px}}@media print{body{font-size:11pt}section,h2{break-inside:avoid}h2{break-after:avoid}}"""
Path('Perseo_W07.html').write_text('<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · W07</title><style>'+style+'</style><body>'+''.join(content)+'</body></html>')
