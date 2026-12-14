from stima import *
from valuta import stats
def extra(seed):
    t,cuts=dati('M');b=tables()[0];x=b['R1'].copy();rng=np.random.default_rng(seed)
    for _,g in rose().groupby(G):
        k=g.index[x[g.index,-1]==0]
        x[k,-2]=rng.permutation(x[k,-2])
    assert np.array_equal(x[:,-1],b['R1'][:,-1])
    v=pd.DataFrame(index=np.arange(len(x)),columns=['Q','R1','Placebo'],dtype=float)
    for key,u in zip(v.columns,[b['Q'],b['R1'],x]):
        for i,j,w,y,info in cuts:v.loc[j,key]=pred(u[i],u[j],y,w,seed)[0]
    return t.join(v).assign(seed=seed)
def main():
    tables();dati('M')
    with ProcessPoolExecutor(max_workers=6) as pool:
        a=pd.concat(list(pool.map(extra,range(21001,21013))),ignore_index=True)
    save(a,'semi_extra.csv.gz')
    com=pd.read_csv(D/'mesi.csv').month
    f=a[a.date.dt.strftime('%Y-%m').isin(com)&a.valid&(a.position>0)]
    keys=['Q','R1','Placebo']
    avg=f.groupby(K+['ret'])[keys].mean().reset_index().assign(seed=0)
    out=[]
    for (m,seed),g in pd.concat([f,avg]).groupby(['market','seed']):
        assert len(g)==430
        s=stats(g,keys,dict(market=m,seed=seed));s['gain']=s.accuracy-s.accuracy.iloc[0];s['gain_placebo']=s.accuracy-s.accuracy.iloc[-1];s['diff_placebo']=s.br.iloc[-1]-s.br
        out.append(s)
    r=pd.concat(out);save(r,'casualita.csv')
    print(r.query('model=="R1" and seed>0').groupby('market')[['gain','diff','gain_placebo','diff_placebo']].agg(['mean',lambda v:sum(v>0)]))
if __name__=='__main__':main()
