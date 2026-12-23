from pathlib import Path
import numpy as np,pandas as pd
T=Path('tmp16');R=Path('eq16')
D=['2025-09-03','2026-07-02']
z=np.load('tmp15/prezzi.npz');days=pd.DatetimeIndex(z['dates']);names=pd.Index(z['tickers'][:-2]);s=np.load('tmp12/barre.npz')
o,lo,hi,cl,vol,div,sp,obs=np.moveaxis(s['raw'],2,0)
pc=s['pc'];med=s['med'];div=np.nancumsum(div,0);rows=[]
meta=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin')
for date,end,codes in [(D[0],'2025-10-02',['IE00B6R52036','IE00BQQP9F84','IE00BLPK3577']),(D[1],'2026-08-04',['IE00BDFBTQ78','IE00BMC38736','IE0005TF96I9'])]:
 k=days.get_loc(date);l=days.get_loc(end)
 for isin in codes:
  i=names.get_loc(isin)
  rows.append([date,end,isin,meta.symbol[isin],o[k,i],o[l,i],(o[l,i]+div[l,i]-div[k,i])/o[k,i]-1,med[k,i],int(.01*med[k,i]),int(.01*med[k,i])*o[k,i],cl[k-1,i]/cl[k-64,i]-1])
f=pd.DataFrame(rows,columns='data fine isin ticker apertura uscita rendimento mediana20 tetto_quote tetto_euro storico63'.split())
f.to_csv(T/'titoli.csv',index=False);print(f.round(4).to_string(index=False))
p=pd.read_csv(T/'proposte_C.csv');idx=np.load('tmp12/panieri_id.npy')
# Sensibilità storica rimuovendo una proposta matura per volta.
rows=[]
for d in D:
 for tag in 'HC':
  a=p[p.replica==0]
  q=a[(a.date==d)&(a.market=='TR')].iloc[0]
  z=a[(a.end<d[:7]+'-01')&a.net.notna()]
  if tag=='H':z=z[z.active]
  for i in [None]+list(z.index):
   t=z.drop(i) if i is not None else z;u=t[t.market=='TR']
   prob=lambda x:(1+x.win.sum())/(2+len(x))
   fr=(prob(t)+prob(u))/2;gain=q.pred+(t.bias.mean()+u.bias.mean())/2
   rows.append([d,tag,z.at[i,'date'] if i!=None else '-',z.at[i,'market'] if i!=None else '-',gain,fr,gain>0 and fr>.5])
f=pd.DataFrame(rows,columns='data ramo escluso area vantaggio frequenza passerebbe_se_attivo'.split());f.to_csv(R/'influenza.csv',index=False)
print(f[f.escluso!='-'].groupby(['data','ramo']).passerebbe_se_attivo.agg(['sum','size']))
print(f[(f.escluso==D[0])&(f.area=='TR')])
# Frequenza dei cambi, rispetto al numero di date uniche.
u={b:np.load(T/b/'plans_TR_D.npz')['plan'][idx] for b in 'HC'}
k=np.load('tmp201/piani_TR.npz');ix=k['ix']
rows=[]
for j in range(len(ix)):
 h,c=[u[b][:,j,6].astype(bool) for b in 'HC'];assert np.array_equal(u['H'][h&c,j,:2],u['C'][h&c,j,:2])
 if (h|c).any():rows.append([days[ix[j]],int(h[-1]),int(c[-1]),h[:-1].sum(),c[:-1].sum(),(h&c)[:-1].sum(),(h^c)[:-1].sum()])
v=pd.DataFrame(rows,columns='data H C H90 C90 entrambi90 diversi90'.split());print(v);v.to_csv(R/'scambi.csv',index=False)
# Serie dei mesi vincenti del paniere e selezionati a inizio ciclo.
g=pd.read_csv(T/'scelti.csv');print('esclusi',sum(~g.ammesso_benchmark))
d=pd.read_csv(T/'mesi.csv').query('id==0')
print(d.assign(rel=np.log1p(d.HX)-np.log1p(d.EW)).nlargest(7,'rel')[['mese','HX','EW','coppia','rel']])
print(g.nlargest(10,'rendimento').to_string(index=False))
