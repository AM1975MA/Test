from pathlib import Path
import pandas as pd,numpy as np
W=Path('W04')
def gather(k):
 a=pd.concat([pd.read_csv(W/f'{k}_{m}.csv',float_precision='round_trip') for m in ['TR','USA','EU']],ignore_index=True)
 return a
areas=['TR','USA','EU'];keys=['C63','mobile','calo','congiunta','globale']
t=gather('mesi').query('scenario=="base"').pivot(index='mese',columns=['area','metodo'],values='log')
f=gather('flussi').query('scenario=="base"').pivot(index='mese',columns=['area','nomi','riserva'],values='log')
assert len(t)==len(f)==55 and not t.isna().any().any() and not f.isna().any().any()
audit=gather('audit');ledger=gather('interni');pref=gather('tagli')
assert len(audit)==195 and audit.errori.max()==0 and audit.gap.min()>=5
assert len(ledger)==165*9 and ledger.finestre.min()>=12 and ledger.gap.min()>=5
assert len(pref)==972 and pref.errore.max()<1.e-6
print('Gaps',audit.gap.min(),ledger.gap.min(),'errore',max(pref.errore.max(),ledger.errore.max()))
main=[(m,k,t[m,k].values,t[m,'R'].values) for m in areas for k in keys]
add=[(m,k,f[m,'C',k].values,f[m,'R',k].values) for m in areas for k in ('R','C','no')]
years=1676/365.2425
def cg(x):return np.expm1(x/years)*100
rows=[];B=50000
for b in (3,6,12):
 rng=np.random.default_rng(20261225+b)
 idx=((rng.integers(55,size=(B,54//b+1,1))+np.arange(b))%55).reshape(B,-1)[:,:55]
 counts=np.zeros((B,55));np.add.at(counts,(np.arange(B)[:,None],idx),1)
 for family,cols in [('principale',main),('riserva',add)]:
  a,c=[np.array([j[i] for j in cols]).T for i in [2,3]]
  samples=cg(counts@a)-cg(counts@c);d=cg(a.sum(0))-cg(c.sum(0))
  sd=samples.std(0,ddof=1);keep=sd>1.e-10
  crit=np.quantile(np.max(abs((samples[:,keep]-d[keep])/sd[keep]),axis=1),.95)
  for j,(m,k,xx,yy) in enumerate(cols):
   rows.append([family,m,k,b,d[j],d[j]-crit*sd[j],d[j]+crit*sd[j],bool(keep[j])])
bands=pd.DataFrame(rows,columns='famiglia area metodo blocco delta min95 max95 distinti'.split());bands.to_csv(W/'bande.csv',index=False)
print(bands[bands.blocco==6].round(2).to_string(index=False))
data=[]
for m,k in t.columns:
 x=t[m,k];v=t[m,'R'];u=x-v
 data.append([m,k,(u>1.e-9).sum(),(u< -1.e-9).sum(),cg(x.sum()-u.nlargest(3).sum())-cg(v.sum()),' '.join(u.nlargest(3).index),cg(x.sum()-x.nlargest(3).sum())])
pd.DataFrame(data,columns='area metodo vinti persi delta_senza3 mesi cagr_azzerati3'.split()).to_csv(W/'omissioni.csv',index=False)
for k in ['risultati','riserva','gestione','esclusioni']:
 gather(k).to_csv(W/(k+'.csv'),index=False)
aa=[]
for m in areas:
 cov=gather('copertura').query('area==@m').tail(55)
 fit=pd.read_csv(W/f'fit_{m}.csv')
 assert fit.gap.min()>=5
 rr=gather('rimozioni').query('area==@m')
 assets=pd.read_csv(W/f'assetti_{m}.csv')
 aa.append([m,fit.gap.min(),len(rr),sum(rr.effetto>0),sum(rr.effetto<0),assets.riserva_R.sum(),assets.riserva_C.sum(),*cov.iloc[:,2:8].sum().values])
pd.DataFrame(aa,columns='area minimo_fit scambi positivi negativi riserva_R riserva_C proxy_primo proxy_dieci geo settore famiglia tutte'.split()).to_csv(W/'controlli.csv',index=False)
# Controllo Wolfram sui quattro conti TR, serie in ordine RR, RC, CR, CC.
x=np.array([f['TR',k,j] for k in ['R','C'] for j in ['R','C']])
s="""x=N[DATI/10^11]; y=1676/365.2425; saldi=10000 Exp[Total /@ x]; g=100((saldi/10000)^(1/y)-1);{saldi,g,saldi[[4]]-saldi[[2]],g[[4]]-g[[2]],g[[4]]-g[[1]],g[[3]]-g[[1]]}"""
(W/'verifica.wl').write_text(s.replace('DATI',str(np.rint(x*1.e11).astype('int64').tolist()).replace('[','{').replace(']','}')))

