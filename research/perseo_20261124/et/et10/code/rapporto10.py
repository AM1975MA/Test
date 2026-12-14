"""Static text, live event explorer and account tables, entirely offline."""
from conti10 import *
import json
def n(x,d=2,sign=True):
    if not np.isfinite(x):return '—'
    v=100*x
    v=0 if abs(v)<.5*10**(-d) else v
    return (('+' if sign and v>0 else '')+f'{v:.{d}f}').replace('.',',').replace('-','−')
def pct(x,d=2):return n(x,d,False)+'%' if np.isfinite(x) else '—'
def table(head,body):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in body)+'</tbody></table></div>'
def df(n):return pd.read_csv(R/(n+'.csv'))
def main():
    a=df('protezione').query("scenario=='base' and market=='All' and h==5")
    b=df('casuale').query("market=='All' and match=='market' and metric=='saved5'").set_index('rule')
    p=df('copertura').query("scenario=='base' and market=='All' and label=='persistent'").set_index('rule')
    labels={'F8':'Freno ET08','R9':'Rimbalzo ET09','F9':'Freno ET09','ET10':'ET10 previsto','DecileRischio':'ET10 · rischio alto','DecileValore':'ET10 · valore alto','Valore':'Solo valore','R8':'Rimbalzo ET08','SenzaCurva':'ET10 senza curva','Persistenza':'Sola persistenza'}
    market={'TR':'Trade Republic','USA':'USA','EU':'Europa'}
    data={};rows=[]
    for rule in list(labels)[:7]:
        g=a[a.rule==rule].set_index('metric')
        u=g.loc['saved'];v=g.loc['delta'];z=p.loc[rule]
        rows.append([labels[rule],int(u.selected),str(int(z.correct))+' / '+str(int(z.cases)),n(u.per_action),n(b.loc[rule,'random_avg']) if rule in b.index else '—',pct(u.net_share,1),n(v.per_action)])
    data['comp']=table(['Regola','Scelte¹','Inversioni²','Protezione','Casuale','Quota netta','Saldo a 5'],rows)
    s=df('conti');base=s[s.scenario=='base'].set_index(['market','rule'])
    rows=[]
    for m in MARKETS:
        for r in ['UNICA','MarketOff','F8','F9','R9','ET10','DecileRischio','Valore']:
            v=base.loc[(m,r)]
            rows.append([market[m],labels.get(r,'ET07' if r=='MarketOff' else r),int(v.stops),pct(v.cagr),pct(v.mdd),pct(v.worst1),pct(v.worst5),pct(v.es5)])
    data['accounts']=table(['Paniere','Regola','Stop','CAGR','Calo max','Giorno peggiore','5 sedute','Coda 5%'],rows)
    t=df('annuali').query("scenario=='base'").pivot(index=['market','rule'],columns='year',values='ret')
    data['years']=table(['Paniere','Regola','2022','2023','2024','2025','2026¹'],[[market[m],labels.get(r,'ET07' if r=='MarketOff' else r)]+[pct(v) for v in t.loc[(m,r)]] for m in MARKETS for r in ['UNICA','MarketOff','F8','F9','R9']])
    v=df('protezione').query("market=='All' and metric=='saved' and h==5").set_index(['rule','scenario'])
    data['stress']=table(['Protezione in punti','Ordinario','Costi maggiori','Ritardo','Combinato'],[[labels[r]]+[n(v.loc[(r,sc),'per_action']) for sc in CASES] for r in ['F8','R9','F9','ET10','DecileRischio','DecileValore','Valore']])
    e=df('controfattuali')
    cols=['market','scenario','date','ticker','initial_weight','persistent','risk_E10','prior_E10','benefit_E10','cost_E10']+list(labels)+['saved'+str(h) for h in (1,5,21)]+['delta'+str(h) for h in (1,5,21)]
    data['events']=e[cols].to_json(orient='records',double_precision=10)
    data['labels']=json.dumps(labels,ensure_ascii=False)
    t=(E/'code'/'modello.html').read_text()
    for key,val in data.items():t=t.replace('@@'+key+'@@',val)
    assert '@@' not in t
    (E/'Perseo_ET10_Protezione.html').write_text(t)
if __name__=='__main__':main()
