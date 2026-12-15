"""Descriptive decomposition after the primary comparisons. No refit or new rule."""
from pathlib import Path
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parent/'out'
def read(key):return pd.read_csv(root/(key+'.csv'),float_precision='round_trip')
fore=read('forecasts').query('not remove')
logs=read('monthly').query('month>="2022-01"')
rows=[]
for m in ['EU','USA','TR']:
    panel=fore[fore.market==m].pivot(index='month',columns='rule',values='loss')
    acc=logs[logs.market==m].pivot(index='month',columns='rule',values='logret')
    assert panel.index.equals(acc.index) and len(acc)==58
    for rb,base in [('KX','C'),('KX','K'),('KX','E14'),('R','C'),('L','S')]:
        d=acc[rb]-acc[base]
        r=dict(market=m,rule=rb,ref=base,log_wins=(d>1.e-12).sum(),log_sum=d.sum(),
               log_best3='|'.join(d.nlargest(3).index),log_trim3=d.drop(d.nlargest(3).index).sum())
        if base in panel.columns:
            x=panel[base]-panel[rb]
            key=x.nlargest(3).index
            r.update(loss_wins=(x>1.e-14).sum(),loss_sum=x.sum(),loss_best3='|'.join(key),
                     loss_sum_best3=x.loc[key].sum(),skill=x.sum()/panel[base].sum(),
                     skill_trim3=x.drop(key).sum()/panel[base].drop(key).sum(),
                     log_trim_loss3=d.drop(key).sum())
        rows.append(r)
res=pd.DataFrame(rows)
assert len(res)==15
res.to_csv(root/'diagnosi45.csv',index=False,float_format='%.15g')
print(res.query("market=='EU'").to_string(index=False))
