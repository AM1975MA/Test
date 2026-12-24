from utility import *
out=[]
for m in areas:
 z=pd.read_pickle('private/'+m+'S.pkl');q=get('privP/'+m+'_data.npz')
 d=z.t.values;i=z.id.values;s=z.S.values
 z['conf']=(q['c'][d+4,i]/q['o'][d,i]-1)*s>0
 z['r']=(q['c'][d+19,i]/q['o'][d+5,i]-1)*s
 z['right']=z.r>0
 for scope,take in [('A2',z.pairA),('catalog',z.prev>=0)]:
  g=z[take&z.Y.notna()].copy()
  for ctrl in ['noFire','steady']:
   f=g if ctrl=='noFire' else g[g.fire|~g.switch]
   for k in ['r','right']:
    a=f.groupby(['date','S','fire','conf'])[k].mean().unstack().reindex(columns=[False,True]);a['delta']=a[True]-a[False]
    c=a.delta.unstack().reindex(columns=[False,True]).dropna()
    for side,u in [('up',c[c.index.get_level_values('S')==1]),('down',c[c.index.get_level_values('S')==-1]),('pooled',c)]:
     v=u.groupby(level=0).mean()
     out.append(dict(area=m,scope=scope,control=ctrl,metric=k,side=side,alarm=v[True].mean(),placebo=v[False].mean(),**interval(v[True]-v[False],'2024-01')))
write(out,'p15/placebo')
