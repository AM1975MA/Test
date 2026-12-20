"""Sintesi dei rendimenti, sensibilità, episodi e criteri ET177."""
from local import *
def run():
    A=join('account');par=join('parity');om=join('omit');qc=join('riconciliazione','.csv.gz')
    pm=join('mesi','.csv.gz');pm=pm[pm.month>='2024-01'].copy()
    assert len(pm)==3*9*4*34 and not pm.duplicated(['market','arm','scenario','month']).any()
    assert len(par)==24 and len(A)==108 and len(om)==read('choices').n.sum()
    assert qc[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7 and qc.min_cash.min()>-1.e-7
    for k,obj in [('accounts',A),('parity',par),('control',qc),('monthly',pm),('prefix',join('prefix'))]:save(obj,k+'.csv')
    margins=[];balance=[]
    for (m,sc),g in A.groupby(['m','sc'],sort=False):
        z=g.set_index('arm');r=z.cagr
        for a,row in z.iterrows():
            margins.append(dict(m=m,sc=sc,arm=a,cagr=row.cagr,maxdd=row.maxdd,orders=row.orders,exposure=row.exposure,
                      gain=row.cagr-r.UNICA,over_f7=row.cagr-r.F7,over_D=row.cagr-r.D,dd_change=row.maxdd-z.maxdd.UNICA,
                      orders_delta=row.orders-z.orders.UNICA,exp_change=row.exposure-z.exposure.UNICA))
    G=pd.DataFrame(margins);save(G,'gains.csv')
    base=G[G.sc=='base'].set_index(['m','arm'])
    om['over_U']=[t.cagr-base.loc[t.m,'UNICA'].cagr for t in om.itertuples()]
    om['impact']=[base.loc[t.m,t.arm].cagr-t.cagr for t in om.itertuples()]
    save(om,'omissions.csv')
    ix=join('isolate');obs=read('labels')
    f=ix.merge(obs[obs.B==1][K+['mature','scored','y','p3','available']],on=K,validate='1:1')
    assert len(f)==98 and np.array_equal(f.mature,f.actual_renewal)
    save(f,'isolated.csv')
    paths=[];byclass=[]
    for m in M:
        sub=f[f.m==m]
        for tag,z in [('all',sub),('actual',sub[sub.mature]),('scored',sub[sub.scored]),
                   ('first',sub[sub.mature].drop_duplicates('plan'))]:
            x=z.control5>0;end=z.control_end>0;benefit=z.gain_terminal>1.e-10
            paths.append(dict(m=m,sample=tag,n=len(z),plans=z.plan.nunique(),short_positive=x.sum(),end_positive=end.sum(),
                     held=(x&end).sum(),lost=(x&~end).sum(),late=(~x&end).sum(),both_negative=(~x&~end).sum(),
                     help=benefit.sum(),harm=(z.gain_terminal< -1.e-10).sum(),
                     help_at_open=(z.gain_open>1.e-10).sum(),gain5=z.control5.mean(),gain_end=z.control_end.mean(),
                     avg_impact=z.gain_terminal.mean()))
        for n,b in [('none',[0]),('single',[1,2]),('both',[3])]:
            u=sub[sub.y.isin(b)]
            byclass.append(dict(m=m,group=n,n=len(u),positive=(u.control_end>0).sum(),help=(u.gain_terminal>1.e-10).sum(),
                       avg=u.gain_terminal.mean(),avg_prob=u.p3.mean()))
    save(paths,'recoveries.csv');save(byclass,'byclass.csv')
    data={n:{} for n in ('account','bench','relative')};rec=[];years=[];episode=[]
    for m in M:
        x=pm[pm.market.eq(m)&pm.scenario.eq('base')].pivot(index='month',columns='arm',values='log')
        for k in ('S','P','J','D','H','R'):
            series=x[k]-x.UNICA
            if k!='R':data['account'][m,k]=12*series
            d=series.sort_values(ascending=False,kind='stable')
            g=om[om.m.eq(m)&om.arm.eq(k)]
            rec.append(dict(m=m,arm=k,positive=(series>1.e-10).sum(),negative=(series< -1.e-10).sum(),
                    without_best3=np.expm1(d.iloc[3:].mean()*12),without_worst3=np.expm1(d.iloc[:-3].mean()*12),
                    omit_n=len(g),omit_min=g.over_U.min(),omit_max=g.over_U.max(),omit_wins=(g.over_U>1.e-10).sum(),
                    best=g.loc[g.impact.idxmax(),'date'] if len(g) else '',worst=g.loc[g.impact.idxmin(),'date'] if len(g) else ''))
        for k in ['B','H','D','F7']:data['bench'][m,'J-'+k]=12*(x.J-x[k])
        for k in ['UNICA','D']:data['relative'][m,'R-'+k]=12*(x.R-x[k])
        nav=rd(D/f'nav_{m}.csv.gz').query("scenario=='base' & date>='2024-01-01'")
        pts=nav.pivot(index='date',columns='arm',values='nav').sort_index()
        for k,r in pts.items():
            for label,start,stop in [('2024','2024','2025'),('2025','2025','2026'),('2026','2026','2026-11'),('24m','2024','2026')]:
                i=r.loc[start:].index[0];j=r.loc[stop:].index[0]
                yrs=(pd.Timestamp(j)-pd.Timestamp(i)).days/365.2425
                years.append(dict(m=m,arm=k,part=label,start=i,end=j,ret=r[j]/r[i]-1,cagr=(r[j]/r[i])**(1/yrs)-1))
        for t in obs[(obs.m==m)&(obs.J>0)].itertuples():
            j=om[(om.m==m)&(om.arm=='J')&(om.date==t.date)].iloc[0]
            cut=nav[(nav.arm=='J')&(nav.origin==t.date)]
            episode.append(dict(m=m,date=t.date,plan=t.plan,until=t.renew,days=len(cut),slot=t.J,ticker=t.a if t.J==1 else t.b,
                predicted=t.pred_a if t.J==1 else t.pred_b,real=t.ret_a if t.J==1 else t.ret_b,
                p=t.prob_a if t.J==1 else t.prob_b,actual=t.y,impact=j.impact,without=j.over_U))
    iv,st,ys=families(data)
    for k,obj in [('intervals',iv),('stability',st),('annual_log',ys),('robust',rec),('years',years),('focus',episode)]:save(obj,k+'.csv')
    rows=[];R=pd.DataFrame(rec);act=read('activity')
    for arm in ('S','P','J','D','H','R'):
        z=G[G.arm.eq(arm)];b=z[z.sc.eq('base')];r=R[R.arm.eq(arm)]
        u=iv[iv.family.eq('account')&iv.ref.eq(arm)&iv.block.eq(6)] if arm!='R' else iv[iv.family.eq('relative')&iv.ref.eq('R-UNICA')&iv.block.eq(6)]
        tests=dict(active=(act[(act.sc=='base')&(act.arm==arm)].enabled>0).all(),base=(b.gain>=.005).all(),f7=(b.over_f7>=0).all(),
              stress=(z[~z.sc.eq('base')].gain>=0).all(),drawdown=(z.dd_change>=-.01).all(),omit=(r.omit_min>1.e-10).all(),
              top3=(r.without_best3>1.e-10).all(),evidence=(u.lo>0).any(),no_harm=not (u.hi<0).any(),
              ahead=(b.over_D>0).all() if arm=='J' else True)
        rows.append(dict(arm=arm,**tests,qualified=all(tests.values()) and arm in ['S','P','J']))
    save(rows,'decision.csv')
    print(pd.DataFrame(paths).query("sample=='actual'")[['m','n','short_positive','end_positive','held','lost','late','both_negative','help','harm']].to_string(index=False))
    print(pd.DataFrame(byclass).groupby('group')[['n','positive','help']].sum())
    print(pd.DataFrame(episode).round(5).to_string(index=False))
if __name__=='__main__':run()
