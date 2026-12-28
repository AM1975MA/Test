"""Raccordo con BP, verifica separata del filtro di liquidità e degli intervalli."""
from comune import *
def controls():
    out=[];ref=pd.read_csv(P/'bp.csv').set_index(['area','gruppo'])
    for g,m in U:
        with np.load(Q/f'seg_{g}_{m}.npz') as ar:
            w=ar['w'];ids=ar['ids'];kn=ar['keep'];dates=pd.DatetimeIndex(ar['days'])
            assert np.all(w>=0) and np.all(w.sum(2)<=1+1.e-10)
            on=w>0;alone=on.sum(2)==1
            assert np.all(on[:,:,0][alone]) and np.all(~on[:,:,1][alone])
            assert np.all((ids[:,:,0]!=ids[:,:,1])|(on.sum(2)<2))
        a=leggi(g,m);mo=a['mo'];v=a['operativi'];nm=a['nomi_operativi'].tolist()
        assert len(mo)==83 and len(v)==90 and len(a['grid'])==336
        assert np.isfinite(v).all() and (v>0).all() and (v[:,0]==10000).all()
        bp=v[nm.index(base)]
        rec=ref.loc[(m,g)]
        assert hashlib.sha256(bp.tobytes()).hexdigest()==rec.firma
        np.testing.assert_allclose(metric(bp[None],dates)[0],rec[['CAGR','maxDD','Calmar','Sortino']].astype(float),atol=2.e-8,rtol=0.)
        x=a['grid'].reshape(7,3,16,-1);r=x[:,:2,:,mo[1:]]/x[:,:2,:,mo[:-1]]-1.
        for j in range(25,82):
            lo=max(0,j-37);right=j-1;h=(lo+right-6)//2
            assert mo[right]<=mo[j]-18
            for pred,b in [('pred',np.arange(lo,right)),('pred2',np.r_[lo:h,h+6:right])]:
                d=r[:,0]-r[:,1];expected=np.take(d,b,axis=2).mean(-1)
                np.testing.assert_allclose(a[pred][:,:,j],expected,atol=1.e-15,rtol=0.)
        # Nessuna differenza prima della prima possibilità di usare la cassa stimata.
        np.testing.assert_equal(x[:,0,:,:mo[25]+1],x[:,2,:,:mo[25]+1])
        out.append([m,g,int(alone.sum()),int((on.sum(2)==2).sum()),int((alone&on[:,:,1]).sum()),57*16*7*2])
    return pd.DataFrame(out,columns='area gruppo solo_primo entrambi solo_secondo stime_riverificate'.split())
def check():
    a=controls();pd.testing.assert_frame_equal(a,pd.read_csv(P/'integrita.csv'))
    z=pd.read_csv(P/'intervalli.csv')
    b=pd.read_csv(P/'confronti.csv').set_index(['area','metodo','base'])
    assert len(z)==len(pairs)*3*4 and np.isfinite(z.sim_inf).all()
    for r in z.itertuples():
        v=b.loc[(r.area,r.metodo,r.base),('med_' if r.ambito=='panieri' else '')+r.metrica]
        assert abs(v-r.scarto)<2.e-8
    for k in ['verifica','prefissi','replica','integrita']:
        d=pd.read_csv(P/(k+'.csv'));assert set(zip(d.gruppo,d.area))==set(U) and len(d)==93
    print('93 universi, 93 identità di saldo BP,',a.solo_primo.sum(),'singoli,',a.stime_riverificate.sum(),'stime,',len(z),'intervalli.')
if __name__=='__main__':
    if 'base' in sys.argv:
        b=pd.read_csv(P.parent/'F01/privato/percorsi.csv.gz').query("metodo=='BP' and periodo=='82'").copy()
        assert len(b)==93
        signs=[]
        for r in b.itertuples():
            with np.load(P.parent/f'F01/privato/dati_{r.gruppo}_{r.area}.npz') as ar:
                v=ar['operativi'][ar['nomi_operativi'].tolist().index('BP')];signs.append(hashlib.sha256(v.tobytes()).hexdigest())
        b['firma']=signs;save('bp',b)
    elif 'verifica' in sys.argv:check()
    else:save('integrita',controls())
