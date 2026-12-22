from strategie import *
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
    score=np.array([5,0,0,5,12,17,20,9])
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
            # Seconda implementazione esatta. Punteggi in ventesimi, frazioni in 240esimi.
            seq=[]
            for h in [*valid,None]:
                x=score[ph[h,ids] if h is not None else P[u,ids]]
                assert x[0,2]==x[1,2]
                t,c,mkt=6*x.sum(axis=0)
                seq.append([(c+mkt)//2,mkt,c,t,(t+c)//2,(t+c+mkt)//3,(c+mkt)//2])
            for i,arr in enumerate(zip(*seq)):
                level=0
                for a,b,c in zip(arr,arr[1:],arr[2:]):
                    if c>b and c-2*b+a>=48 and c>=120:level=max(c,level)
                cut=level/320
                if i==6 and arr[-1]<120:cut/=2
                assert np.max(abs(w[i,rep,j]-(1-cut)/2))<1e-12
        checks.append(dict(plan=log.decision,known=log.known,weeks=len(valid),replicas=21,weights_match=True))
    assert sum(r['weeks'] for r in checks)==142
    sizes=data['lengths'];orders=data['fills'];nav=data['nav']
    assert len(sizes)==588 and nav.shape[:3]==(7,4,21) and sum(sizes)==len(orders)
    offset=0
    for p,(i,sc,rep) in enumerate(np.ndindex(7,4,21)):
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
    old=np.load('tmp06/simulazioni.npz')
    np.testing.assert_array_equal(nav[0],old['nav'][6])
    start=old['lengths'][:5*84].sum()
    assert np.array_equal(sizes[:84],old['lengths'][5*84:6*84])
    np.testing.assert_array_equal(orders[:sizes[:84].sum()],old['fills'][start:start+sizes[:84].sum()])
    save(checks,'verifica')
    print('OK',len(checks),'date,',len(sizes),'conti mensili,',len(orders),'ordini. D3 identica anche negli eseguiti')
if __name__=='__main__':run()
