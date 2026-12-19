from pathlib import Path
import numpy as np,pandas as pd
D=Path('et160')
t=pd.read_csv(D/'pred.csv.gz',float_precision='round_trip')
keys=['A','F','L','5','10','15','up','down','half']
rows=[];quality=[];cover=[];comp=[]
for (m,win),b in t.groupby(['market',np.where(t.date<'2026-10','main','oct')]):
 h=b.dropna(subset=['A'])
 cover.append([m,win,len(b),len(h),b.date.nunique(),b.ticker.nunique(),h.sessions.min(),h.sessions.max(),h.vol.isna().sum()])
 if not len(h):continue
 for k in keys:
    p=h['H'+k]
    for v in ['A','F',k] if k not in ['A','F'] else ['A','F']:
        y=h[v];tp=((p>0)&(y>0)).sum();tn=((p<=0)&(y<=0)).sum()
        fp=((p>0)&(y<=0)).sum();fn=((p<=0)&(y>0)).sum()
        quality.append([m,win,k,v,len(y),tp,fp,tn,fn,.5*(tp/(tp+fn)+tn/(tn+fp)),np.sqrt(((p-y)**2).mean())])
 for date,z in b.groupby('date'):
    z=z.copy()
    z['bin']=np.ceil(10*z.vol.rank(pct=True,method='average')).fillna(0)
    valid=z.dropna(subset=['A'])
    cols=['A','F','late','time','vol']
    ref=valid.groupby('bin')[cols].mean()
    for k in keys:
        raw=z.nlargest(int(np.ceil(len(z)/10)),'H'+k)
        s=raw.dropna(subset=['A'])
        assert len(s)>0
        control=ref.loc[s.bin].mean()
        row=dict(m=m,window=win,date=date,model=k,n=len(raw),valid=len(s))
        for v in cols:row.update({v:s[v].mean(),v+'_adj':control[v],v+'_all':valid[v].mean()})
        rows.append(row)
w=pd.DataFrame(rows)
a=w.query("window=='main'")
av=a.groupby(['m','model']).mean(numeric_only=True)
av[['n','valid']]=a.groupby(['m','model'])[['n','valid']].sum()
idx=((np.random.default_rng(160).integers(33,size=(5000,11,1))+np.arange(3))%33).reshape(5000,33)
for (m,k),u in a.groupby(['m','model']):
 assert len(u)==33 and u.date.is_monotonic_increasing
 for v in ['A','F','late']:
    for ref in ['adj','all']:
        d=(u[v]-u[v+'_'+ref]).values
        primary=k=='L' and v=='late' and ref=='adj'
        q=.025/3 if primary else .025
        lo,hi=np.quantile(d[idx].mean(1),[q,1-q])
        comp.append([m,k,v,ref,primary,d.mean(),lo,hi,(d>0).sum(),np.median(d),np.delete(d,np.argmax(d)).mean(),d[:12].mean(),d[12:24].mean(),d[24:].mean()])
def save(name,x,col=None):
 if col:x=pd.DataFrame(x,columns=col.split())
 x.to_csv(D/(name+'.csv'),index=False,float_format='%.10g')
save('coverage',cover,'m window n valid months tickers minDays maxDays missingVol')
save('quality',quality,'m window model outcome n TP FP TN FN BA rmse')
save('months',w)
save('top',av.reset_index())
save('comparison',comp,'m model metric ref primary delta lo hi wins median omit_best y2024 y2025 y2026')
