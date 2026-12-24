from utility import *
def analyse(frame,scope,conditions):
 f=frame[frame.fire].copy()
 base=dict(area=m,study=key,scope=scope)
 g=f[f.false.notna()].copy()
 ts=g.groupby('date').false.agg(['sum','count','mean']);ts['real']=ts['count']-ts['sum']
 top=ts.sort_values('sum',ascending=False);den=max(1,ts['sum'].sum())
 if len(ts):dates.append(ts.reset_index().assign(**base))
 overview.append(dict(**base,**counts(f),mature_dates=len(ts),mixed=sum((ts['sum']>0)&(ts.real>0)),allfalse=sum(ts['mean']==1),alltrue=sum(ts['mean']==0),top=top.index[0] if len(top) else '',top1=top['sum'].head(1).sum(),top3=top['sum'].head(3).sum(),share3=top['sum'].head(3).sum()/den))
 for k,cond in conditions.items():
  b=cond.loc[f.index]
  for on in (True,False):strata.append(dict(**base,factor=k,on=on,**counts(f[b==on])))
  split=g.groupby(['date',cond.loc[g.index].rename('group')]).false.mean().unstack().reindex(columns=[False,True])
  diffs.append(dict(**base,factor=k,**interval(split[True]-split[False],'2024-01')))
  if key=='S':
   ab=g.groupby(['date','S',cond.loc[g.index].rename('group')]).false.mean().unstack().reindex(columns=[False,True])
   diffs.append(dict(**base,factor=k+'_sameDirection',**interval((ab[True]-ab[False]).groupby(level=0).mean(),'2024-01')))
 q=f[f.date>='2025'];u=q[q.false.notna()].copy();u['b']=(u.pred-u.false)**2;u['b0']=(u.ref-u.false)**2
 gg=u.groupby('date');v=gg[['b','b0']].mean()
 aucs=pd.Series({dt:auc(h) for dt,h in gg},dtype=float)
 for name,series in [('dBrier',v.b-v.b0),('auc',aucs)]:
  bands.append(dict(**base,metric=name,**interval(series,'2025-01')))
 tests.append(dict(**base,**counts(q),active=sum(q.active==1),br=v.b.mean(),ref=v.b0.mean(),auc=aucs.mean(),mixed=aucs.count(),veto=q.veto.sum(),saved=sum(q.veto&(q.false==1)),lost=sum(q.veto&(q.false==0)),unknown=sum(q.veto&q.false.isna())))
 for name,mask in [('model',q.veto)]+[(k,v.loc[q.index]) for k,v in conditions.items()]:
  fixed.append(dict(**base,rule=name,**counts(q[mask])))
def evaluate_sign(z,scope):
 v=z.prev.values;t=z.t.values;Y=z.Y.values;S=z.S.values
 use=z.A.values if scope=='A2' else np.ones(len(z),bool)
 valid=z.ext.values&use;both=(v>=0)&valid&valid[v];st=(Y*Y[v]>0)&both;rev=both&~st
 good=(S*Y>0);origin=rev&good&good[v]
 for rule,override in [('base',np.zeros(len(z),bool)),('filter',z.veto.values)]:
  C=S*np.where(override,-1,1);right=C*Y>0;chg=C!=C[v];exact=rev&right&right[v]
  for period,mask in [('all',np.ones(len(z),bool)),('test',z.date.values>='2025')]:
   stats=dict(area=m,scope=scope,rule=rule,period=period,stable=sum(mask&st),turns=sum(mask&rev),false=sum(mask&st&chg),corrections=sum(mask&st&chg&right),damage=sum(mask&st&chg&~right),exact=sum(mask&exact),lost=sum(mask&origin&~exact),added=sum(mask&exact&~origin),lateDamage=sum(mask&st&chg&~right&~z.ready),lateExact=sum(mask&exact&~z.ready))
   signs.append(stats)
   if rule=='base' and period=='all':
    g='cat' if scope=='catalog' else 'A2_dec'
    row=pd.read_csv('p6/direct_summary.csv').query("method=='S' and m==@m and g==@g").iloc[0]
    assert (stats['false'],stats['damage'],stats['exact'])==(row['false'],row.harm,row.exact)
  if rule=='base':
   for k,idx in [('damage',st&chg&~right),('exact',exact),('damage_ready',st&chg&~right&z.ready),('exact_ready',exact&z.ready)]:
    u=z[idx];s=u.S
    path.append(dict(area=m,scope=scope,group=k,n=len(u),dates=u.date.nunique(),up=sum(s>0),early=sum(u.early>0),touch=sum(u.peak>=.03),never=sum(u.peak<=0),market_wrong=sum(s*u.market<0),market_explains=sum((s*u.market<0)&(s*(u.Y-u.market)>=0)),both_wrong=sum((s*u.market<0)&(s*(u.Y-u.market)<0)),relative_only=sum((s*u.market>=0)&(s*(u.Y-u.market)<0))))
overview=[];dates=[];diffs=[];strata=[];tests=[];bands=[];fixed=[];signs=[];path=[];movement=[];pivots=[]
for m in areas:
 for key in ['S','H20','H5']:
  z=pd.read_pickle('private/'+m+key+'.pkl')
  if key=='S':
   cond=dict(down=z.S<0,close=z.margin<.2,weakening=z.margin<z.strength,noSelf5=z.self5<=0,noSelf20=z.self20<=0,noMarket5=z.market5<=0,noMarket20=z.market20<=0,rotation=z.rotation>=.5)
   for scope in ['A2','catalog']:
    evaluate_sign(z,scope);analyse(z[z['eval']] if scope=='A2' else z,scope,cond)
  else:
   cond=dict(directDisagrees=~z.direct,outsideDisagrees=~z.exdown,weak=z.pS>=.45,broad=z.diffusion>=.5,marketOnlyUp=~z.mktweak,relativeOnlyUp=~z.relweak)
   analyse(z,'catalog',cond)
   x=z[z.Y.notna()&(z.Y!=0)];r=pd.read_csv('p14/metrics.csv')
   for k,b in [('S',x.fire),('D',x.direct),('both',x.fire&x.direct),('new',x.fire&~x.direct),('removed',~x.fire&x.direct)]:
    d=x[b];f=d[d.Y>0];real=d[d.Y<0]
    if k in ['S','D']:
     h=int(key[1:]);row=r[(r.area==m)&(r['index']=='all')&(r.target=='Y')&(r.model==k)&(r.h==h)].iloc[0]
     assert len(d)==row.called_down and len(real)==row.hit_down
    movement.append(dict(area=m,study=key,group=k,n=len(d),dates=d.date.nunique(),false=len(f),real=len(real),falseDates=f.date.nunique(),marketUp=sum(f.M>0),marketErrLarger=sum(f.M-f.fM>f.R-f.fR),predReturnUp=sum(f.fS>=0),actualRelDown=sum(f.R<0),largeUp=sum(f.Y>=np.log(1.03)),weak=sum(f.pS>=.45),mktErr=(f.M-f.fM).mean(),relErr=(f.R-f.fR).mean()))
    for kind,u in [('both',d.mktweak&d.relweak),('market',d.mktweak&~d.relweak),('relative',~d.mktweak&d.relweak),('neither',~d.mktweak&~d.relweak)]:
     a=d[u];pivots.append(dict(area=m,study=key,group=k,source=kind,n=len(a),false=sum(a.Y>0),real=sum(a.Y<0),dates=a.date.nunique()))
for name,data in [('overview',overview),('bydate',pd.concat(dates)),('differences',diffs),('conditions',strata),('test',tests),('bands',bands),('rules',fixed),('sign',signs),('paths',path),('decomp',movement),('components',pivots)]:write(data,'p15/'+name)
print('S and P14 reconcile')
