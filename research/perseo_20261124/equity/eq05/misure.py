from conti import *
def run():
    data=np.load(tmp/'plans.npz')
    picks,w=data['picks'],data['weights']
    a=pd.read_csv(out/'campioni.csv')
    v=np.load(tmp/'conti.npz')['nav']
    assert len(a)==len(v)==756
    np.testing.assert_allclose(a.final,v[:,-1],atol=1e-6,rtol=0)
    sel=(v[:,m[1:]]/v[:,m[:-1]]-1)
    rng=np.random.default_rng(20261222)
    N=len(m)-1
    idx=((rng.integers(0,N,(10000,(N+2)//3,1))+np.arange(3))%N).reshape(10000,-1)[:,:N]
    def delta(x,y):
        a,b=np.log1p(x),np.log1p(y)
        diff=np.exp(a[idx].sum(axis=1)/years)-np.exp(b[idx].sum(axis=1)/years)
        d=a-b
        return dict(low=np.quantile(diff,.025),high=np.quantile(diff,.975),
              best=dates[m[d.argmax()]].strftime('%Y-%m'),worst=dates[m[d.argmin()]].strftime('%Y-%m'),
              relative=np.expm1(sum(d)),min_rel_loo=np.expm1(sum(d)-d.max()),max_rel_loo=np.expm1(sum(d)-d.min()))
    rows=[];criteria=[];aux=[];attribution=[];additional={}
    for sc,(bp,lag) in scenarios.items():
        def sample(tag):
            return a[(a.model==tag)&(a.scenario==sc)].sort_values('rep')
        for s,b in [(tag,'EQ02') for tag in models[1:]]+[(tag,tag+'_m') for tag in 'ABCD']:
            t,r=sample(s),sample(b)
            np.testing.assert_array_equal(t.rep,r.rep)
            t1=t.iloc[0];r1=r.iloc[0]
            dr=t1.cagr-r1.cagr;dd=r1.dd-t1.dd
            sub=t.iloc[1:].cagr.to_numpy()-r.iloc[1:].cagr.to_numpy()
            draw=r.iloc[1:].dd.to_numpy()-t.iloc[1:].dd.to_numpy()
            rows.append(dict(model=s,ref=b,scenario=sc,delta_cagr=dr,dd_saved=dd,delta_sharpe=t1.sharpe-r1.sharpe,
                y26=t1.y26-r1.y26,median_cagr=t.iloc[1:].cagr.median(),median_delta=np.median(sub),
                wins=(sub>1e-10).sum(),wins_dd=(draw>1e-10).sum(),median_dd_saved=np.median(draw),
                **delta(sel[t1.name],sel[r1.name])))
            if sc=='base' and b=='EQ02':
                tests=dict(dd=dd>=.05,cagr=dr>=-.03,sharpe=t1.sharpe>r1.sharpe,y26=t1.y26>r1.y26,
                           median_delta=np.median(sub)>=0)
                criteria.append(dict(model=s,**tests,count=sum(tests.values()),passed=all(tests.values())))
        for tag in ['B','D']:
            t=sample(tag).iloc[0]
            z=w[models.index(tag),0].sum(axis=1)
            past=np.r_[1.,np.cumsum(z)[:-1]/np.arange(1,len(z))]
            for key,ex in [('F70',np.full(N,.70)),('passato_'+tag,past),('pari_B',z)]:
                if tag=='D' and key!='passato_D':continue
                q=np.repeat(ex[:,None]/2,2,axis=1)
                row,nav,R,f=single(picks[0,0],q,bp,lag)
                aux.append(dict(model=key,scenario=sc,**row))
                additional[key+'_'+sc+'_nav']=nav
                additional[key+'_'+sc+'_fills']=f
                for compare in (['B','D'] if key=='F70' else [tag]):
                    z1=sample(compare).iloc[0]
                    attribution.append(dict(model=compare,ref=key,scenario=sc,delta_cagr=z1.cagr-row['cagr'],
                        dd_saved=row['dd']-z1.dd,delta_sharpe=z1.sharpe-row['sharpe'],
                        y26=z1.y26-row['y26'],**delta(sel[z1.name],R)))
    moves=[]
    for tag in ['A','C']:
        q=picks[models.index(tag),0]
        for j,(k,h) in enumerate(zip(plans,np.r_[plans[1:],m[-1]])):
            ref=set(picks[0,0,j]);chosen=set(q[j])
            if chosen==ref:continue
            rr=op[h]/op[k]-1
            base=rr[list(ref)].mean();y=rr[list(chosen)].mean()
            moves.append(dict(model=tag,plan=dates[k],end=dates[h],added=' '.join(sorted(names[list(chosen-ref)])),
                omitted=' '.join(sorted(names[list(ref-chosen)])),gross_ref=base,gross=y,delta=y-base))
    save(moves,'sostituzioni')
    save(rows,'differenze');save(criteria,'criteri');save(aux,'liquidita');save(attribution,'attribuzione')
    np.savez_compressed(tmp/'controlli.npz',**additional)
if __name__=='__main__':run()
