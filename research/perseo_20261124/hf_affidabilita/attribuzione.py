"""HF03B. Attribute interactions to the 13 discordant decisions using all subsets."""
from previsioni import *
from conto03 import Run,load_signals,c
from concurrent.futures import ProcessPoolExecutor
from math import comb

def market(m):
    s=load_signals('results/segnali.csv')
    r=Run(m,s)
    d=r.v
    active=d.pari_toto.ne(d.pari_price)&r.valid
    dates=d.index[active]
    n=len(dates)
    assert n==dict(USA=6,EU=5,TR=2)[m]
    all_bits=(1<<n)-1
    remove=sum(1<<j for j,t in enumerate(dates) if d.pari_price.at[t])
    add=all_bits^remove
    audit=[]
    ref=pd.read_csv('results/conto_metriche.csv')
    old=ref.query('scenario=="base" and period=="main" and market==@m').set_index('arm')
    for mask in range(1<<n):
        flag=d.pari_price.copy()
        for j,t in enumerate(dates):
            if mask&(1<<j):flag.at[t]=d.pari_toto.at[t]
        out=r.simulate('pari_toto','base',flag)
        nav=out['nav']
        stats=c.summary(nav.loc[B:])
        price=pd.DataFrame(out['q']['O'],index=nav.index,columns=out['q']['tickers'])
        rec=c.reconcile(price,out['fills'],15)
        err=float(np.max(abs(rec['nav']-nav.to_numpy())))
        assert err<1.e-7
        if mask in (0,all_bits):
            name='pari_price' if not mask else 'pari_toto'
            for k in ('cagr','maxdd','final'):
                assert abs(stats[k]-old.at[name,k])<1e-7
        audit.append(dict(market=m,mask=mask,n=n,changes=int(flag.sum()),cagr=stats['cagr'],maxdd=stats['maxdd'],
                          final=stats['final'],max_nav_error=err,only_cancels=mask==remove,only_additions=mask==add))
    v=np.array([row['cagr'] for row in audit])
    contributions=[]
    for j,t in enumerate(dates):
        bit=1<<j
        value=sum((v[i+bit]-v[i])/(n*comb(n-1,i.bit_count())) for i in range(1<<n) if (i&bit)==0)
        contributions.append(dict(market=m,date=t,bit=bit,prior=bool(d.pari_price.at[t]),new=bool(d.pari_toto.at[t]),
                     shapley=value,isolated=v[bit]-v[0],last=v[-1]-v[all_bits^bit],
                     delta_without=v[all_bits^bit]-v[0],vs_unica_without=v[all_bits^bit]-old.at['UNICA','cagr']))
    assert abs(sum(x['shapley'] for x in contributions)-(v[-1]-v[0]))<1e-11
    best=sorted(contributions,key=lambda a:a['shapley'],reverse=True)
    without=all_bits^sum(z['bit'] for z in best[:3])
    table=dict(market=m,n=n,cancels=remove.bit_count(),additions=add.bit_count(),unica=old.at['UNICA','cagr'],
        price=v[0],toto=v[-1],delta=v[-1]-v[0],cancel_only=v[remove]-v[0],add_only=v[add]-v[0],
        cancels_vs_unica=v[remove]-old.at['UNICA','cagr'],no_best=v[all_bits^best[0]['bit']]-v[0],
        min_omission=min(x['delta_without'] for x in contributions),
        no_best_three=(v[without]-v[0]) if n>=3 else np.nan,best_date=best[0]['date'])
    return pd.DataFrame(audit),pd.DataFrame(contributions),pd.DataFrame([table])

if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        a,b,d=[pd.concat(v,ignore_index=True) for v in zip(*pool.map(market,M))]
    save(a,'B_sottoinsiemi',False)
    save(b,'B_contributi',False)
    save(d,'B_sintesi_pesi',False)
    print(d.round(6).to_string(index=False))
