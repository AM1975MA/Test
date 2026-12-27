from pathlib import Path
import pandas as pd,subprocess,re
B=Path('W15')
def md(s):return subprocess.check_output(['pandoc','-f','gfm','-t','html5'],input=s,text=True)
def n(x):return f'{x:,.2f}'.replace(',',' ').replace('.',',').replace('-','−')
def p(x):return n(x*100)+'%'
def diff(x):return ('+' if x>0 else '')+n(x*100)
def dt(t):return pd.Timestamp(t).strftime('%d.%m.%y')
def table(h,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in h.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
t=pd.read_csv(B/'TR_conti.csv');e=pd.read_csv(B/'TR_esclusioni.csv');a=pd.read_csv(B/'TR_singole.csv');j=pd.read_csv(B/'congiunta.csv')
names={'stress2':'+2 sedute','stress1':'+1 seduta','base':'Base','estremo':'Limite 1%','consuntivo':'Volume finale'}
html='''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · W15</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#15334a;background:#f4f6f7;font:16px/1.53 system-ui,sans-serif}main{max-width:970px;margin:auto;padding:30px 4vw 65px;background:#fff}header{font-weight:750;letter-spacing:2px;color:#087266;font-size:13px;border-bottom:2px solid #087266;padding-bottom:12px}h1{font-size:clamp(28px,4vw,43px);line-height:1.13;letter-spacing:-.03em}h2{font-size:23px;margin-top:1.7em;line-height:1.2}h3{margin:20px 0 6px}p{max-width:84ch}a{color:#056e66}select,summary{font:inherit;font-weight:650;cursor:pointer;color:#115e5b}select{border:1px solid #9bb9bb;border-radius:4px;padding:7px;background:white}summary{padding:10px 0}details{border-top:1px solid #ccd9df;margin-top:15px}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px 10px;border-bottom:1px solid #dce5e9}th{text-align:right;background:#e8eff2;color:#23455a}td:first-child,th:first-child{text-align:left}td:first-child{font-weight:600}small{color:#4b6170}section{border-bottom:1px solid #d9e3e5;padding-bottom:16px}.bar{display:grid;grid-template-columns: minmax(100px,32%) 1fr 72px;gap:8px;align-items:center;font-size:14px;margin:9px 0}.bar i{display:block;height:16px}.bar b{text-align:right;font-variant-numeric:tabular-nums}.track{background:#edf1f4}footer{margin-top:32px;color:#4b6170;font-size:13px}@media(max-width:600px){main{padding:18px 15px}p{font-size:15px}h2{font-size:21px}.bar{font-size:13px}}@media print{body,main{background:white;padding:0}table{white-space:normal;font-size:10px}tr,.bar{break-inside:avoid}select{border:0}.scroll{overflow:visible}*{print-color-adjust:exact}}
</style><main><header>PERSEO ETF　 /　 W15　　 27.12.2026</header><h1>Quanto resta senza le decisioni migliori?</h1>
<p>Su TR il vantaggio dipende in gran parte da due date del 2024. Il confronto qui sotto mantiene le altre decisioni e ricalcola l’intero conto da 10.000 € dopo ogni esclusione.</p>
<label for="sc"><b>Scenario TR　</b></label><select id="sc" onchange="document.querySelectorAll('section').forEach(x=>x.hidden=x.id!=this.value)">'''+''.join(f'<option value="{k}">{v}</option>' for k,v in names.items())+'</select>'
for sc in names:
 h=t[t.scenario==sc].set_index('modello');u=e[(e.scenario==sc)&(e.criterio=='fisso2')]
 w=j[(j.scenario==sc)&(j.n==2)].iloc[0]
 html+='<section id="'+sc+'"'+(' hidden' if sc!='stress2' else '')+'><h3>CAGR simulato su TR</h3>'
 for lab,r,col in [('Mensile',h.loc['AM000'],'#49647b'),('Con revisioni',h.loc['AR000'],'#1c5073'),('Con revisioni e liquidità',h.loc['WF_liq'],'#007669'),('Senza i due episodi',w,'#b15427')]:
  html+=f'<div class="bar"><span>{lab}</span><div class="track"><i style="width:{r.CAGR*100:.3f}%;background:{col}"></i></div><b>{p(r.CAGR)}</b></div>'
 html+='<small>Si escludono la revisione del 4 gennaio e le due sostituzioni dell’11 settembre 2024. La revisione di settembre resta attiva. Prova aggiunta dopo la prima analisi.</small>'
 html+='<h3>Esclusioni progressive</h3><p>Le date sono ordinate per effetto a +2 sedute e rimangono fisse quando cambi scenario. Il margine indica i punti di CAGR rispetto al controllo di ogni gruppo.</p>'
 for fam,lab in [('rev','Revisioni rispetto al mensile'),('politica','Sostituzioni e cassa rispetto alla fissa'),('revL','Revisioni con liquidità rispetto alla stessa gestione mensile')]:
  html+='<b>'+lab+'</b>'+table('Date escluse|CAGR|Margine|Sharpe|Sortino|Calo',[[', '.join(map(dt,r.date.split('|'))) if r.numero else 'Nessuna',p(r.CAGR),diff(r.vantaggio),n(r.Sharpe),n(r.Sortino),p(r.DD)] for r in u[u.famiglia==fam].itertuples()])
 html+='<details><summary>Contributi delle singole decisioni su TR</summary><p>Variazione del CAGR in punti quando si include la singola decisione. La colonna Shapley ripartisce le interazioni su tutte le combinazioni della famiglia. I trattini indicano attribuzioni non calcolate.</p>'
 for fam,lab in [('rev','Revisioni sulla fissa'),('revL','Revisioni con liquidità'),('sost','Alternative liquide'),('cassa','Ripieghi in cassa')]:
  rr=[];f=B/f'shap_{fam}_{sc}.csv'
  for r in a[(a.scenario==sc)&(a.famiglia==fam)].itertuples():
   sh='—'
   if f.exists():
    d=pd.read_csv(f);sh=diff(d[(d.data==r.data)&(d.col==r.col)].CAGR.iloc[0])
   rr.append([dt(r.data),diff(r.CAGR),sh,r.senza.replace('+',' / '),r.con.replace('+',' / ')])
  html+='<h3>'+lab+'</h3>'+table('Data|Effetto|Shapley|Senza|Con',rr)
 html+='</details></section>'
txt=(B/'README.md').read_text().split('## 1.')[1]
report=md('## 1.'+txt)
html+='<p><small>La selezione modifica solo il pannello superiore. La relazione seguente riporta tutti gli scenari principali.</small></p>'+report.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
html+='<details><summary>Metodo, controlli e istruzioni di replica</summary>'+md((B/'verifica.md').read_text())+'</details><footer>Perseo ETF · W15 · Ricerca storica. Nessun ordine reale. Gli esiti futuri restano incerti.</footer></main></html>'
Path('Perseo_W15.html').write_text(html)
df=pd.concat([pd.read_csv(B/(m+'_conti.csv')) for m in ['TR','USA','EU']])
df[df.modello.isin(['AM000','AR000','WF_liq','mens_liq','noS','noSub','Ridge'])].to_csv(B/'sintesi.csv',index=False)
d=pd.concat([pd.read_csv(B/(m+'_anni.csv.gz')) for m in ['TR','USA','EU']])
d[d.modello.isin(['AM000','AR000','WF_liq','mens_liq','noS','noSub','Ridge'])].to_csv(B/'anni.csv',index=False)
pd.concat([pd.read_csv(f) for f in sorted(B.glob('shap_*.csv'))]).to_csv(B/'attribuzione.csv',index=False)
