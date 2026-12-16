"""AD04 and AD04B: same-start counterfactuals and independently compounded portfolios."""
from base04 import *
import sys, gzip, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
sys.path.insert(0,str(OLD))
import accounts as A
C=A.C
REF=['UNICA','E14','Solo']
RULES=['Risk','Vol','Freq','Always','Pari','Rel','RelVol','PariRel']
def pack(f,name):
    with (TABLES/(name+'.csv.gz')).open('wb') as h:
        with gzip.GzipFile(filename='',fileobj=h,mode='wb',mtime=0,compresslevel=6) as z:
            f.to_csv(z,index=False,float_format='%.15g')
@lru_cache(maxsize=3)
def frozen(m):
    c=C.load(m)
    f=get('forecasts').merge(get('relative'),on=['month','date','market'],validate='one_to_one')
    a=f[f.market==m].sort_values('month').reset_index(drop=True)
    assert list(a.month)==list(MONTH[24:]) and list(a.date)==list(c.days[c.bound[24:-1]].strftime('%Y-%m-%d'))
    assert list(a.fav)==list(c.names[c.ids[c.bound[24:-1],0]])
    return a
@lru_cache(maxsize=3)
def tapes(m):
    c=C.load(m);t=c.original.copy()
    mask=c.ok&(c.v>.5);mask[-1]=False
    j=c.ids[mask,0];v=t[mask,j]/3
    t[mask,j]-=v;t[mask,c.cash]+=v
    assert np.max(abs(t.sum(1)-1))<1e-10 and t.min()>-1e-10
    assert np.max(abs((t-c.original)[c.ok,c.ids[c.ok,1]]))<1e-10
    return dict(Cut=t,Pari=C.target(c,np.full(82,.5)),Solo=C.target(c,np.zeros(82)))
def decision(m,r,shift=0):
    c=C.load(m);f=frozen(m)
    if r in REF:return A.path(m,r)
    key={'Pari':'Risk','PariRel':'Rel'}.get(r,r)
    flag=np.ones(58,bool) if key=='Always' else f[key].to_numpy(bool)
    mask=np.r_[np.zeros(24,bool),np.roll(flag,shift)][c.mi]
    t=np.where(mask[:,None],tapes(m)['Pari' if r.startswith('Pari') else 'Cut'],c.original)
    assert np.array_equal(t[:c.bound[24]],c.original[:c.bound[24]])
    return t,c.dist
def episode(key):
    m,i=key;c=C.load(m);s,e=c.bound[i:i+2];h=C.trim(c,e)
    plan=dict(market=m,month=MONTH[i],date=c.days[s],end=c.days[e],fav=c.names[c.ids[s,0]],other=c.names[c.ids[s,1]])
    raw=c.ids[s,0]
    ok=c.q['observed'][s:e+1,raw];v=c.q['O'][s:e+1,raw]
    row=dict(**plan,raw_missing=(~ok).sum(),raw_depth=1-v.min()/v[0] if ok.all() else np.nan,
       role_changes=np.any(c.ids[s+1:e]!=c.ids[s:e-1],axis=1).sum())
    for r in ['E14','Solo']+(['Cut','Pari'] if i>=24 else []):
        if r=='E14':
            nav=c.unit.nav[s:e+1];x=c.unit;err=0.
        else:
            t=c.original[:e+1].copy();t[s:e]=tapes(m)[r][s:e]
            x=C.simulate(h,t,h.dist)
            err=np.max(abs(x.nav[:s+1]-c.unit.nav[:s+1]))
            assert err<2e-6
            nav=x.nav[s:e+1]
        z=nav/nav[0];hit=np.flatnonzero(z<.95)
        keep=(x.i>=s)&(x.i<e)
        row.update({r+'_return':z[-1]-1,r+'_depth':1-z.min(),
            r+'_first':int(hit[0]) if len(hit) else -1,r+'_min_day':int(z.argmin()),
            r+'_orders':keep.sum(),r+'_cost':x.fee[keep].sum()/nav[0],
            r+'_prefix_err':err})
    return row
def validate_ep(a):
    prev=old('episodes')
    for r in ['E14','Solo']:
        t=a.merge(prev[prev.rule==r],on=['market','date','month','end'],validate='one_to_one')
        assert len(t)==246
        assert np.max(abs(t[r+'_depth']+np.expm1(t.floor)))<1e-10
        assert np.max(abs(t[r+'_return']-np.expm1(t.logret)))<1e-10
        assert np.max(abs(t[r+'_cost']-t.cost))<1e-10 and np.array_equal(t[r+'_orders'],t.orders)
    z=a.merge(labels(),on=['month','date','market','end'],validate='one_to_one')
    assert len(z)==246 and np.max(abs(z.depth-z.Solo_depth))<1e-10
    assert (z[z.month>='2022-01'].event.sum()==42)
    assert z[z.month>='2022-01'].notna().drop(columns=['raw_depth']).all().all()
    print('Matched 492 common-state episodes; 42 events.',flush=True)
@lru_cache(maxsize=6)
def ref_data(m,name):
    return pd.read_csv(OLD/'tables'/f'{name}_ref_{m}.csv.gz',float_precision='round_trip',parse_dates=['date'])
def ledger(key):
    m,r=key;c=C.load(m);t,d=decision(m,r)
    stats=[];months=[];trades=[];curves={'date':c.days,'rule':r}
    for sc in A.SC:
        x=C.simulate(c,t,d,sc)
        f=C.fills(x).drop(columns='price')
        if r in REF:
            A.reconcile(m,r,sc,x)
            ref=ref_data(m,'nav');ref=ref[ref.rule==r]
            assert np.array_equal(ref.date.values,c.days.values)
            assert np.max(abs(ref[sc].values-x.nav))<2e-6
            oldtr=ref_data(m,'orders')
            h=oldtr[(oldtr.rule==r)&(oldtr.scenario==sc)][f.columns].reset_index(drop=True)
            pd.testing.assert_frame_equal(h,f,atol=1.e-7,rtol=0.)
        curves[sc]=x.nav;f['rule']=r;f['scenario']=sc;trades.append(f)
        for year in [2020,2022,2024]:
            k=x.days.searchsorted(str(year)+'-01-01')
            stats.append(dict(market=m,rule=r,scenario=sc,year=year,
                fees=x.fee[x.i>=k].sum(),end_nav=x.nav[-1],**C.stats(x,year)))
        if sc=='base':
            if r!='UNICA':
                k=c.bound[24]+1
                assert np.max(abs(x.nav[:k]-c.unit.nav[:k]))<2e-6
            for i,month in enumerate(MONTH):
                s,e=c.cal[i:i+2];v=x.nav[s:e+1]
                months.append(dict(market=m,rule=r,month=month,logret=np.log(v[-1]/v[0]),
                    low=v.min()/v[0]-1,maxdd=(v/np.maximum.accumulate(v)-1).min()))
    return stats,months,pd.DataFrame(curves),pd.concat(trades)
def rotate(key):
    m,r,k=key;c=C.load(m);t,d=decision(m,r,k)
    return dict(market=m,rule=r,shift=k,**C.stats(C.simulate(c,t,d)))
def main():
    save(sum([C.common(m) for m in M],[]),'parity')
    for m in M:frozen(m);tapes(m)
    all_stats=[];all_months=[]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as pool:
        for tag,rules in [('ref',REF),('ad04',RULES[:5]),('ad04b',RULES[5:])]:
            for m in M:
                z=list(pool.map(ledger,[(m,r) for r in rules]))
                for l,q,_,_ in z:all_stats.extend(l);all_months.extend(q)
                pack(pd.concat([a[2] for a in z]),'nav_'+tag+'_'+m)
                pack(pd.concat([a[3] for a in z]),'orders_'+tag+'_'+m)
            print(tag,18*len(rules),'ledgers checked',flush=True)
            if tag=='ref':
                a=list(pool.map(episode,[(m,i) for i in range(82) for m in M]))
                save(a,'episodes');validate_ep(get('episodes'))
        save(all_stats,'accounts');save(all_months,'months')
        # All shifts of an empty calendar coincide. Keep the 58 rows and flag this in the report.
        jobs=[(m,r,k) for r in ['Risk','Rel'] for m in M for k in range(58 if frozen(m)[r].nunique()>1 else 1)]
        rows=list(pool.map(rotate,jobs))
        for a in list(rows):
            if a['shift']==0 and frozen(a['market'])[a['rule']].nunique()==1:
                rows.extend([{**a,'shift':k} for k in range(1,58)])
        assert len(rows)==348
        save(rows,'rotations')
    print('348 schedules including controls and identical rotations',flush=True)
if __name__=='__main__':main()
