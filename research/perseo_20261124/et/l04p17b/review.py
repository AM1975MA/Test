from fit import *
s=read(w/'details.csv.gz');m=read(w/'metrics.csv');g=read(w/'gates.csv')
for a in areas:
 x=s[(s.area==a)&(s['index']=='all')&(s.weak==1)]
 y=x.M2>0
 for k in list(mods)+['freq','cond','daily','OLD']:
  p=x[k];ba=((p[y]>=.5).mean()+(p[~y]<.5).mean())/2
  loss=((p-y.astype(float))**2).mean()
  z=m[(m.area==a)&(m.ix=='all')&(m.group=='low')&(m.model==k)].iloc[0]
  assert np.allclose([ba,loss],[z.BA,z.brier],rtol=0,atol=1.e-13)
 for k,l,r in [('joint','W','WRED'),('B','noB','W'),('R','WED','WRED'),('E','WRD','WRED'),('D','WRE','WRED')]:
  value=((x[l]-y.astype(float))**2-(x[r]-y.astype(float))**2).mean()
  assert abs(value-g.loc[g.contrast==k,a].iloc[0])<1.e-13
 print(a,'weak',len(x),'up',sum(y),'after loss',sum(y&(x.m5<0)),sum(x.m5<0))
print(g.to_string(index=False))
