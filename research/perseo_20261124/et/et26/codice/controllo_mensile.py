"""Ricostruzione dalla sola esportazione delle previsioni alle aperture mensili."""
import pandas as pd,numpy as np
from pathlib import Path
df=pd.concat([pd.read_csv(x) for x in sorted(Path('risultati/previsioni').glob('*.csv.gz'))],ignore_index=True)
assert not df.duplicated(['market','ticker','data']).any()
tab=pd.read_csv('risultati/sintesi.csv')
for t,c,b in [(26,'L','P'),(27,'X','M'),(27,'Cred','M')]:
    rows=df[(df['n'+str(t)]>0)&df.rM.notna()]
    assert (rows['ultimo'+str(t)]<=rows.vigilia).all()
    for met,k,target in [('Brier','p',(rows.rM>0).astype(float)),('MSE','r',rows.rM)]:
        for i,col in [(c,'err_mod'),(b,'err_base')]:
            mean=((target-rows[f'{t}_{i}_{k}'])**2).groupby([rows.market,rows.data]).mean().groupby(level=0).mean()
            obs=tab.query('test==@t and h=="M" and metrica==@met and modello==@c and base==@b').set_index('market')
            np.testing.assert_allclose(mean,obs.loc[mean.index,col],rtol=1.e-7)
print(len(df),'righe, 36 errori medi confermati')
