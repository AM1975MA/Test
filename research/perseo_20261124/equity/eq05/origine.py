"""EQ05. Da lab con dipendenze congelate EQ02 e directory EQ03 ed EQ04."""
import sys
sys.path[:0]=['eq04','stock']
from ciclo import np,pd,Path,dates,names,c,o,spy,n,ix,test,step
import ranking as r
out=Path('eq05')
tmp=Path('tmp05')
tmp.mkdir(exist_ok=True)
plans=ix[test]
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def run():
    data=np.load('tmpstock/prezzi.npz')
    bm=np.load('tmp/prices_USA.npz')
    b=list(bm['tickers']).index('SPY')
    ext=lambda key:np.column_stack([data[key],bm[key][:,b]])
    raw=(ext('O'),data['H'],data['L'],ext('C'),data['volume'])
    ni=pd.Index(names)
    ref=dict(np.load('tmpstock/rank.npz'))
    cal=1+np.flatnonzero(~dates.to_period('M').duplicated())
    cal=cal[cal<len(dates)]
    full,audit,f7=r.build(dates,ni,data['sector'],*raw)
    r.compare(ref,full,len(dates))
    np.testing.assert_array_equal(full['ix'],plans)
    np.testing.assert_array_equal(names[full['D'][0,:,:2].astype(int)],pd.read_csv('eq02/out/A/coppie.csv')[['a','b']].values)
    for col in ['known','last_m45','last_m6']:
        assert (f7[col].notna()&(f7[col]<f7.date)).all()
    assert (audit.last_training_end<audit.date).all()
    with np.errstate(divide='ignore',invalid='ignore'):
        roster,_,_=r.orders(dates,ni,cal,*raw,np.log(raw[3][:,:-1]))
    ranks=[];clusters=[];log=[]
    for k in plans:
        order,cid=roster[k]
        assert len(order)==n
        ranks.append(order);clusters.append(cid)
        z=audit[audit.date==dates[k]].iloc[0]
        u=f7[f7.date==dates[k]]
        log.append(dict(decision=dates[k],known=dates[k-1],last_U94=z.last_training_end,n_U94=z.training_months,
                last_M45=u.last_m45.max(),last_M6=u.last_m6.max(),F7=bool(full['D'][0,len(log),6])))
    np.savez(tmp/'base.npz',pairs=full['D'][:,:,:2].astype(int),mask=full['mask'],rank=ranks,cid=clusters)
    save(log,'tempi')
    print('34 coppie originali e 20 maschere verificate',flush=True)
    # Repliche complete su date interne, con barre terminali perturbate.
    checks=[]
    for t in (0,18,24,33):
        k=plans[t];length=k+1
        cut=[x[:length].copy() for x in raw]
        for j,ar in enumerate(cut):
            ar[-1]*=np.random.default_rng(k+j).uniform(.55,1.55,ar.shape[1])
        pre,_,_=r.build(dates[:length],ni,data['sector'],*cut)
        r.compare(full,pre,length)
        with np.errstate(divide='ignore',invalid='ignore'):
            ro,_,_=r.orders(dates[:length],ni,cal[cal<length],*cut,np.log(cut[3][:,:-1]))
        np.testing.assert_array_equal(ro[k][0],ranks[t])
        np.testing.assert_array_equal(ro[k][1],clusters[t])
        checks.append(dict(plan=dates[k],prefix=length,plans=t+1,masks=21,same_ranking=True,same_pairs=True))
    save(checks,'prefissi')
if __name__=='__main__':run()
