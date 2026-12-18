"""ET135B. Sharp conditional bounds using one label per instrument and date."""
from measure import *
B=Path('et135/b')
def run():
    a=arrays()
    cov=rd(OUT/'coverage.csv').set_index(INDEX)
    original=rd(OUT/'diffs.csv').query("metric=='ndcg10'").set_index(INDEX+['contrast'])
    out=[]
    for (m,t),g in a[a.date.ge('2024')].groupby(KEY):
        month=t[:7];r=cov.loc[m,month]
        if not g.complete.all() or not r['info']:continue
        y=g.up.to_numpy(int);known=g.valid.to_numpy()
        if not r.full:assert y.sum()>=10
        ideal=disc[:min(10,y.sum())].sum()
        # Row indices are local to this date. Every weighted contrast uses one outcome per local index.
        W={};J={};H={}
        for k in ALL:
            ranks=g[k].to_numpy()
            W[k]=np.r_[0.,disc/ideal][np.where(ranks<=10,ranks,0)]
            J[k]=(ranks<=10)*disc.mean()/ideal
            H[k]=W[k]*(ranks<=2)
        for name,co in contrasts().items():
            def mix(d):return sum(val*d[k] for k,val in co.items())
            diff=mix(W);u=diff[~known]
            val=diff@y;lo=val+u[u<0].sum();hi=val+u[u>0].sum()
            rec=dict(market=m,month=month,contrast=name,main=bool(r.full),low=lo,high=hi,exact=hi-lo<1e-12,
                     unknown=(abs(u)>1.e-12).sum())
            if r.full:
                assert np.max(abs(u),initial=0)==0
                expected=original.loc[m,month,name].delta
                baseline=mix(J);top=mix(H)
                rec.update(delta=val,membership=baseline@y,order=(diff-baseline)@y,first2=top@y,rest=(diff-top)@y)
                for x in [val,rec['membership']+rec['order'],rec['first2']+rec['rest']]:
                    assert abs(x-expected)<1.e-12
            out.append(rec)
    df=pd.DataFrame(out);write(df,B/'monthly.csv')
    s=df.groupby(['market','contrast'],as_index=False).agg(months=('month','size'),main_months=('main','sum'),exact=('exact','sum'),
        low=('low','mean'),high=('high','mean'),delta=('delta','mean'),membership=('membership','mean'),order=('order','mean'),first2=('first2','mean'),rest=('rest','mean'))
    assert len(s)==57 and s.main_months.sum()==len(original)
    write(s,B/'summary.csv')
    print(s.query("contrast in ['D-R','D-X','DG-R','G-R','F-R','DI-I']").round(6).to_string(index=False))
    print(df.query("not main and contrast=='D-R'").round(6).to_string(index=False))
if __name__=='__main__':run()
