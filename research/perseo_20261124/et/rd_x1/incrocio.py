from pathlib import Path
import pandas as pd,numpy as np
from criteri import S
P=Path('out')
t=pd.read_csv('x1/confronto_g3.csv')
df=pd.concat([pd.read_csv(P/f'{f}.csv') for f in ['base','prova']])
df=df[(df.gruppo=='FULL')&(df.regola=='Z')].set_index(['area','scenario'])
rerun=[]
for row in t.itertuples():
    key=(row.lag,row.volume,row.pb,row.stop)
    sc=next((k for k,v in S.items() if v==key),f'f{row.lag}_{int(100*row.volume)}_{row.pb}_{row.stop}')
    rerun.append(df.loc[(row.area,sc),'finale'])
assert len(t)==48
t['finale_X1_Z']=rerun
t['differenza']=t.finale_X1_Z-(10000+t.Z*100)
print(t.differenza.abs().max())
assert t.differenza.abs().max()<.01
t.to_csv(P/'incrocio_g3.csv',index=False,float_format='%.12g')
print(t.assign(positivo=t.vantaggio_log>0).groupby('area').positivo.sum())
u=t.pivot(index=['area','lag','pb','stop'],columns='volume',values='vantaggio_log')
u['variazione']=u[.01]-u[.10]
u.to_csv(P/'effetto_volume_W.csv',float_format='%.9g')
v=pd.read_csv('x1/g3_full.csv');v=v[v.metodo.isin(['Z','P','Q','W','K','C','J'])]
b=pd.read_csv('x1/g3_72.csv')
v=v.merge(b[['area','scenario','metodo','inf','sup','p']],on=['area','scenario','metodo'],how='left')
v['relativo']=100*(v.finale/v.finale_Z-1)
v[['area','scenario','metodo','finale','relativo','cagr','dd','stallo','inf','sup','p']].to_csv(P/'g3.csv',index=False)
