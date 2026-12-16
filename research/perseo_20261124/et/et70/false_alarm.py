"""ET72B. Conditional, post-outcome description of the already simulated subsets."""
from base70 import *
def split():
    z=get('detail').query('market=="TR" and NETTO').copy()
    a=get('accounts').query('market=="TR" and scenario=="base" and year==2022').set_index('rule')
    s=get('subsets').copy()
    choices=set(z.month)
    changed=set(z.month[z.reset==1])
    s['hit']=[len(changed-set(x.split('|'))) for x in s.choices]
    assert set(s.loc[s.selected,'choices'].item().split('|'))==set(z.month[z.FILTRO])
    rows=[]
    for n,v in s.groupby('hit'):
        r=dict(changes_avoided=n,stable_veto=int(z.avoided.sum())-n,n=len(v),share=len(v)/len(s),
               median=v.cagr.median(),p05=v.cagr.quantile(.05),p95=v.cagr.quantile(.95))
        for k in ['FILTRO','NETTO','E14']:
            r[k]=int((v.cagr>=a.loc[k,'cagr']-1e-12).sum())
        rows.append(r)
    save(rows,'conditional')
    print(pd.DataFrame(rows).to_string(index=False))
    detail=z[['month','reset','PIANO','STORIA','FILTRO','avoided','days','full_days','B75','delta_filter']].copy()
    detail['type']=np.select([~detail.avoided,detail.reset==1],['retained','correct_veto'],'false_alarm')
    led=get('monthly').query('market=="TR" and scenario=="base" and month>="2022-01"').pivot(index='month',columns='rule',values='plan')
    log=100*(led.FILTRO-led.NETTO)/a.loc['NETTO','elapsed']
    detail['log_change_pa']=detail.month.map(log)
    save(detail,'active_TR')
    rows=[]
    for x,y in [('FILTRO','NETTO'),('FUTURO','NETTO'),('FILTRO','FUTURO')]:
        diff=100*(led[x]-led[y])/a.loc[x,'elapsed']
        g=100*(np.log1p(a.loc[x,'cagr'])-np.log1p(a.loc[y,'cagr']))
        assert abs(diff.sum()-g)<1e-10
        b=z.loc[z.avoided,'month'];correct=diff.loc[list(sorted(changed))].sum()
        stable=diff.loc[sorted(set(b)-changed)].sum()
        rows.append(dict(rule=x,control=y,cagr_delta=100*(a.loc[x,'cagr']-a.loc[y,'cagr']),annual_log=g,
             veto_changed=correct,veto_stable=stable,other_plans=g-correct-stable))
    save(rows,'false_alarm')
    print(pd.DataFrame(rows).to_string(index=False))
    print(detail.round(4).to_string(index=False))
if __name__=='__main__':split()
