from confirm_k import confirm
from engine_k import *
pairs=[('CP','MP'),('C','A'),('AP','A'),('CP','C'),('CP','AP'),('A','M'),('AP','MP'),('C','M'),('CP','M'),('MP','M')]
def evaluate(a,label):
 confirm()
 legs=[];dates=[];signal=[]
 for key,w in a.groupby(KEY):
  w=w.reset_index(drop=True).copy()
  assert not w.duplicated(['sid','asset']).any() and w.adv21.min()>=1.e6
  assert (w.date<w.entry).all() and (w.exit<=w.maturity).all()
  assert w.groupby('sid').used.nunique().max()==1
  assert w.groupby('sid').size().min()>=10
  z,w['cluster_score'],w['cluster_rank']=select(w)
  w[methods]=z
  for k,o in [('A','original'),('M','momentum')]:
   if o in w:assert np.array_equal(w[o]<=10,w[k])
  for k in methods:
   b=trades(w,k)
   legs.append(b[I+['asset','method','date','entry','exit','gross','mark','buy','sell','net','change','broken','fee','variable','flex','cluster_id']])
   g=b.groupby('sid')
   s=g[['gross','net','variable','fee','tickets','volume','change','broken']].mean()
   s['n']=g.gross.count();s['k']=g.cluster_id.nunique();s['used']=g.used.all();s['date']=g.date.first()
   s['ok']=s.used&s.n.eq(10)&g.net.count().eq(10)
   s.loc[~s.ok,['gross','net','variable','fee','tickets','volume']]=np.nan
   s.loc[s.index.min(),'change']=np.nan
   dates.append(s.reset_index().assign(**dict(zip(KEY,key)),method=k))
  u=w[w.used&w.gross.notna()].copy()
  g=u.groupby('sid')
  q=g.date.first().to_frame()
  def corr(y):
   x=y-y.groupby(u.sid).transform('mean');v=u.groupby('sid').gross.rank()
   v=v-v.groupby(u.sid).transform('mean')
   return (x*v).groupby(u.sid).sum()/np.sqrt((x*x).groupby(u.sid).sum()*(v*v).groupby(u.sid).sum()).replace(0,np.nan)
  for k,col in [('A','mix_resid'),('M','mom63'),('C','cluster_score'),('C_order','cluster_rank')]:
   q[k]=corr(g[col].rank(ascending=k!='C_order'))
  for k in methods:q['select_'+k]=corr(u[k].astype(float))
  signal.append(q.reset_index().assign(**dict(zip(KEY,key))))
  print(label,key,len(w),flush=True)
 x=pd.concat(dates,ignore_index=True);b=pd.concat(legs,ignore_index=True);ic=pd.concat(signal,ignore_index=True)
 for name,t in [('tickets',b),('daily',x),('signal',ic)]:t.to_parquet(P/f'{label}_{name}.parquet',index=False,compression='zstd')
 summaries(x,ic,label)
def summaries(x,ic,label):
 records=[];comp=[];grid=[];signals=[]
 for key,q in x.groupby(KEY):
  data={m:v.sort_values('sid').set_index('sid') for m,v in q.groupby('method')}
  sg=ic[(ic.market==key[0])&ic['view'].eq(key[1])&ic.H.eq(key[2])].set_index('sid')
  mask=data['A'].date.dt.year
  sets={'all':mask.index}
  if label=='history':
   sets.update({'2022-24':mask[mask.between(2022,2024)].index,'2026':mask[mask.eq(2026)].index})
  for period,ids in sets.items():
   f=dict(**dict(zip(KEY,key)),period=period)
   valid=sg[sg.index.isin(ids)]
   for col in ['A','M','C','C_order']+['select_'+m for m in methods]:
    st=stats(valid[col])
    signals.append(dict(**f,score=col,**st))
   for name,y in data.items():
    u=y.loc[ids];a=u[u.ok]
    records.append(dict(**f,method=name,scheduled=len(u),complete=len(a),first=u.date.min(),last=u.date.max(),n_break=int(round(u.broken.sum()*10)),changes=u.change.mean(),groups=u.k.mean(),gross=a.gross.mean(),tickets=10*a.tickets.mean(),variable=a.variable.mean(),fee=a.fee.mean(),net=a.net.mean(),hit=(a.net>0).mean()))
   for m,n in pairs:
    x1=data[m].loc[ids];x2=data[n].loc[ids];ok=x1.ok&x2.ok
    a=x1[ok];b=x2[ok]
    diff=a.net-b.net;gd=a.gross-b.gross
    var=a.variable-b.variable;fee=a.fee-b.fee
    info=dict(**f,pair=m+'-'+n,scheduled=len(ids),gross=gd.mean(),var=var.mean(),fee=fee.mean(),cost=(var+fee).mean(),d_change=(x1.change-x2.change).mean())
    comp.append(dict(**info,**stats(diff)))
    if period=='all':
     for multiple in [0,.5,1,2,3]:
      for fee_factor in [0,.5,1]:
       grid.append(dict(**f,pair=m+'-'+n,spread_x=multiple,fee_pb=10*fee_factor,**stats(gd-multiple*var-fee_factor*fee)))
 t=pd.DataFrame(comp)
 if label=='history':
  for k,v in t[t.period.eq('all')].groupby('pair'):
   assert len(v)==12
   t.loc[v.index,'holm']=holm(v.p)
  mask=t.period.eq('all')&t.pair.ne('CP-MP')
  t.loc[mask,'holm_other']=holm(t.loc[mask,'p'])
 for name,q in [('contrast',t),('metrics',pd.DataFrame(records)),('costs',pd.DataFrame(grid)),('ic',pd.DataFrame(signals))]:
  q.to_csv(R/f'{label}_{name}.csv',index=False,float_format='%.10g')
def historical():
 confirm()
 cols=I+['used','date','entry','exit','maturity','early','asset','adv21','open_t1','open_end','gross','original','momentum','mix_resid','mom63','cluster_id','flex']
 evaluate(pd.concat([pd.read_parquet(J/'private'/(m+'.parquet'),columns=cols) for m in MARKETS],ignore_index=True),'history')
if __name__=='__main__':historical()
