"""EQ09. Ricalcolo indipendente cronologico dei fattori e verifica degli ordini."""
from simula import *
from math import floor,ceil
def score(x):
    return max([0]+[z for a,b,z in zip(x,x[1:],x[2:]) if z>b and z>=40 and z-2*b+a>=16])/80
def run():
    report=[];checks=[]
    for area in areas:
        p,old,prices,args=feed(area)
        dates,m,years,o,op,plans,obs=args
        v=dict(np.load(tmp/(area+'.npz')))
        w,picks,nav=v['weights'],v['picks'],v['nav']
        n=len(picks)
        trace=pd.read_csv(out/('piani_'+area+'.csv'))
        raw=p['tape']
        limits=np.r_[0,np.cumsum(p['lengths'])]
        if area.startswith('AZ'):
            np.testing.assert_array_equal(picks,np.load(tmp/'base.npz')['pairs'])
            src=np.load('tmp04/input.npz')
            ix=src['ix'];t=np.flatnonzero(np.isin(ix,plans))
            for j,u in enumerate(t):
                z=src['phase'][src['when'][:,0]==u]
                np.testing.assert_array_equal(raw[limits[j]:limits[j+1]],np.array([.25,0,0,.25,.6,.85,1,.45])[np.concatenate([z,src['P'][u][None]])])
        history=[[] for _ in range(n)]
        successes=np.zeros(n);count=np.zeros(n)
        for t,k in enumerate(plans):
            assert trace.known[t]==str(dates[k-1].date()) and trace.plan[t]==str(dates[k].date())
            if t:
                # Il primo giorno del mese corrente è già trascorso.
                assert m[t]<k and trace.last_end[t]==str(dates[m[t]].date())
                net=nav[0,0,:,t]/nav[0,0,:,t-1]-nav[1,0,:,t]/nav[1,0,:,t-1]
                active=w[0,:,t-1,:].sum(-1)<1-1e-10
                successes+=active*np.where(abs(net)<=1e-10,.5,(net>0).astype(float))
                count+=active
            ret=np.diff(np.log(prices[:k][-127:]))
            if np.isfinite(ret).all() and ret.std()>0:
                e=min(1.,.5*np.var(ret[-21:],ddof=1)/np.var(ret,ddof=1))
            else:e=.5
            for r in range(n):
                vals=np.rint(20*raw[limits[t]:limits[t+1],picks[r,t]]).astype(int)
                g=vals[:,:,1:].sum((1,2))
                a,b=(score(4*z) for z in vals[:,:,0].T)
                weight=.5+.25*(b-a) if area=='AZB' else .5
                q=sorted(history[r]);h=score(g)
                ii=(len(q)-1)*.9
                cutoff=.90 if len(q)<12 else (q[floor(ii)]+(q[ceil(ii)]-q[floor(ii)])*(ii-floor(ii)))/80
                factors=np.array([1.,0.,.25,.5,.75,h+1e-12>=cutoff,e,(successes[r]+2)/(count[r]+4)])
                assert abs(cutoff-v['ad'][t,0,r])<1e-12
                assert np.max(abs(factors-v['factors'][:,t,r]))<1e-12
                expected=np.outer(1-.75*h*factors,[weight,1-weight])
                assert np.max(abs(expected-w[:,r,t]))<1e-12
                history[r].extend(g.tolist())
            checks.append(dict(area=area,plan=dates[k],known=dates[k-1],matured=t,weight_checks=n*8,match=True))
        events=v['fills'];sizes=v['lengths'];offset=0
        assert len(sizes)==8*4*n and len(events)==sum(sizes)
        waits=longest=0
        for seq,(i,j,r) in enumerate(np.ndindex(8,4,n)):
            f=events[offset:offset+sizes[seq]];offset+=sizes[seq]
            days=np.unique(f['day']);bps,delay=list(scenarios.values())[j]
            earliest=plans+delay
            assert len(days)==34 and np.all(days>=earliest) and np.all(days[:-1]<earliest[1:])
            if obs is not None:
                assert obs[f['day'],f['id']].all()
                for t in np.flatnonzero(days>earliest):
                    ids=picks[r,max(0,t-1):t+1].ravel()
                    assert not obs[earliest[t]:days[t],ids].all(axis=1).any()
                    waits+=1;longest=max(longest,days[t]-earliest[t])
            # Ricostruzione alle prime aperture. Nessun movimento prima della valorizzazione.
            ids,loc=np.unique(f['id'],return_inverse=True)
            steps=np.searchsorted(m,f['day'],side='right')
            trade=f['qty']*o[f['day'],f['id']]
            cash=10000-np.bincount(steps,weights=trade+1+abs(trade)*bps/1e4,minlength=35).cumsum()
            qty=np.zeros((35,len(ids)));np.add.at(qty,(steps,loc),f['qty'])
            value=cash+(qty.cumsum(axis=0)*op[m][:,ids]).sum(axis=1)
            assert np.max(abs(value-nav[i,j,r]))<1e-5
        report.append(dict(area=area,accounts=len(sizes),orders=len(events),weights=8*n*34,delayed=waits,
                           longest=longest,weeks=sum(p['lengths']-1),controls_verified=(1 if area=='AZB' else 2)*4*n))
    save(report,'audit');save(checks,'cronologia')
    print(pd.DataFrame(report).to_string(index=False))
if __name__=='__main__':run()
