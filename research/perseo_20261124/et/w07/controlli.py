from pathlib import Path
import numpy as np,pandas as pd
B=Path('W07')
out=[];monthly=[]
for pref in ['','cal_']:
 t=pd.read_csv(B/(pref+'risultati.csv'))
 a=np.load(B/(pref+'nav.npz'));b=np.load(B/(pref+'ordini.npz'))
 for x in t.itertuples():
  name='_'.join([x.area,x.versione,x.modello,x.scenario]);nav=a[name];d=pd.DatetimeIndex(a[x.area+'_date']);o=b[name]
  k=np.where(~d.to_period('M').duplicated())[0];assert len(k)==83 and d[-1]==pd.Timestamp('2026-11-02')
  j=k[-1-x.mesi];n=nav[j:]
  c=100*np.expm1(np.log(n[-1]/n[0])*365.2425/(d[-1]-d[j]).days)
  dd=100*(1-n/np.maximum.accumulate(n)).max()
  assert abs(c-x.CAGR)<1.e-9 and abs(dd-x.DD)<1.e-9 and abs(n[-1]-x.finale)<1e-6
  assert (o['day']>=j).sum()==x.ordini and x.errore_contabile<1e-6
  if x.mesi==82:
   r=nav[k[1:]]/nav[k[:-1]]-1
   monthly.extend([[name,str(d[i].to_period('M')),nav[i],v] for i,v in zip(k,r)])
   for sl in [slice(0,48),slice(48,82),slice(0,82)]:
    v=r[sl];i=k[sl.start];e=k[sl.stop];years=(d[e]-d[i]).days/365.2425;z=np.log1p(v)
    out.append([name,d[i],d[e],len(v),int((v>0).sum()),100*np.expm1(z.sum()/years),100*np.expm1(np.sort(z)[:-3].sum()/years),100*max(v),100*min(v)])
print('Conti e mesi',len(monthly)//82,len(monthly))
assert len(monthly)==288*82
x=pd.DataFrame(out,columns='conto inizio fine mesi positivi CAGR senza_tre_migliori massimo minimo'.split())
print(x[x.conto.isin(['TR_csv_E0414_base','TR_doppio_E0414_base','TR_csv_E0414_joint'])].round(3).to_string(index=False))
x.to_csv(B/'concentrazione.csv',index=False)
pd.DataFrame(monthly,columns='conto mese capitale rendimento'.split()).to_csv(B/'mesi.csv.gz',index=False)
t=pd.concat(pd.read_csv(B/(p+'risultati.csv')) for p in ['','cal_'])
print(t.query("area=='TR' and modello=='E0414' and mesi==34").pivot(index='versione',columns='scenario',values='CAGR').round(3))
print(t.query("versione=='csv'")[['delta_CAGR','delta_DD','max_scarto_NAV']].abs().max())
assert t.query("versione=='csv'")[['delta_CAGR','delta_DD']].abs().max().max()<.01
print(t.query("area=='TR' and versione=='doppio' and modello=='E0414' and scenario=='base'").to_string(index=False))
