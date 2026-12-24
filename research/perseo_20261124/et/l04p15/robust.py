from utility import *
rows=[];baskets=[];dt=[]
for m in areas:
 z=pd.read_pickle('private/'+m+'S.pkl');r=get('priv2/'+m+'.npz');q=get('privP/'+m+'_data.npz');j=list(r['groups']).index('A2_dec')
 ix=z.id.values;d=z.t.values;C=z.S.values;b=z.prev.values;y=z.Y.values
 ok=z.fire.values&np.isfinite(y)
 z['gain']=C*(q['c'][d+19,ix]/q['o'][d+5,ix]-1);z['conf']=z.early>0
 z['prevconf']=z.self5>0;z['win']=z.gain>0;z['clip']=z.gain.clip(-.10,.10)
 z['abs5']=abs(z.early)
 def paired(u,col,tag):
  a=u.groupby(['date','S',tag])[col].mean().unstack().reindex(columns=[False,True]);return (a[True]-a[False]).dropna().groupby(level=0).mean()
 for scope,mask in [('A2',z.pairA.values),('catalog',np.ones(len(z),bool))]:
  g=z[ok&mask]
  for name,k in [('raw',g),('families',g.groupby(['date','S','fam','conf'],as_index=False)[['gain','win','clip']].mean()),('noTop3',g[~g.date.isin(['2026-05-05','2025-08-04','2025-09-03'])]),('min2',g[g.groupby(['date','S','conf']).id.transform('size')>=2]),('past5',g)]:
   for col in ['gain','win','clip']:
    v=paired(k,col,'prevconf' if name=='past5' else 'conf')
    rows.append(dict(area=m,scope=scope,measure=col,check=name,positive=sum(v>0),minLeave=((v.sum()-v)/(len(v)-1)).min() if len(v)>1 else np.nan,**interval(v,'2024-01')))
    if name=='raw' and col=='gain':
     for day,val in v.items():dt.append(dict(area=m,scope=scope,date=day,difference=val))
 for idx,bit in enumerate(r['bits'][:-1]):
  sel=(bit&(1<<j))!=0
  use=ok&sel&sel[b];v=paired(z[use],'gain','conf')
  valid=sel&(abs(y)>=.03);pair=valid&valid[b]&(b>=0)
  switch=pair&(C!=C[b]);st=pair&(y*y[b]>0);rev=pair&~st
  correct=C*y>0;ex=rev&correct&correct[b]
  new=np.where(z.veto,-C,C);right=new*y>0;diff=new!=new[b];nx=rev&right&right[b]
  baskets.append(dict(area=m,basket=100*(idx//30)+71+idx%30,n_dates=len(v),gain=v.mean(),falseDiff=int((st&diff).sum())-int((st&switch).sum()),harmDiff=int((st&diff&~right).sum())-int((st&switch&~correct).sum()),lost=sum(ex&~nx),added=sum(~ex&nx)))
write(rows,'p15/robust');write(baskets,'p15/baskets');write(dt,'p15/day5')
