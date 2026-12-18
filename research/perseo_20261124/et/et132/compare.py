"""ET133B: post-hoc uncertainty audit of already scored rankings."""
from opt import *
C=D/'c'
def compare():
    C.mkdir(exist_ok=True)
    df=rd(B/'monthly.csv')
    methods=['R','M','P','S','L07','ET90','VOL','ORIG']
    bands(df,list(itertools.combinations(methods,2)),C,1331)
    # Reconstitute each recorded monthly score from the same head to break
    # its existing contribution in two. No rebuilding, fitting or selection.
    population=rd(B/'coverage.csv').query("status=='ok' and month>='2024'").set_index(['market','month'])
    heads=rd(L/'orders.csv.gz').merge(rd(B/'orders.csv.gz'),on='row',validate='1:1')
    y=history().iloc[heads.row].reset_index(drop=True)
    heads['month']=y.date.str[:7];heads['market']=y.market
    heads['hit']=y.up;heads['valid']=y.valid
    tape=df[df.main & df.month.ge('2024')].set_index(['market','month','model'])
    log=[]
    for (m,t),g in heads.groupby(['market','month']):
        if (m,t) not in population.index:continue
        n=population.loc[m,t]['up']
        assert n==g.hit.sum()
        ideal=disc[:min(int(n),10)].sum()
        front={}
        for k in methods:
            x=g[g[k]<=10].sort_values(k)
            assert x.valid.all()
            contrib=x.hit.to_numpy()*disc/ideal
            assert abs(sum(contrib)-tape.loc[m,t,k].ndcg)<1.e-12
            front[k]=contrib[:2].sum()
        ref=tape.loc[m,t,'R']
        for k in methods[1:]:
            a=tape.loc[m,t,k]
            gain=ref.ndcg-a.ndcg;two=front['R']-front[k]
            log.append(dict(market=m,month=t,other=k,delta=gain,first2=two,rest=gain-two,
                 up2=ref.up2-a.up2,down2=ref.down2-a.down2,up10=ref.up10-a.up10,down10=ref.down10-a.down10))
    t=pd.DataFrame(log)
    assert len(t)==len(population)*7
    save(t,C/'parts.csv')
    out=[]
    for (m,k),v in t.groupby(['market','other']):
        out.append(dict(market=m,ref=k,n=len(v),delta=v.delta.mean(),first2=v.first2.mean(),rest=v.rest.mean(),
              **{'omit'+y:v.loc[~v.month.str.startswith(y),'delta'].mean() for y in ['2024','2025','2026']},
              **{name:v[name].sum() for name in ['up2','down2','up10','down10']}))
    save(out,C/'contributions.csv')
    u=rd(C/'bands.csv').query("model=='R' and block==6")
    w=u.merge(pd.DataFrame(out),on=['market','ref'],validate='1:1')
    np.testing.assert_allclose(w.delta_x,w.delta_y,atol=1.e-12)
    print(w.query("ref in ['ET90','L07','ORIG','VOL']")[['market','ref','wins','losses','delta_x','omit3','lo','hi','first2','rest','omit2024','omit2025','omit2026','down2','down10']].round(5).to_string(index=False))
if __name__=='__main__':compare()
