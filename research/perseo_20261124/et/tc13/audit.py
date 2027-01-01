from tabelle import *
from pathlib import Path
import hashlib
def main():
    a,b=tables()
    outv=[]
    for m in ['TR','USA','EU']:
        for sc in ['c1','c2','s1','s2']:
            select=lambda d:d[(d.area==m)&(d.scenario==sc)]
            s=select(a);z=s[s.ingresso=='Z'].iloc[0];o=select(b)
            dt=select(read('conti'));ext=select(read('estensione'));ex=select(read('rientro_E'));cost=[dt,ext,ex]
            ctr=np.max([d.errore.max() for d in cost]);minc=min(d.cassa_min.min() for d in cost)
            assert ctr<1.e-6 and minc>=-1.e-6
            peakset=o[o.ingresso=='Z'].Z_pct.to_numpy()>=10
            for (k,g),df in o.groupby(['ingresso','regola']):
                r=s[(s.ingresso==k)&(s.regola==g)].iloc[0]
                mask=df.forte.to_numpy()==1
                assert len(mask)==22 and mask.sum()==r.n
                assert (peakset==(df.proprio.to_numpy()==1)).all()
                if r.n:
                    assert int((df.vsZ_pp.to_numpy()[mask]<-1e-8).sum())==r.sotto
                    np.testing.assert_allclose(df.vsZ_pp.to_numpy()[mask].min(),r.minimo,atol=1.e-8)
                for col,ind in [('ordinari',~mask),('picchi',mask)]:
                    if ind.any():np.testing.assert_allclose(100*(np.prod(1+df.r_pct.to_numpy()[ind]/100)-1),r[col],atol=1.e-8)
                np.testing.assert_allclose(df.saldo.iloc[-1],r.saldo,atol=1.e-7)
            outv.append(dict(area=m,scenario=sc,conti=len(s),estensione_E=len(ex),errore_max=ctr,cassa_min=minc,picchi=z.n,propri=peakset.sum()))
    save(pd.DataFrame(outv),'controlli')
if __name__=='__main__':main()
