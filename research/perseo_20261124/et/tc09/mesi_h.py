"""Verifica descrittiva post hoc. Ancorare i mesi a H storico, non ai risultati di un particolare scenario."""
import numpy as np,pandas as pd,sys,zipfile
from pathlib import Path
out=Path('tc09/out')
with zipfile.ZipFile(Path(sys.argv[1])/'Perseo_F13.zip') as ar:
    h=pd.read_csv(ar.open('f13/rientri/mesi_forti.csv')).query("area=='TR' and regola=='H'")
assert len(h)==13
strong=h[h.mese>='2024-04'].mese.tolist()
assert len(strong)==9 and strong==pd.read_csv(out/'scomposizione.csv').iloc[0].date.split()
rows=[]
with np.load('p09/TR_conti.npz') as z,np.load('p09/TR_piani.npz') as plan:
    dates=pd.DatetimeIndex(plan['date'])[-len(z['fx2024']):]
    mo=np.flatnonzero(~dates.to_period('M').duplicated())
    mask=dates[mo[:-1]].strftime('%Y-%m').isin(strong)
    assert mask.sum()==9 and (~mask).sum()==22
    def pct(a):return 100*np.expm1(a.sum())
    for sc in ['c1','c2','s1','s2']:
        def lr(k):return np.diff(np.log(z[k][mo]))
        for off in range(21):
            a=lr(f'fase{off}_{sc}' if off else f'2024_{sc}_PC')
            for ref in ['Z','I150']:
                b=lr('2024_'+sc+'_'+ref)
                for k,sel in [('H9',mask),('altri22',~mask)]:
                    d=(a-b)[sel]
                    rows.append(dict(scenario=sc,fase=off,rif=ref,gruppo=k,n=sel.sum(),PC=pct(a[sel]),riferimento=pct(b[sel]),
                      relativo=pct(d),senza3=pct(np.sort(d)[:-3]),mesi_sopra=(d>1.e-10).sum()))
t=pd.DataFrame(rows)
t.to_csv(out/'fasi_TR_H.csv',index=False,float_format='%.12g')
print(t.groupby(['gruppo','scenario','rif']).agg(min_PC=('PC','min'),med_PC=('PC','median'),max_PC=('PC','max'),base=('riferimento','mean'),
    vincenti=('relativo',lambda x:(x>0).sum()),senza3=('senza3',lambda x:(x>0).sum())).round(2).to_string())
print(t.query("scenario=='c1' and fase==0").round(2))
