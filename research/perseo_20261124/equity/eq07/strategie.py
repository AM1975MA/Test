"""EQ07. Estrazione dei segnali sui titolari noti solo alla data del piano."""
import sys
sys.path.insert(0,'eq06')
from segnali import np,pd,n,plans,ix,test,dates,Path,names,levels,scenarios,single,m,years,o,op,decide
out=Path('eq07')
tmp=Path('tmp07')
models=['D3','A','B','C','D','E','F']
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def peak(x):
    delta=np.diff(x)
    hit=(np.round(delta[1:],12)>0)&(np.round(np.diff(delta),12)>=.20)&(np.round(x[2:],12)>=.50)
    return x[2:][hit].max(initial=0.)
def rule(path):
    d3,meta=decide(path,1.)
    t,c,m=path.mean(axis=1).T
    g=(c+m)/2
    raw=[g,m,c,t,(t+c)/2,(t+c+m)/3,g]
    shock=np.array([peak(r) for r in raw])
    weights=np.repeat(((1-.75*shock)*.5)[:,None],2,axis=1)
    np.testing.assert_allclose(weights[0],d3[2],atol=1e-12,rtol=0)
    weights[0]=d3[2]
    weights[-1]=d3[2] if round(g[-1],12)>=.5 else (.5+d3[2])/2
    assert (weights>=.125-1e-12).all() and (weights<=.5).all()
    return weights,raw,shock
def run():
    old=np.load('tmp06/target.npz')
    eq=np.load(tmp/'base.npz')
    pairs=eq['pairs']
    np.testing.assert_array_equal(pairs,old['pairs'])
    src=np.load('tmp04/input.npz')
    ph,when,P=src['phase'],src['when'],src['P']
    np.testing.assert_array_equal(src['ix'],ix)
    np.testing.assert_array_equal(src['names'],names)
    weights=np.empty((7,21,34,2))
    records=[];history=[]
    for j,u in enumerate(test):
        k=ix[u]
        valid=np.flatnonzero((when[:,1]>=ix[u-1])&(when[:,1]<k-1))
        assert np.all(when[valid,0]==u) and len(valid) in (4,5)
        stamps=np.r_[when[valid,1],k-1]
        assert np.all(stamps<k) and np.all(np.diff(stamps)>0)
        obs=levels[np.concatenate((ph[valid],P[u][None]),axis=0)]
        for rep in range(21):
            ids=pairs[rep,j]
            tape=obs[:,ids,:]
            w,signals,shock=rule(tape)
            weights[:,rep,j]=w
            if rep:continue
            base=dict(plan=dates[k],known=dates[k-1],a=names[ids[0]],b=names[ids[1]])
            for i,tag in enumerate(models):
                records.append(dict(**base,model=tag,series=' '.join('%.7f'%x for x in signals[i]),
                     last=signals[i][-1],peak=shock[i],wa=w[i,0],wb=w[i,1],exposure=w[i].sum(),
                     cash=1-w[i].sum(),change=w[i].sum()-w[0].sum()))
            for h,b in enumerate(stamps):
                t,c,s=tape[h].mean(axis=0)
                history.append(dict(**base,read=dates[b],final=b==k-1,T=t,C=c,M=s,G=signals[0][h]))
    np.testing.assert_array_equal(weights[0],old['weights'][list(old['models']).index('D3')])
    save(records,'piani');save(history,'percorso')
    np.savez_compressed(tmp/'target.npz',pairs=pairs,weights=weights,plans=plans,names=names,models=models)
    print('OK',weights.shape,len(history),'letture incluse chiusure finali. D3 identica')
if __name__=='__main__':run()
