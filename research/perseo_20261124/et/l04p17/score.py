from fit import *
from scipy.stats import rankdata
from itertools import permutations
from functools import lru_cache
from math import ceil
months=pd.period_range('2024-01','2026-10',freq='M').astype(str)
@lru_cache(None)
def draws(L):
 r=np.random.default_rng(17000+L)
 i=((r.integers(0,34,(10000,ceil(34/L),1))+np.arange(L))%34).reshape(10000,-1)[:,:34]
 return np.stack([(i==j).sum(1) for j in range(34)],1).astype(float)
metrics=[];bands=[];baskets=[];ledger=[];mon=[];diffs=[]
pred=read('pred.csv.gz');roses=read('roses.csv.gz').rename(columns=lambda c:'rose'+c if c.startswith('B') else c)
ks=[k for k in pred.columns[7:] if not k.endswith('pred')]
pairs=[('total','D','W'),('overlap','A_D','B_D'),('density','B_D','F_D'),('calendar','F_D','WDD'),('penalty','D','DWD'),('balanced','Q_D','T_D'),('oldgap','D','OLD'),('cut','OLD','W'),('freq','FreqD','W'),('wfreq','FreqW','W'),('fit','D','WDD'),('cal','WWD','W'),('regW','WDD','WWD'),('first','D','A_D'),('x','D','Dx'),('nativeAB','A','B'),('nativeBF','B','F'),('nativeFW','F','W')]
for j in range(4):
 for l,r in [('A','B'),('B','F'),('F','W'),('D','W')]:pairs.append((l+r+str(j),l+'_p'+str(j),r+'_p'+str(j)))
def scores(z):
 y=(z.M2.values>0).astype(float)
 loss={k:(z[k].values-y)**2 for k in ks if z[k].notna().all()}
 for k,n in zip('ABFQT',[4,2,5,4,2]):
  for suffix in ['','_D']+['_p'+str(j) for j in range(4)]:
   loss[k+suffix]=np.mean([loss[k+str(i)+suffix] for i in range(n)],0)
 gains={name:loss[l]-loss[r] for name,l,r in pairs if r in loss and l in loss}
 for i,n in enumerate(['sample','ridge','calibration']):
  vec=[]
  for perm in permutations(range(3)):
   a=['D']*3
   for j in perm:
    before=''.join(a);a[j]='W'
    if j==i:vec.append(loss[before]-loss[''.join(a)])
  gains[n]=np.mean(vec,0)
 assert np.allclose(gains['sample']+gains['ridge']+gains['calibration'],gains['total'],atol=1e-14)
 return y,loss,gains
def report(z,group):
 y,loss,g=scores(z);n=len(y);u=int(y.sum());b=n-u;month=z.date.str[:7].values;year=z.date.str[:4].values
 for k,x in loss.items():
  values=[ar,ix,group,k,n,u,b,x.mean()]
  if k in z:
   p=z[k].values;call=p>=.5;up=int(call@y);dn=int((~call)@(1-y))
   auc=((rankdata(p)[y==1].sum()-u*(u+1)/2)/(u*b)) if u*b else np.nan
   ba=lambda c:(c[y==1].mean()+1-c[y==0].mean())/2 if u*b else np.nan
   values.extend([ba(call),up,dn,u-up,b-dn,auc,p.mean(),p.std(),(p==.5).sum(),ba(p>.5)])
  else:values.extend([np.nan]*10)
  metrics.append(values)
 if group not in ['all','low','high','other']:return
 M=np.array([(month==m) for m in months],float)
 out=M@np.stack(list(g.values())).T;cnt=M.sum(1)
 for L in [3,6]:
  den=draws(L)@cnt
  dist=(draws(L)@out)[den>0]/den[den>0,None]
  lo,hi=np.quantile(dist,[.005,.995],axis=0)
  for j,(k,x) in enumerate(g.items()):
   bands.append([ar,ix,group,k,L,n,x.mean(),lo[j],hi[j],*[x[year!=str(yr)].mean() for yr in [2024,2025,2026]]])
   if L==3:
    for m,c,a in zip(months,cnt,out[:,j]):mon.append([ar,ix,group,k,m,int(c),a])
 if group=='all':
  for k in ['OLD','W','DWD','WDD','Dx']:
   c=z[k].values>=.5;d=z.D.values>=.5
   for sub,mask in [('all',np.ones(n,bool)),('low',z.mb5.round(12).values<=.5)]:
    change=(c!=d)&mask
    diffs.append([ar,ix,k,sub,change.sum(),(change&(c==y)).sum(),(change&(c!=y)).sum()])
for ar in areas:
 data=read(ar+'_data.csv.gz')
 for ix in ['all','ex']:
  q=pred[(pred.area==ar)&(pred['index']==ix)].merge(data[['index','date','M2','mass2']],on=['index','date'],validate='one_to_one')
  z=q[q.M2.notna()&(q.M2!=0)].copy()
  w=z[z.weekly==1];assert len(w)==147 and w.mass2.min()>=.8-1e-12
  low=w.mb5.round(12)<=.5
  ledger.append([ar,ix,len(q),len(z),len(w),w.date.min(),w.date.max(),low.sum(),w.mass2.min()])
  for name,s in [('all',w),('low',w[low]),('high',w[~low]),('other',z[z.weekly==0]),('fri',w[w.day==4])]:report(s,name)
  for year,sub in w.groupby(w.date.str[:4]):report(sub,year)
  if ix=='all':
   panel=w.merge(roses[roses.area==ar],on=['date','area'],validate='one_to_one')
   assert len(panel)==147
   for i in range(90):
    v=panel['roseB'+str(i)];b=panel[v.notna()&(v!=0)].copy();b['M2']=v.loc[b.index]
    _,_,g=scores(b)
    for k in ['total','overlap','density','calendar','penalty','freq','sample','ridge','calibration']:baskets.append([ar,i,k,len(b),g[k].mean()])
def save(rows,name,cols):
 df=pd.DataFrame(rows,columns=cols.split());df.to_csv(name+'.csv',index=False);return df
save(ledger,'coverage','area ix n mature weekly first last low min_mass')
save(metrics,'metrics','area ix group model n up down brier BA tp tn false_alarm missed AUC mean sd ties BA_ties_down')
save(diffs,'changes','area ix alt group changed corrected spoiled')
save(mon,'monthly','area ix group contrast month n sum_gain')
g=save(bands,'bands','area ix group contrast L n delta lo hi omit24 omit25 omit26')
B=save(baskets,'baskets','area basket contrast n delta')
B.groupby(['area','contrast']).agg(positive=('delta',lambda x:(x>0).sum()),median=('delta','median'),min_n=('n','min'),max_n=('n','max')).to_csv('basket_summary.csv')
gates=[]
for k,_,_ in pairs[:5]:
 s=g[(g.group=='all')&(g.contrast==k)]
 def val(a,i='all'):return s[(s.area==a)&(s.ix==i)].delta.iloc[0]
 tr=s[(s.area=='TR')&(s.ix=='all')];d=val('TR');sign=np.sign(d)
 a=[*list((tr.lo if d>0 else tr.hi)*sign>0),*(tr.iloc[0][['omit24','omit25','omit26']].values*sign>0),val('USA')*sign>0,val('EU')*sign>0,val('TR','ex')*sign>0]
 gates.append([k,d,val('USA'),val('EU'),val('TR','ex'),*a,all(a)])
print(save(gates,'gates','contrast TR USA EU TR_ex b3 b6 omit24 omit25 omit26 USA_sign EU_sign ex_sign passed').to_string(index=False))
