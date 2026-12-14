"""Diagnostica ET23B. Non cambia la famiglia primaria."""
import pandas as pd,numpy as np
from pathlib import Path
out=Path('risultati')
def read(p):return pd.read_csv(p,float_precision='round_trip')
def save(rows,f):
    pd.DataFrame(rows).to_csv(out/f,index=False,compression=dict(method='gzip',mtime=0) if f.endswith('.gz') else None)
data=read('dati/piani.csv.gz')
x=data[data.slot.notna()&(data.date>='2022')].copy().reset_index(drop=True)
x['year']=x.date.str[:4].astype(int)
market=['USA','EU','TR'];key=['market','date'];ev=[];om=[];diag=[];ranks=[];pairs=[];sel=[];co=[];pred=[]
ext=pd.concat([read('dati/esterni_'+m+'.csv.gz') for m in market])
q=read(out/'previsioni.csv.gz')
for h in ['M','21']:
    a=q[q.h==h].copy().reset_index(drop=True);a['year']=a.date.str[:4].astype(int)
    a=a.merge(x[['market','date','ticker','valid'+h]].rename(columns={'valid'+h:'valid'}),on=key+['ticker'],validate='1:1')
    y=a.up.to_numpy();base=a.Q.to_numpy();octs=a.Oct.to_numpy()
    mk=a.market.to_numpy();yr=a.year.to_numpy()
    fold=[((a.end<cut).to_numpy()&np.isfinite(y),(a.cut==cut).to_numpy()) for cut in a.cut.unique()]
    def forecast(mask,drop=None):
        p=base.copy()
        for tr,te in fold:
            tr=tr&mask
            if drop is not None:tr&=yr!=drop
            p[te]=np.clip(base[te]+np.sum(y[tr]-base[tr])/(np.sum(tr)+20),.01,.99)
        return p
    a['global']=forecast(octs>=0);a['bear']=forecast(octs>=5)
    a['own']=forecast(octs==8)
    np.testing.assert_allclose(a.proba,np.where(octs==8,a.own,base),atol=2e-15,rtol=0.)
    for m in market:
        other=forecast((octs==8)&(mk!=m));a.loc[mk==m,'transfer']=other[mk==m]
    for code in range(1,9):
        same=forecast(octs==code)
        z=a.assign(g0=np.where(octs==code,(base-y)**2-(same-y)**2,0.),g1=np.where(octs==code,(a['global']-y)**2-(same-y)**2,0.))
        z=z[z.up.notna()];mm=z.groupby(key)[['g0','g1']].mean().groupby('market').mean()
        ranks.append(dict(h=h,oct=code,n=(z.Oct==code).sum(),n_dates=z[z.Oct==code].date.str[:7].nunique(),gain=mm.g0.mean(),specific=mm.g1.mean(),**mm.g1.to_dict()))
    for leave in [0,2022,2023,2024,2025,2026]:
        v=a[(a.year!=leave)&a.up.notna()&(a.Oct==8)].copy()
        for tag,mask in [('same',octs==8),('global',octs>=0),('bear',octs>=5)]:
            v[tag]=forecast(mask,leave)[v.index]
        for m,g in v.groupby('market'):
            loss=(g['same']-g.up)**2
            om.append(dict(market=m,h=h,omitted=leave,n=len(g),dates=g.date.nunique(),**{tag:((g[tag]-g.up)**2-loss).mean() for tag in ['Q','global','bear']}))
    t=a[a.Oct==8].copy()
    pred.append(t)
    for m,b in t[t.up.notna()].groupby('market'):
        for new,ref in [('own','Q'),('own','global'),('own','bear'),('transfer','Q')]:
            g=b.assign(gain=(b[ref]-b.up)**2-(b[new]-b.up)**2)
            d=g.groupby('date').gain.mean()
            diag.append(dict(market=m,h=h,model=new,ref=ref,n=len(b),dates=len(d),gain=g.gain.mean(),by_date=d.mean(),without_best=d.drop(d.idxmax()).mean(),best=d.idxmax(),worst=d.idxmin(),first=g[g.year<2024].gain.mean(),last=g[g.year>=2024].gain.mean(),complete=g[g.valid].gain.mean(),n_complete=g.valid.sum(),positive_dates=(d>0).sum()))
    # Rendimento lordo della coppia equiponderata. Conto invariato.
    for (m,date),g in a.groupby(key):
        n=(g.Oct==8).sum();r=g.ret
        both=r.count()==2;v=g[g.Oct==8];j=g[g.Oct!=8]
        ev.append(dict(market=m,h=h,date=date,n8=n,complete=both,ret=r.mean() if both else np.nan,wins=(r>0).sum() if both else np.nan,r8=v.ret.mean(),other=j.ret.mean(),single_spread=v.ret.mean()-j.ret.mean() if n==1 and both else np.nan,classified=(g.Oct>0).all()))
    l=ext.copy();l['ret']=l['ret'+h];l['up']=(l.ret>0).astype(float).where(l.ret.notna())
    extavg=l.groupby(key+['Oct'])[['up','ret']].mean().reset_index()
    joined=a.merge(extavg,on=key+['Oct'],suffixes=('','_ext'),how='left')
    for m,g in joined.groupby('market'):
        for label,idx in [('8',g.Oct==8),('5-7',g.Oct.between(5,7)),('1-7',g.Oct.between(1,7))]+[(str(k),g.Oct==k) for k in range(1,8)]:
            s=g[idx&g.up.notna()&g.up_ext.notna()];d=s.groupby('date')[['up','up_ext','ret','ret_ext']].mean()
            sel.append(dict(market=m,h=h,state=label,total=idx.sum(),n=len(s),dates=len(d),held=d.up.mean(),external=d.up_ext.mean(),gap=(d.up-d.up_ext).mean(),spread=(d.ret-d.ret_ext).mean()))
f=pd.DataFrame(ev)
for (m,h,n),b in f.groupby(['market','h','n8']):
    g=b[b.complete];r=g.single_spread.dropna()
    pairs.append(dict(market=m,h=h,n8=n,plans=len(b),complete=len(g),classified=g.classified.sum(),both_win=(g.wins==2).sum(),both_lose=(g.wins==0).sum(),up=(g.ret>0).sum(),mean=g.ret.mean(),median=g.ret.median(),worst=g.ret.min(),r8=g.r8.mean(),companion=g.other.mean(),beats=(r>0).sum(),spread=r.mean(),med_spread=r.median(),no_max=r.drop(r.idxmax()).mean() if len(r) else np.nan,no_min=r.drop(r.idxmin()).mean() if len(r) else np.nan))
save(pd.concat(pred),'B_previsioni.csv')
for name,o in [('taratura',diag),('omissioni',om),('specificita',ranks),('coppie',pairs),('episodi',ev),('selezione',sel)]:
    save(o,'B_'+name+'.csv')
print(pd.DataFrame(diag).round(5).to_string(index=False))
print(pd.DataFrame(pairs).query("h=='M'").round(5).to_string(index=False))
print(pd.DataFrame(ranks).round(5).to_string(index=False))
print(pd.DataFrame(sel).query("state in ['1-7','5-7','8']").round(5).to_string(index=False))
