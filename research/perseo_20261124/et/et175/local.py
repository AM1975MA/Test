"""ET175 · Misure locali dopo il congelamento. Medie per data prima che per paniere."""
import numpy as np,pandas as pd
from freeze import D,K,M,MODELS,rd,save,carica,actual,labels
def read(n):return rd(D/(n+'.csv'))
def realize():
    x=rd(D/'features.csv.gz');x=x[x.date>='2024-01'].copy()
    f=rd(D/'pred.csv.gz')
    h=rd('et174/forecasts.csv.gz')
    z=x.merge(f.drop(columns=['dir','f7','avail','event','known','used']),on=K,validate='1:1')
    z=z.merge(h[K+['A0','A1','A2','sign']],on=K,validate='1:1')
    z=z.merge(labels(),on=K,validate='1:1')
    assert len(z)==55088
    data=[]
    for m in M:
        d=carica(m)
        for dt,g in z[z.market==m].groupby('date'):
            t=g.copy()
            if t.complete.all():
                lab,r,s,r5,n=actual(t,d,days5=True)
            else:
                lab=-1;r=s=r5=np.nan;n=0
            t['label']=lab;t['ret']=r;t['future_speed']=s;t['ret5']=r5;t['days']=n
            data.append(t)
        del d
    z=pd.concat(data,ignore_index=True);z['observed']=z.label>=0
    z['month']=z.date.str[:7]
    assert len(z)==55088 and z.ret.notna().sum()==52270
    save(z[K+['end','label','ret','future_speed','ret5','days','valid','complete']],'outcomes.csv.gz')
    return z
def score(t):
    y=t.label.to_numpy(int)
    a=y==0;r=y==1;clear=(a|r)
    assert (y>=0).all()
    z=dict(n=len(y),n_acc=a.sum(),n_rev=r.sum(),n_clear=clear.sum(),acc=a.mean(),rev=r.mean(),
           neutral=(~clear).mean(),up=(t.ret>0).mean(),pace=t.speed.mean()*100,change=(t.future_speed-t.speed).mean()*100,
           ret=t.ret.mean(),magnitude=t.ret.abs().mean(),up5=(t.ret5.dropna()>0).mean(),n5=t.ret5.notna().sum(),
           first5=t.ret5.mean(),large=(t.ret.abs()>=.05).mean())
    for k in MODELS:
        prob=t[[k+c for c in 'aro']].to_numpy()
        z['br'+k]=np.sum((prob-np.eye(3)[y])**2,axis=1).mean()
        z['pa'+k]=prob[:,0].mean();z['pr'+k]=prob[:,1].mean()
        if clear.any():
            cond=(prob[:,0]/(prob[:,0]+prob[:,1]))
            z['bi'+k]=np.mean((cond[clear]-a[clear])**2)
            v=(cond>.5)+.5*(cond==.5)
            if a.any() and r.any():z['ba'+k]=.5*(v[a].mean()+(1-v[r]).mean())
            z['win'+k]=np.where(a[clear],v[clear],1-v[clear]).mean()
    extr=(t.up|t.dn).astype(float)
    z['relative_ext']=extr.mean()
    for k in ['A0','A1','A2']:
        z['relative_'+k]=((t[k]-extr)**2).mean()
        z['relative_up_'+k]=((t[k]*t.sign-t.up.astype(float))**2).mean()
    return z
def pairs(m,t,p):
    h=t[t.f7].set_index('ticker');f=h.loc[p.fav];b=h.loc[p.mate]
    spread=f.ret-b.ret;hit=.5+.5*np.sign(spread)
    d=dict(m=m,date=p.date,month=p.date[:7],fav=p.fav,mate=p.mate,valid=np.isfinite(spread),
           ret_f=f.ret,ret_b=b.ret,spread=spread,hit=hit,E=p.E,flag=p.S,
           old=p.H22,known=p.known,used=p.used,cal=(p.used==p.known and f.prev==p.used),
           label=f.label,ratio=f.ratio,speed=f.speed)
    for k in ('T','V','S','H22','G','E'):
        decision=p[k]
        d['hit'+k]=1-hit if decision else hit
        d['delta'+k]=-(p.w_fav-.5)*spread*.5*decision
    return d
def run():
    z=realize();P=read('plans').set_index(['m','date'])
    stats=[];rows=[];cov=[];pair=[]
    for (m,dt),t in z.groupby(['market','date']):
        q=t[t.observed];primary=q.event
        same=t.known.iloc[0]==t.used.iloc[0]==t.prev.iloc[0]
        meta=dict(m=m,date=dt,month=dt[:7])
        cov.append(dict(**meta,known=t.known.iloc[0],asof=t.used.iloc[0],prev=t.prev.iloc[0],calendar=same,
             n=len(t),features=t.avail.sum(),outcomes=t.ret.notna().sum(),sufficient=t.observed.sum(),
             eligible=t.event.sum(),observed=q.event.sum(),n_rep=(q.event&q.rep).sum(),n_f7=(q.event&q.f7).sum(),
             held_features=t[t.f7].avail.sum(),complete=t.complete.all()))
        p=P.loc[m,dt].copy();p['date']=dt
        pair.append(pairs(m,t,p))
        masks={'universe':q.avail,'main':primary,'no_rise':(q.dir>0)&(q.ratio<=1),
               'fall_rise':(q.dir<0)&(q.ratio>1),'fall_quiet':(q.dir<0)&(q.ratio<=1),
               'strong':primary&(q.ratio>=1.25),'rep':primary&q.rep,'f7':primary&q.f7,
               'positive':primary&(q.balance>0),'negative':primary&(q.balance<0),
               'material':primary&(q.ret.abs()>=.01),'sameclock':primary&same,
               'fav':primary&(q.ticker==p.fav)}
        for name,mask in masks.items():
            g=q[mask]
            if len(g):rows.append(dict(**meta,group=name,**score(g)))
    A=pd.DataFrame(rows);R=pd.DataFrame(pair);C=pd.DataFrame(cov)
    assert len(R)==102 and R.valid.sum()==100
    for (m,k),u in A.groupby(['m','group']):
        n=['n','n_acc','n_rev','n_clear','n5']
        means=u.drop(columns=n).mean(numeric_only=True).to_dict()
        stats.append(dict(m=m,group=k,months=len(u),months_bi=u.biS.notna().sum(),months_ba=u.baS.notna().sum(),
                     **u[n].sum().to_dict(),**means))
    summary=pd.DataFrame(stats)
    for name,obj in [('local',summary),('scores',A),('coverage',C),('pairs',R)]:save(obj,name+'.csv')
    print(summary.query('group in ["main","no_rise","positive","negative"]').iloc[:,0:13].round(4).to_string(index=False))
    print(summary[summary.group=='main'][['m','brN','brT','brV','brS','biT','biV','biS','baS','relative_A0','relative_A2']].round(6).to_string(index=False))
    print(R[R.valid].groupby('m')[['hit','hitT','hitV','hitS']].mean())
    print(R[R.valid & R.flag.eq(1)].groupby('m').agg(n=('hit','size'),fav_won=('hit','sum'),spread=('spread','mean')))
if __name__=='__main__':run()
