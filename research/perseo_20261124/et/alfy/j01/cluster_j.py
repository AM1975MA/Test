from common_j import *
from confirm_j import verified
def equal_groups(a):
 k=I+['cluster_id']
 g=a.groupby(k)
 z=a[g.asset.transform('size')>=3].copy()
 g=z.groupby(k)
 for var in ['mix_resid','gross']:
  # centered ranks in each group
  z['u'+var]=g[var].rank()-(1+g.asset.transform('size'))*.5
 z['s']=z.umix_resid*z.ugross;z['xx']=z.umix_resid**2;z['yy']=z.ugross**2
 b=z.groupby(k).agg(s=('s','sum'),xx=('xx','sum'),yy=('yy','sum'),signal=('mix_resid','mean'),ret=('gross','mean'),size=('asset','size')).reset_index()
 b['rho']=b.s/np.sqrt(b.xx*b.yy).replace(0,np.nan)
 u=b.groupby(I)
 x=u.signal.rank()-(1+u.signal.transform('size'))*.5;y=u.ret.rank()-(1+u.signal.transform('size'))*.5
 b['xy2']=x*y;b['x2']=x*x;b['y2']=y*y
 t=b.groupby(I).agg(ew_in=('rho','mean'),ng3=('rho','count'),groups3=('size','size'),assets3=('size','sum'),s=('xy2','sum'),x=('x2','sum'),y=('y2','sum')).reset_index()
 t['ew_out']=(t.s/np.sqrt(t.x*t.y).replace(0,np.nan)).where(t.groups3>=3)
 return t.drop(columns=['s','x','y'])
def run():
 verified()
 output=[];summary=[]
 for m in MARKETS:
  p=pd.read_parquet(P/(m+'.parquet'))
  a=p[p.used&p.gross.notna()].copy()
  a['peer']=a.gross.where(a.original>10)
  a['others']=a.groupby(I+['cluster_id']).peer.transform('mean')
  a['self_mean']=a.groupby(I+['cluster_id']).gross.transform('mean')
  a['peer_edge']=a.others-a.gross+a.gross_edge
  a['choice']=a.gross-a.others
  a['matched']=a.gross_edge.where(a.others.notna())
  a['internal']=a.gross-a.self_mean
  a['base']=a.gross_edge-a.internal
  first=a[a.original<=10].groupby(I).agg(count=('asset','size'),covered=('matched','count'),peer=('peer_edge','mean'),selection=('choice','mean'),matched=('matched','mean'),all_top=('gross_edge','mean'),internal=('internal','mean'),base=('base','mean')).reset_index()
  first=first[first['count']==10]
  r=[]
  for key,w in a.groupby(I):
   k=w.cluster_id.to_numpy(int)
   cnt=np.bincount(k)
   ic,b,c=decompose(w.mix_resid.to_numpy(),w.gross.to_numpy(),k)
   r.append(dict(**dict(zip(I,key)),date=w.date.iloc[0],assets=len(k),ng=(cnt>0).sum(),single=(cnt==1).sum(),ic=ic,between=b,within=c,gap=b-c))
  z=pd.DataFrame(r).merge(equal_groups(a),on=I,how='left',validate='1:1').merge(first,on=I,how='left',validate='1:1')
  for key,q in z.groupby(KEY):
   for period,w in [('all',q),('before2026',q[q.date.dt.year<2026]),('2026',q[q.date.dt.year==2026])]:
    f=dict(**dict(zip(KEY,key)),period=period,dates=len(w),n_assets=w.assets.mean(),groups=w.ng.mean(),single_group=(w.single/w.ng).mean(),single_asset=(w.single/w.assets).mean(),coverage3=(w.assets3.fillna(0)/w.assets).mean(),top_dates=w['count'].count(),peer_dates=w.matched.count(),peer_share=w.covered.mean()/10)
    for var in ['ic','between','within','gap','ew_in','ew_out','peer','selection','matched','all_top','internal','base']:
     d=stats(w[var]);f[var]=d.pop('mean')
     f.update({var+'_'+k:v for k,v in d.items() if k in ['n','t','p','lo','hi','hit']})
    summary.append(f)
  output.append(z)
 z=pd.concat(output,ignore_index=True)
 np.testing.assert_allclose(z.ic,z.between+z.within,atol=1.e-11)
 np.testing.assert_allclose(z.matched,z.peer+z.selection,atol=1.e-8)
 np.testing.assert_allclose(z.all_top,z.base+z.internal,atol=1.e-8)
 z.to_parquet(P/'clusters.parquet',index=False)
 s=pd.DataFrame(summary)
 w=s.period=='all'
 for field in ['within','gap','between','selection','ic','ew_in','ew_out']:
  s.loc[w,field+'_holm']=holm(s.loc[w,field+'_p'])
 s.to_csv(R/'clusters.csv',index=False)
 print(s[w][KEY+'ic between within within_holm gap_holm ew_in ew_out peer_share selection selection_holm'.split()].round(4).to_string(index=False))
if __name__=='__main__':run()
