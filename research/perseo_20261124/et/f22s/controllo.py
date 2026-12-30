"""Riscontro descrittivo indipendente della base, senza importare lo stimatore. Nessun nuovo adattamento."""
import numpy as np,pandas as pd
from pathlib import Path
src=Path('f22s')
df=pd.read_csv(src/'cataloghi.csv')
measures=[]
for m in ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as data:
        mo=data['mo']
    for sc in ('c1','c2'):
        with np.load(f'sim22/{m}_FULL_{sc}_fit.npz') as a:
            z,st,p,w,rami,azioni,choice=(a[k] for k in ('z','st','pred','test','rami','azioni','choice'))
        k=z[:,1].astype(int)
        idx=np.searchsorted(mo,k,side='right')-1
        plan=np.searchsorted(mo,z[:,0],side='right')-1
        benefit=(rami[:,0,10]-rami[:,1,10])*10000/z[:,4]
        half=(rami[:,2,10]-rami[:,0,10])*10000/z[:,4]
        eligible=np.isfinite(p[:,0])&np.isfinite(benefit)
        for tag,msk in [('82',idx>=0),('36',(idx>=24)&(idx<60)),('fuori36',(idx<24)|(idx>=60))]:
            for state,quiet in [('tutte',idx>=0),('calma',st[:,0]==1)]:
                x=msk&quiet&eligible
                sub=df[(df.area==m)&(df.ritardo==sc)&(df.finestra==tag)&(df.stato==state)&(df.separati==0)]
                f=sub[sub.gruppo=='F22'].iloc[0]
                model=-p[x,0]*10000;target=benefit[x]
                average=np.array([benefit[(k<=mo[j]-15)&np.isfinite(benefit)].mean() for j in plan[x]])
                np.testing.assert_allclose(average,-10000*w[x,0,0],atol=1.e-9)
                np.testing.assert_allclose(np.sqrt(np.mean((model-target)**2)),f.rmse_pb)
                assert f.n==x.sum()
                se=np.mean((model-target)**2)
                np.testing.assert_allclose(100-100*se/np.mean((average-target)**2),f.vs_media,atol=1.e-8)
                q=azioni[x,-1]
                adj=np.where(q==1,0.,np.where(q==.5,half[x],-target))
                np.testing.assert_allclose(adj.mean(),f.azione_vs_intero_pb,atol=1.e-8)
                assert (sub.loc[sub.cambi_p==0,'azione_vs_P_pb'].abs()<1.e-9).all()
                np.testing.assert_allclose(100-100*sub.mse/se,sub.vs_F22,atol=1.e-6)
                measures.append(dict(area=m,ritardo=sc,finestra=tag,stato=state,n=x.sum(),media_scelta=(choice[plan[x],0]==0).sum(),
                    correlazione=np.corrcoef(model,target)[0,1],errore_medio_pb=(model-target).mean(),
                    effettivo_mediano_pb=np.median(target),previsto_mediano_pb=np.median(model),
                    effetto_meta_pb=np.median(half[x]+.5*target)))
for name,y in df.query("area=='TR' and ritardo=='c1' and separati==0 and stato=='tutte'").groupby('gruppo'):
    r=y.set_index('finestra')
    np.testing.assert_allclose((r.mse*r.n)['82'],(r.mse*r.n)[['36','fuori36']].sum())
pd.DataFrame(measures).to_csv(src/'riscontro.csv',index=False,float_format='%.10g')
print(len(measures),'controlli OK')
