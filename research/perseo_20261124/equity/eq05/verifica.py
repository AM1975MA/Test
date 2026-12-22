from conti import scenarios,m
from rischio import *
def run():
    ref=np.load(tmp/'base.npz')
    r=np.load(tmp/'plans.npz')
    h=np.load('tmp04/input.npz')
    data=np.load(tmp/'conti.npz')
    picks,w,risk=r['picks'],r['weights'],r['risk']
    when,ph,P=h['when'],h['phase'],h['P']
    rank,mask,p0,cid=[ref[f] for f in ('rank','mask','pairs','cid')]
    checks=[]
    # Ricostruzione alternativa della memoria con somma ricorsiva e soli punti disponibili.
    for j,u in enumerate(test):
        k=ix[u]
        valid=np.flatnonzero((when[:,1]<k-1)&(when[:,1]>ix[u-1]-1))
        assert np.all(when[valid,0]==u)
        for v in [0,1]:
            arr=[*ph[valid],P[u]] if not v else list(P[u-2:u+1])
            num=den=0.
            for x in arr:
                num=.7*num+np.take(levels,x)
                den=.7*den+1.
            z=num/den if not v else levels[P[u]]
            R=(10*z[:,0]+7*z[:,1]+3*z[:,2])/20.
            flag=sum((np.isin(x,[4,5,6]).sum(axis=1)>=2).astype(int) for x in arr[-3:])>=2
            np.testing.assert_allclose(risk[j,v],np.column_stack([z,R,flag]),atol=1e-12)
            for rep in range(21):
                a,b=p0[rep,j]
                reserve=[i for i in rank[j] if mask[rep,i] and i not in (a,b)]
                ids=[a,b]+reserve
                sorted_ids=sorted(enumerate(ids),key=lambda q:round(q[0]+8*R[q[1]],12))
                first=sorted_ids[0][1]
                second=next(i for pos,i in sorted_ids[1:] if cid[j,first]!=cid[j,i])
                i=1+4*v
                if set(x[1] for x in sorted_ids[:2])=={a,b}:first,second=a,b
                assert set(picks[i,rep,j])=={first,second}
                np.testing.assert_allclose(w[i+1,rep,j],.5-.375*R[[a,b]],atol=1e-12)
                exp=1-.375*z[a,2]-.1875*(z[a,1]+z[b,1])
                np.testing.assert_allclose(w[i+3,rep,j],[exp/2]*2,atol=1e-12)
                eligible=[x for x in (a,b) if flag[x] and round(R[x],12)>=.45]
                desired={a,b}
                if eligible:
                    remove=max(eligible,key=lambda x:round(R[x],12))
                    keep=b if remove==a else a
                    replacement=next((x for x in reserve if round(R[remove]-R[x],12)>=.20 and cid[j,x]!=cid[j,keep]),remove)
                    desired={keep,replacement}
                assert set(picks[i+2,rep,j])==desired
        checks.append(dict(plan=dates[k],last_close=dates[k-1],weeks=len(valid),replicas=21,variants=8,match=True))
    save(checks,'verifica')
    sizes=data['lengths'];orders=data['fills'];nav=data['nav']
    assert len(sizes)==len(nav)==756 and sum(sizes)==len(orders)
    offset=0
    for p,(i,sc,rep) in enumerate(np.ndindex(9,4,21)):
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
            net=nav[p,k]-sum(today['fee'])
            ids=picks[i,rep,j]
            assert set(np.flatnonzero(abs(shares)>1e-6))==set(ids)
            assert np.max(abs(shares[ids]*o[k,ids]/net-w[i,rep,j]))<1e-8
            assert abs(cash/net-(1-sum(w[i,rep,j])))<1e-8
    print('OK',len(checks),'date,',len(nav),'conti,',len(orders),'eseguiti e soli piani mensili')
if __name__=='__main__':run()
