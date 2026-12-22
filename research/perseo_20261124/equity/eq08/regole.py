"""EQ08. Stessa trasformazione del rischio per azioni ed ETF."""
import numpy as np,pandas as pd,sys
from pathlib import Path
out=Path('eq08')
tmp=Path('tmp08')
tmp.mkdir(exist_ok=True)
models=['D3','A','B','C','D','E','EQ']
scenarios={'base':(15,0),'costo':(30,0),'ritardo':(15,1),'insieme':(30,1)}
levels=np.array([.25,0.,0.,.25,.60,.85,1.,.45])
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def peak(x):
    d=np.diff(x,axis=0)
    hit=(np.round(d[1:],12)>0)&(np.round(np.diff(d,axis=0),12)>=.20)&(np.round(x[2:],12)>=.50)
    return np.where(hit,x[2:],0.).max(axis=0)
def process(area,dates,names,masks,fam,pairs,source):
    R=len(masks)
    weights=np.zeros((7,R,34,2));picks=np.broadcast_to(pairs,weights.shape).copy()
    plans=[];trace=[];timing=[];tapes=[];reserves=[]
    for j,(k,stamps,tape,cid,rank,ready,meta) in enumerate(source):
        assert len(stamps)>=3 and stamps[-1]==k-1 and np.all(np.diff(stamps)>0)
        plans.append(k)
        assert np.isfinite(tape).all()
        shock=peak(tape[:,:,0])
        div=np.round(np.average(tape[:,:,0]-tape[:,:,1],axis=0,weights=.7**np.arange(len(tape)-1,-1,-1)),12)
        timing.append(dict(area=area,plan=dates[k],known=dates[k-1],weeks=len(stamps)-1,
            closes=' '.join(str(dates[h].date()) for h in stamps),**meta))
        assert np.array_equal(tape[:,:,2],np.broadcast_to(tape[:,0:1,2],tape[:,:,2].shape))
        market=peak(tape[:,0,2])
        for r,mask in enumerate(masks):
            pair=pairs[r,j]
            a,b=pair
            assert a!=b and mask[a] and mask[b]
            G=tape[:,pair,1:].mean(axis=(1,2))
            cluster=peak(tape[:,pair,1].mean(axis=1))
            amount=1-.75*peak(G)
            W=weights[:,r,j];Q=picks[:,r,j]
            W[:]=amount/2
            W[1]=(1-.75*market)*(1-.375*cluster)/2
            W[2]=amount*(.5+.25*(shock[b]-shock[a])*np.array([1,-1]))
            W[6]=.5
            alt=rank[mask[rank]][:10]
            def other(index):
                keep=pair[1-index]
                return [h for h in alt if h not in pair and ready[h] and fam[h]!=fam[keep] and cid[h]!=cid[keep]]
            reserve=other(1)
            if reserve and round(shock[reserve[0]]-shock[b],12)<0:Q[3,1]=reserve[0]
            worst=int(div[b]>=div[a])
            if div[pair[worst]]>=.2:
                Q[4,worst]=next((h for h in other(worst) if div[h]<=0),pair[worst])
            Q[5,worst]=next((h for h in other(worst) if div[h]<=-.2 and round(div[pair[worst]]-div[h],12)>=.2),pair[worst])
            assert mask[Q].all() and (Q[:,0]!=Q[:,1]).all() and (W>=0).all() and (W.sum(1)<=1+1e-12).all()
            reserves.append([j,r,a,b,*list(alt),*([-1]*(10-len(alt)))])
            if r==0:
                for i,tag in enumerate(models):
                    x,y=Q[i]
                    trace.append(dict(area=area,plan=dates[k],model=tag,a=names[x],b=names[y],
                       wa=W[i,0],wb=W[i,1],exposure=W[i].sum(),market=market,cluster=cluster,combined=peak(G),
                       shock_a=shock[x],shock_b=shock[y],div_a=div[x],div_b=div[y],
                       reserve=names[reserve[0]] if reserve else '',changed=bool((pair!=Q[i]).any() or np.max(abs(W[i]-W[0]))>1e-10)))
        tapes.append(tape)
    assert len(plans)==34
    save(trace,'piani_'+area);save(timing,'date_'+area)
    np.savez_compressed(tmp/(area+'_piani.npz'),picks=picks,weights=weights,plans=plans,names=names,models=models,
             tape=np.concatenate(tapes),lengths=[len(x) for x in tapes],reserves=reserves)
    print(area,len(plans),sum(len(x)-1 for x in tapes),weights.shape,flush=True)
