"""Rigenera ET182 senza Q. Sostituzione dopo l'ammissione e prima delle regole di peso."""
import os,sys,inspect,warnings
from pathlib import Path
import numpy as np,pandas as pd
B=Path('W16').resolve()
os.chdir('D2')
sys.path.insert(0,str(Path('et182').resolve()))
import select182 as sel
fc=sel.load_fc()
p=pd.read_csv('et12/dati/piani.csv',float_precision='round_trip')
def rank6(c,dates,h,names,eligible):
    # h escluso. Gli estremi dipendono solo dal calendario già osservato.
    m=dates[h-1].to_period('M')
    # h può essere la prima seduta. Il mese di decisione è fornito dal chiamante.
    t=decision
    j=dates[:h].searchsorted(t.start_time)-1
    i=dates[:h].searchsorted((t-6).start_time)-1
    assert 0<=i<j<h and dates[i].to_period('M')==t-7 and dates[j].to_period('M')==t-1
    ok=eligible&(c[i]>0)&(c[j]>0)&np.isfinite(c[i])&np.isfinite(c[j])
    ids=np.flatnonzero(ok);assert len(ids)>=2
    v=c[j,ids]/c[i,ids]
    a=ids[np.lexsort((names[ids].to_numpy(),-v))[:2]]
    return a,ok.sum(),i,j
def pick(m,tag,dt,cl,h,avail):
    global decision
    decision=pd.Period(dt,'M')
    k=tag,str(decision)
    if k not in cache:
        a,n,i,j=rank6(cl,cal,h,names,avail)
        b=rank6(cl[:h],cal[:h],h,names,avail)[0]
        np.testing.assert_array_equal(a,b)
        assert tuple(a)==tuple(sorted(np.flatnonzero(avail&(cl[i]>0)&(cl[j]>0)),key=lambda x:(-cl[j,x]/cl[i,x],names[x]))[:2])
        rows.append([m,tag,str(decision),dt,cal[i],cal[j],avail.sum(),n,*names[a]])
        cache[k]=a
    return cache[k]
src=inspect.getsource(sel.dense)
src=src.replace('layers=BRANCH[:1] if ctrl else BRANCH',"layers=['D','NO_CLUSTER']")
src=src.replace("alg=load_fc().query('market==@m')","alg=mask119.copy()")
src=src.replace("np.savez_compressed(W/f'plans_", "np.savez_compressed(B/f'{prefix}_")
src=src.replace('  adv=np.nanmedian',"""  if prefix=='M' and k>=start:
   u,v=pick(m,'H',row.date,cl,h,avail)
   jj,hh=u,v
  adv=np.nanmedian""")
src=src.replace('    a,b=chosen','    a,b=(u,v) if prefix=="M" and k>=start else chosen')
src=src.replace('    if possible and','    if not (prefix=="M" and k>=start) and possible and')
rows=[]
for m in sel.M:
 cache={}
 a=p[(p.market==m)&(p.date<'2026-11-02')].copy()
 assert (a.known<a.date).all() and (a.prior.dropna()<a.date[a.prior.notna()]).all()
 u=pd.read_csv('../W09/'+m+'_piani.csv').set_index('date')
 f=pd.read_csv(sel.F/'plans'/f'{m}_F7.csv').set_index('date')
 for key in ['a','b']:
    assert a.date.map(u[key+'_nuovo']).equals(a['origin_'+key])
    assert a.date.map(f[key]).equals(a[key])
 raw=sel.carica(m,base=True);cal=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names'])
 mask=fc[fc.market==m].copy().reset_index(drop=True);count=0
 for dt,g in mask.groupby('date'):
    assert dt==a[a.date.str[:7]==dt[:7]].date.min()
    k=cal.get_loc(dt);j=names.get_indexer(g.ticker);assert j.min()>=0 and len(j)==len(names)
    d=np.diff(np.log(raw['close'][k-64:k,j]),axis=0)
    good=np.isfinite(d[:,g.position.values>0]).sum(1)>=10
    ok=np.isfinite(d)&good[:,None]
    avail=(ok.sum(0)>=42)&(ok[-21:].sum(0)>=14)
    count+=np.count_nonzero(avail!=g.ok)
    mask.loc[g.index,'ok']=avail
 assert count==(2 if m=='TR' else 0)
 mask['p']=mask['sign']=np.nan
 for prefix in ['W','M']:
    env=dict(sel.__dict__,B=B,prefix=prefix,mask119=mask,pick=pick,carica=lambda m:raw)
    exec(src,env);env['dense'](m,True)
    print(m,prefix,flush=True)
 with np.load('../W10/'+m+'_fit.npz') as z:ix=z['I'];pairs=z['pair']
 days=pd.DatetimeIndex(np.load('tmp/prices_'+m+'.npz')['dates'])
 fit=pd.read_csv('../W10/'+m+'_fit.csv')
 assert (fit.ultimo_target<fit.ultimo).all() and (fit.ultimo<fit.esecuzione).all() and fit.distanza.min()>=5
 assert days[ix].equals(pd.DatetimeIndex(fit.esecuzione))
 for r,dt in enumerate(days[ix]):
    h=cal.get_loc(dt);x=raw['close'][h-127:h]
    eligible=np.isfinite(x[-1])&(np.isfinite(np.diff(np.log(x),axis=0)).sum(0)>=100)
    assert eligible[pairs[r]].all()
    pairs[r]=pick(m,'R',str(dt.date()),raw['close'],h,eligible)
 np.savez(B/f'{m}_fit.npz',I=ix,pair=pairs)
pd.DataFrame(rows,columns='area ramo mese piano da a eleggibili validi primo secondo'.split()).to_csv(B/'nomi.csv',index=False)
