from data import *
from math import ceil
months=pd.period_range('2024-01','2026-10',freq='M').astype(str)
def draw(L):
 n=34;rng=np.random.default_rng(15000+L)
 i=((rng.integers(0,n,(10000,ceil(n/L),1))+np.arange(L))%n).reshape(10000,-1)[:,:n]
 return np.stack([(i==j).sum(1) for j in range(n)],1).astype(float)
def boot(z,x,W):
 tab=pd.DataFrame({'m':z.date.str[:7],'x':x}).groupby('m').x.agg(['sum','count']).reindex(months,fill_value=0)
 den=W@tab['count'].values
 return np.divide(W@tab['sum'].values,den,out=np.full(len(den),np.nan),where=den>0)
extra=[];ties=[];comparison=[]
for ar in areas:
 l=pd.read_csv(root/(ar+'_locked.csv.gz'),float_precision='round_trip')
 m=pd.read_csv(root/(ar+'_data.csv.gz'),float_precision='round_trip')
 p14=pd.read_csv('p14/'+ar+'_market_locked.csv.gz')
 for ix in ['all','ex']:
  z=l[(l['index']==ix)&(l['mode']=='daily')].merge(m[['t','index','M2']],on=['t','index'],validate='one_to_one').dropna().copy()
  z['up']=(z.M2>0).astype(float)
  w=l[(l['index']==ix)&(l['mode']=='weekly')][['date','RVP','Freq']].rename(columns={'RVP':'weeklyP','Freq':'weeklyF'}).merge(p14[(p14['index']==ix)&(p14.h==2)][['date','pM']]).merge(z,on='date')
  assert len(w)==147 and (w.weekly==1).all()
  for k in ['pM','weeklyP','RVP','RGVP']:
   for policy in ['std','down']:
    p=w[k];pred=p>=.5 if policy=='std' else p>.5
    u=w.up==1
    ties.append([ar,ix,k,policy,(p==.5).sum(),((p-.5).abs()<1e-12).sum(),(pred&u).sum(),(~pred&~u).sum(),(pred[u].mean()+(~pred[~u]).mean())/2,((p-w.up)**2).mean()])
  for L in [3,6]:
   W=draw(L)
   for k in ['RVP','RGVP','weeklyF','Freq']:
    x=(w[k]-w.up)**2-(w.weeklyP-w.up)**2
    comparison.append([ar,ix,k,L,x.mean(),*np.quantile(boot(w,x,W),[.005,.995])])
   for name,c in [('Fri',z.day==4),('vol',z.mvol>z.med),('part',z.mb5.round(12)>.5)]:
    x=z.up;dist=boot(z[c],x[c],W)-boot(z[~c],x[~c],W)
    extra.append([ar,ix,name,L,x[c].mean(),x[~c].mean(),x[c].mean()-x[~c].mean(),*np.nanquantile(dist,[.005,.995])])
pd.DataFrame(extra,columns='area ix var L high low diff lo hi'.split()).to_csv(root/'rates.csv',index=False)
pd.DataFrame(comparison,columns='area ix ref L delta lo hi'.split()).to_csv(root/'paired.csv',index=False)
pd.DataFrame(ties,columns='area ix model policy exact near tp tn BA brier'.split()).to_csv(root/'ties.csv',index=False)
# Post-hoc matched comparison with the P16 low participation result
subgroups=[]
for ar in areas:
 l=pd.read_csv(root/(ar+'_locked.csv.gz'),float_precision='round_trip')
 m=pd.read_csv(root/(ar+'_data.csv.gz'),float_precision='round_trip')
 for ix in ['all','ex']:
  for mode in ['daily','weekly']:
   z=l[(l['index']==ix)&(l['mode']==mode)&(l.weekly==1)].merge(m[['t','index','M2']],on=['t','index'],validate='one_to_one').dropna(subset=['M2'])
   for low,d in z.groupby(z.mb5.round(12)<=.5):
    u=d.M2>0
    for k in (['RVP','RGVP'] if mode=='daily' else ['RVP']):
     call=d[k]>=.5
     subgroups.append([ar,ix,mode,k,low,len(u),u.sum(),(call&u).sum(),(~call&~u).sum(),(call[u].mean()+(~call[~u]).mean())/2,((d[k]-u)**2).mean()])
pd.DataFrame(subgroups,columns='area ix mode model low n up tp tn BA brier'.split()).to_csv(root/'matched.csv',index=False)
