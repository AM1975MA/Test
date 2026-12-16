"""Recover identifiers aligned exactly with archived M5 arrays. No future inputs in scoring."""
from common59 import *
import extract55 as ex
b=ex.b
def extract(k):
    m='EU' if k.isdigit() else k
    b.ROOT=OLD/k
    b.metadata=ex.orig if k!='191' else lambda m:pd.concat([ex.orig(m),catalog()[['family','isin']]])
    name_map={}
    env=dict(vars(b),name_map=name_map)
    src=inspect.getsource(b.extract)
    assert src.count('training.append(')==1
    exec(src.replace('training.append(', 'name_map[dt]=names[ids[good]].to_numpy();training.append('),env)
    v=env['extract'](m,b.END)
    old=pd.read_pickle(OLD/k/'origin.pkl')
    assert len(v[5])==len(old[5])==len(name_map)
    for a,c in zip(v[5],old[5]):
        assert a[:4]==c[:4]
        for x,y in zip(a[4:],c[4:]):np.testing.assert_array_equal(x,y)
    with (TMP/(k+'.ids')).open('wb') as f:pickle.dump(name_map,f,protocol=5)
def match():
    eu=pd.read_csv(P/'et46/out/eu_universe.csv').query('in_base').set_index('symbol')['isin']
    ids=pd.concat([eu,catalog()['isin']])
    tr=pd.Index(np.load(R/'corrette/TR.npz')['names'])
    assert len(ids)==191 and ids.is_unique and tr.is_unique and ids.notna().all()
    z=ids.rename('isin').to_frame();z['added']=z.index.isin(ADD);z['in_TR']=z['isin'].isin(tr)
    z['symbol']=z.index
    zz=pd.read_csv(R/'project/u69/FAMIGLIE.csv')
    usa=zz[zz.market.eq('USA')].set_index('ticker')['isin'].reindex(np.load(R/'corrette/USA.npz')['names'])
    print('USA mapped',usa.notna().sum(),len(usa),'TR',len(tr))
    print(z.groupby('added').in_TR.agg(['sum','size']))
    names=pd.read_pickle(TMP/'TR.ids')
    v=pd.read_pickle(OLD/'TR/origin.pkl');log=[];cross=[]
    for n in ('159','191'):
        e=pd.read_pickle(TMP/(n+'.ids'))
        eu_t={r[1]:r for r in pd.read_pickle(OLD/n/'origin.pkl')[5]}
        marked=[]
        for r in v[5]:
            _,dt,end,_,X,y,_=r
            keep=np.zeros(len(y),bool);same_date=0;eq=0;eqx=0;add=0;n_e=0
            if dt in e:
                et=eu_t[dt];n_e=len(et[5]);ei=ids.loc[e[dt]];ix=pd.Index(names[dt]).get_indexer(ei)
                same_date=int((ix>=0).sum())
                if end==et[2]:
                    for i in np.flatnonzero(ix>=0):
                        j=ix[i];keep[j]=True
                        delta=abs(et[5][i]-y[j]);zero=delta<=1.e-10
                        xf=np.allclose(et[4][i],X[j],rtol=0,atol=1.e-10)
                        eq+=int(zero);eqx+=int(xf);add+=int(e[dt][i] in ADD)
                        cross.append((n,dt,end,ei.iloc[i],e[dt][i],delta,zero,xf))
            k=min(int(keep.sum()),int((~keep).sum()),len(y)-10)
            log.append(dict(eu=n,date=dt,maturity=end,n_tr=len(y),n_eu_on_tr_date=n_e,same_start=same_date,matched=keep.sum(),same_y=eq,same_features=eqx,added=add,removed=k))
            marked.append((keep,k))
    log=pd.DataFrame(log)
    save59(log,'origins');save59(z.reset_index(drop=True),'catalog')
    t=pd.DataFrame(cross,columns=['eu','date','maturity','isin','ticker','abs_diff','same_y','same_features'])
    save59(t.groupby(['eu','isin','ticker']).agg(n=('date','size'),first=('date','min'),last=('date','max'),equal_y=('same_y','sum'),equal_x=('same_features','sum'),mean_delta=('abs_diff','mean'),max_delta=('abs_diff','max')).reset_index(),'matched_etfs')
    print(log.groupby('eu').sum(numeric_only=True).T)
    for test in TESTS:
        root=TMP/test
        for d in ('TR','191'):(root/d).mkdir(exist_ok=True,parents=True)
        for link,src in [('191/origin.pkl','191/origin.pkl'),('USA','USA'),('191/m2_work','191/m2_work')]:
            if not (root/link).exists():(root/link).symlink_to(OLD/src)
        rng=np.random.default_rng(591216+TESTS.index(test))
        rows=[];stats=v[0].copy()
        cols=[k+str(j) for k,n in [('s',25),('r',5),('q',5)] for j in range(n)]+['n']
        arr=stats[cols].values.copy()
        for i,(r,(same,k)) in enumerate(zip(v[5],marked)):
            if not k:rows.append(r);continue
            drop=np.flatnonzero(same)[:k] if test=='CLEAN' else rng.choice(np.flatnonzero(~same),k,replace=False)
            keep=np.ones(len(same),bool);keep[drop]=False
            assert np.all(same[drop]==(test=='CLEAN'))
            x,y,h=[a[keep] for a in r[4:]]
            rows.append((*r[:4],x,y,h))
            S,L,Q,n=b.stats(x,y);arr[i]=np.r_[S.ravel(),L,Q,n]
        stats[cols]=arr;stats['n']=stats.n.astype(int)
        assert len(rows)==len(v[5]) and stats.n.min()>=10
        with (root/'TR/origin.pkl').open('wb') as f:pickle.dump((stats,*v[1:5],rows,*v[6:]),f,protocol=5)
if __name__=='__main__':
    if sys.argv[1]=='match':match()
    else:extract(sys.argv[1])
