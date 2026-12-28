"""W24. Confronti appaiati per calendario. Usa i soli esiti privati W24."""
from pathlib import Path
import numpy as np,pandas as pd
w=Path('W24');p=w/'privato'
gs=['FULL']+[f'{i:02}{j}' for i in range(1,16) for j in 'AB']
areas=['TR','USA','EU']
cmp=[('D_I','D'),('XD101_I','XD101'),('M1213_I','T_I'),('D_I','M1213_I'),('V','D_I'),('B','V'),('Q','B'),('P','Q')]+[('P',k) for k in ['D_I','XD101_I','R','R010','T_I']]+[('N','D_I'),('J','D_I')]
names=list(dict.fromkeys([k for pair in cmp for k in pair]))
def read(s):return pd.read_csv(p/(s+'.csv'),float_precision='round_trip')
def save(rows,fn,cols=None):
 t=pd.DataFrame(rows,columns=cols.split()) if cols else rows
 t.to_csv(w/(fn+'.csv'),index=False,float_format='%.12g')
 return t
def scope(a):return a.assign(ambito=np.where(a.gruppo=='FULL','catalogo','panieri'))
def summarize(df,suf=''):
 cols=['CAGR','maxDD','Sharpe','vol','saldo','ordini','stop','costi','limitati','anno24','anno25','anno26']
 k=['ambito','area','scenario','metodo']
 group=scope(df).groupby(k)
 t=group[cols].median()
 t['p10']=group.CAGR.quantile(.1);t['DDpeggiore']=group.maxDD.min();t['n']=group.size()
 return save(t.reset_index(),'risultati'+suf)
def contrast(df,pairs,suf=''):
 rows=[]
 for (area,ambito,sc),z in scope(df).groupby(['area','ambito','scenario']):
  t=z.set_index(['metodo','gruppo']).select_dtypes('number').sort_index()
  for a,b in pairs:
   d=t.loc[a]-t.loc[b];u=d.CAGR;v=d.maxDD
   rows.append([area,ambito,sc,a,b,u.median(),u.quantile(.1),sum(u>1e-8),sum(abs(u)<=1e-8),sum(u< -1e-8),v.median(),sum(v>1e-8),sum((u>1e-8)&(v>1e-8)),d.Sharpe.median(),d.vol.median(),d.ordini.median(),d.costi.median(),d.stop.median(),d.saldo.median()])
 return save(rows,'confronti'+suf,'area ambito scenario variante riferimento delta p10 meglio pari peggio deltaDD difende entrambi deltaSharpe deltaVol deltaOrdini deltaCosti deltaStop deltaSaldo')
def calendar(area,labels,suf):
 series=[];trace=[]
 for g in gs:
  with np.load(p/(suf+g+'_'+area+'.npz')) as file:
   dt=pd.DatetimeIndex(file['dates']);mo=file['month'];m=dt[int(file['start'])+mo]
   assert len(m)==35 and m[0]==pd.Timestamp('2024-01-02') and m[-1]==pd.Timestamp('2026-11-02')
   nav=np.stack([file[n][mo] for n in labels]);series.append(np.diff(np.log(nav),axis=1))
   if g=='FULL':
    for k,v in zip(labels,nav):
     for t,x in zip(m,v):trace.append([area,k,str(t.date()),x])
 arr=np.stack(series,axis=1)
 return arr,m,trace
def inference(pairs,labels,suf='',src='',ref=None):
 rng=np.random.default_rng(20261228)
 idx=((rng.integers(0,34,(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
 counts=np.stack([np.bincount(v,minlength=34) for v in idx])
 reps=[];cells=[];periods=[];trace=[];monthly=[]
 for area in areas:
  arr,m,tr=calendar(area,labels,src);trace+=tr
  dur=np.diff(m.values).astype('timedelta64[D]').astype(float);years=dur.sum()/365.2425
  def annual(a,days):return 100*np.expm1(a.sum(-1)*(365.2425/days.sum()))
  ori=annual(arr,dur);boot=100*np.expm1((arr@counts.T)/years)
  for a,b in pairs:
   i=labels.index(a);j=labels.index(b)
   for kind,sl in [('panieri',slice(1,None)),('catalogo',slice(0,1))]:
    v=np.median(ori[i,sl]-ori[j,sl])
    if ref is not None:
     x=ref.query("area==@area and ambito==@kind and scenario=='base' and variante==@a and riferimento==@b")
     assert len(x)==1 and abs(x.delta.iloc[0]-v)<1e-9
    reps.append(np.median(boot[i,sl]-boot[j,sl],axis=0))
    cells.append([area,kind,a,b,v])
    data=arr[[i,j],sl,:]
    def omit(remove):
     k=~np.isin(np.arange(34),remove)
     u=annual(data[:,:,k],dur[k]);return np.median(u[0]-u[1])
    monthly_dif=100*(np.expm1(data[0])-np.expm1(data[1]))
    for k,t in enumerate(m[:-1]):
     x=monthly_dif[:,k];monthly.append([area,kind,a,b,str(t.date())[:7],np.median(x),sum(x>1e-8),sum(x< -1e-8)])
    high=np.argsort(-np.median(data[0]-data[1],axis=0),kind='stable')[:3]
    loo=np.array([omit([k]) for k in range(34)])
    periods.append([area,kind,a,b,v,omit(np.arange(24,34)),loo.min(),loo.max(),sum(loo>1e-8),omit(high),' '.join(str(m[k].date())[:7] for k in high)])
 samples=np.stack(reps);se=samples.std(1,ddof=1);ok=se>1.e-10
 theta=np.array([r[-1] for r in cells])
 z=np.abs((samples[ok]-theta[ok,None])/se[ok,None])
 c=np.quantile(z.max(0),.95)
 for r,s in zip(cells,se):
  a=r[-1];r.extend([s,a-c*s if s>1e-10 else np.nan,a+c*s if s>1e-10 else np.nan,c])
 out=save(cells,'intervalli'+suf,'area ambito variante riferimento delta dev inf sup soglia')
 save(periods,'periodi'+suf,'area ambito variante riferimento delta senza2026 min_omissione max_omissione omissioni_positive senza_tre mesi_rimossi')
 save(trace,'curve'+suf,'area metodo data saldo')
 save(monthly,'mesi'+suf,'area ambito variante riferimento mese scarto_mensile meglio peggio')
 print('Contrasti',len(cells),'stimabili',sum(ok),'soglia',c,'escludono zero',sum((out.inf>0)|(out.sup<0)))
if __name__=='__main__':
 df=read('conti');assert len(df)==93*14*4 and not df.duplicated(['area','gruppo','scenario','metodo']).any()
 assert df.erroreNAV.max()<1.e-6 and df.cassaMin.min()>=-1.e-6
 print(len(df),'conti, max errore NAV',df.erroreNAV.max(),'minimo cassa',df.cassaMin.min())
 res=summarize(df);c=contrast(df,cmp)
 same=['CAGR','maxDD','saldo','ordini','stop','costi','vol','Sharpe']
 keys=['ambito','area','scenario','metodo']
 f=pd.read_csv(w/'controllo23.csv').set_index(keys);x=res.set_index(keys)
 k=x.index.intersection(f.index);assert len(k)==108
 np.testing.assert_allclose(f.loc[k,same],x.loc[k,same],rtol=1.e-10,atol=1.e-8)
 print('W23, riepiloghi coerenti',len(k),'campi',len(same))
 save(scope(read('log')).groupby(['ambito','area']).agg({'gain_S11':'sum','previsioni_S11':'sum','segni_S11':'sum','mesi_ridotti':'sum','scala_media':'mean','distanze':'sum'}).reset_index(),'stima')
 save(scope(read('azioni')).groupby(['ambito','area','variante','controllo']).agg({'sedute':'sum','nomi':'sum','pesi':'sum','budget':'sum','esposizione_delta':'mean','esposizione':'mean'}).reset_index(),'azioni')
 save(scope(read('liquidita')).groupby(['ambito','metodo','scenario']).agg({'acquisti':'sum','vol_assente':'sum','sopra_volume':'sum','med_assente':'sum','sopra_uno_percento':'sum','massimo_pct':'max'}).reset_index(),'liquidita')
 inference(cmp,names,ref=c)
