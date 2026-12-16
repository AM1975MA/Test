from pairs import *
def form():
    check()
    rows=[];ranks=[]
    for m in M:
        a=data(m)
        for t,p in enumerate(a.p.itertuples()):
            if t<24:continue
            u=a.d.get_loc(p.date)
            g=features(a,a.c[u-64:u])
            if g.n<30:continue
            pts=np.rint((1+wins(g,np.sign(g.X[:,5])))*(g.n-1)).astype(int)
            assert pts.sum()==g.n*(g.n-1)
            ranks.append(pd.DataFrame(dict(market=m,month=p.month,j=g.k,double_points=pts)))
            left,right=top(g,pts,2)
            v,w=top(g,g.z[:,0],2)
            k=key(g,p.fav,p.other)
            code=lambda h: np.nan if k is None else k[1]*np.sign(g.X[k[0],h])
            rows.append(dict(market=m,month=p.month,n=g.n,da=g.names[left],db=g.names[right],
                     ma=g.names[v],mb=g.names[w],fav=p.fav,other=p.other,direct=code(5),momentum=code(0)))
    save(rows,'direct_lock.csv')
    save(pd.concat(ranks),'votes.csv.gz')
def result():
    z=read('direct_lock.csv')
    out=[];info=[]
    for m in M:
        a=data(m);P=a.p.set_index('month')
        pred=read('pred_'+m+'.csv').set_index('month')
        score=read('months_'+m+'.csv').set_index('month')
        for d in z[z.market==m].itertuples():
            p=P.loc[d.month];r=score.loc[d.month];f=pred.loc[d.month]
            assert d.n==r.n
            assert np.isnan(d.direct) or d.direct==np.sign(f.freq)
            info.append(dict(market=m,month=d.month,usable=r.usable,
                model_change=set([f.base_a,f.base_b])!=set([f.rel_a,f.rel_b]),scored_model=np.isfinite(r.ret_gain),
                vote_change=set([d.da,d.db])!=set([d.ma,d.mb]),has_both=np.isfinite(d.direct)))
            if not r.usable:continue
            x,y=100*selected_return(a,p,[p.fav,p.other])
            D=100*selected_return(a,p,[d.da,d.db]).mean()
            V=100*selected_return(a,p,[d.ma,d.mb]).mean()
            diff=x-y
            hd=gethit(d.direct,diff);hm=gethit(d.momentum,diff)
            h0=gethit(1,diff) if np.isfinite(d.direct) else np.nan
            if np.isfinite(hd):assert abs(hd-r.raw_holder)<1.e-10
            out.append(dict(market=m,month=d.month,hit=hd,mom=hm,fav=h0,
                 direct_minus_fav=hd-h0,direct_minus_mom=hd-hm,
                 tilt_minus_fav=.5*(d.direct-1)*diff,tilt_minus_mom=.5*(d.direct-d.momentum)*diff,
                 opposite=d.direct*d.momentum==-1,tied=d.direct==0,
                 top_vote=D,top_mom=V,top_et35=(x+y)/2,top_rel=r.top_rel))
    save(info,'decisions.csv')
    save(out,'direct_months.csv')
    frame=pd.DataFrame(out)
    report=[]
    for m,x in frame.groupby('market'):
        a=x.dropna(subset=['hit','mom','fav'])
        z=a[a.opposite]
        report.append(dict(market=m,n=len(a),ties=a.tied.sum(),hit=a.hit.mean(),mom=a.mom.mean(),fav=a.fav.mean(),
            vs_mom=a.tilt_minus_mom.mean(),vs_fav=a.tilt_minus_fav.mean(),
            trim_vs_fav=a.tilt_minus_fav.sort_values()[:-3].mean(),trim_vs_mom=a.tilt_minus_mom.sort_values()[:-3].mean(),
            opposite=len(z),wins=z.hit.sum(),losses=len(z)-z.hit.sum()))
    save(report,'direct_summary.csv')
    reports=[]
    for m,x in frame.groupby('market'):
        for scope,y in [('observed',x),('both_in',x.dropna(subset=['hit']))]:
            for u,v in [('vote','mom'),('vote','et35'),('mom','et35'),('rel','et35')]:
                at=y.dropna(subset=['top_vote','top_mom','top_et35']) if u!='rel' else y.dropna(subset=['top_rel','top_et35'])
                diff=at['top_'+u]-at['top_'+v]
                reports.append(dict(market=m,scope=scope,contrast=u+'-'+v,n=len(diff),mean=diff.mean(),trim=diff.sort_values()[:-3].mean()))
    save(reports,'head.csv')
    tab=frame.pivot(index='month',columns='market',values=['direct_minus_fav','direct_minus_mom']).reindex(MONTH[24:].astype(str))
    valid=tab.notna().all(axis=1).to_numpy();assert valid.sum()>=24
    n=len(tab);point=tab[valid].mean().values;v=tab.fillna(0).to_numpy()*valid[:,None]
    rows=[]
    for b in [6,3,12]:
        rng=np.random.default_rng(20261212)
        idx=(rng.integers(n,size=(12000,(n+b-1)//b,1))+np.arange(b))%n
        idx=idx.reshape(12000,-1)[:,:n]
        boot=v[idx].sum(1)/valid[idx].sum(1)[:,None]
        sd=boot.std(0,ddof=1);assert sd.min()>0
        w=np.quantile((np.abs(boot-point)/sd).max(axis=1),.95)*sd
        for k,(field,m) in enumerate(tab.columns):
            rows.append(dict(market=m,against=field,block=b,n=valid.sum(),point=point[k],low=point[k]-w[k],high=point[k]+w[k]))
    save(rows,'direct_bands.csv')
if __name__=='__main__':
    import sys
    {'form':form,'score':result}[sys.argv[1]]()
