"""Apply archived M6 and F7 to the refitted daily scores."""
from u55 import *
sys.path[:0]=[str(R),str(DEP/'M6')]
import regenerate_f7 as gen
import m6
import prova
syn=gen.syn
def mfit(q):
    z=q.copy();z['month']=z.date.dt.to_period('M');z['pr']=np.nan;z['pd']=np.nan;co=[]
    for month,cur in z.groupby('month',sort=True):
        t=z[z.end.lt(month.start_time)&z.y.notna()&z.dd.notna()]
        if t.month.nunique()<12:continue
        # Identical weighting to m6.fit, vectorised.
        w=1/t.groupby(['month','market','date']).a.transform('size')
        w/=t.groupby(['month','market']).date.transform('nunique')*t.groupby('month').market.transform('nunique')
        w=w.values/w.sum()
        assert t.end.max()<month.start_time
        for f,target,scale,dst in [(m6.RF,'y',.04,'pr'),(m6.DF,'dd',.1,'pd')]:
            x=t[f].to_numpy(); yy=t[target].to_numpy()/scale
            b=np.linalg.solve(x.T@(x*w[:,None])+m6.LAMBDA*np.eye(len(f)),x.T@(w*yy))
            z.loc[cur.index,dst]=(cur[f].to_numpy()@b)*scale
            co.append(dict(month=str(month),objective=target,n_train=len(t),n_months=t.month.nunique(),max_maturity=str(t.end.max().date()),**dict(zip(f,b))))
    return z.drop(columns='month'),pd.DataFrame(co)
def run(n):
    base_id=n.lstrip('D')
    loc=W/base_id/'m2_work/corrette'
    for m in ['TR','USA']:
        if not (loc/(m+'.npz')).exists():(loc/(m+'.npz')).symlink_to(R/'corrette'/(m+'.npz'))
    syn.CACHE=gen.native.CACHE=loc
    m6.ROOT=R
    m6.parents=lambda cut:pd.read_pickle(W/n/'scores.pkl')
    def prices(m,cut):
        a=np.load(loc/(m+'.npz'));dt=pd.DatetimeIndex(a['dates'])
        return pd.DataFrame(a['open'],index=dt,columns=a['names']).loc[:cut]
    m6.prices=prices
    meta=prova.metadata
    if base_id!='159':
        ext=catalog().iloc[:int(base_id)-159]
        prova.metadata=lambda m:meta(m) if m!='EU' else pd.concat([meta(m),ext[['family','isin']]])
        syn.market.metadata=prova.metadata  # also expose new families to the original U76 reserve test
    raw,opp,cov,cand=m6.build();q,coef=mfit(raw)
    save(coef,'pair_fit_'+n);save(cov,'coverage_'+n)
    q.reindex(sorted(q.columns),axis=1).to_csv(W/n/'pairs.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.14g')
    if n=='159':
        ref=syn.source();key=['market','date','a','b','active','UNION']
        pd.testing.assert_frame_equal(q[key],ref[key])
        for k in ['pr','pd','y','dd']:
            print('M6 replica',k,(q[k]-ref[k]).abs().max())
            np.testing.assert_allclose(q[k],ref[k],atol=1.e-10,rtol=0,equal_nan=True)
    p=syn.calibrate(syn.proposals(q));plans,dec=syn.choose(p)
    for cut in [m6.CUT,m6.CUT2]:
        pref=raw[raw.date<=cut].copy();pref.loc[pref.end>cut,['y','dd']]=np.nan
        f,_=mfit(pref);v=syn.calibrate(syn.proposals(f,cut))
        cols=['date','market','a','b','kind','pred','mean','prob','calibrated']
        pd.testing.assert_frame_equal(v[cols],p.loc[p.date<=cut,cols].reset_index(drop=True),atol=1.e-10,rtol=0)
    save(p[p.kind=='DD0'],'proposals_'+n)
    rows=[]
    for m in gen.native.M:
        base,op,cl=gen.native.reconstruct(m)
        b,g=syn.native_variants(m,{'F7':plans[m]['CAL_MEAN_DD0']},base,op,cl)
        old=pd.read_csv(R/'plans'/f'{m}_F7.csv',parse_dates=['date','known']).set_index('date')
        if n=='159':pd.testing.assert_frame_equal(b['F7'][old.columns],old,check_dtype=False,atol=1.e-10,rtol=1.e-10)
        h=dec[(dec.market==m)&(dec.arm=='CAL_MEAN_DD0')].set_index('date').copy()
        h=h.rename(columns={'a':'proposed_a','b':'proposed_b'})
        h[['a','b']]=b['F7'][['a','b']];h[['old_a','old_b']]=old[['a','b']]
        h[['anchor_a','anchor_b']]=base[['a','b']]
        h['changed']=(b['F7'][['a','b']].fillna('')!=old[['a','b']].fillna('')).any(axis=1)
        if len(g):h['guard']=g.groupby('date').status.last()
        print(m,h[['proposal','calibrated','accepted','changed']].sum().to_dict())
        rows.append(h.reset_index())
    save(pd.concat(rows,ignore_index=True),'plans_'+n)
if __name__=='__main__':run(sys.argv[1])
