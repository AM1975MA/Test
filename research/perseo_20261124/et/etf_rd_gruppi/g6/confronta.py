"""Scomposizione dei piani e confronto su base empirica comune."""
from origine import *
from sintesi6 import results
def report():
    rows=[];stat=[]
    for m in AREAS:
        e=area(m)
        for g in G:
            mat=load(D6/f'{m}_{g}_O.npz')
            for sc in S:
                X={i:1.e4*monthly(mat[sc+t],e['mo']) for i,t in enumerate(TAGS_O[1:])}
                parts=effect(X)
                for k,v in parts.items():
                    n=(mat['bits']==k).sum()
                    rows.append(dict(area=m,gruppo=g,scenario=sc,origine=k,sedute=n,totale=v.sum(),
                        per100=100*v.sum()/n if n else np.nan,**{r:v[MASK[r]].sum() for r in ('ord22','forti','altri69','triennio')}))
        print(m,flush=True)
    a=put(rows,'scomposizione_totale',True)
    put(a[a.gruppo=='FULL'],'scomposizione')
    for (m,sc,k),b in a[a.gruppo!='FULL'].groupby(['area','scenario','origine']):
        stat.append(dict(area=m,scenario=sc,origine=k,usati=(b.sedute>0).sum(),sedute=b.sedute.sum(),positivi=(b.totale>1.e-7).sum(),
          media=b.totale.mean(),mediana=b.totale.median(),per100=100*b.totale.sum()/b.sedute.sum(),ord22=b.ord22.mean(),forti=b.forti.mean(),altri69=b.altri69.mean()))
    put(stat,'origini_meta')
if __name__=='__main__':
    results('O',TAGS_O);report()
