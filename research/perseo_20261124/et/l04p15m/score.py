from data import *
from scipy.stats import rankdata
from functools import lru_cache
from math import ceil
models='Freq Flat Day R RG RV RP RGV RGP RVP RGVP I C'.split()
refs='Freq R RVP RGP RGV'.split()
months=pd.period_range('2024-01','2026-10',freq='M').astype(str)
@lru_cache(None)
def draws(L):
 n=34;rng=np.random.default_rng(15000+L)
 i=((rng.integers(0,n,(10000,ceil(n/L),1))+np.arange(L))%n).reshape(10000,-1)[:,:n]
 return np.stack([(i==j).sum(1) for j in range(n)],1).astype(float)
metrics=[];bands=[];contrasts=[];baskets=[];ledger=[];mon=[]
def bs(z,x,L):
 m=z.date.str[:7].values
 u=pd.DataFrame({'m':m,'x':np.asarray(x)}).groupby('m').x.agg(['sum','count']).reindex(months,fill_value=0)
 den=draws(L)@u['count'].values
 return np.divide(draws(L)@u['sum'].values,den,out=np.full(len(den),np.nan),where=den>0)
def loss(d,k):return (d[k]-(d.M2>0))**2
def report(ar,ix,name,z,ks=models):
 y=(z.M2>0).values;a=y.sum();b=len(y)-a
 for k in ks:
  p=z[k].values;call=p>=.5;up=(call&y).sum();dn=(~call&~y).sum()
  auc=((rankdata(p)[y].sum()-a*(a+1)/2)/(a*b)) if a*b else np.nan
  err=loss(z,k)
  metrics.append([ar,ix,name,k,len(z),a,b,up,dn,a-up,b-dn,a/len(z),p.mean(),err.mean(),(loss(z,'Freq')-err).mean(),(up/a+dn/b)/2,up/a,dn/b,auc])
 if name in ['total','P14','same_dates','even','odd'] or name.startswith(('day','vol','part','joint')):
  for alt in (['RVP'] if name=='P14' else ['RGVP','RVP']):
   for ref in (refs+['I','C','Day','Flat'] if alt=='RGVP' and name=='total' else ['Freq']):
    x=loss(z,ref)-loss(z,alt)
    if name=='total':
     for month,sub in x.groupby(z.date.str[:7]):mon.append([ar,ix,ref,alt,month,len(sub),sub.sum()])
    for L in (3,6):
     vec=bs(z,x,L)
     bands.append([ar,ix,name,ref,alt,L,len(x),np.isfinite(vec).sum(),x.mean(),*np.nanquantile(vec,[.005,.995]),*[x[z.date.str[:4]!=str(yr)].mean() for yr in [2024,2025,2026]]])
for ar in areas:
 l=pd.read_csv(root/(ar+'_locked.csv.gz'),float_precision='round_trip')
 m=pd.read_csv(root/(ar+'_data.csv.gz'),float_precision='round_trip')
 for ix in ['all','ex']:
  for mode in ['daily','weekly']:
   z=l[(l['index']==ix)&(l['mode']==mode)].merge(m[['t','index','M2','mass2']],on=['t','index'],validate='one_to_one')
   mature=z.M2.notna()&(z.M2!=0)
   ledger.append([ar,ix,mode,z.date.min(),z.date.max(),len(z),mature.sum(),z.date[mature].max(),z.mass2[mature].min()])
   z=z[mature].copy()
   if mode=='weekly':report(ar,ix,'P14',z,['Freq','RVP']);continue
   report(ar,ix,'total',z)
   v=z.mvol>z.med;p=z.mb5.round(12)>.5
   for name,g in [('day',z.day),('year',z.date.str[:4]),('vol',v.astype(int)),('part',p.astype(int)),('joint',v.astype(int).astype(str)+p.astype(int).astype(str))]:
    for k,s in z.groupby(g):report(ar,ix,name+str(k),s)
   for name,cond in [('even',z.t%2==0),('odd',z.t%2==1),('same_dates',z.weekly==1),('other',z.day!=4)]:report(ar,ix,name,z[cond])
   for name,c in [('Fri',z.day==4),('vol',v),('part',p)]:
    for k in ['RGVP','RVP']:
     x=loss(z,'Freq')-loss(z,k)
     for L in [3,6]:
      dist=bs(z[c],x[c],L)-bs(z[~c],x[~c],L)
      contrasts.append([ar,ix,name,k,L,np.isfinite(dist).sum(),x[c].mean(),x[~c].mean(),x[c].mean()-x[~c].mean(),*np.nanquantile(dist,[.005,.995])])
   if ix=='all':
    B=pd.read_csv(root/'roses.csv.gz');q=z.merge(B[B.area==ar],on=['date','area'],validate='one_to_one')
    for j in range(90):
     y=q['B'+str(j)];valid=y.notna()&(y!=0)
     b=(y[valid]>0).values
     lossb=lambda k: ((q[k].values[valid]-b)**2).mean()
     for ref in refs:baskets.append([ar,j,len(b),ref,lossb(ref)-lossb('RGVP')])
def save(data,name,cols):
 df=pd.DataFrame(data,columns=cols.split());df.to_csv(root/(name+'.csv'),index=False);return df
f=save(metrics,'metrics','area ix group model n up down tp tn false_alarm missed rate mean_prob brier gain BA recall_up recall_down auc')
g=save(bands,'bands','area ix group ref model L n draws delta lo hi omit24 omit25 omit26')
save(contrasts,'contrasts','area ix contrast model L draws high low diff lo hi')
save(ledger,'coverage','area ix mode start last n mature last_mature min_mass')
save(mon,'monthly','area ix ref model month n sum_gain')
b=save(baskets,'basket','area basket n ref delta')
b.groupby(['area','ref']).agg(positive=('delta',lambda x:(x>0).sum()),median=('delta','median'),min_n=('n','min'),max_n=('n','max')).to_csv(root/'basket_summary.csv')
gates=[]
for ref in refs:
 a=g[(g.group=='total')&(g.model=='RGVP')&(g.ref==ref)]
 get=lambda ar,ix='all':a[(a.area==ar)&(a.ix==ix)]
 tr=get('TR')
 gates.append([ref,*list(tr.lo>0),*(tr.iloc[0][['omit24','omit25','omit26']].values>0),get('USA').delta.iloc[0]>0,get('EU').delta.iloc[0]>0,get('TR','ex').delta.iloc[0]>0])
gates=pd.DataFrame(gates,columns='ref band3 band6 omit24 omit25 omit26 USA EU ex'.split())
gates['passed']=gates.iloc[:,1:].all(axis=1);gates.to_csv(root/'gates.csv',index=False)
print(gates)
print(f[(f.ix=='all')&(f.group=='total')].round(5).to_string(index=False))
