"""Diagnosi aggiunta dopo la prima lettura. Solo il bacino dei leader USA cambia.
Mantiene gli stessi fold, modelli e regole congelate. Nessuna scelta di variante in base al saldo."""
import selettore as s
from pathlib import Path
import numpy as np,pandas as pd
from conto.motore import run,dates,mo
R=Path('et208')
code=Path('et208/selettore.py').read_text().split("if __name__==")[0]
assert code.count('np.where(us&np.isfinite(um)')==1
g={'__name__':'settori'}
exec(code.replace('np.where(us&np.isfinite(um)','np.where(us&np.isin(np.arange(len(us)),sec)&np.isfinite(um)'),g)
a,b,c,ic,stages,bs,ix=g['generate']()
p=dict(np.load(R/'piani.npz'))
np.testing.assert_array_equal(bs,p['beta'])
np.testing.assert_array_equal(np.array(c,object)[:,6],pd.read_csv(R/'fold.csv').scelta.values)
rows=[];reg=[]
for k in ['NE0','NE1','NL1']:
    for i,rep in enumerate(ix):
        w=np.array(a[k][i]);orig=p[k][p[k][:,0]==rep,1:]
        if k=='NL1':
            np.testing.assert_array_equal(w,orig);continue
        for model in ['U-A','UNICA']:
            rec,v,f=run(w[:,0],w[:,1:3],model=model,confirm=w[:,3].astype(bool),ramo='P')
            ext=mo[26];r=100*((v[-1]/v[ext])**(365.2425/(dates[-1]-dates[ext]).days)-1)
            rec.update(paniere=rep,modello=model,variante=k,esterno=r,dd_esterno=100*(1-v[ext:]/np.maximum.accumulate(v[ext:])).max(),piani=len(w))
            rows.append(rec)
        reg.extend([[rep,k,*t] for t in w])
x=pd.DataFrame(rows);z=pd.read_csv(R/'conti.csv').query('scenario=="base"')
out=x.merge(z[['paniere','modello','variante','esterno','dd_esterno','cagr']],on=['paniere','modello','variante'],suffixes=['','_ampio'],validate='one_to_one')
out['delta']=out.esterno-out.esterno_ampio;out.to_csv(R/'settori.csv',index=False)
pd.DataFrame(reg,columns='paniere variante indice id1 id2 conferma proxy'.split()).to_csv(R/'settori_piani.csv.gz',index=False)
print(out.query('paniere==0')[['variante','modello','cagr','esterno','dd_esterno','delta']]);print(out.query('paniere>0').groupby(['modello','variante']).delta.agg(['median',lambda v:(v>0).sum()]))
