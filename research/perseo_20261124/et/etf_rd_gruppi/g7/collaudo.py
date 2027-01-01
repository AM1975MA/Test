"""Riscontro finale sugli archivi aggregati e sui percorsi a volume simmetrico."""
from conti7 import *
def main():
    a=pd.read_csv(P7/'conti_tutti.csv');s=pd.read_csv(P7/'capienze_tutte.csv')
    assert len(a)==2604 and len(s)==3048
    assert a.errore.max()<1e-7 and a.groupby(['area','gruppo','scenario','modello']).size().eq(1).all()
    for z in [a,s]:
        np.testing.assert_allclose(z.finale,10000*(1+z.forti/100)*(1+z.altri69/100),rtol=1.e-9)
        np.testing.assert_allclose(z.attivi+z.indice+z.cassa+z.diritti,100,atol=1.e-7)
    d=pd.read_csv(P7/'incroci_tutti.csv');assert len(d)==2232
    seg=pd.read_csv(P7/'segmenti_tutti.csv')
    np.testing.assert_allclose(seg.totale,seg.giorno+seg.notte+seg.dividendi+seg.incerto+seg.scarto+seg.costi,atol=1e-7)
    np.testing.assert_allclose(seg.totale,seg.indice+seg.attivi,atol=1e-7)
    agg=[]
    for m in AREAS:
        e=area(m);g='FULL';plans=read(m,g);run=engine(e,g);ref=load(P7/f'{m}_stress.npz')
        n=0
        for lag in (1,2):
            for pct,f in [('10',.1),('3',.03),('1',.01),('01',.001)]:
                sc=f'c{lag}entrambi'+pct;S[sc]=(lag,f,15,10)
                for tag in ['Z','I150','B','I']:
                    v=run(plans[tag],sc,False,True)
                    np.testing.assert_array_equal(v,ref[sc+tag]);n+=1
        b=a[a.area==m]
        agg.append(dict(area=m,conti=len(b),eseguiti=b.eseguiti.sum(),eseguiti_confrontati=b[b.modello.isin(['Z','I150','B','T','F'])].eseguiti.sum(),errore_max=b.errore.max(),conti_capienza=(s.area==m).sum(),percorsi_python_capienza=n,incroci=(d.area==m).sum()))
        print(agg[-1],flush=True)
    out(agg,'collaudo')
if __name__=='__main__':main()
