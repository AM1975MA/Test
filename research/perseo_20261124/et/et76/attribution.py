"""ET78B post hoc. Two finite decompositions and the complete fixed-count comparison."""
from ledger import *
from itertools import combinations
def run(job):
    m,selected,code=job
    x=book(m,selected)
    return dict(market=m,code=code,terminal=x.nav[-1],**C.stats(x)),x.nav,C.fills(x).drop(columns='price').assign(code=code)
def one(m):
    c,_,z,_=inputs(m)
    A=set(np.flatnonzero(z.DOPPIO&~z.N_DOPPIO))
    B=set(np.flatnonzero(z.N_DOPPIO&~z.DOPPIO))
    C0=set(np.flatnonzero(z.DOPPIO&z.N_DOPPIO))
    base=set(np.flatnonzero(z.DUE))
    assert base<=C0|A
    groups=dict(C=C0,CA=C0|A,CB=C0|B,CAB=C0|A|B,S=base,SA=base|A,SC=base|C0,SAC=base|A|C0)
    menu={f'fixed_{i:03d}':C0|set(picks) for i,picks in enumerate(combinations(sorted(A|B),len(A)))}
    ids={}; entries=[]
    for label,idx in {**groups,**menu}.items():
        key=tuple(sorted(idx))
        code=ids.setdefault(key,m+'_'+str(len(ids)).zfill(3))
        entries.append(dict(market=m,label=label,n=len(idx),code=code,choices='|'.join(z.month.iloc[list(key)])))
    with pool(5) as w:out=list(w.map(run,[(m,key,code) for key,code in ids.items()]))
    meta=pd.DataFrame(entries).merge(pd.DataFrame([v[0] for v in out]),on=['market','code'],validate='many_to_one')
    pack(pd.DataFrame(dict(date=c.days,**{v[0]['code']:v[1] for v in out})),'attrib_nav_'+m)
    pack(pd.concat([v[2] for v in out],ignore_index=True),'attrib_orders_'+m)
    ref=rd('accounts').query('year==2022 and scenario=="base" and market==@m').set_index('rule')
    costs=meta.set_index('label')
    for s,r in [('S','DUE'),('CA','DOPPIO'),('CB','N_DOPPIO'),('SAC','DOPPIO')]:
        assert abs(costs.loc[s,'terminal']-ref.loc[r,'end_nav'])<2e-6
        assert abs(costs.loc[s,'cagr']-ref.loc[r,'cagr'])<1e-10
        code=costs.loc[s,'code']
        _,nv,orders=next(t for t in out if t[0]['code']==code)
        n0=old.packed('nav_'+m,H/'tables').query('rule==@r').base
        f=old.packed('orders_'+m,H/'tables').query('rule==@r and scenario=="base"')[['date','ticker','kind','notional','fee']].reset_index(drop=True)
        f.date=pd.to_datetime(f.date)
        np.testing.assert_allclose(nv,n0,rtol=0,atol=2e-6)
        pd.testing.assert_frame_equal(orders.drop(columns='code'),f,atol=1.e-7,rtol=0.)
    v=100*costs.cagr
    def meanstep(a,b,c,d):return ((v[a]-v[b])+(v[c]-v[d]))*.5
    add=meanstep('CA','C','CAB','CB')
    avoid=meanstep('C','CB','CA','CAB')
    recovered=meanstep('SA','S','SAC','SC')
    other=meanstep('SC','S','SAC','SA')
    assert abs(add+avoid-v.CA+v.CB)<1e-10 and abs(recovered+other-v.CA+v.S)<1e-10
    fixed=costs.loc[list(menu)]
    row=dict(market=m,nA=len(A),nB=len(B),nC=len(C0),nS=len(base),new_A=len(A-base),new_C=len(C0-base),
             cagr_DOPPIO=v.CA,cagr_N_DOPPIO=v.CB,cagr_common=v.C,cagr_DUE=v.S,cagr_DUE_plus_A=v.SA,
             added_pp=v.CA-v.C,avoided_pp=v.C-v.CB,avg_added_pp=add,avg_avoided_pp=avoid,
             delta_intermediate_pp=v.CA-v.CB,avg_recovered_pp=recovered,avg_other_pp=other,
             delta_stability_pp=v.CA-v.S,fixed_n=len(menu),at_least=(fixed.cagr>=v.CA/100-1e-10).sum(),
             strictly_better=(fixed.cagr>v.CA/100+1e-10).sum(),median=100*fixed.cagr.median(),unique_ledgers=len(out))
    return row,meta
if __name__=='__main__':
    out=[one(m) for m in M]
    save([v[0] for v in out],'attribution')
    save(pd.concat([v[1] for v in out]),'fixed')
    print(rd('attribution').round(5).to_string(index=False))
