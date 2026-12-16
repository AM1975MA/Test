"""ET78. Compare the nine continuous accounts using the unchanged ET75 execution path."""
from shared76 import *
import books
from itertools import product
from functools import lru_cache
C=books.C
@lru_cache(maxsize=3)
def history(m):
    c=C.load(m)
    mask,_=old.periods(m,c)
    z=frozen(m)
    assert list(z.month)==list(C.MONTH[24:]) and list(z.date)==list(c.days[c.bound[24:-1]].strftime('%Y-%m-%d'))
    assert np.array_equal(z[['A','B']],c.names[c.ids[c.bound[24:-1]]])
    return c,mask,z,old.packed('nav_'+m,P/'et73/tables'),old.packed('orders_'+m,P/'et73/tables')
books.frozen=history
books.CTRL=CTRL
@lru_cache(maxsize=3)
def inputs(m):
    c,mask,z,*_=history(m)
    return c,mask,z,C.target(c,np.full(82,.75))

def book(m,ids):
    c,mask,z,tar=inputs(m)
    active=np.zeros(82,dtype=bool)
    active[np.array(ids,dtype=int)+24]=True
    apply=mask&active[c.mi]
    t=c.original.copy()
    t[apply]=tar[apply]
    x=C.simulate(c,t,c.dist)
    assert x.err<2e-6 and np.max(abs(x.nav[:c.bound[24]+1]-c.unit.nav[:c.bound[24]+1]))<2e-6
    return x

def ledgers():
    for m in M:inputs(m)
    with pool() as w:out=list(w.map(books.simulate,product(M,RULES)))
    for group,k in zip(list(zip(*out))[:4],['accounts','annual','monthly','parity']):save(sum(group,[]),k)
    assert len(rd('parity'))==60 and len(rd('accounts'))==324
    for m in M:
        a=out[M.index(m)*len(RULES):(M.index(m)+1)*len(RULES)]
        for idx,name in [(4,'nav'),(5,'orders')]:
            z=pd.concat([entry[idx] for entry in a],ignore_index=True)
            pack(z,name+'_'+m)
    for k,index in [('accounts','year'),('monthly','month')]:
        cols=['market','rule','scenario',index]
        f=rd(k)
        pd.testing.assert_frame_equal(f[f.rule.isin(CTRL)].set_index(cols).sort_index(),rd(k,73).set_index(cols).sort_index(),atol=1.e-10,rtol=0.)
    print('108 paths, 60 comparisons verified')

def drop(job):
    m,excluded=job
    c,_,z,_=inputs(m)
    active=np.flatnonzero(z.DOPPIO&~z.month.isin(excluded))
    x=book(m,active)
    key=m+'_'+('_'.join(excluded) if excluded else 'all')
    row=dict(market=m,code=key,excluded='|'.join(excluded),n=len(excluded),active=len(active),terminal=x.nav[-1],**C.stats(x))
    return row,x.nav,C.fills(x).drop(columns='price').assign(code=key)

def omissions():
    info=rd('accounts').query('year==2022 and scenario=="base"')
    for m in M:
        c,_,z,_=inputs(m)
        extra=z.month[z.DOPPIO&~z.DUE].tolist()
        with pool(5) as w:a=list(w.map(drop,[(m,[])]+[(m,[s]) for s in extra]))
        assert abs(a[0][0]['terminal']-info.query('market==@m and rule=="DOPPIO"').end_nav.item())<2e-6
        if len(extra)>=3:
            chosen=[r['excluded'] for r in sorted([v[0] for v in a[1:]],key=lambda r:r['terminal'])[:3]]
            a.append(drop((m,chosen)))
        df=pd.DataFrame([v[0] for v in a])
        df['delta_due_pp']=100*(df.cagr-info.query('market==@m and rule=="DUE"').cagr.item())
        df['cost_of_removal_pp']=100*(df.cagr.iloc[0]-df.cagr)
        save(df,'leave_'+m)
        pack(pd.DataFrame(dict(date=c.days,**{v[0]['code']:v[1] for v in a})),'leave_nav_'+m)
        pack(pd.concat([v[2] for v in a],ignore_index=True),'leave_orders_'+m)
if __name__=='__main__':
    ledgers()
    omissions()
