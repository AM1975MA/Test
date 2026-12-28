"""Riscontro di saldi, conteggi, diagnosi del veto, nessun accesso alle fonti di quotazioni."""
from lettura32 import *
def controlla(m):
    rows=[];gates=[]
    for g in gruppi:
        u=unione(g,m);v=u['v0'];d=pd.DatetimeIndex(u['dates']);end=len(d)-1
        with np.load(q/f'pred_{g}_{m}.npz') as ar:
            jump=ar['ix'];t=np.arange(end);h=jump.searchsorted(t,'right')-1
            assert np.all(jump[h]<=t)
            pct=np.median(ar['quota'][h],axis=1)
            w=u['pesi'][1];pred=ar['attese'][h]
            x=np.median(pred,axis=2)<0
            neg=((pred<np.log(.9965)).sum(2)>=2)&x
            alarm=(((w>0)&neg).sum(1)==(w>0).sum(1))&(w.sum(1)>0)
            np.testing.assert_array_equal(alarm,u['allarme'])
            veto=alarm&(pct<.25)
            np.testing.assert_array_equal(w*(~veto[:,None]),u['pesi'][nomi.index('MERCATO')])
            for status,select in [('vigili',np.isfinite(pct)&(w.sum(1)>0)),('scarse',pct<.25),('deboli',alarm),('veto',veto)]:
                val=jump[select[jump]&(jump+5<=end)]
                r=100*(v[1,val+5]/v[1,val]-1)
                gates.append([m,g,status,select.sum(),len(val),(r>0).sum(),np.mean(r),np.median(r)])
            b=ar['b5'];recovery=(b>.55)|(ar['r2']>0)
        # Seconda ricostruzione del limite primario dai massimi e perdite calcolati in blocco.
        counts=0;ordini_tot=0
        for j,sc in enumerate(scene):
            off=u['mo'][24 if j==5 else 48 if j==6 else 0];lag=int(j in [1,3,4])
            nav=u['v'+str(j)];assert (nav[:,0]==10000).all()
            for k in ['FRENO','FRENO_BP','FRENO_RISCHIO','FRENO_ROT','FRENO_QUOTA','FRENO_CINQUE']:
                i=nomi.index(k);y=nav[i];dd=1-y/np.maximum.accumulate(y)
                speed=np.r_[np.zeros(5),1-y[5:]/y[:-5]]
                expected=np.ones(end)
                locked=0;limit=1.;age=0
                for a in range(off+1,end-lag):
                    z=a-1-off
                    hit=dd[z]>=.08 and speed[z]>=.02 and b[a]<.45
                    if age>0 and (age==5 or recovery[a]):
                        limit=1.;age=0;locked=1
                    locked=locked and hit
                    if age or (hit and not locked):
                        limit=min(limit,.5 if dd[z]>=.14 or speed[z]>=.05 else .75)
                        age+=1
                    expected[a]=limit
                np.testing.assert_array_equal(u['freno'][i,j],expected);counts+=1
            bp=metrics(nav,d[off:])
            with np.load(q/f'run_{g}_{m}.npz') as a,np.load(q/f'b_{g}_{m}.npz') as bfile:
                for bank in [a,bfile]:
                    f=bank['f'+str(j)];ref=bank['r'+str(j)];bounds=bank['bounds'+str(j)]
                    N=np.diff(bounds)[ref]
                    assert f['day'].min()>=off and f['day'].max()<end
                    np.testing.assert_array_equal(N,bank['stat'][:,j,0])
                    ordini_tot+=N.sum()
        rows.append([m,g,counts,ordini_tot,veto.sum(),int(np.sum(alarm&~veto))])
    return rows,gates
if __name__=='__main__':
    with mp.get_context('fork').Pool(3) as pool:a,b=zip(*pool.map(controlla,aree))
    df=pd.DataFrame(sum(a,[]),columns='area gruppo freni ordini veto non_confermati'.split())
    assert df.ordini.sum()==sum(pd.read_csv(p/(x+'.csv')).ordini.sum() for x in ['conti','contiB'])
    save('audit',df);save('segnali',pd.DataFrame(sum(b,[]),columns='area gruppo stato sedute revisioni rialzi media5 mediana5'.split()))
    print(df.sum(numeric_only=True))
