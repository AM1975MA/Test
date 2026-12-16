from pairs import *
def avg(x):return np.mean(x) if len(x) else np.nan
def br(p,y):return (p-y)**2
def summary(m):
    a=data(m);fm=pd.factorize(a.f)[0]
    pred=read('pred_'+m+'.csv');assert len(pred)==82
    ranks=pd.concat([read(p.name) for p in sorted(O.glob('ranks_'+m+'*.csv.gz'))],ignore_index=True)
    rows=[]
    for t,p in enumerate(a.p.itertuples()):
        if t<24:continue
        row=pred.iloc[t]
        assert row.month==p.month
        u=a.d.get_loc(p.date)
        g=features(a,a.c[u-64:u])
        y=returns(a,g.k,u,a.d.get_loc(p.end))
        fv=np.isfinite(y)
        okay=g.n>=30 and fv.mean()>=.9
        f=dict(market=m,month=p.month,n=g.n,observed=fv.sum(),coverage=fv.mean(),pairs=len(g.i),
               observed_pairs=fv.sum()*(fv.sum()-1)//2,usable=okay)
        if not okay:
            rows.append(f);continue
        rr=ranks[ranks.month==p.month]
        np.testing.assert_array_equal(rr.j,g.k)
        keep=fv[g.i]&fv[g.j]
        i,j=g.i[keep],g.j[keep]
        f['scored']=len(i)
        Y=.5+.5*np.sign(y[i]-y[j])
        assert len(Y)==f['observed_pairs']
        d=fm[g.k[i]]!=fm[g.k[j]]
        rep=np.isin(g.k,unique(g.k,a))
        both=rep[i]&rep[j]
        f['other_family']=int(d.sum());f['representative_pairs']=int(both.sum())
        f['hit_mom']=avg(gethit(g.X[keep,0],Y-.5))
        f['hit_raw']=avg(gethit(g.X[keep,5],Y-.5))
        f['br_half']=avg(br(.5,Y))
        f['ties']=int((Y==.5).sum())
        a0=key(g,p.fav,p.other)
        target=selected_return(a,p,[p.fav,p.other])
        f['holder']=100*target.mean()
        A=.5+.5*np.sign(target[0]-target[1]) if a0 is not None else np.nan
        f['y_fav']=A
        f['raw_holder']=gethit(row.freq,A-.5)
        for tag,n in [('base',5),('rel',6)]:
            b=np.array([row[tag+str(h)] for h in range(n)])
            est=probs(g,b)
            w=.5+wins(g,est-.5)
            np.testing.assert_allclose(w,rr[tag].values,rtol=0,atol=1.e-11)
            picks=[row[tag+'_a'],row[tag+'_b']]
            np.testing.assert_array_equal(g.names[top(g,w,2)],picks)
            score=est[keep];loss=br(score,Y)
            f['br_'+tag]=avg(loss)
            f['br_distinct_'+tag]=avg(loss[d])
            f['br_one_'+tag]=avg(loss[both])
            f['hit_'+tag]=avg(gethit(score-.5,Y-.5))
            f['ic_'+tag]=np.corrcoef(rankdata(w[fv]),rankdata(y[fv]))[0,1]
            f['top_'+tag]=100*selected_return(a,p,picks).mean()
            f['br_holder_'+tag]=br(row[tag+'_fav'],A)
            f['hit_holder_'+tag]=gethit(row[tag+'_fav']-.5,A-.5)
        f['changed']=set([row.rel_a,row.rel_b])!=set([row.base_a,row.base_b])
        f['b_gain']=f['br_base']-f['br_rel']
        f['half_gain']=f['br_half']-f['br_rel']
        f['d_gain']=f['br_distinct_base']-f['br_distinct_rel']
        f['one_gain']=f['br_one_base']-f['br_one_rel']
        f['ret_gain']=f['top_rel']-f['top_base']
        f['to_et35']=f['top_rel']-f['holder']
        y3=f['raw_holder']
        f['br30']=br(row.p30,y3);f['br31']=br(row.p31,y3);f['br3mean']=br(row.hist3,y3)
        f['gain3']=f['br30']-f['br31']
        y4=pair_y(a,p,row)
        f['y4']=y4
        for z in ['40','41','42']:f['br'+z]=br(row['p'+z],y4)
        f['gain41']=f['br40']-f['br41']
        f['gain42']=f['br41']-f['br42']
        f['sd']=row.sd;f['confirmation']=row.confirmation;f['same_pair']=row.same_pair
        rows.append(f)
    save(rows,'months_'+m+'.csv')
def combine():
    z=pd.concat([read('months_'+m+'.csv') for m in M],ignore_index=True)
    out=[];extra=[]
    for m,g in z[z.usable].groupby('market'):
        f=g.dropna(subset=['ret_gain'])
        h=g.dropna(subset=['br_holder_rel'])
        rec=dict(market=m,months=len(g),pairs=g.scored.sum(),nmedian=g.n.median(),
             eligible_min=g.n.min(),eligible_max=g.n.max(),avail=g.observed.sum(),
             holders=len(h),top_m=len(f),changed=f.changed.sum(),diff=f.ret_gain.mean(),
             trim=f.ret_gain.sort_values().iloc[:-3].mean(),rel_vs_et35=f.to_et35.mean(),
             beats=(f.ret_gain>0).sum(),losses=(f.ret_gain<0).sum())
        for field in ['br_base','br_rel','br_half','b_gain','half_gain','d_gain','one_gain','hit_base','hit_rel','hit_mom','hit_raw','ic_base','ic_rel','br_holder_base','br_holder_rel','hit_holder_base','hit_holder_rel','raw_holder']:
            rec[field]=g[field].mean()
        out.append(rec)
        a=g.dropna(subset=['gain3']);b=g.dropna(subset=['gain42','gain41'])
        extra.append(dict(market=m,n3=len(a),n4=len(b),**{s:a[s].mean() for s in ['br30','br31','gain3','br3mean']},
                    **{s:b[s].mean() for s in ['br40','br41','br42','gain41','gain42','sd','confirmation','same_pair']}))
    save(out,'summary02.csv');save(extra,'summary34.csv')
def inference():
    z=pd.concat([read('months_'+m+'.csv') for m in M],ignore_index=True)
    a=read('months01.csv')
    a=a[a.usable&(a['mode']=='full')]
    allcols={
      'FI01':{m+'_'+q+'_'+str(h):a[(a.market==m)&(a.h==h)].set_index('month')[q] for m in M for h in [6,1] for q in ['W','WL']}}
    for fam,fields in [('FI02',['b_gain','half_gain']),('FI03',['gain3']),('FI04',['gain41','gain42'])]:
        allcols[fam]={m+'_'+q:z[z.market==m].set_index('month')[q] for m in M for q in fields}
    rows=[];obs=[]
    for name,cols in allcols.items():
        table=pd.DataFrame(cols).reindex(MONTH[24:].astype(str))
        valid=table.notna().all(axis=1).to_numpy()
        obs.append(pd.DataFrame(dict(family=name,month=table.index,common=valid)))
        point=table.loc[valid].mean().values
        n=len(table);v=table.fillna(0).to_numpy()*valid[:,None]
        assert valid.sum()>=24
        for b in [6,3,12]:
            rng=np.random.default_rng(20261212)
            idx=(rng.integers(n,size=(12000,(n+b-1)//b,1))+np.arange(b))%n
            idx=idx.reshape(12000,-1)[:,:n]
            N=valid[idx].sum(1)
            assert N.min()>0
            boot=v[idx].sum(axis=1)/N[:,None]
            sd=boot.std(axis=0,ddof=1);assert sd.min()>0
            maximum=np.abs((boot-point)/sd).max(axis=1)
            for lvl in [.95,.9875]:
                width=np.quantile(maximum,lvl)*sd
                for pos,key0 in enumerate(table):
                    x=table[key0].dropna()
                    w=table.loc[valid,key0]
                    rows.append(dict(family=name,key=key0,block=b,confidence=lvl,n=len(x),
                        own=x.mean(),trim_own=x.sort_values()[:-3].mean(),common=len(w),point=point[pos],
                        low=point[pos]-width[pos],high=point[pos]+width[pos],trim_common=w.sort_values()[:-3].mean(),
                        positive=(w>0).sum(),best=w.idxmax(),worst=w.idxmin(),first_nonpositive=next(iter(w[w<=0].index),'')))
    save(rows,'bands.csv');save(pd.concat(obs),'intersection.csv')
if __name__=='__main__':
    import sys
    if sys.argv[1]=='all':
        combine();inference()
    else:summary(sys.argv[1])
