"""Simulate the locked allocations with ET28's original execution and protection rules."""
from plans import *
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import gzip, time
TABLES=HOME/'tables'; TABLES.mkdir(exist_ok=True)
def pack(f,name):
    with (TABLES/(name+'.csv.gz')).open('wb') as h:
        with gzip.GzipFile(filename='',fileobj=h,mode='wb',mtime=0,compresslevel=6) as z:
            f.to_csv(z,index=False,float_format='%.14g')
@lru_cache(maxsize=3)
def frozen(m,extra=False):
    p=pd.read_csv(OUT/('plans_b.csv' if extra else 'plans.csv'),parse_dates=['date'],float_precision='round_trip')
    return p[p.market==m]
def tape(c,r,rotation=None):
    if r=='UNICA':
        u,t,_,_=D.native(c.m)
        return np.column_stack((t[:,:-2],np.zeros((c.n,c.cash+2-t.shape[1])),t[:,-2:])),0
    z=frozen(c.m,r in ('C2','CLibera')); names=c.q['tickers']
    if rotation is None:
        z=z[z.rule.eq(r)]
        assert len(z)==len(c.blocks)
    else:
        ks=np.roll(z[z.rule.eq('V80')&z.main].k.to_numpy(),rotation)
        assert len(ks)==58
    a=np.full((c.n,10),c.cash,int);a[:,:2]=c.original_ids
    raw=np.zeros_like(c.q['O']);factor=np.ones(c.n);truncated=0
    for i,b in enumerate(c.blocks):
        if rotation is None:
            v=z.iloc[i]; assert c.days[b.k]==v.date
            ix=np.array([int(j)-1 for j in str(v.roles).split('|')])
            w=np.zeros(len(b.li))
            w[ix]=[float(t) for t in str(v.weights).split('|')]
            assert list(names[np.array(b.li)[ix]])==v.names.split('|')
            cap=r not in ['E14','Solo','V80Raw']
        else:
            truncated+=ks[b.mi]>len(b.li)
            w=native(b,ks[b.mi]);cap=True
        f,_,_=mix(b,w,cap)
        if rotation is None:assert abs(f-v.factor)<1.e-11
        sel=np.array(b.li)[w>0]
        a[b.k:b.end]=c.cash;a[b.k:b.end,:len(sel)]=sel
        raw[b.k:b.end,sel]=w[w>0];factor[b.k:b.end]=f
    ctx=copy.copy(c);ctx.ids=a;ctx.c=D.NS(tape=raw,start=c.start)
    ctx.review=np.r_[True,(np.diff(np.sort(a,axis=1),axis=0)!=0).any(1)]|(np.arange(c.n)%5==0)
    trail=D.et.trail(ctx,True);t=raw*(~(trail.visible&trail.state))
    last=((t>0).sum(1)==1)&((raw>0).sum(1)>1)
    t[last]=np.minimum(.5,t[last]); t*=c.factor[:,None];t*=factor[:,None]
    t[:,c.cash]=1.-t.sum(1)
    k=c.blocks[0].k;t[:k]=c.original[:k];t[-1]=c.original[-1]
    assert t.min()>-1.e-10 and np.max(abs(t.sum(1)-1))<1.e-10
    if r=='E14':np.testing.assert_allclose(t,c.original,atol=1.e-12,rtol=0.)
    return t,truncated
def check(c,r,x,sc):
    ref=HOME.parent/'et55/out'
    source=pd.read_csv(ref/'accounts.csv',float_precision='round_trip')
    h=source[(source.market==c.m)&(source.model==r)&(source.group=='BASE')&(source.scenario==sc)&(source.year==2022)]
    assert len(h)==1
    s=D.stats(x)
    for k in ['cagr','mdd','worst','es5','vol','orders','stops','turnover','cost_pa']:
        assert abs(s[k]-h.iloc[0][k])<1.e-9,(c.m,r,sc,k,s[k],h.iloc[0][k])
    if sc=='base':
        refnav=pd.read_csv(ref/f'nav_{c.m}.csv',parse_dates=['date']).set_index('date')['BASE_'+r]
        assert c.days.equals(refnav.index)
        np.testing.assert_allclose(x.nav,refnav.values,atol=1.e-6,rtol=0.)
        reftr=pd.read_csv(ref/f'trades_{c.m}.csv',parse_dates=['date'])
        q=D.fills(x).drop(columns='price')
        h=reftr[(reftr.group=='BASE')&(reftr.model==r)][q.columns].reset_index(drop=True)
        pd.testing.assert_frame_equal(q,h,atol=1.e-7,rtol=0.)
def stats(x):
    st=D.stats(x);k=x.days.searchsorted('2022-01-01')
    v=x.nav[k:];high=np.maximum.accumulate(v)
    st['underwater']=np.max(np.arange(len(v))-np.maximum.accumulate(np.where(v==high,np.arange(len(v)),0)))
    st['fees']=x.fee[x.i>=k].sum();st['active_days']=(x.held[k:-1]>0).sum()
    return st
def run(job):
    m,r=job;c=D.setup(m)
    t,_=tape(c,r)
    d=np.full_like(c.dist,.055) if r=='UNICA' else c.dist
    rows=[];orders=[];paths={'date':c.days}
    for sc in SCENARIOS:
        x=D.simulate(c,t,d,sc)
        if r in ['UNICA','E14']:check(c,r,x,sc)
        row=dict(market=m,rule=r,scenario=sc,**stats(x))
        rows.append(row)
        f=D.fills(x).drop(columns=['price']);f['scenario']=sc
        orders.append(f)
        paths[sc]=x.nav
        if sc=='base':
            logs=D.monthly(x)
            first=c.blocks[0].k
            ref=pd.read_csv(HOME.parent/'et55/out'/f'nav_{m}.csv')['BASE_E14']
            np.testing.assert_allclose(x.nav[:first+1],ref.values[:first+1],atol=1.e-6,rtol=0.)
    pack(pd.DataFrame(paths),f'nav_{m}_{r}')
    pack(pd.concat(orders,ignore_index=True),f'orders_{m}_{r}')
    return rows,[dict(market=m,rule=r,month=mo,logret=lr,ret=np.expm1(lr)) for mo,lr in zip(MONTHS,logs)]
def placebo(job):
    m,i=job;c=D.setup(m)
    t,n=tape(c,'KOnly',i)
    x=D.simulate(c,t,c.dist,'base')
    return dict(market=m,rotation=i,truncated=n,**stats(x))
def main():
    start=time.monotonic()
    for m in MARKETS:D.setup(m)
    print('Contexts ready',flush=True)
    import multiprocessing as mp
    with ProcessPoolExecutor(5,mp_context=mp.get_context('fork')) as pool:
        a=list(pool.map(run,[(m,r) for r in RULES for m in MARKETS]))
        save([row for x,_ in a for row in x],'accounts')
        save([row for _,x in a for row in x],'months')
        print('216 accounts validated, 36 locked strategies and markets',flush=True)
        b=list(pool.map(placebo,[(m,i) for i in range(58) for m in MARKETS]))
        save(b,'rotations')
    print('174 rotations including 3 original calendars',flush=True)
if __name__=='__main__':main()
