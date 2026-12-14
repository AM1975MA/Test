"""ET23C. Tutte le coppie per data, mai considerate osservazioni indipendenti."""
from pathlib import Path
import numpy as np,pandas as pd
def read(p):return pd.read_csv(p,float_precision='round_trip')
def save(rows,f):
    pd.DataFrame(rows).to_csv('risultati/'+f,index=False,compression=dict(method='gzip',mtime=0) if f.endswith('.gz') else None)
markets=['USA','EU','TR'];key=['market','date']
p=read('dati/piani.csv.gz')
t=p[p.slot.notna()].copy()
reg=read('dati/D.csv').set_index(key)
assert t.pivot(index=key,columns='slot',values='ticker').sort_index().eq(reg[['A','B']].sort_index()).all().all()
ee=pd.concat([read('dati/esterni_'+m+'.csv.gz') for m in markets],ignore_index=True)
events=[];detail=[];summary=[];model=[];years=[];allpr=[]
for (m,date),g in t.groupby(key):
    v=g.sort_values('slot');o=v.Oct.values
    for h in ['M','21']:
        r=v['ret'+h].values;l=v['late'+h].values
        valid=np.isfinite(r).all()
        group='doppio' if min(o)==8 else 'uno' if min(o)>=5 and max(o)==8 else 'nessuno' if min(o)>=5 else 'altro'
        events.append(dict(market=m,date=date,h=h,period='2020-21' if date<'2022' else '2022-26',group=group,D=reg.loc[(m,date),'common'],oA=o[0],oB=o[1],A=v.ticker.iloc[0],B=v.ticker.iloc[1],retA=r[0],retB=r[1],ret=r.mean(),late=l.mean(),both=(r>0).all() if valid else np.nan,neither=(r<=0).all() if valid else np.nan,zone8=(v.zone==8).sum()))
ev=pd.DataFrame(events);save(ev,'C_piani.csv')
for (m,h,period),b in ev.groupby(['market','h','period']):
    for group,g in list(b.groupby('group'))+[('altre_negative',b[b.group.isin(['uno','nessuno'])]),('totale',b)]:
        a=g.dropna(subset=['ret']);summary.append(dict(market=m,h=h,period=period,group=group,total=len(g),n=len(a),win=(a.ret>0).sum(),up=(a.ret>0).mean(),both=a.both.astype(int).sum(),neither=a.neither.astype(int).sum(),ret=a.ret.mean(),median=a.ret.median(),worst=a.ret.min(),late=a.late.count(),late_win=(a.late>0).sum()))
save(summary,'C_gruppi.csv')
double=set(ev[ev.group=='doppio'].set_index(key).index)
def pool(ar):
    ar=np.sort(ar);n=len(ar)
    # Conta le somme strettamente positive tra coppie non ordinate senza diagonale.
    stop=np.maximum(np.arange(n)+1,np.searchsorted(ar,-ar,side='right'))
    return (n*(n-1)//2,int((n-stop).sum()),ar.sum()*(n-1)/2)
for src,z in [('altri',p[p.slot.isna()&(p.date>='2022')]),('esterni',ee)]:
    for (m,date),g in z[z.Oct>=5].groupby(key):
        for h in ['M','21']:
            r='ret'+h
            f=g.dropna(subset=[r]);a=f.loc[f.Oct==8,r].values
            n,w,total=pool(f[r].values);n8,w8,t8=pool(a)
            if not n8 or n==n8:continue
            detail.append(dict(market=m,date=date,sample=src,h=h,observed=(m,date) in double,n8=n8,others=n-n8,up=w8/n8,control=(w-w8)/(n-n8),delta=w8/n8-(w-w8)/(n-n8),spread=t8/n8-(total-t8)/(n-n8)))
d=pd.DataFrame(detail);save(d,'C_date.csv')
tab=[]
for (m,src,h),g in d.groupby(['market','sample','h']):
    for s,j in [('tutte',g),('doppio_effettivo',g[g.observed])]:
        tab.append(dict(market=m,sample=src,h=h,scope=s,dates=len(j),**j[['up','control','delta','spread']].mean().to_dict()))
save(tab,'C_esterni.csv')
for h in ['M','21']:
    a=read('risultati/previsioni.csv.gz');a=a[a.h==h].copy().reset_index(drop=True)
    y=a.up.to_numpy();base=a.Q.to_numpy();o=a.Oct.to_numpy()
    a['year']=a.date.str[:4]
    groups={'tutti':np.ones_like(o),'negativi':np.where(o>=5,5,0),'separati':np.where(o==8,8,np.where(o>=5,5,0)),'otto_gruppi':o,'solo8':np.where(o==8,8,0)}
    for label,groups_ in groups.items():
        new=base.copy()
        for cut in a.cut.unique():
            for gr in np.unique(groups_):
                if gr==0:continue
                train=np.isfinite(y)&(a.end<cut).to_numpy()&(groups_==gr);test=(a.cut==cut).to_numpy()&(groups_==gr)
                new[test]=np.clip(base[test]+(y[train]-base[train]).sum()/(train.sum()+20),.01,.99)
        a[label]=new
    np.testing.assert_allclose(a.solo8,a.proba,atol=2.e-15,rtol=0.)
    allpr.append(a)
    for m,b in a[a.up.notna()].groupby('market'):
        for label,ref in [(name,'Q') for name in groups]+[('separati','negativi'),('negativi','tutti')]:
            z=b.assign(gain=(b[ref]-b.up)**2-(b[label]-b.up)**2)
            v=z.groupby('date').gain.mean()
            model.append(dict(market=m,h=h,model=label,ref=ref,n=len(z),dates=len(v),gain=v.mean(),no_best=v.drop(v.idxmax()).mean(),wins=(v>0).sum(),losses=(v<0).sum(),base_correct=((z[ref]>.5)==z.up).sum(),right=((z[label]>.5)==z.up).sum(),changes=((z[label]>.5)!=(z[ref]>.5)).sum()))
            for yr,s in z.groupby('year'):
                years.append(dict(market=m,h=h,model=label,ref=ref,year=yr,gain=s.groupby('date').gain.mean().mean(),n=len(s)))
save(model,'C_modelli.csv');save(years,'C_anni.csv');save(pd.concat(allpr),'C_previsioni.csv.gz')
print(pd.DataFrame(summary).query("period=='2022-26' and group in ['doppio','altre_negative','totale'] and h=='M'").round(4).to_string(index=False))
print(ev.query('group=="doppio" and h=="M"').round(4).to_string(index=False))
print(pd.DataFrame(tab).query('scope=="tutte"').round(4).to_string(index=False))
print(pd.DataFrame(model).query("model in ['negativi','solo8'] and ref=='Q' or ref=='negativi'").round(5).to_string(index=False))
