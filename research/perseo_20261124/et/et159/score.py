import pandas as pd,numpy as np
from pathlib import Path
D=Path('et159')
t=pd.read_csv(D/'pred.csv.gz',float_precision='round_trip')
rng=np.random.default_rng(159);ix=((rng.integers(33,size=(5000,11,1))+np.arange(3))%33).reshape(5000,33)
models=[k+j for k in 'RHE' for j in 'AFLGD']
rows=[];quality=[];cover=[];stats=[];comp=[];aux=[]
def ba(x,y):
 return .5*((x[y>0]>0).mean()+(x[y<=0]<=0).mean())
def save(name,l):pd.DataFrame(l).to_csv(D/(name+'.csv'),index=False,float_format='%.10g')
def err(p,y):return np.sqrt(((p-y)**2).mean())
for m,g in t.groupby('market'):
 for window,b in [('main',g[g.date<'2026-10']),('oct',g[g.date>='2026-10'])]:
    h=b.dropna(subset=['A'])
    cover.append(dict(m=m,window=window,months=b.date.nunique(),pred=len(b),tickers=b.ticker.nunique(),valid=len(h),up=(h.A>0).sum(),Fup=(h.F>0).sum(),diff=((h.A>0)!=(h.F>0)).sum(),gain5=(h.late>0).sum()))
    if h.empty:continue
    for v in 'AFLGPN':
        stats.append(dict(m=m,window=window,target=v,mean=h[v].mean(),sd=h[v].std(),corrA=h[v].corr(h.A),corrF=h[v].corr(h.F),diffA=((h[v]>0)!=(h.A>0)).mean()))
        for k in 'RHE':
            aux.append(dict(m=m,window=window,model=k+v,rmse=err(h[k+v],h[v]),mae=(h[k+v]-h[v]).abs().mean()))
    for model in ['meanA']+models:
        p=h[model];a=h.A;f=h.F
        quality.append(dict(m=m,window=window,model=model,rmseA=err(p,a),maeA=(p-a).abs().mean(),bias=(p-a).mean(),BA_A=ba(p,a),BA_F=ba(p,f),TP=((p>0)&(a>0)).sum(),FP=((p>0)&(a<=0)).sum(),TN=((p<=0)&(a<=0)).sum(),FN=((p<=0)&(a>0)).sum()))
    for date,z in b.groupby('date'):
        valid=z.dropna(subset=['A'])
        for k in ['all']+models:
            top=z if k=='all' else z.nlargest(int(np.ceil(len(z)/10)),k)
            s=top.dropna(subset=['A'])
            assert len(s)>0
            rows.append(dict(m=m,window=window,date=date,model=k,chosen=len(top),observed=len(s),A=s.A.mean(),F=s.F.mean(),late=s.late.mean(),time=s.time.mean(),Apos=(s.A>0).mean(),Fpos=(s.F>0).mean(),corrA=valid[k].corr(valid.A) if k!='all' else np.nan,corrF=valid[k].corr(valid.F) if k!='all' else np.nan))
w=pd.DataFrame(rows)
u=w.query("window=='main'")
av=u.groupby(['m','model']).agg({'chosen':'sum','observed':'sum',**{k:'mean' for k in ['A','F','late','time','Apos','Fpos','corrA','corrF']}}).reset_index()
for m,b in u.groupby('m'):
 for metric in ['A','F','late','corrA']:
    v=b.pivot(index='date',columns='model',values=metric)
    assert len(v)==33
    for k in models:
        for ref in [k[0]+'F','all','RA']:
            if k==ref or (metric=='corrA' and ref=='all'):continue
            z=(v[k]-v[ref]).values
            assert np.isfinite(z).all()
            primary=metric=='A' and k[1]=='A' and ref==k[0]+'F'
            alpha=.025/9 if primary else .025
            lo,hi=np.quantile(z[ix].mean(1),[alpha,1-alpha])
            comp.append(dict(m=m,metric=metric,model=k,ref=ref,primary=primary,delta=z.mean(),lo=lo,hi=hi,wins=(z>0).sum()))
for n,x in [('coverage',cover),('targets',stats),('errors',aux),('quality',quality),('months',w),('top',av),('comparison',comp)]:save(n,x)
