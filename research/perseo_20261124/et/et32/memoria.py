"""ET34-C. Identify path memory and apply the same monitoring to each fixed preference."""
from simula import *
def inspect_market(m):
    c=load_m(m)
    def trails(n):
        ctx=copy.copy(c)
        ids=np.column_stack([c.original_ids,np.full(c.n,c.cash,int)])
        ids[c.first:]=np.where(np.arange(3)[None,:]<n,c.legdays,c.cash)
        ctx.ids=ids;ctx.c=NS(tape=c.original,start=c.start)
        ctx.review=np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]|(np.arange(c.n)%5==0)
        return et.trail(ctx,True),ctx.review
    single,rs=trails(1);pair,rp=trails(2)
    a=allowed(c,np.ones(len(c.blocks),int))
    b=allowed(c,np.full(len(c.blocks),2))
    changes=[];stats_rows=[]
    for off in np.where(a[:-1,0]!=b[:-1,0])[0]:
        k=c.first+off;f=c.legdays[off,0];i=off;j=off
        while i>0 and f in c.legdays[i-1,:2]: i-=1
        while j>0 and f==c.legdays[j-1,0]: j-=1
        changes.append(dict(market=m,date=c.days[k],fav=c.q['tickers'][f],
            watched_pair=c.days[c.first+i],watched_solo=c.days[c.first+j],basis_pair=pair.basis[k,f],
            basis_solo=single.basis[k,f],peak_pair=pair.peak[k,f],peak_solo=single.peak[k,f],width=c.width[k,f],
            prev=c.prev[k,f],pair_break=pair.broken[k,f],solo_break=single.broken[k,f],
            review_pair=rp[k],review_solo=rs[k],allow_pair=b[off,0],allow_solo=a[off,0]))
    for y in [2022,2024]:
        for rule in (['Solo','90_10','E14'] if y==2022 else ['Solo','90_10','E14','Margine']):
            p=policy(m,y,rule)
            native=target(c,p)
            # Impose the same two-name monitoring regardless of actual first and second weights.
            # A zero-weight companion does not trigger a 50% ceiling in 'memoria'.
            common=target(c,p,mask=b)
            assert np.allclose(native[:c.bound[(y-2022)*12]],common[:c.bound[(y-2022)*12]])
            # Also impose ceiling on a single-name plan when the unwaged partner is suspended.
            same=common.copy()
            ix=np.arange(c.first,c.n-1);j=c.legdays[:-1,0]
            clip=(~b[:-1,1])&(same[ix,j]>.5*c.factor[ix])
            r=ix[clip];s=j[clip]
            same[r,c.cash]+=same[r,s]-.5*c.factor[r]
            same[r,s]=.5*c.factor[r]
            for mode,t in [('nativo',native),('memoria',common),('memoria50',same)]:
                assert np.allclose(t.sum(1),1) and t.min()>=-1.e-10
                for sc in (['base'] if y==2022 else SC):
                    x=simulate(c,t,c.dist,sc)
                    stats_rows.append(dict(market=m,start=y,rule=rule,mode=mode,scenario=sc,
                        days_changed=(abs(native-t).max(axis=1)>1.e-9).sum(),**stats(x,y)))
    return changes,stats_rows
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        a=list(pool.map(inspect_market,M))
    save(sum([x[0] for x in a],[]),'memoria')
    result=pd.DataFrame(sum([x[1] for x in a],[]))
    key=['market','start','rule','scenario']
    v=get('conti').set_index(key)
    for r in result.itertuples():
        if r.mode=='nativo' or r.rule in ('90_10','E14'):
            x=v.loc[(r.market,r.start,r.rule,r.scenario)]
            assert abs(x.cagr-r.cagr)+abs(x.mdd-r.mdd)<1e-10
    save(result,'comune')

