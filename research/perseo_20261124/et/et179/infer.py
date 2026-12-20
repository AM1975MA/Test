"""Calcola le differenze di CAGR dai singoli percorsi e l'incertezza su mesi sincronizzati."""
from metrics import bands
from shared import *
RELS={'H21-H11':('H21','H11'),'H21-UNICA':('H21','UNICA'),'N-UNICA':('N','UNICA'),'M2-M1':('M2','M1')}
def main():
    a=read('accounts');d=read('decisions');om=read('omissions')
    p=rd('et174/plans.csv');previous=rd('et174/omissions.csv')
    chk=d.merge(p,on=['m','date'],validate='1:1')
    assert (chk.H21==chk.x22).all() and (chk.H21==chk.x21).all()
    assert len(om)==(d.H21!=d.H11).sum()+d.N.sum() and len(previous)==d.H21.sum()
    pm=join('mesi','.csv.gz');pm=pm[pm.month>='2024-01'].copy()
    assert len(pm)==34*120 and not pm.duplicated(['market','month','arm','scenario']).any()
    save(pm,'monthly.csv.gz')
    gains=[];series={};robust=[];gates=[];changes=[];details=[];yrs=[]
    for m in M:
        sub=d[d.m==m];p0=p[p.m==m].set_index('date');v=rd('et174/pairs.csv').query('m==@m').set_index('date')
        x=a[a.m==m].pivot(index='sc',columns='arm',values='cagr')
        assert len(sub)==34
        for sc,w in a[a.m==m].groupby('sc'):
            r=w.set_index('arm');b=pm[(pm.market==m)&(pm.scenario==sc)].pivot(index='month',columns='arm',values='log').sort_index()
            assert np.allclose(b.sum().loc[r.index],r.log,atol=1.e-10,rtol=0.)
            for k,t in r.iterrows():
                gains.append(dict(m=m,sc=sc,arm=k,cagr=t.cagr,dd=t.maxdd,orders=t.orders,vs_U=t.cagr-r.loc['UNICA','cagr'],
                          vs_H11=t.cagr-r.loc['H11','cagr'],vs_M1=t.cagr-r.loc['M1','cagr'],vs_F7=t.cagr-r.loc['F7','cagr'],
                          dd_delta=t.maxdd-r.loc['UNICA','maxdd'],exposure=t.exposure))
            if sc!='base':continue
            for tag,(new,old) in RELS.items():
                y=b[new]-b[old];series[m,tag]=12*y
                z=y.sort_values(ascending=False,kind='stable')
                robust.append(dict(m=m,ref=tag,delta=x.loc[sc,new]-x.loc[sc,old],
                    positive=(y>1.e-10).sum(),negative=(y< -1.e-10).sum(),best3=' '.join(z.index[:3]),
                    without3=12*z.iloc[3:].mean(),without_worst3=12*z.iloc[:-3].mean()))
                for yr,t in y.groupby(y.index.str[:4]):
                    yrs.append(dict(m=m,ref=tag,year=yr,months=len(t),relative=np.expm1(t.sum())))
        for t in om[om.m==m].itertuples():
            ref='H11' if t.arm=='H21' else 'UNICA'
            p1=p0.loc[t.date]
            details.append(dict(m=m,arm=t.arm,date=t.date,category=t.category,days=t.days,fav=p1.fav,mate=p1.mate,
                 risk1=p1.g11,risk2=p1.g21,fav_spread=v.loc[t.date,'spread'],without=t.cagr,vs_ref=t.cagr-x.loc['base',ref],
                 impact=x.loc['base',t.arm]-t.cagr))
        hs=om[(om.m==m)&(om.arm=='H21')]
        changes.append(dict(m=m,plans=len(sub),changed=len(hs),new=sub.N.sum(),removed=sub.R.sum(),common=sub.K.sum(),
            same=(sub.H11==sub.H21).sum(),changed_M=(sub.M1!=sub.M2).sum(),gain=x.loc['base','H21']-x.loc['base','H11'],
            min_without=(hs.cagr-x.loc['base','H11']).min(),max_without=(hs.cagr-x.loc['base','H11']).max()))
    G=pd.DataFrame(gains);R=pd.DataFrame(robust);B=bands(pd.DataFrame(series),'D')
    for m in M:
        w=G[(G.m==m)&(G.arm=='H21')];j=w[w.sc=='base'].iloc[0]
        u=B[(B.block==6)&(B.m==m)&(B.ref=='H21-UNICA')].iloc[0]
        change=next(t for t in changes if t['m']==m)
        rec=dict(m=m,over_H11=j.vs_H11>0,over_H11_omit=change['min_without']>1.e-10,
            base=j.vs_U>=.005,f7=j.vs_F7>=0,stress=(w[w.sc!='base'].vs_U>=0).all(),drawdown=(w.dd_delta>=-.01).all(),
            omission=(previous[previous.m==m].without_vs_u>0).all(),
            top3=R[(R.m==m)&(R.ref=='H21-UNICA')].without3.item()>0,lower=u.lo>0,no_harm=not (u.hi<0))
        gates.append(rec)
    gt=pd.DataFrame(gates);valid=gt.drop(columns=['m','lower']).all().all() and gt.lower.any()
    predictive=read('gates_prediction').passed.all()
    for name,obj in [('gains',G),('robust',R),('bands_economic',B),('annual',yrs),('changes',changes),
           ('episodes',details),('gates_economic',gt),('verdict',[dict(prediction=predictive,economy=valid,both=predictive and valid)])]:
        save(obj,name+'.csv')
    print(G.query("sc=='base'").pivot(index='arm',columns='m',values='cagr')[M].round(6))
    print(pd.DataFrame(changes).round(6).to_string(index=False))
    print(pd.DataFrame(details).round(6).to_string(index=False))
    print(gt.to_string(index=False))
if __name__=='__main__':main()
