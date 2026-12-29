"""Esiti delle coppie, inclusi confronti su date appaiate."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from intervalli import bande
from criteri import G
U,O=map(Path,sys.argv[1:3])
def save(x,k):pd.DataFrame(x).to_csv(O/(k+'.csv'),index=False,float_format='%.10g')
pairs=[(k,'R') for k in ['K','X','C','CC']]+[(k,'C') for k in 'ABVDW']+[('C','CC')]
areas=['TR','USA','EU']
aud=[];tot=[];keys=[];cols=[];paired=[]
for m in areas:
    aud.append(pd.read_csv(U/f'{m}_audit.csv'))
    z=pd.read_csv(U/f'{m}_ranking.csv')
    for (g,i),df in z.groupby(['gruppo','modello']):
        d=df.dropna(subset=['coppia'])
        tot.append(dict(area=m,gruppo=g,modello=i,revisioni=len(df),valide=len(d),mancanti=len(df)-1-len(d),
            **d['IC primo secondo coppia rialzi ribassi esatti alto1 basso2 qualita'.split()].mean().to_dict(),
            pre=d[d.t<47].coppia.mean(),dal24=d[d.t>=48].coppia.mean(),cambi=100*df.cambio.mean()))
    for i,j in pairs:
        x=z.pivot(index=['t','gruppo'],columns='modello',values='coppia')
        v=(x[i]-x[j]).unstack('gruppo').reindex(index=np.arange(82),columns=G)
        for g in G:
            b=x.xs(g,level=1)[[i,j]].dropna()
            paired.append(dict(area=m,gruppo=g,prova=i,base=j,n=len(b),media_prova=b[i].mean(),media_base=b[j].mean(),delta=v[g].mean(),
                 migliori=(v[g]>1e-10).sum(),pari=(abs(v[g])<=1e-10).sum()))
        for g,a in [('catalogo',v.FULL),('meta',v.iloc[:,1:].mean(axis=1))]:
            keys.append(dict(area=m,gruppo=g,prova=i,base=j));cols.append(a.values)
save(pd.concat(aud),'audit')
save(tot,'graduatorie')
save(paired,'appaiati')
save(bande(keys,cols),'bande_coppie')
