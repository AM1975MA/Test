"""EQ01. Attribuzione e riconciliazione diretta da ordini e serie azionarie."""
from passivi import T,OUT,d,m,first,metric,anni,np,pd
def run():
    data=np.load(T/'prezzi.npz')
    op=data['O'];cl=data['C'];low=data['L'];tick=data['tickers'];sec=data['sector']
    valid=np.isfinite(op)
    assert len(tick)==1000 and not pd.Index(tick).duplicated().any()
    op[~valid]=np.roll(cl,1,axis=0)[~valid]
    rk=np.load(T/'rank.npz')
    ix=rk['ix']; z=rk['D'][0,:,:2].astype(int)
    np.testing.assert_array_equal(z,rk['N'][0,:,:2])
    np.testing.assert_array_equal(ix,m[:-1]+1)
    assert (z<1000).all() and (z[:,0]!=z[:,1]).all() and (rk['mask'][0]).all()
    assert np.all(rk['mask'][1:].sum(1)==800)
    pairs=[]
    for j,(k,stop) in enumerate(zip(ix,np.r_[ix[1:],len(d)-1])):
        a,b=z[j]
        assert valid[k,[a,b]].all() and valid[stop,[a,b]].all()
        pairs.append(dict(piano=d[k],fine=d[stop],a=tick[a],b=tick[b],settore_a=sec[a],settore_b=sec[b],F7=int(rk['D'][0,j,6]),r50=(op[stop,[a,b]]/op[k,[a,b]]).mean()-1))
    pd.DataFrame(pairs).to_csv(OUT/'coppie.csv',index=False)
    controls=[]
    for fee in (False,True):
        v=np.ones(len(d))*10000
        qty=np.zeros(1000)
        costs=0.;orders=0
        for j,(k,stop) in enumerate(zip(ix,np.r_[ix[1:],len(d)-1])):
            old=qty*op[k]
            net=v[k]
            for i in range(25):
                target=np.zeros(1000)
                target[z[j]]=.5*net
                delta=np.abs(target-old)
                n=(delta>1e-8).sum()
                charge=(n+.0015*delta.sum()) if fee else 0
                net=v[k]-charge
            assert abs(target.sum()+charge-v[k])<1e-7
            qty=target/op[k]
            costs+=charge;orders+=n
            v[k+1:stop+1]=op[k+1:stop+1]@qty
        if not fee:assert abs(v[-1]-10000*np.prod([1+x['r50'] for x in pairs]))<1e-7
        per={"r"+str(2024+ii):v[m[h]]/v[m[g]]-1 for ii,(g,h) in enumerate([(0,12),(12,24),(24,34)])}
        controls.append(dict(costi_base=fee,**metric(v),costi=costs,ordini=orders,**per))
    pd.DataFrame(controls).to_csv(OUT/'controllo50.csv',index=False)
    a=dict(np.load(T/'conti.npz'))
    meta=pd.read_csv(OUT/'conti.csv')
    dist=np.load(T/'q.npz')['dist']
    attrib=[];stats=[];test=[]
    offset=0
    for i,(j,b,s) in enumerate(np.ndindex(21,4,4)):
        name=a['nomi'][b];scenario=a['scenari'][s];v=a['nav'][j,b,s]
        row=meta.iloc[i]
        assert (j,name,scenario)==(row.paniere,row.strategia,row.scenario)
        end=offset+a['lunghezze'][i]
        f=a['eseguiti'][offset:end];offset=end
        k=f['day'].astype(int);t=f['id'].astype(int);q=f['qty']
        assert valid[k,t].all() and np.all(rk['mask'][j,t]) and k.min()>first and k.max()<len(d)-1
        st=f['stop']>0
        price=op[k,t].copy()
        h=k[st];w=t[st]
        threshold=cl[h-1,w]*(1-(.055 if b<2 else dist[h-s//2,w]))
        assert (low[h,w]<=threshold+1e-8).all() and (q[st]<0).all()
        price[st]=np.minimum(price[st],threshold)*(.999 if s==3 else 1.)
        debit=price*q
        cost=1+np.abs(debit)*(.003 if s%2 else .0015)
        np.testing.assert_allclose(price,f['price'],rtol=1e-10)
        np.testing.assert_allclose(cost,f['fee'],rtol=1e-10)
        ids,tt=np.unique(t,return_inverse=True)
        flows=np.zeros((len(d),len(ids)))
        np.add.at(flows,(k,tt),q)
        pos=np.cumsum(flows,axis=0)
        changes=(pos[:-1]*np.diff(op[:,ids],axis=0)).sum(1)
        gap=(op[k,t]-price)*q-cost
        changes+=np.bincount(k,weights=gap,minlength=len(d))[:-1]
        err=np.max(abs(v[1:]-10000-changes.cumsum()))
        assert err<1e-6 and abs(v[-1]-row.finale)<1e-6
        rt=np.diff(v[m])/v[m[:-1]]
        assert abs(np.prod(1+rt)**(1/anni)-1-row.cagr)<1.e-10
        assert abs(-min(v/np.maximum.accumulate(v)-1)-row.drawdown)<1e-10
        pnl=np.bincount(tt,weights=-debit-cost,minlength=len(ids))+pos[-1]*op[-1,ids]
        assert abs(pnl.sum()+10000-v[-1])<1e-6
        test.append(dict(paniere=j,strategia=name,scenario=scenario,err_nav=err,err_contributi=abs(pnl.sum()+10000-v[-1]),ordini=len(f)))
        if j==0 and s==0:
            for r in pnl.argsort()[::-1]:
                attrib.append(dict(strategia=name,ticker=tick[ids[r]],settore=sec[ids[r]],pnl_usd=pnl[r],ordini=(tt==r).sum(),stop=((tt==r)&st).sum(),costi=cost[tt==r].sum()))
            capr=d.get_loc('2025-12-03')
            exposure=(pos[first:-1]*op[first:-1,ids]).sum(1)/v[first:-1]
            stats.append(dict(strategia=name,finale_lordo_fisso=v[-1]+cost.sum(),cagr_lordo_fisso=((v[-1]+cost.sum())/10000)**(1/anni)-1,
                esposizione=exposure.mean(),giorni_investiti=(exposure>1.e-6).sum(),CAPR_salto=bool(np.any((ids==list(tick).index('CAPR'))&(pos[capr-1]>1.e-8))),
                pnl_primi3=np.sort(pnl)[-3:].sum(),pnl_peggiori3=np.sort(pnl)[:3].sum(),titoli_positivi=(pnl>0).sum()))
    assert offset==len(a['eseguiti'])
    pd.DataFrame(attrib).to_csv(OUT/'contributi.csv',index=False)
    pd.DataFrame(stats).to_csv(OUT/'diagnosi.csv',index=False)
    pd.DataFrame(test).to_csv(OUT/'audit.csv',index=False)
    print('Verifica saldi, componenti e prezzi',len(test),offset,'errore massimo USD',max(i['err_nav'] for i in test))
if __name__=='__main__':run()
