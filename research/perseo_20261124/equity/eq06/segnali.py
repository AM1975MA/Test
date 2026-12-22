"""EQ06. Solo informazioni disponibili entro la chiusura prima di ogni piano."""
import sys
sys.path.insert(0,'eq05')
from conti import np,pd,n,plans,ix,test,dates,Path,names,levels,scenarios,single,m,years,o,op
out=Path('eq06')
tmp=Path('tmp06')
models=['EQ02','B_m','D','UNICA','D1','D2','D3','D4','D5']
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def decide(path,previous):
    # path ha dimensione letture x 2 titoli x 3 livelli di rischio.
    decay=.7**np.arange(len(path)-1,-1,-1)
    t,c,mkt=np.average(path,axis=0,weights=decay).mean(axis=0)
    g=(c+mkt)/2
    raw=path[:,:,1:].mean(axis=(1,2))
    peak=raw.max()
    current=path[-1]@np.array([.50,.35,.15])
    total=np.ones((5,2))*.5
    if round(g,12)>=.6:total[0]*=1-.75*g
    if sum(round(v,12)>=.50 for v in [t,c,mkt])>=2:total[1]*=1-.25*(t+c+mkt)
    changes=np.diff(raw)
    accel=np.diff(changes)
    risky=(np.round(changes[1:],12)>0)&(np.round(accel,12)>=.20)&(np.round(raw[2:],12)>=.50)
    impact=raw[2:][risky].max(initial=0.)
    total[2]*=1-.75*impact
    limit=1-.75*peak if round(peak,12)>=.6 else 1.
    total[3]*=min(previous+.2,limit)
    activated=(np.round(current,12)>=.6)|(round(g,12)>=.6)
    total[4,activated]=.5*(1-.375*(current[activated]+g))
    assert np.all(total>=0) and np.all(total.sum(axis=1)<=1+1e-12)
    return total,dict(T=t,C=c,M=mkt,G=g,gmax=peak,accel_max=accel.max(),shock=impact,
                    monthly_a=current[0],monthly_b=current[1],limit=limit,previous=previous)
def run():
    b=np.load(tmp/'base.npz')
    eq=np.load(tmp/'plans.npz')
    pairs=b['pairs']
    calendar=np.load('tmp04/input.npz')
    ph,when,P=calendar['phase'],calendar['when'],calendar['P']
    np.testing.assert_array_equal(calendar['ix'],ix)
    np.testing.assert_array_equal(calendar['names'],names)
    w0=eq['weights'];p0=eq['picks']
    W=np.zeros((9,21,34,2))
    for j in [0,1,2]:
        i=list(eq['models']).index(models[j])
        np.testing.assert_array_equal(p0[i],pairs)
        W[j]=w0[i]
    W[3]=np.nan # UNICA viene rigiocata separatamente.
    trace=[]
    for rep in range(21):
        prev=1.
        for j,u in enumerate(test):
            k=ix[u]
            ii=np.flatnonzero((when[:,1]>ix[u-1]-1)&(when[:,1]<k-1))
            assert (when[ii,0]==u).all() and len(ii) in (4,5)
            ids=pairs[rep,j]
            path=levels[np.concatenate([ph[ii][:,ids,:],P[u,ids][None]],axis=0)]
            rule,meta=decide(path,prev)
            W[4:,rep,j]=rule
            np.testing.assert_allclose(W[1,rep,j],.5*(1-.75*np.array([meta['monthly_a'],meta['monthly_b']])),atol=1e-12)
            np.testing.assert_allclose(W[2,rep,j],.5*(1-.75*meta['G']),atol=1e-12)
            prev=rule[3].sum()
            if rep==0:
                row=dict(date=dates[k],known=dates[k-1],a=names[ids[0]],b=names[ids[1]],weeks=len(ii),**meta,
                         path=' '.join('%.4f'%v for v in path[:,:,1:].mean(axis=(1,2))))
                for i,tag in enumerate(models):
                    if tag=='UNICA':continue
                    row[tag+'_a'],row[tag+'_b']=W[i,rep,j]
                    row[tag]=W[i,rep,j].sum()
                trace.append(row)
    save(trace,'piani')
    np.savez_compressed(tmp/'target.npz',pairs=pairs,weights=W,models=models,names=names,plans=plans)
    print('OK',W.shape)
if __name__=='__main__':run()
