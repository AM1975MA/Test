from pathlib import Path
import pandas as pd,numpy as np,json
E=Path(__file__).resolve().parents[1];R=E/'results'
def tab(name):return pd.read_csv(R/(name+'.csv'),float_precision='round_trip')
def pack(d):return json.loads(d.to_json(orient='records',double_precision=9))
data={'c':pack(tab('scarti')),'year':pack(tab('annuali')),'impact':pack(tab('costi')),'ci':pack(tab('intervalli').query("block==6 and reference=='UNICA'")),'extra':pack(tab('prove_extra'))}
a=pd.read_csv(R/'serie.csv.gz',usecols=['version','market','rule','date','scenario','nav'],float_precision='round_trip')
a=a[(a.date>='2022-01-03') & a.version.eq('D2') & a.rule.isin(['UNICA','F8','Budget','ET07','F7'])]
history={}
for (m,sc,r),z in a.groupby(['market','scenario','rule']):
    n=z.nav.values
    history.setdefault(m,{}).setdefault(sc,{})[r]=np.round(n/n[0]*100,4).tolist()
    history[m]['dates']=z.date.tolist()
data['h']=history
d=tab('dettaglio_eventi').query('scenario=="base" and F8==True')
data['dec']=pack(d[['market','date','ticker','saved5','delta5','persistence']].sort_values('date'))
text=(E/'code'/'modello.html').read_text().replace('##JSON##',json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')))
# Visible tables for viewers that do not run the interactive script.
def it(x):return ('%.2f'%(100*x)).replace('.',',').replace('-','−')+'%'
def row(values):return '<tr>'+''.join('<td>'+str(s)+'</td>' for s in values)+'</tr>'
def table(cols,rows):return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in cols)+'</tr></thead><tbody>'+''.join(row(x) for x in rows)+'</tbody></table></div>'
base=tab('scarti').query("version=='D2' and scenario=='base'").set_index(['market','rule'])
markets=['USA','EU','TR']
names={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
titles={'UNICA':'UNICA','F7':'F7','ET07':'ET07','F8':'Freno ET08','Budget':'Budget'}
body=[]
default=[]
for m in markets:
    b=base.loc[m]
    z=b.cagr
    body.append(row([names[m],it(z.UNICA),it(z.ET07),it(z.F8),it(z.F8-z.UNICA)[:-1]+' pp',it(z.F8-z.ET07)[:-1]+' pp',it(z.Budget)]))
    for k in titles:
        u=b.loc[k]
        default.append([m,titles[k],it(u.cagr),it(u.mdd),it(u.worst1),it(u.es5),int(u.orders),int(u.stops)])
text=text.replace('<tbody id="intro"></tbody>','<tbody id="intro">'+''.join(body)+'</tbody>')
def fallback(k,head,lines):
    global text
    text=text.replace('<div id="'+k+'"></div>','<div id="'+k+'">'+table(head,lines)+'</div>')
fallback('table',['Conto','Regola','CAGR','Calo max','Giorno peggiore','Coda 5%','Ordini','Stop'],default)
yr=tab('annuali').query("version=='D2' and scenario=='base'").set_index(['market','rule','year'])['return']
fallback('year',['Conto','Regola','2022','2023','2024','2025','2026 parz.'],[[m,titles[r],*[it(yr.loc[m,r,i]) for i in range(2022,2027)]] for m in markets for r in ['UNICA','F8','Budget']])
fallback('events',['Data','Conto','ETF','Protezione · pp','Saldo · pp'],[[e['date'],e['market'],e['ticker'],*[it(e[k])[:-1] if e[k] is not None else 'Aperto' for k in ['saved5','delta5']]] for e in data['dec']])
fallback('limits',['Conto','Regola','Fine 2024','Fine 2025','Nov. 2026'],[[m,titles[r],*[it(s['cagr']) for s in data['impact'] if s['market']==m and s['rule']==r]] for m in markets for r in ['UNICA','F8']])
fallback('ci',['Conto','Regola','Stima · pp','Inf. · pp','Sup. · pp'],[[e['market'],titles[e['rule']],*[it(e[k])[:-1] for k in ['annual_log','lo','hi']]] for e in data['ci']])
fallback('origin',['Conto','Prezzi · pp','Costi · pp','Totale · pp'],[[m,*[it((1 if k!='fee_log' else -1)*(next(x[k] for x in data['impact'] if x['market']==m and x['rule']=='F8' and x['until']=='2026-11-02')-next(x[k] for x in data['impact'] if x['market']==m and x['rule']=='UNICA' and x['until']=='2026-11-02')))[:-1] for k in ['gross_annual_log','fee_log','net_annual_log']]] for m in markets])
(E/'Perseo_ET11_Strategia.html').write_text(text)
