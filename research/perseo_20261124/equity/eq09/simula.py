"""EQ09. Esecuzione da lab. I due controlli alimentano F solo con rendimenti maturati."""
from pathlib import Path
import numpy as np,pandas as pd,sys
sys.path.insert(0,'eq08')
from conti08 import single
from regole import scenarios,peak
out=Path('eq09');tmp=Path('tmp09');tmp.mkdir(exist_ok=True)
areas=['AZ','AZB','TR','EU','USA']
models=['MAX','ZERO','A','B','C','D','E','F']
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def feed(area):
    a='AZ' if area=='AZB' else area
    p=dict(np.load('tmp08/'+a+'_piani.npz'))
    old=dict(np.load('tmp08/'+a+'_eseguiti.npz'))
    if a=='AZ':
        sys.path.insert(0,'eq07')
        import strategie as base
        dates,o,op,obs=base.dates,base.o,base.op,None
        bm=np.load('tmp/prices_USA.npz')
        np.testing.assert_array_equal(bm['dates'],dates)
        bench=bm['C'][:,list(bm['tickers']).index('SPY')]
        np.testing.assert_array_equal(p['names'],base.names)
    else:
        z=dict(np.load('tmp08/'+a+'_input.npz'))
        dates=pd.DatetimeIndex(z['dates']);o=z['O'];obs=z['observed']
        prev=np.vstack([z['C'][0],z['C'][:-1]])
        op=np.where(obs,o,np.where(np.isfinite(prev),prev,0.))
        bench=z['C'][:,int(z['bm'])]
        np.testing.assert_array_equal(p['names'],z['names'])
    m=np.flatnonzero((dates.year>=2024)&~dates.to_period('M').duplicated())
    assert len(m)==35 and m[-1]==len(dates)-1
    assert (m[:-1]<p['plans']).all()
    np.testing.assert_array_equal(m,old['m'])
    assert list(old['scenarios'])==list(scenarios)
    return p,old,bench,(dates,m,(dates[-1]-dates[m[0]]).days/365.2425,o,op,p['plans'],obs)
def make_h(p):
    split=np.r_[0,np.cumsum(p['lengths'])]
    H=[];G=[];rel=[]
    for j,k in enumerate(p['plans']):
        pair=p['picks'][0,:,j]
        x=p['tape'][split[j]:split[j+1]][:,pair,:]
        g=x[:,:,:,1:].mean(axis=(2,3))
        H.append(peak(g));G.append(g)
        u=peak(x[:,:,:,0])
        b=.5+.25*(u[:,1]-u[:,0])
        rel.append(np.column_stack([b,1-b]))
    return np.array(H),G,np.stack(rel,axis=1)
def adaptive(history,level,prices,hits,net):
    # Solo ingressi noti all'ultima chiusura prima del piano.
    threshold=np.quantile(history,.90,axis=0) if len(history)>=12 else np.full(level.shape,.90)
    d=np.round(level-threshold,12)>=0
    logret=np.diff(np.log(prices[-127:]))
    v21=logret[-21:].std(ddof=1);v126=logret.std(ddof=1)
    e=min(1.,.5*(v21/v126)**2) if np.isfinite(v21+v126) and v126>0 else .5
    total=hits.sum(axis=0)
    good=(hits&(net>1e-10)).sum(axis=0)
    tie=(hits&(np.abs(net)<=1e-10)).sum(axis=0)
    f=(2+good+.5*tie)/(4+total)
    return d,e,f,threshold,v21,v126,total,good,tie
def run(area):
    p,old,bench,args=feed(area)
    dates,m,years,o,op,plans,obs=args
    picks=p['picks'][0];R=len(picks)
    H,G,rb=make_h(p)
    rel=rb if area=='AZB' else np.full_like(rb,.5)
    L=np.zeros((8,34,R));L[0]=1;L[2:5]=np.array([.25,.5,.75])[:,None,None]
    refid=2 if area=='AZB' else 0
    W=np.zeros((8,R,34,2));nav=np.empty((8,4,R,35))
    rows=[];monthly=[];sizes=[];fills=[];trace=[];ad=[]
    oldoff=np.r_[0,old['lengths'].cumsum()]
    def simulate(i):
        tag=models[i]
        W[i]=rel*(1-.75*H*L[i]).T[:,:,None]
        assert (W[i]>=0).all() and (W[i].sum(2)<=1+1e-12).all()
        ref=refid if i==0 else (6 if i==1 and area!='AZB' else None)
        if ref is not None:
            np.testing.assert_allclose(W[i],p['weights'][ref],rtol=0,atol=1e-14)
            W[i]=p['weights'][ref]
        for j,(sc,(bps,delay)) in enumerate(scenarios.items()):
            for r in range(R):
                st,v,rr,f=single(picks[r],W[i,r],bps,delay,*args)
                nav[i,j,r]=v[m]
                assert st['missed']==0
                if obs is not None:assert obs[f['day'],f['id']].all()
                if ref is not None:
                    np.testing.assert_array_equal(v[m],old['nav'][ref,j,r])
                    ii=(ref*4+j)*R+r
                    np.testing.assert_array_equal(f,old['fills'][oldoff[ii]:oldoff[ii+1]])
                rows.append(dict(area=area,model=tag,scenario=sc,rep=r,**st))
                sizes.append(len(f));fills.append(f)
                if r==0:
                    for h,x in enumerate(rr):
                        monthly.append(dict(area=area,model=tag,scenario=sc,month=dates[m[h]].strftime('%Y-%m'),net=x,nav=v[m[h+1]]))
        print(area,tag,len(rows),flush=True)
    simulate(0);simulate(1)
    for t,k in enumerate(plans):
        assert m[t]<k and (t==0 or m[t]>plans[t-1])
        # Il rendimento h termina alla prima apertura del mese h+1.
        past=nav[:2,0,:,:t+1]
        r=past[:,:,1:]/past[:,:,:-1]-1
        delta=(r[0]-r[1]).T
        hist=np.vstack(G[:t]) if t else np.zeros((0,R))
        d,e,f,thr,v21,v126,tot,good,tie=adaptive(hist,H[t],bench[:k],H[:t]>0,delta)
        L[5,t]=d;L[6,t]=e;L[7,t]=f
        ad.append(np.vstack([thr,tot,good,tie]))
        a,b=p['names'][picks[0,t]]
        row=dict(area=area,plan=dates[k],known=dates[k-1],last_end=dates[m[t]] if t else None,
                 history=t,prior_reads=len(hist),a=a,b=b,rel_a=rel[0,t,0],H=H[t,0],q90=thr[0],sigma21=v21,sigma126=v126,
                 alerts=tot[0],wins=good[0],ties=tie[0],weeks=len(G[t])-1)
        for i,tag in enumerate(models):
            row['lambda_'+tag]=L[i,t,0];row[tag]=1-.75*H[t,0]*L[i,t,0]
        trace.append(row)
    for i in range(2,8):simulate(i)
    save(rows,'conti_'+area);save(monthly,'mesi_'+area);save(trace,'piani_'+area)
    np.savez_compressed(tmp/(area+'.npz'),nav=nav,models=models,scenarios=list(scenarios),m=m,plans=plans,picks=picks,
         weights=W,levels=H,factors=L,ad=ad,lengths=sizes,fills=np.concatenate(fills))
    print(area,'OK',len(rows),sum(sizes),max(x['error'] for x in rows))
if __name__=='__main__':run(sys.argv[1])
