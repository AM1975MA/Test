"""Verifica economica e criteri ET178."""
from local import *
def run():
    A=join('account');par=join('parity');om=join('omit');qc=join('riconciliazione','.csv.gz')
    pm=join('mesi','.csv.gz');pm=pm[pm.month>='2024-01'].copy()
    assert len(pm)==3*10*4*34 and not pm.duplicated(['market','arm','scenario','month']).any()
    assert len(par)==24 and len(A)==120 and len(om)==read('choices').query("arm in ('V','N','C')").n.sum()
    assert qc[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7 and qc.min_cash.min()>-1.e-7
    for k,obj in [('accounts',A),('parity',par),('control',qc),('monthly',pm)]:save(obj,k+'.csv')
    margins=[];balance=[]
    for (m,sc),g in A.groupby(['m','sc'],sort=False):
        z=g.set_index('arm');r=z.cagr
        for a,row in z.iterrows():
            margins.append(dict(m=m,sc=sc,arm=a,cagr=row.cagr,maxdd=row.maxdd,orders=row.orders,exposure=row.exposure,
                      gain=row.cagr-r.UNICA,over_f7=row.cagr-r.F7,over_J=row.cagr-r.J,over_T=row.cagr-r['T'],dd_change=row.maxdd-z.maxdd.UNICA,
                      orders_delta=row.orders-z.orders.UNICA,exp_change=row.exposure-z.exposure.UNICA))
    G=pd.DataFrame(margins);save(G,'gains.csv')
    base=G[G.sc=='base'].set_index(['m','arm'])
    om['over_U']=[t.cagr-base.loc[t.m,'UNICA'].cagr for t in om.itertuples()]
    om['impact']=[base.loc[t.m,t.arm].cagr-t.cagr for t in om.itertuples()]
    save(om,'omissions.csv')
    data={'primary':{},'diagnostic':{}};rec=[];years=[]
    for m in M:
        x=pm[pm.market.eq(m)&pm.scenario.eq('base')].pivot(index='month',columns='arm',values='log')
        for ref in ['UNICA','F7','J','T']:data['primary'][m,ref]=12*(x.V-x[ref])
        for k in POL:
            series=x[k]-x.UNICA
            if k!='V':data['diagnostic'][m,k]=12*series
            d=series.sort_values(ascending=False,kind='stable')
            g=om[om.m.eq(m)&om.arm.eq(k)]
            rec.append(dict(m=m,arm=k,positive=(series>1.e-10).sum(),negative=(series< -1.e-10).sum(),
                    without_best3=np.expm1(d.iloc[3:].mean()*12),without_worst3=np.expm1(d.iloc[:-3].mean()*12),
                    omit_n=len(g),omit_min=g.over_U.min(),omit_max=g.over_U.max(),omit_wins=(g.over_U>1.e-10).sum(),
                    best=g.loc[g.impact.idxmax(),'date'] if len(g) else '',worst=g.loc[g.impact.idxmin(),'date'] if len(g) else ''))
        nav=rd(D/f'nav_{m}.csv.gz').query("scenario=='base' & date>='2024-01-01'")
        pts=nav.pivot(index='date',columns='arm',values='nav').sort_index()
        for k,r in pts.items():
            for label,start,stop in [('2024','2024','2025'),('2025','2025','2026'),('2026','2026','2026-11'),('24m','2024','2026')]:
                i=r.loc[start:].index[0];j=r.loc[stop:].index[0]
                yrs=(pd.Timestamp(j)-pd.Timestamp(i)).days/365.2425
                years.append(dict(m=m,arm=k,part=label,start=i,end=j,ret=r[j]/r[i]-1,cagr=(r[j]/r[i])**(1/yrs)-1))
    iv,st,ys=families(data)
    for k,obj in [('intervals',iv),('stability',st),('annual_log',ys),('robust',rec),('years',years)]:save(obj,k+'.csv')
    R=pd.DataFrame(rec);act=read('activity');rows=[]
    for arm in POL:
        z=G[G.arm.eq(arm)];b=z[z.sc.eq('base')];r=R[R.arm.eq(arm)]
        u=iv[iv.family.eq('primary')&iv.block.eq(6)] if arm=='V' else iv[iv.family.eq('diagnostic')&iv.ref.eq(arm)&iv.block.eq(6)]
        tests=dict(active=(act[(act.sc=='base')&(act.arm==arm)].enabled>0).all(),base=(b.gain>=.005).all(),f7=(b.over_f7>=0).all(),
              J=(b.over_J>=0).all(),T=(b.over_T>=0).all(),stress=(z[~z.sc.eq('base')].gain>=0).all(),
              drawdown=(z.dd_change>=-.01).all(),omit=(r.omit_min>1.e-10).all() if arm in ('V','N','C') else None,
              top3=(r.without_best3>1.e-10).all(),evidence=(u[u.ref=='UNICA'].lo>0).any() if arm=='V' else (u.lo>0).any(),
              no_harm=not (u.hi<0).any())
        rows.append(dict(arm=arm,**tests,qualified=all(tests.values()) and arm=='V'))
    save(rows,'decision.csv')
    loc=read('local_bands');ld=[]
    for family,a in loc[loc.block==6].groupby('family'):
        ld.append(dict(family=family,common=a.months.min(),positive=(a.estimate>0).sum(),n=len(a),lower=(a.lo>0).sum(),
                     damage=(a.hi<0).sum(),passed=(a.estimate>0).all() and (a.lo>0).any() and not (a.hi<0).any()))
    save(ld,'local_decision.csv')
    print(G.query("arm=='V'").round(5).to_string(index=False))
    print(R.query("arm=='V'").round(5).to_string(index=False))
    print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__':run()
