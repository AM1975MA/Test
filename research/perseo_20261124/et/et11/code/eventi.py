from conto11 import *
@lru_cache(maxsize=3)
def base(m,sc):
    return scenario('D2',m,'ET07',sc)
def occasions(m,sc):
    z=base(m,sc);c=z.c;q=z.q;d=z.d
    qty=z.a['quantity'].copy()
    f=z.f[z.f.kind=='STOP']
    ii=c.days.get_indexer(f.date);jj=pd.Index(q['tickers']).get_indexer(f.ticker)
    np.add.at(qty,(ii,jj),-f.notional/f.price)
    low=np.where(q['low_observed'],np.minimum(q['O'],q['L']),q['O'])
    take=(qty>1.e-8)&q['observed']&(low<=q['PC']*.945)
    take[:c.start]=False;take[-1]=False;take[:,-2:]=False
    k,j=np.where(take);h=(k,j)
    p=q['PC'][h];o=q['O'][h];l=low[h]
    how=np.select([d[h]<=.055,o<=p*(1-d[h])],['protected','gap'],default='eligible')
    tight=np.minimum(o,.945*p)
    a=pd.DataFrame(dict(market=m,scenario=sc,k=k,j=j,date=c.days[k],ticker=q['tickers'][j],why=how,
         opening=o,low=l,previous=p,dist=d[h],sigma=c.sig[h],price=tight,plan_weight=z.t[h],actual_weight=qty[h]*o/z.nav[k]))
    for r in ['F8','Budget']:
        alt=scenario('D2',m,r,sc)
        a[r+'_dist']=alt.d[h]
        a[r]=(alt.d[h]<d[h])&(l<=p*(1-alt.d[h]))&(how=='eligible')
    for num in (5,21):
        u=np.minimum(k+num,len(c.days)-1)
        a['ret'+str(num)]=np.where((k+num<len(c.days))&q['observed'][u,j],q['O'][u,j]/tight-1,np.nan)
    a['persistence']=np.where((a.sigma>0)&np.isfinite(a.ret5+a.ret21),((a.ret5<=-a.sigma)&(a.ret21<=-a.sigma)).astype(float),np.nan)
    return a
def simulate_one(row):
    m,sc,k,j,delta=row
    z=base(m,sc)
    x=scenario('D2',m,'ET07',sc,edit=(k,j,delta))
    assert np.max(abs(x.nav[:k+1]-z.nav[:k+1]))<1.e-7 and any(s['signal_index']==k and s['ticker']==z.q['tickers'][j] for s in x.st)
    a=dict(market=m,scenario=sc,k=k,j=j,bar=delta,error=x.err)
    for h in (1,5,21):
        if k+h<len(x.nav):
            a['delta'+str(h)]=(x.nav[k+h]-z.nav[k+h])/z.nav[k]
            a['saved'+str(h)]=(min(x.nav[k:k+h+1])-min(z.nav[k:k+h+1]))/z.nav[k]
    return a
def main():
    a=pd.concat([occasions(m,s) for m,s in product(MARKETS,CASES)],ignore_index=True)
    save(a,'occasioni.csv')
    b=a[a.why=='eligible'].copy()
    keys=['market','scenario','k','j']
    jobs=[(*u,.055) for u in b[keys].itertuples(index=False,name=None)]
    jobs+=[tuple(u) for u in b.loc[b.Budget&(b.Budget_dist>.055),keys+['Budget_dist']].itertuples(index=False,name=None)]
    print(len(jobs),'simulazioni appaiate',flush=True)
    with ProcessPoolExecutor(max_workers=5) as pool:
        out=pd.DataFrame(pool.map(simulate_one,jobs,chunksize=9))
    save(out,'ripetizioni.csv')
    cols=['delta1','delta5','delta21','saved1','saved5','saved21']
    d=b.merge(out[out.bar.eq(.055)][keys+cols],on=keys,validate='1:1')
    sel=d.loc[d.Budget,keys+['Budget_dist']].rename(columns={'Budget_dist':'bar'})
    z=sel.merge(out,on=keys+['bar'],validate='1:1')
    assert len(z)==len(sel)
    d=d.merge(z[keys+cols],on=keys,how='left',suffixes=['','_B'],validate='1:1')
    save(d,'dettaglio_eventi.csv')
    rows=[];rng=np.random.default_rng(20261214)
    for sc in CASES:
        for zone in ['All']+MARKETS:
            t=d[(d.scenario==sc)&(d.saved5.notna())&((zone=='All')|(d.market==zone))]
            for r in ['UNICA','F8','Budget']:
                flag=t[r] if r!='UNICA' else np.ones(len(t),bool)
                pick=t.loc[flag]
                ending='_B' if r=='Budget' else ''
                benefit=pick['saved5'+ending];cash=pick['delta5'+ending]
                a=dict(scenario=sc,market=zone,rule=r,n=len(t),selected=len(pick),persistent=t.persistence.sum(),observed=t.persistence.count(),hits=pick.persistence.sum(),good=(benefit>1.e-12).sum(),bad=(benefit< -1.e-12).sum(),
                    protection=benefit.mean(),saldo=cash.mean(),share=benefit.sum()/t.saved5.clip(lower=0).sum() if t.saved5.max()>0 else np.nan,
                    favorable=cash.clip(lower=0).sum(),harm=-cash.clip(upper=0).sum())
                if r=='F8' and len(pick):
                    dist=np.zeros(20000)
                    for m,sub in t.groupby('market'):
                        count=(pick.market==m).sum()
                        if not count:continue
                        ix=rng.random((len(dist),len(sub))).argsort(axis=1)[:,:count]
                        dist+=sub.saved5.values[ix].sum(axis=1)
                    a['random']=dist.mean()/len(pick)
                    a['frac_ge']=(dist>=benefit.sum()-1.e-12).mean()
                rows.append(a)
    save(pd.DataFrame(rows),'protezione.csv')
    print('ok')
if __name__=='__main__':main()
