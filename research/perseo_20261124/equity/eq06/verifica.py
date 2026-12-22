from segnali import *
def run():
    data=np.load(tmp/'simulazioni.npz')
    nav=data['nav']
    z=np.load(tmp/'target.npz')
    w,picks=z['weights'],z['pairs']
    calendar=np.load('tmp04/input.npz')
    ph,when,P=calendar['phase'],calendar['when'],calendar['P']
    times=pd.read_csv(out/'tempi.csv')
    weekly=pd.read_csv(out/'letture.csv')
    candidates=pd.read_csv('tmpstock/rank_f7.csv')
    previous=np.ones(21)
    checks=[]
    for j,u in enumerate(test):
        k=ix[u]
        log=times.iloc[j]
        assert log.decision==str(dates[k].date()) and log.known==str(dates[k-1].date())
        assert log.last_U94<=log.known
        # M45 e M6 sono registrati soltanto quando F7 ha un candidato.
        cand=candidates[candidates.date==log.decision]
        if len(cand):
            assert max(log.last_M45,log.last_M6)<=log.known
            assert log.last_M45==cand.last_m45.max() and log.last_M6==cand.last_m6.max()
        else:
            assert pd.isna(log.last_M45) and pd.isna(log.last_M6) and not log.F7
        stamps=weekly.iloc[j].weekly_closes.split()
        assert max(stamps)<log.known
        valid=[int(np.flatnonzero(when[:,1]==dates.get_loc(stamp))[0]) for stamp in stamps]
        assert len(valid)==weekly.iloc[j].weeks and weekly.iloc[j].month_match and weekly.iloc[j].weekly_match
        for rep in range(21):
            ids=picks[rep,j]
            series=[levels[ph[h,ids]] for h in valid]+[levels[P[u,ids]]]
            raw=[];risk=mass=0.;peak=shock=0.
            for x in series:
                risk=.7*risk+x.mean(axis=0)
                mass=.7*mass+1.
                raw.append(round((x[0,1]+x[1,1]+2*x[0,2])/4,10))
                assert x[0,2]==x[1,2]
                peak=max(peak,raw[-1])
                if len(raw)>=3:
                    a,b,c=raw[-3:]
                    if c>b and round(c-2*b+a,10)>=.2 and c>=.5:shock=max(shock,c)
            t,gp,mkt=risk/mass
            g=(gp+mkt)/2
            s=sum(round(r,10)>=.5 for r in (t,gp,mkt))
            new=min(1.,previous[rep]+.2,1-.75*peak if peak>=.6 else 1.)
            previous[rep]=new
            B=[round(.5*a+.35*b+.15*c,10) for a,b,c in series[-1]]
            high=round(g,10)>=.6
            v=[.5-.375*g if high else .5,.5-.125*(t+gp+mkt) if s>=2 else .5,.5-.375*shock,new/2]
            check=[[.5,.5],[.5-.375*b for b in B],[.5-.375*g]*2]+[[a,a] for a in v]+[[
                 (w[1,rep,j,h]+w[2,rep,j,h])/2 if high or b>=.6 else .5 for h,b in enumerate(B)]]
            np.testing.assert_allclose(check,w[[0,1,2,4,5,6,7,8],rep,j],rtol=0,atol=1e-10)
        checks.append(dict(plan=log.decision,known=log.known,weeks=len(valid),replicas=21,weights_match=True))
    assert sum(r['weeks'] for r in checks)==142
    sizes=data['lengths'];orders=data['fills'];nav=data['nav']
    assert len(sizes)==672 and nav.shape[:3]==(9,4,21) and sum(sizes)==len(orders)
    offset=0
    for p,(i,sc,rep) in enumerate(np.ndindex(9,4,21)):
        if i==3:continue
        p=(i-int(i>3))*84+sc*21+rep
        f=orders[offset:offset+sizes[p]];offset+=sizes[p]
        bps,lag=list(scenarios.values())[sc]
        assert set(f['day'])<=set(plans+lag)
        shares=np.zeros(n);cash=10000.
        for j,k in enumerate(plans+lag):
            today=f[f['day']==k]
            z=today['id'];q=today['qty']
            amount=o[k,z]*q
            cash-=sum(amount+1+abs(amount)*bps/1e4)
            shares[z]+=q
            net=nav[i,sc,rep,k]-sum(today['fee'])
            ids=picks[rep,j]
            assert set(np.flatnonzero(abs(shares)>1e-6))==set(ids)
            assert np.max(abs(shares[ids]*o[k,ids]/net-w[i,rep,j]))<1e-8
            assert abs(cash/net-(1-sum(w[i,rep,j])))<1e-8
    assert offset==len(orders)
    np.testing.assert_array_equal(nav[3],np.load(tmp/'unica/conti.npz')['nav'][:,0].transpose(1,0,2))
    save(checks,'verifica')
    print('OK',len(checks),'date,',len(sizes),'conti mensili,',len(orders),'ordini mensili e 84 conti nativi UNICA')
if __name__=='__main__':run()
