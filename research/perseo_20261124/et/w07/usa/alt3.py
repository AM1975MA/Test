"""Da root. Prova di sensibilità con WeightRule nativo su nastro U87, nessun accesso agli ordini U90 prima del confronto finale."""
from pathlib import Path
import numpy as np,pandas as pd,sys,zipfile,warnings
warnings.filterwarnings('ignore',category=FutureWarning)
sys.path.insert(0,'et208/storia')
import donatore as d
B=Path('usa');F=d.F;P=d.P
with zipfile.ZipFile(next(Path('input/ETF').glob('*F7*.zip'))) as z:
 src=z.read('project/u89/pesi_nativi.py').decode()
 exec(src[src.index('class WeightRule'):src.index('def run(')])
def run(m,bm):
 env=dict(d.__dict__);env['BM']=bm
 src=Path('et208/storia/donatore.py').read_text()
 exec(src[src.index('def combinato'):].replace("'TR'","'"+m+"'").replace('CODA_TR','CODA_'+m).replace('ORDINI_TR','ORDINI_'+m),env)
 anag,names,marks,obs,wt,stop,_=env['get']()
 z=pd.read_csv('W06/ingressi/U75.csv',parse_dates=['date','known','local_known']).query("market==@m and bps==15").set_index('date')
 z['target']=np.where((z['corr']>=.8)&(~z.confirmed)&z.broad_trend.notna(),.5,1.)
 z['target_benchmark']=np.where((z.target==.5)&(z.broad_trend>0),.5,0.)
 book=z[(z.target!=z.target.shift(1,fill_value=1))|(z.target_benchmark!=z.target_benchmark.shift(1,fill_value=0))][['known','target','target_benchmark']]
 cal=pd.read_csv('W07/'+m+'_mom.csv',parse_dates=['date']).set_index('date')
 rule=WeightRule(wt,anag.index,names,cal,'MOMENTO',None)
 out=wt.copy()
 last=None
 z2=np.load('adm/'+m+'.npz');h=pd.DatetimeIndex(z2['dates']);nom=z2['names'];op,cl=[pd.DataFrame(z2[k],index=h,columns=nom) for k in ['op','cl']]
 gap=op/cl.ffill().shift()-1
 idx=[k for k,t in enumerate(names) if t in nom]
 std=adj=-1
 for i,day in enumerate(anag.index):
  goal=rule.before(i,None,None)
  if not rule.pair:continue
  a,b,f=rule.pair
  if day in cal.index:
   current=(a,b) if f else (b,a)
   if current!=last and min(wt[i,a],wt[i,b])>1e-10:anag.iloc[i,anag.columns.get_loc('regular')]=True
   last=current
  if anag.regular.iloc[i]:
   out[i]=goal
   if (wt[i,[a,b]]>1e-8).sum()==1 and (wt[i].sum()>.25 or (wt[i]>1e-8).sum()==1) and np.isfinite(stop[anag.index.get_loc(cal.index[cal.index.searchsorted(day, side="right")-1]):i,[a,b]]).any():
    out[i,a]*=4/3 if f else 2/3;out[i,b]*=2/3 if f else 4/3
  if day in gap.index and m=='USA' and a!=b and a in idx and b in idx:
   k=anag.index.get_loc(day)
   j=gap.index.get_loc(day)-1
   pv=gap.iloc[j]
   def alarm(p):
    q=p*pv[names[a]]+(1-p)*pv[names[b]]
    return ((q<=-.032 and (pv<-.01).mean()>=.70) or (q<=-.044 and (pv<0).mean()>=.75))
   if alarm(.5):std=k+3
   if alarm((1+f)/3):adj=k+3
   if k<=std and k>adj:out[i]*=4
   if k>std and k<=adj:out[i]*=.25
   if k==std+1 and k>adj+1 and np.allclose(out[i-1],out[i]):anag.iloc[i,anag.columns.get_loc('regular')]=False
 ee=dict(np=np,pd=pd,FEE=.0015,BENCH={m:bm})
 src=(P/'u87_esecuzione/storia.py').read_text()
 exec(src[src.index('def rebalance('):src.index('def check_parent(')],ee)
 nav,o=ee['simulate'](m,(anag,names,marks,obs,out,stop,None),book)
 o.assign(method='MOMENTUM_2020',bps=15,lag=0).to_csv(B/(m+'_alt3.csv'),index=False,float_format='%.14g')
 old=env['orders']('MOMENTUM_2020');end=pd.Timestamp('2026-11-02')
 q=o[o.date<=end];r=old[old.date<=end]
 merged=q.merge(r,on=['date','kind','ticker'],how='outer',indicator=True,validate='1:1')
 merged['err']=abs(merged.signed_notional_x-merged.signed_notional_y)
 bad=merged[(merged._merge!='both')|(merged.err>1.e-7)]
 print(m,len(q),len(r),len(bad),merged.err.max(),bad.head(3).to_string(),flush=True)
for m,b in [('EU','SXR8.DE'),('USA','SPY')]:run(m,b)
