"""Run in the et/ directory with private Q unpacked in q172/. Daily targets in incumbent slots stay fixed."""
from pathlib import Path
import sys, types, copy
import numpy as np
import pandas as pd
sys.path.insert(0,'q172/prova')
import esposizione as e
from rettifiche import carica
c=e.c
D=Path('et173')
source=Path('q172/prova/out')
def read(name):return pd.read_csv(source/('e_'+name+'.csv.gz'),parse_dates=['date'],float_precision='round_trip')
def save(rows,name):
    pd.concat(rows,ignore_index=True).to_csv(D/(name+'.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
def controls(m,ref):
    if m=='EU':
        # Reuse the dated reserve targets, never earnings or future prices.
        def reviewed(p,*args):return pd.DataFrame(dict(updated_veto=False),index=p.index)
        sys.modules['extra']=types.SimpleNamespace(reviewed=reviewed)
    models,h=e.environment(m)
    if m=='EU':
        pk,t=models['UNICA']
        hist=ref[(ref.arm=='UNICA')&(ref.scenario=='base')].set_index('date')
        assert pk.days.equals(hist.index)
        for col,key in [('A','d1'),('B','d2')]:
            ids=pk.q[key][0]; assert np.array_equal(pk.q['tickers'][ids],hist[col.lower()])
            idx=np.arange(len(t));old=t[idx,ids].copy();target=hist[col].to_numpy().copy()
            assert np.isnan(target[-1]) and np.isfinite(target[:-1]).all()
            target[-1]=old[-1]
            assert np.all(np.isclose(old,target)|np.isclose(old,2*target))
            t[idx,ids]=target;t[:,-2]+=old-target
        assert np.allclose(t.sum(1),1)
    return models,h

def expand(pk,t,m,P):
    # Preserve the old ticker order and all market-level gates. Add only preselected names.
    q=pk.q.copy();orig=pd.Index(q['tickers'])
    extra=sorted(set(P.new.dropna())|set(P.near.dropna())-set(orig))
    extra=[x for x in extra if x not in orig]; n=len(extra)
    ix=pd.Index(list(orig[:-2])+extra+list(orig[-2:]))
    q['tickers']=ix.to_numpy()
    for leg in ['d1','d2']:q[leg]=ix.get_indexer(orig[pk.q[leg][0]])[None,:]
    if n:
        raw=carica(m);ids=pd.Index(raw['names']).get_indexer(extra)
        assert np.min(ids)>=0
        op,cl,lo=[pd.DataFrame(raw[k][:,ids],index=pd.DatetimeIndex(raw['dates'])) for k in ('open','close','low')]
        prev=cl.ffill().shift()
        def add(a,x):return np.column_stack((a[:,:-2],x,a[:,-2:]))
        for k,frame in [('O',op.fillna(prev)),('L',lo.fillna(prev)),('C',cl.ffill()),('PC',prev),
                        ('observed',op.notna()),('low_observed',lo.notna()),('gap',(op/prev-1).fillna(0))]:
            q[k]=add(q[k],frame.loc[pk.days].fillna(1.).to_numpy())
        q['UH']=q['SA']=np.zeros_like(q['O'],dtype=bool)
        t=add(t,np.zeros((len(t),n)))
    x=copy.copy(pk);x.q=q
    return x,t

def variant(pk,tape,P,arm,omit=-1):
    p=copy.copy(pk);p.q=q=pk.q.copy(); t=tape.copy()
    ix=pd.Index(q['tickers']);d=pk.days
    for leg in ['d1','d2']:q[leg]=q[leg].copy()
    if arm in ('R','R50','NEAR'):
        for r in P[P.change & P.j.ne(omit)].itertuples():
            l=d.get_loc(r.date); assert q['events'][l]
            h=l+1+np.argmax(q['events'][l+1:]) if q['events'][l+1:].any() else len(d)
            col=['d1','d2'][r.slot]
            a,b=ix.get_loc(r.old),ix.get_loc(r.near if arm=='NEAR' else r.new)
            assert (q[col][0,l:h]==a).all() and (t[l:h,b]==0).all()
            t[l:h,b]=t[l:h,a];t[l:h,a]=0
            q[col][0,l:h]=b
    if arm in ('U50','R50'):
        a,b=q['d1'][0],q['d2'][0];i=np.arange(len(t))
        use=(a!=b)&(a<len(ix)-2)&(b<len(ix)-2)&(t[i,a]>0)&(t[i,b]>0)&(d>=pd.Timestamp('2024-01-01'))
        mid=(t[i,a]+t[i,b])/2
        t[i[use],a[use]]=mid[use];t[i[use],b[use]]=mid[use]
    assert np.allclose(t[:,-2:],tape[:,-2:]) and np.allclose(t.sum(1),1,atol=1.e-10) and t.min()>=-1.e-10
    return p,t
def parity(arm,sc,nav,j,ref,fills):
    def part(df):return df[(df.arm==arm)&(df.scenario==sc)].reset_index(drop=True)
    b=part(ref);r=part(fills);u=nav.reset_index(drop=True);v=j.reset_index(drop=True)
    assert len(b)==len(u) and len(r)==len(v)
    for k in ['a','b','date','event']:assert np.array_equal(u[k],b[k]),(arm,sc,k)
    for k in ['date','ticker','kind']:assert np.array_equal(r[k],v[k]),(arm,sc,k)
    err=lambda f,g,cols:np.nanmax(np.abs((f[cols]-g[cols]).to_numpy()))
    a=err(b,u,['nav','cash_after']);z=err(v,r,['price','notional','fee','quantity']);w=err(b,u,['A','B'])
    assert a<1.e-7 and z<1.e-7 and w<1.e-10,(arm,sc,a,z,w)
    return a,z,w

def run(m):
    ref=read('nav').query('market==@m')
    fills=read('eseguiti').query('market==@m')
    P=pd.read_csv(D/'choices.csv',parse_dates=['date']).query('m==@m')
    models,h=controls(m,ref)
    pk,t=expand(*models['UNICA'],m,P)
    lag=pd.read_csv('et173/choices.csv',parse_dates=['date']).query('m==@m')
    assert all(pk.days[pk.q['events']].isin(pk.plans.index))
    print(m,'extra events',len(pk.plans.loc[lag.date.min():'2026-10-31'])-len(P),flush=True)
    parity_log=[];rows=[];omits=[]
    files={k:[] for k in ['eseguiti','nav','mesi','riconciliazione']}
    for arm in ['UNICA','F7','R','U50','R50','NEAR']:
        a,b=models['F7'] if arm=='F7' else variant(pk,t,P,arm)
        for sc in c.CASES:
            res=c.run_native(a,b,sc)
            f=c.ledger(m,arm,sc,res,h)
            if arm in ('F7','UNICA'):
                quality=parity(arm,sc,f['nav'],f['eseguiti'],ref,fills)
                parity_log.append([m,arm,sc,len(f['nav']),len(f['eseguiti']),*quality])
            for k in files:files[k].append(f[k])
            u=res['nav'].loc['2024':];s=c.summary(u)
            j=f['eseguiti'].query("date >= '2024-01-01'")
            v=f['nav'].iloc[:-1].query("date >= '2024-01-01'")
            uw=u.lt(u.cummax());dd=u/u.cummax()-1
            r=dict(m=m,arm=arm,sc=sc,**s,orders=len(j),fees=j.fee.sum(),stops=j.kind.eq('STOP').sum(),
                   reentries=v.reentries.sum(),slip=j.stop_slip.sum(),turnover=(j.notional.abs()/j.date.map(u)).sum()/(2*s['years']),
                   exposure=v.exposure_open.mean(),underwater=uw.sum(),longest=uw.groupby((~uw).cumsum()).cumsum().max(),
                   dd_date=dd.idxmin(),stale=v.stale_open.sum(),volume_flags=j.volume_flag.sum(),blocked=v.blocked.sum())
            rows.append(r)
            if sc=='base':print(m,arm,round(s['cagr'],5),round(s['maxdd'],5),len(j),flush=True)
    for r in P[P.change].itertuples():
        res=c.run_native(*variant(pk,t,P,'R',r.j),'base')
        u=res['nav'].loc['2024':];s=c.summary(u)
        omits.append(dict(m=m,date=r.date,j=r.j,old=r.old,new=r.new,**s))
    for k in files:save(files[k],k+'_'+m)
    pd.DataFrame(omits).to_csv(D/f'omit_{m}.csv',index=False)
    pd.DataFrame(rows).to_csv(D/f'account_{m}.csv',index=False)
    pd.DataFrame(parity_log,columns='m arm sc dates fills err_nav_cash err_fill err_weight'.split()).to_csv(D/f'parity_{m}.csv',index=False)
if __name__=='__main__':run(sys.argv[1])
