"""Portable report built only from verified tables."""
from pathlib import Path
import pandas as pd
import numpy as np
from html import escape
D=Path('et134')
def read(p):return pd.read_csv(D/p,float_precision='round_trip')
s=read('b/summary.csv')
old=read('out/summary.csv')
both=old.merge(s,on=['market','sample','model'],validate='1:1')
for col in ('months','up2','down2','t2','ndcg10'):
    np.testing.assert_allclose(both[col+'_x'],both[col+'_y'],rtol=0,atol=1e-12,equal_nan=True)
export=pd.concat([s,old.loc[~old['sample'].isin(s['sample']),s.columns]],ignore_index=True)
assert not export.duplicated(['market','sample','model']).any()
export.rename(columns=dict(market='paniere',sample='campione',model='metodo',months='mesi_T2',up2='rialzi_forti_2',down2='ribassi_forti_2',n10='mesi_NDCG10',ndcg10='NDCG_10',t2='T2')).to_csv(D/'Perseo_ET134_risultati.csv',index=False,encoding='utf-8-sig',decimal=',',sep=';',float_format='%.9f')
p=read('b/parts.csv').set_index(['market','sample'])
c=read('out/components.csv').query("model=='R' and metric=='ndcg10'").set_index(['market','bins'])
b=read('out/bands.csv').query('block==6').set_index(['market','ref'])
b2=read('b/bands.csv').query('block==6').set_index(['market','model','ref'])
v=s.set_index(['market','sample','model'])
M=['USA','EU','TR'];name=['USA','Europa','Trade Republic']
def num(y,sign=False):
    return format(y,'+.4f' if sign else '.4f').replace('.',',').replace('-','−')
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(k)+'</th>' for k in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(str(j))+'</td>' for j in row)+'</tr>' for row in rows)+'</tbody></table></div>'
from types import SimpleNamespace
def get(m,k,sample='main'):
    z=v.loc[m,sample,k].to_dict()
    for col in ('months','up2','down2','n10'):z[col]=int(z[col])
    return SimpleNamespace(**z)
def mark(z):return num(z,True)
def band(z):return '['+mark(z.lo)+' / '+mark(z.hi)+']'
out=['''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET134 e ET134B</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#142e38;font:16px/1.53 system-ui,sans-serif}main{max-width:980px;margin:auto;padding:28px 20px 60px}header{background:#12333c;color:white;padding:clamp(20px,5vw,52px);border-radius:16px}h1{font-size:clamp(29px,5.2vw,48px);line-height:1.08;letter-spacing:-.04em;margin:20px 0}header p{max-width:700px;font-size:18px}small{color:#9fe2cb;font-size:12px;letter-spacing:.1em;font-weight:700}h2{font-size:25px;line-height:1.22;margin:34px 0 10px}p{max-width:83ch}section,details{background:white;border:1px solid #d5dfdc;border-radius:12px;padding:17px;margin:12px 0}summary{cursor:pointer;font-weight:700}.scroll{overflow-x:auto}table{border-collapse:collapse;min-width:100%;font-size:14px;white-space:nowrap;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:9px 10px;border-bottom:1px solid #dde4e3}th{background:#e5efec;color:#1b534e}th:first-child,td:first-child{text-align:left;font-weight:bold}td:first-child{position:sticky;left:0;background:white}tr:last-child td{border-bottom:0}aside{background:#fbedd5;padding:16px 21px;border-left:4px solid #b77424;margin-top:16px}a{color:#18605a}svg{display:block;width:100%;height:auto}.foot{font-size:14px;color:#425962}h3{margin:5px 0}figure{margin:0}figcaption{font-size:14px;color:#45605e}strong{font-weight:720}@media print{body{background:white}main{padding:0}header{background:white;color:#142e38;padding:0}section,table,figure{break-inside:avoid}details>*{display:block}td,th{padding:5px;font-size:11px}}
</style><main><header><small>PERSEO &nbsp; / &nbsp; 18 DICEMBRE 2026 &nbsp; / &nbsp; L07</small><h1>Chi merita i primi due posti?</h1><p>ET134 prova a evitare i ribassi forti. H ne evita alcuni negli USA e in Europa, ma perde rialzi in tutti i panieri. In Trade Republic peggiora su entrambi i fronti.</p><small>ET134 E ET134B &nbsp; · &nbsp; 14 ALTRI LAYER CONGELATI</small></header>
<h2>1 &nbsp; Il risultato del test registrato</h2><p>H può cambiare soltanto l’ordine dei dieci ETF di R. I conteggi sommano le occorrenze mensili nei primi due posti, anche nei mesi senza vincitori forti. Più rialzi e meno ribassi sono preferibili.</p>''']
out.append(table(['Paniere','Mesi','Rialzi R → H','Ribassi R → H','T2 di R','T2 di H','Δ T2'],[[m,get(m,'R').months,str(get(m,'R').up2)+' → '+str(get(m,'H').up2),str(get(m,'R').down2)+' → '+str(get(m,'H').down2),num(get(m,'R').t2),num(get(m,'H').t2),mark(b.loc[m,'R'].delta)] for m in M]))
out.append('''<p><b>T2</b> misura il saldo ponderato fra rialzi e ribassi forti. Vale +1 per due rialzi, −1 per due ribassi. Il primo posto pesa il 61,3%, il secondo il 38,7%. Un esito intermedio vale zero. La soglia è a ±5 punti percentuali dalla mediana dei rendimenti validi P01 del paniere nel mese.</p>
<aside><b>H non supera i criteri.</b> La qualità dei primi dieci, misurata con NDCG@10, diminuisce in ogni paniere. Tolti i tre mesi più favorevoli, anche il vantaggio di H sul saldo dei primi due scompare ovunque.</aside>
<h2>2 &nbsp; Quanto conta l’ordine dei dieci?</h2>
<p>ORIG, la graduatoria originale, ha ottenuto il T2 medio più alto. Per capire perché, dopo ET134 abbiamo calcolato un passaggio intermedio I che applica l’ordine ORIG ai soli dieci nomi di R. Questa verifica è esplorativa.</p><section><figure>
<svg viewBox="0 0 640 265" role="img" aria-label="Vantaggio medio di ORIG su R in T2, scomposto in riordino dei dieci e accesso ai nomi esclusi" xmlns="http://www.w3.org/2000/svg"><g font-family="system-ui" font-size="15" fill="#14373c"><rect x="10" y="9" width="14" height="14" fill="#167966"/><text x="32" y="22">Ordine dei dieci</text><rect x="250" y="9" width="14" height="14" fill="#d39a43"/><text x="273" y="22">Accesso agli altri ETF</text>''')
for i,m in enumerate(M):
    y=51+i*64;t=p.loc[m,'main'];a=t.order*2575;l=t.access*2575
    out.append(f'<text x="10" y="{y+22}" font-weight="700">{m}</text><rect x="63" y="{y}" width="{a}" height="31" fill="#167966"/><rect x="{63+a}" y="{y}" width="{l}" height="31" fill="#d39a43"/><text x="{75+a+l}" y="{y+22}">{mark(t.total)}</text>')
out.append('</g></svg><figcaption>Δ T2 medio di ORIG rispetto a R. La somma dei due contributi dipende dal passaggio intermedio scelto.</figcaption></figure></section>')
out.append(table(['Paniere','Ordine I − R','Accesso ORIG − I','Totale','Fuori dai 20 ET90'],[[m,mark(t.order),mark(t.access),mark(t.total),f'{int(t.out20)} su {int(2*t.months)}'] for m in M for t in [p.loc[m,'main']]]))
out.append('''<p>In USA ed Europa pesa soprattutto il riordino. In TR, nei 28 mesi principali, 42 su 56 posizioni di testa di ORIG riguardano ETF fuori dai primi venti ET90. Le 42 occorrenze escluse contano 8 rialzi e 5 ribassi. I sostituti in I contano 14 rialzi e 16 ribassi. In questo confronto ORIG evita più ribassi di quanti rialzi sacrifichi.</p>
<aside><b>La lettura di TR cambia con la copertura.</b> Includendo altri quattro mesi con i primi due osservabili, la differenza ORIG − R scende da +0,1395 a +0,0716. Il contributo dell’accesso agli altri ETF scende da +0,1176 a +0,0283. L’esclusione di molti nomi è verificata. L’entità del suo effetto è incerta.</aside>
<h2>3 &nbsp; Le otto graduatorie</h2><p>R combina i ranghi ET90 e ORIG nei primi venti ET90. U impara a favorire i rialzi. H considera anche i ribassi. I usa ORIG nei dieci di R. VOL ordina per volatilità relativa. ET90 stima il forte rialzo. L07 è la scelta trimestrale congelata. ORIG ordina l’intero insieme idoneo.</p>''')
for m,label in zip(M,name):
    out.append(f'<section><h3>{label}</h3><p class="foot">{get(m,"R").months} mesi per T2 · {get(m,"R").n10} con rialzi per NDCG@10</p>')
    out.append(table(['Metodo','T2','Rialzi nei 2','Ribassi nei 2','NDCG@10'],[[k,num(t.t2),t.up2,t.down2,num(t.ndcg10)] for k in ['L07','ET90','VOL','ORIG','R','U','H','I'] for t in [get(m,k)]]))
    out.append('</section>')
out.append('''<p>NDCG@10 premia il posizionamento dei rialzi forti rispetto alla graduatoria ideale. La scala va da 0 a 1. I mesi senza alcun rialzo sono inclusi in T2 ed esclusi dalla NDCG. Un miglior T2 può derivare da meno perdenti anche se si intercettano meno vincitori.</p>
<h2>4 &nbsp; Che cosa spiega il vantaggio di R su L07?</h2><p>La tabella scompone il divario di NDCG@10. Per ogni mese prima si attribuisce a ogni ETF il risultato medio della sua fascia di volatilità, poi si divide ciascuna fascia in due per probabilità di estremo. Il residuo misura la differenza che resta all’interno dei gruppi.</p>''')
out.append(table(['Paniere','Fasce','Volatilità','Estremo aggiuntivo','Residuo','Δ totale'],[[m,n,mark(t.vol),mark(t.extreme),mark(t.within),mark(t.delta)] for m in M for n in (10,5) for t in [c.loc[m,n]]]))
out.append('''<p>Con dieci fasce, nei tre panieri il vantaggio residuo di R vale rispettivamente +0,0299, +0,0099 e +0,0440. Negli USA e in Europa la stima dipende da come si dividono le fasce. In TR la suddivisione usata non separa le esposizioni delle due graduatorie. Un contributo nullo per fascia non esclude differenze di volatilità dentro la stessa fascia. Il residuo non dimostra abilità direzionale.</p>''')
pairs=read('out/pairs.csv').query('scope=="top10"').set_index('market')
out.append(table(['Nei dieci di R','Coppie','Mesi con coppie','R corrette','H corrette'],[[m,int(t.pairs),int(t.supported),f'{t.R:.1%}'.replace('.',','),f'{t.H:.1%}'.replace('.',',')] for m in M for t in [pairs.loc[m]]]))
out.append('''<p class="foot">Un rialzo e un ribasso di famiglie diverse con rapporto di volatilità entro 1,05 e probabilità di estremo entro un punto percentuale. Accuratezza media dei mesi con coppie. La copertura è troppo ridotta per un verdetto sul segno.</p>
<h2>5 &nbsp; Robustezza e replica</h2><details open><summary>Confronti su T2 e bande simultanee al 95%</summary><p>12.000 ricampionamenti sincronizzati su calendario, con blocchi di sei mesi. La colonna finale omette i tre mesi più favorevoli del singolo confronto. Famiglie separate per ET134 (18 confronti) ed ET134B (84).</p>''')
out.append(table(['Paniere','Confronto','Δ T2','Banda a 6 mesi','Senza i 3 migliori'],[[m,k,mark(t.delta),band(t),mark(t.omit3)] for m in M for k,t in [('H − R',b.loc[m,'R']),('H − U',b.loc[m,'U']),('I − R',b2.loc[m,'I','R']),('ORIG − R',b2.loc[m,'ORIG','R'])]]))
out.append('''<p>Tutte le bande a tre e sei mesi includono zero. In ET134B nessuna banda tra ORIG, I e R esclude zero, nemmeno a dodici mesi. Con blocchi di dodici mesi H risulta inferiore a R e U in TR nella famiglia iniziale. Il segnale dipende dalla lunghezza del blocco.</p></details>
<details><summary>Metodo, fiducia e limiti</summary><p>174 piani mensili da gennaio 2022 a ottobre 2026. Stime per trimestre e paniere sui soli esiti già maturi. USA in USD, EU e TR in EUR. Un rappresentante P01 idoneo per famiglia. Misura principale da gennaio 2024 su date con dieci esiti osservabili in tutte le graduatorie ET133. Nessun recupero di nomi dopo la scadenza.</p>
<p>La perdita per coppie assegna più peso agli scambi che coinvolgono la testa di R. I segnali usano posizioni ET90 e ORIG, volatilità, probabilità di estremo e probabilità condizionata del segno preesistenti. La penalità sui ribassi rende utilizzabili per H alcuni mesi che non informano U. Il confronto include l’effetto di questa diversa disponibilità di esempi.</p>
<p>Due piani EU dal 2024 hanno una chiusura locale successiva alla data di conoscenza di UNICA, pur precedente all’apertura. Omettendoli nella sola misura, il vantaggio T2 di ORIG su R passa da +0,0588 a +0,0383. Cataloghi storici e rettifiche non certificati. Lo storico è già stato utilizzato. Nessuna promozione o conclusione sui rendimenti del conto.</p></details>
<details><summary>Guida al CSV</summary><p>main indica la misura principale, info i mesi con esiti informativi, dev il 2022–23, whole tutto il periodo, two i mesi con i primi due osservabili, common le date comuni ai panieri, known le date senza anomalia di disponibilità e no_up i mesi privi di rialzi. Le righe per anno usano i mesi principali. I compare soltanto nei confronti ET134B. Per two la NDCG@10 usa comunque le sole date con dieci esiti osservabili.</p></details>
<p class="foot">Perseo · Ricerca interna sulla sola graduatoria L07. Fonti di metodo S04 di Poh e altri, scheda S05 di Liu e altri e S06 di Zhang e altri. <a href="https://github.com/AM1975MA/Test/commit/702bf80cfd4a39f3d625ac6eaa6a42efe9ddba8a">ET134</a> · <a href="https://github.com/AM1975MA/Test/commit/a0a9e5f2a24a12b06a1a296749197b625826bcb8">ET134B</a></p></main></html>''')
(D/'Perseo_ET134.html').write_text(''.join(out),encoding='utf8')
print(len(export),'rows')
