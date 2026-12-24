from fit import *
from itertools import permutations
from scipy.stats import rankdata
from functools import lru_cache
from math import ceil
months=pd.period_range('2024-01','2026-10',freq='M').astype(str)
@lru_cache(None)
def draws(L):
 r=np.random.default_rng(17020+L)
 i=((r.integers(0,34,(10000,ceil(34/L),1))+np.arange(L))%34).reshape(10000,-1)[:,:34]
 return np.stack([(i==j).sum(1) for j in range(34)],1).astype(float)
metrics=[];bands=[];cases=[];baskets=[];ledger=[];details=[];diffs=[]
pred=read(w/'locked.csv.gz');roses=read('p17/roses.csv.gz')
ks=list(mods)+['freq','cond','daily','OLD']
pairs={'B':('noB','W'),'joint':('W','WRED'),'R':('WED','WRED'),'E':('WRD','WRED'),'D':('WRE','WRED'),'only5':('no5','W'),'vol':('noVol','W'),'RW':('W','WR'),'EW':('W','WE'),'DW':('W','WD'),'freq':('freq','W'),'cond':('cond','W'),'daily':('daily','W'),'vsCondFull':('cond','WRED')}
def gains(z):
 y=(z.M2.values>0).astype(float)
 loss={k:(z[k].values-y)**2 for k in ks}
 g={k:loss[l]-loss[r] for k,(l,r) in pairs.items()}
 for factor in 'RED':
  v=[]
  for order in permutations('RED'):
   prefix=order[:order.index(factor)]
   pre='W'+''.join(k for k in 'RED' if k in prefix)
   post='W'+''.join(k for k in 'RED' if k in prefix or k==factor)
   v.append(loss[pre]-loss[post])
  g['sh'+factor]=np.mean(v,0)
 assert np.allclose(sum(g['sh'+k] for k in 'RED'),g['joint'])
 return y,loss,g
def interval(z,group,g):
 M=np.array([(z.date.str[:7].values==m) for m in months],float)
 out=M@np.stack(list(g.values())).T;cnt=M.sum(1)
 for L in [3,6]:
  den=draws(L)@cnt
  dist=(draws(L)@out)[den>0]/den[den>0,None]
  lo,hi=np.quantile(dist,[.005,.995],axis=0)
  for j,(k,x) in enumerate(g.items()):
   bands.append([a,ix,group,k,L,len(z),x.mean(),lo[j],hi[j],*[x[z.date.str[:4].values!=str(yr)].mean() for yr in [2024,2025,2026]]])
def evaluate(z,group):
 y,loss,g=gains(z);u=int(y.sum());b=len(y)-u
 for k in ks:
  p=z[k].values;call=p>=.5;up=int(call@y);dn=int((~call)@(1-y))
  auc=((rankdata(p)[y==1].sum()-u*(u+1)/2)/(u*b)) if u*b else np.nan
  ba=(up/u+dn/b)/2 if u*b else np.nan
  metrics.append([a,ix,group,k,len(y),u,b,loss[k].mean(),ba,up,dn,u-up,b-dn,auc,p.mean(),(p==.5).sum()])
 if group in ('low','high','all'):interval(z,group,g)
 if group=='low':
  for k,(l,r) in pairs.items():
   flip=(z[l].values>=.5)!=(z[r].values>=.5)
   diffs.append([a,ix,k,flip.sum(),(flip&((z[r].values>=.5)==y)).sum(),(flip&((z[r].values>=.5)!=y)).sum()])
def contrast(z,label,flag,values):
 M=np.array([(z.date.str[:7].values==m) for m in months],float); flag=np.asarray(flag)
 x=np.asarray(values);n=M@flag;k=M@(~flag);s=M@(flag*x);h=M@((~flag)*x)
 for L in [3,6]:
  r=draws(L);u=r@n;v=r@k;ok=(u*v)>0
  dist=(r@s)[ok]/u[ok]-(r@h)[ok]/v[ok]
  if len(dist):
   ledger.append([a,ix,label,L,n.sum(),k.sum(),x[flag].mean(),x[~flag].mean(),x[flag].mean()-x[~flag].mean(),*np.quantile(dist,[.025,.975]),len(dist)])
def describe(z,label):
 if not len(z):return
 up=z.M2>0;dn=~up
 calls=z.W>=.5
 cases.append([a,ix,label,len(z),up.sum(),up.mean(),z.M2.mean()*100,z.M2.median()*100,z.m5.mean()*100,calls[up].sum(),(~calls[dn]).sum(),(calls[up].mean()+(~calls[dn]).mean())/2,z.lagSpread.mean()*100,z.lagSpread.count(),(z.lagSpread.dropna()>0).mean()])
for a in areas:
 data=read('p17/'+a+'_data.csv.gz')
 x=np.load('pannelli/'+a+'.npz');c=x['close'];o=x['open'];v=x['volume']
 sym='XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split() if a=='USA' else [n+'.DE' for n in 'EXV3 EXV1 EXH1 EXV4 EXH4 EXV5 EXH3 EXH9 EXV6'.split()]
 with zipfile.ZipFile('input/ETF/Perseo_EQ17_dati.zip') as f:univ=read(f.open('controlli/universo.csv'))
 sec=pd.Index(x['names']).get_indexer(univ[univ.area==a].set_index('symbol').loc[sym].codice)
 for ix in ['all','ex']:
  q=pred[(pred.area==a)&(pred['index']==ix)].merge(data[['index','date','M2','mass2']],on=['index','date'],validate='one_to_one')
  z=q[q.M2.notna()&(q.M2!=0)].copy()
  assert len(z)==147 and z.mass2.min()>=.8-1e-12 and z.nsec.min()==9
  lag=[]
  for t in z.t:
   f=np.log(c[t+2,sec]/o[t+1,sec]);s=np.log(c[t,sec]/c[t-5,sec])
   valid=(v[t+1:t+3,sec]>0).all(0)&np.isfinite(f)
   assert np.allclose(s,z.loc[z.t==t,['sec'+str(i) for i in range(9)]].values[0])
   i=np.argsort(s);lag.append(f[i[:3]].mean()-f[i[-3:]].mean() if valid[i[np.r_[0:3,6:9]]].all() else np.nan)
  z['lagSpread']=lag;z['exhaust']=(z.fade>0)&(z.fewer>0);z['mixed']=(z.possec>0)&(z.possec<9)
  low=z.weak==1;down=z.m5<0;weak=z[low];hit=z[down&low];details.append(z)
  for name,sub in [('all',z),('low',weak),('high',z[~low])]:
   describe(sub,name);evaluate(sub,name)
  for yr,sub in weak.groupby(weak.date.str[:4]):evaluate(sub,yr);describe(sub,yr)
  for name,sub in [('low_down',hit),('low_up',z[low&~down]),('high_down',z[~low&down]),('high_up',z[~low&~down]),('E',hit[hit.exhaust]),('noE',hit[~hit.exhaust]),('low_E',weak[weak.exhaust]),('low_noE',weak[~weak.exhaust]),('mixed',weak[weak.mixed]),('same',weak[~weak.mixed]),('disp',weak[weak.highdisp==1]),('nodisp',weak[weak.highdisp==0]),('sectorStrong',weak[weak.gap>0]),('sectorWeak',weak[weak.gap<=0]),('Wup',weak[weak.W>=.5]),('Wdown',weak[weak.W<.5])]:describe(sub,name)
  for sub,name,flag in [(z,'low-high',low),(z[down],'low-high|down',low[down]),(weak,'down-up',weak.m5<0),(hit,'E-noE',hit.exhaust),(weak,'disp-nodisp',weak.highdisp==1),(weak,'mixed-same',weak.mixed),(weak,'gap',weak.gap>0)]:
   if flag.sum() and (~flag).sum():
    contrast(sub,name,flag,(sub.M2>0).astype(float));contrast(sub,name+'_return',flag,sub.M2*100)
  for k,g in gains(z)[2].items():contrast(z,'gain_'+k,low,g)
  if ix=='all':
   panel=weak.merge(roses[roses.area==a],on=['date','area'],validate='one_to_one');assert len(panel)==len(weak)
   for i in range(90):
    v1=panel['B'+str(i)];b=panel[v1.notna()&(v1!=0)].copy();b['M2']=v1.loc[b.index]
    for k,g in gains(b)[2].items():baskets.append([a,i,k,len(b),g.mean()])
def save(rows,name,cols):
 df=pd.DataFrame(rows,columns=cols.split());df.to_csv(w/(name+'.csv'),index=False);return df
write(pd.concat(details),'details')
save(cases,'cases','area ix group n up rate avg_pct median_pct past5_pct tp tn W_BA lag_pct lag_n lag_pos')
save(metrics,'metrics','area ix group model n up down brier BA tp tn false_alarm missed AUC mean ties')
save(diffs,'changes','area ix contrast changed corrected spoiled')
save(ledger,'contrasts','area ix contrast L yes no value_yes value_no difference lo95 hi95 valid')
bands=save(bands,'bands','area ix group contrast L n gain lo99 hi99 no24 no25 no26')
b=save(baskets,'baskets','area basket contrast n gain')
b.groupby(['area','contrast']).agg(positive=('gain',lambda x:(x>0).sum()),median=('gain','median'),min_n=('n','min'),max_n=('n','max')).to_csv(w/'basket_summary.csv')
g=[]
for k in ['B','joint','R','E','D']:
 s=bands[(bands.contrast==k)&(bands.group=='low')]
 def row(ar,idx='all'):return s[(s.area==ar)&(s.ix==idx)].iloc[0]
 t=row('TR');u=s[(s.area=='TR')&(s.ix=='all')]
 vals=[t.gain,u.lo99.min(),min(t.no24,t.no25,t.no26),row('USA').gain,row('EU').gain,row('TR','ex').gain]
 g.append([k,*vals,min(vals)>0])
print(save(g,'gates','contrast TR min_lower min_omit USA EU TRex pass').to_string(index=False))
