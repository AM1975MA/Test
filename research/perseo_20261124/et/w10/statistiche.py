"""Intervalli indicativi simultanei sulle sei differenze predefinite."""
from pathlib import Path
import numpy as np,pandas as pd
B=Path('W10');areas=['TR','USA','EU']
a=pd.concat([pd.read_csv(B/f'{m}_conti.csv') for m in areas],ignore_index=True)
b=pd.concat([pd.read_csv(B/f'{m}_mesi.csv') for m in areas],ignore_index=True)
a.to_csv(B/'conti.csv',index=False)
rng=np.random.default_rng(101226)
idx=((rng.integers(34,size=(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
out=[];boot=[];annual=[]
for m in areas:
 x=b[(b.area==m)&(b.scenario=='base')].pivot(index='mese',columns='modello',values='logret')
 z=a[(a.area==m)&(a.scenario=='base')].set_index('modello')
 assert len(x)==34
 dt=pd.DatetimeIndex(np.load('rebuild/senza/grid_'+m+'d2.npz')['dates'])
 years=(dt[-1]-dt[dt.searchsorted('2024-01-01')]).days/365.2425
 np.testing.assert_allclose(100*np.expm1(x.sum()/years),z.loc[x.columns].CAGR)
 for name,y in x.items():
    by=y.groupby(y.index.str[:4]).sum()
    ii=np.argsort(y.values)[-3:]
    annual.append([m,name,*np.expm1(by)*100,','.join(y.index[ii]),100*np.expm1((y.sum()-y.iloc[ii].sum())/years)])
 for k in ['Locale','Esteso']:
    h=x[k].values;ref=x.R10_UNICA.values
    def delta(i):return 100*(np.exp(h[i].sum(-1)/years)-np.exp(ref[i].sum(-1)/years))
    diff=h-ref;drop=diff.argsort()[-3:]
    boot.append(delta(idx))
    out.append([m,k,delta(np.arange(34)),z.loc[k].DD-z.loc['R10_UNICA'].DD,delta(np.setdiff1d(np.arange(34),drop)),','.join(x.index[drop]),(diff>1.e-10).sum(),(diff< -1.e-10).sum()])
df=pd.DataFrame(out,columns='area selettore delta_CAGR delta_DD delta_senza3 mesi_azzerati positivi negativi'.split())
v=np.array(boot);std=v.std(1,ddof=1);keep=std>1.e-10
q=np.quantile((abs(v[keep]-df.delta_CAGR.values[keep,None])/std[keep,None]).max(0),.95)
df['min95']=df.delta_CAGR-q*std;df['max95']=df.delta_CAGR+q*std
df.to_csv(B/'bande.csv',index=False);print(df.round(3).to_string(index=False))
an=pd.DataFrame(annual,columns='area modello anno2024 anno2025 gen_ott_2026 tre_mesi CAGR_senza3'.split())
an.to_csv(B/'anni.csv',index=False)
print(an[an.area=='TR'].round(2).to_string(index=False))
