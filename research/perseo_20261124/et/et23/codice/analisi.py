"""ET23. Replica da dati derivati, senza prezzi originali."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd
from pathlib import Path
out=Path('risultati');out.mkdir(exist_ok=True)
def save(x,name):
    if not isinstance(x,pd.DataFrame):x=pd.DataFrame(x)
    x.to_csv(out/name,index=False,compression=dict(method='gzip',mtime=0) if name.endswith('.gz') else None)
def read(s):return pd.read_csv('dati/'+s,float_precision='round_trip')
M=['USA','EU','TR'];H=['5','10','21','M'];k=['market','date']
p=read('piani.csv.gz');e=pd.concat([read('esterni_'+m+'.csv.gz') for m in M],ignore_index=True)
assert len(p.groupby(k))==246 and p.slot.notna().sum()==492
assert not e.duplicated(k+['line']).any()
p['sample']=np.where(p.slot.notna(),'titolari','altri');e['sample']='esterni'
x=pd.concat([p,e],ignore_index=True)
x['year']=x.date.str[:4]
pairs=p[p.slot.notna()&(p.date>='2022')].copy()
assert (pairs.groupby(k).size()==2).all() and len(pairs)==348
def stats(v):
    a=v.dropna()
    return dict(n=len(a),win=(a>0).sum(),up=(a>0).mean(),ret=a.mean(),median=a.median(),p10=a.quantile(.1),worst=a.min(),loss5=(a<=-.05).mean())
count=[];years=[];dyn=[];memory=[];dates=[];sens=[]
for (m,src),g in x.groupby(['market','sample']):
    z=g[g.year>='2022']
    for h in H:
        r='ret'+h
        for period,d in [('2020-21',g[g.year<'2022']),('2022-26',z)]:
            if d.empty:continue
            for key,sub in [('tutti',d),('5-7',d[d.Oct.between(5,7)])]+[(str(a),b) for a,b in d.groupby('Oct')]:
                count.append(dict(market=m,sample=src,h=h,period=period,oct=key,rows=len(sub),dates=sub[sub[r].notna()].date.nunique(),**stats(sub[r])))
        f=z[z.Oct==8]
        for yr,b in f.groupby('year'):
            years.append(dict(market=m,sample=src,h=h,year=yr,dates=b[b[r].notna()].date.nunique(),**stats(b[r])))
        for key,b in [('O8',f),('neutra',f[f.zone==8]),('debole',f[f.zone==0]),('nuovo',f[f.prev.between(1,7)]),('persistente',f[f.prev==8]),('da7',f[f.prev==7]),('da5',f[f.prev==5]),('da6',f[f.prev==6]),('prezzi_nuovi',f[f.net>0]),('sola_memoria_o_freno',f[f.net<=0]),('inizio',f[f.year<='2023']),('fine',f[f.year>='2024'])]:
            dyn.append(dict(market=m,sample=src,h=h,kind=key,dates=b[b[r].notna()].date.nunique(),**stats(b[r])))
        if h in ['21','M']:
            for key,b,col in [('ritardo',f,'late'+h)]+([('completa',f[f['valid'+h].eq(True)],r)] if src!='esterni' else []):
                dyn.append(dict(market=m,sample=src,h=h,kind=key,dates=b[b[col].notna()].date.nunique(),**stats(b[col])))
            u=f.dropna(subset=[r]).groupby('date')[r].agg(['size','sum','mean',lambda a:(a>0).mean()])
            if len(u)>1:
                u.columns=['n','tot','ret','up'];d=u.drop(u.ret.idxmax())
                sens.append(dict(market=m,sample=src,h=h,dates=len(u),monthly_up=u.up.mean(),monthly_ret=u.ret.mean(),best=u.ret.idxmax(),without_best_ret=d.ret.mean(),without_best_up=d.up.mean(),worst=u.ret.idxmin(),best_ret=u.ret.max(),worst_ret=u.ret.min()))
    for o,t in z[z.Oct>=5].groupby('Oct'):
        b=t.dropna(subset=['real5','flat5','ret5'])
        memory.append(dict(market=m,sample=src,oct=o,n=len(b),real=(b.real5>0).mean(),flat=(b.flat5>0).mean(),only_real=((b.real5>0)&(b.flat5<=0)).mean(),only_flat=((b.real5<=0)&(b.flat5>0)).mean(),up=(b.ret5>0).mean(),net=(t.net.dropna()>0).mean()))
for name,rows in [('ottanti',count),('anni',years),('dinamica',dyn),('memoria',memory),('concentrazione',sens)]:save(rows,name+'.csv')
# Differenze nella stessa data. Il vicino viene deciso prima di scartare gli esiti mancanti.
def matches(g):
    g=g[g.Oct>=5]
    a=g[g.Oct==8];b=g[g.Oct!=8]
    if not len(a) or not len(b):return []
    w=np.column_stack([g.V,np.log(g.sigma)])
    w=w/np.maximum(np.std(w,axis=0),1e-10)
    d=((w[g.Oct==8,None,:]-w[g.Oct!=8][None,:,:])**2).sum(axis=2)
    return list(zip(a.index,b.index[d.argmin(axis=1)],np.sqrt(d.min(axis=1))))
nns=[]
for (m,date),g in e.groupby(k):
    for i,j,dist in matches(g):nns.append([m,date,i,j,dist])
nn=pd.DataFrame(nns,columns=['market','date','i','j','dist'])
save(nn,'vicini.csv.gz')
def aggregate(a,b,paired=False):
    if paired:
        use=a.notna().values&b.notna().values
        a=a.iloc[use];b=b.iloc[use]
    else:a=a.dropna();b=b.dropna()
    if not len(a) or not len(b):return None
    return dict(n=len(a),nc=len(b),up=(a>0).mean(),upc=(b>0).mean(),ret=a.mean(),retc=b.mean(),delta=(a>0).mean()-(b>0).mean(),spread=a.mean()-b.mean(),loss5=(a<=-.05).mean()-(b<=-.05).mean())
def push(src,m,date,key,h,a,b,paired=False):
    val=aggregate(a,b,paired)
    if val:dates.append(dict(sample=src,market=m,date=date,kind=key,h=h,**val))
for (m,date),g in e.groupby(k):
    n=nn[(nn.market==m)&(nn.date==date)]
    o=g.Oct
    a=g[o==8];b=g[o.between(5,7)]
    if not len(a) or not len(b):continue
    for h in H:
        r='ret'+h
        push('esterni',m,date,'base',h,a[r],b[r])
        push('esterni',m,date,'vicino',h,e.loc[n.i,r],e.loc[n.j,r],True)
        for t in (5,6,7):push('esterni',m,date,str(t),h,a[r],b.loc[b.Oct==t,r])
        for key,sel in [('nuovo',a.prev.between(1,7)),('persistente',a.prev==8),('da7',a.prev==7),('da5',a.prev==5),('da6',a.prev==6),('prezzi_nuovi',a.net>0),('sola_memoria_o_freno',a.net<=0)]:
            push('esterni',m,date,key,h,a.loc[sel,r],b[r])
        push('esterni',m,date,'neutra',h,a.loc[a.zone==8,r],b.loc[b.zone.between(5,7),r])
        if h in ['M','21']:push('esterni',m,date,'ritardo',h,a['late'+h],b['late'+h])
for (m,date),g in p[p.date>='2022'].groupby(k):
    a=g[g.slot.notna()];b=g[g.slot.isna()];u=a[a.Oct==8]
    for h in H:
        r='ret'+h
        push('titolari',m,date,'compagno',h,u[r],a.loc[(a.Oct!=8)&(a.Oct!=0),r])
        push('titolari',m,date,'altri',h,u[r],b[r])
        push('titolari',m,date,'altri_567',h,u[r],b.loc[b.Oct.between(5,7),r])
        push('titolari',m,date,'altri_8',h,u[r],b.loc[b.Oct==8,r])
        push('altri',m,date,'base',h,b.loc[b.Oct==8,r],b.loc[b.Oct.between(5,7),r])
        ext=e[(e.market==m)&(e.date==date)]
        push('titolari',m,date,'esterni_8',h,u[r],ext.loc[ext.Oct==8,r])
        push('titolari',m,date,'esterni_567',h,u[r],ext.loc[ext.Oct.between(5,7),r])
d=pd.DataFrame(dates);save(d,'differenze_mensili.csv.gz')
sm=[]
for (src,m,t,h),g in d.groupby(['sample','market','kind','h']):
    sm.append(dict(sample=src,market=m,kind=t,h=h,dates=len(g),n=g.n.sum(),nc=g.nc.sum(),**g[['up','upc','ret','retc','delta','spread','loss5']].mean().to_dict(),first=g[g.date<'2024'].delta.mean(),last=g[g.date>='2024'].delta.mean(),no_best=g.drop(g.delta.idxmax()).delta.mean(),no_best_ret=g.drop(g.spread.idxmax()).spread.mean(),best=g.loc[g.delta.idxmax(),'date'],worst=g.loc[g.delta.idxmin(),'date']))
save(sm,'confronti.csv')
# Calendario senza compressione dei mesi mancanti
z=d[(d['sample']=='esterni')&(d.kind=='base')&d.h.isin(['M','21'])].copy()
cal=pd.period_range('2022-01','2026-10',freq='M').astype(str)
z['mo']=z.date.str[:7]
cols=pd.MultiIndex.from_product([M,['M','21']])
mat=z.pivot(index='mo',columns=['market','h'],values='delta').reindex(index=cal,columns=cols).to_numpy()
assert len(mat)==58
mu=np.nanmean(mat,axis=0);n=np.isfinite(mat).sum(0);bands=[]
for span in [6,3,12]:
    rng=np.random.default_rng(20261214)
    draw=(rng.integers(len(mat),size=(12000,(len(mat)+span-1)//span,1))+np.arange(span))%len(mat)
    draws=draw.reshape(12000,-1)[:,:len(mat)]
    bs=np.nanmean(mat[draws],axis=1);sd=np.nanstd(bs,axis=0,ddof=1)
    valid=(n>=24)&(sd>0)
    maxz=np.max(np.abs((bs[:,valid]-mu[valid])/sd[valid]),axis=1);coef=np.quantile(maxz,.95)
    for i,(m,h) in enumerate(cols):
        width=coef*sd[i] if valid[i] else np.nan
        bands.append(dict(market=m,h=h,block=span,dates=n[i],delta=mu[i],lower=mu[i]-width,upper=mu[i]+width,se=sd[i],critical=coef,p_adj=(1+(maxz>=abs(mu[i]/sd[i])).sum())/12001 if valid[i] else np.nan))
save(bands,'bande.csv')
# Q2 e correzione, incluse le astensioni. Nessuna correzione negli altri stati.
preds=[];qstats=[]
for h in ['M','21']:
    a=pairs[k+['ticker','slot','Oct','Q'+h,'ret'+h,'end'+h]].copy()
    a.columns=k+['ticker','slot','Oct','Q','ret','end']
    a['h']=h;a['up']=(a.ret>0).astype(float).where(a.ret.notna())
    a['cut']=pd.to_datetime(a.date).dt.to_period('Q').dt.start_time.dt.strftime('%Y-%m-%d')
    for cut,g in a.groupby('cut'):
        t=a[(a.Oct==8)&(a.end<cut)&a.up.notna()].copy()
        assert t.empty or t.end.max()<cut<=g.date.min()
        b=(t.up-t.Q).sum()/(len(t)+20)
        a.loc[g.index,'adjust']=b
        a.loc[g.index,'train']=len(t)
        a.loc[g.index,'latest']=t.end.max() if len(t) else ''
    a['proba']=np.where(a.Oct==8,(a.Q+a.adjust).clip(.01,.99),a.Q)
    a['brier_gain']=(a.up-a.Q)**2-(a.up-a.proba)**2
    preds.append(a)
    for m,g in a[a.up.notna()].groupby('market'):
        for src,b in [('tutti',g),('O8',g[g.Oct==8])]:
            qstats.append(dict(market=m,h=h,sample=src,n=len(b),dates=b.date.nunique(),wins=int(b.up.sum()),Q_up=(b.Q>.5).sum(),Q_right=((b.Q>.5)==b.up).sum(),Qmean=b.Q.mean(),changed=((b.Q>.5)!=(b.proba>.5)).sum(),correct=((b.proba>.5)==b.up).sum(),brier=((b.Q-b.up)**2).mean(),gain=b.brier_gain.mean(),date_gain=b.groupby('date').brier_gain.mean().mean(),late_gain=b[b.date>='2024'].brier_gain.mean()))
save(pd.concat(preds),'previsioni.csv.gz');save(qstats,'q2.csv')
# Calendario spostato a orizzonte fisso
w=read('slittamenti.csv.gz')
w['up']=w.wins/w.n;w['mean']=w.total/w.n
s=[]
for (m,src,b),g in w.groupby(['market','sample','offset']):
    u=g[g.group==8];v=g.pivot(index='date',columns='group',values='up').dropna()
    s.append(dict(market=m,sample=src,offset=b,n=u.n.sum(),wins=u.wins.sum(),up=u.wins.sum()/u.n.sum(),ret=u.total.sum()/u.n.sum(),dates=len(v),delta=(v[8]-v[567]).mean()))
save(s,'calendario.csv')
events=[]
for (m,date),g in pairs.groupby(k):
    for _,a in g[g.Oct==8].iterrows():
        b=g[g.slot!=a.slot].iloc[0]
        events.append(dict(market=m,date=date,ticker=a.ticker,slot=a.slot,zone=a.zone,prev=a.prev,V=a.V,R=a.R,A=a.A,net=a.net,Q21=a.Q21,QM=a.QM,ret5=a.ret5,ret10=a.ret10,ret21=a.ret21,retM=a.retM,late21=a.late21,lateM=a.lateM,companion=b.ticker,companion_oct=b.Oct,other21=b.ret21,otherM=b.retM,real5=a.real5,flat5=a.flat5))
save(events,'casi.csv')
print(pd.DataFrame(bands)[:6].round(4).to_string(index=False))
print(pd.DataFrame(qstats).round(5).to_string(index=False))
