"""Post hoc diagnostics. Keep rankings fixed before inspecting future returns."""
from engine_k import *
from confirm_k import confirm
def diag(w):
 z,w['score'],w['order']=select(w)
 w['selected']=z[:,4];w['held']=z[:,5]
 # Ties on the strength are deliberately left as ties. The order within groups uses ADV.
 g=w.groupby(['sid','cluster_id'])
 w['round']=g.adv21.rank(ascending=False,method='first')
 w['first']=w['round'].eq(1)
 w['competitive']=g.asset.transform('size')>1
 u=w[w.used&w.gross.notna()].copy()
 r=u.groupby('sid')
 u['rank']=r.gross.rank(pct=True)
 u['bench']=r['rank'].transform('mean')
 u['center']=u['rank']-u.bench
 u['peer']=u.groupby(['sid','cluster_id']).center.transform('mean')
 u['inside']=u.center-u.peer
 out=r.asset.size().to_frame()
 for key in ['score','order','round','selected','held']:
  a=r[key].rank(ascending=key not in ['order','round']);b=r.gross.rank()
  a=a-a.groupby(u.sid).transform('mean')
  b=b-b.groupby(u.sid).transform('mean')
  den=(a.pow(2).groupby(u.sid).sum()*b.pow(2).groupby(u.sid).sum()).pow(.5).replace(0,np.nan)
  out[key]=(a*b).groupby(u.sid).sum()/den
 for name in ['selected','held','first']:
  for k in ['center','peer','inside']:
   out[name+'_'+k]=u[u[name]].groupby('sid')[k].mean()*100
 return out
def run():
 confirm();rows=[];details=[]
 for m in MARKETS:
  q=pd.read_parquet(J/'private'/f'{m}.parquet',columns=I+['used','asset','adv21','mix_resid','mom63','cluster_id','gross'])
  for key,w in q.groupby(KEY):
   f=dict(zip(KEY,key));v=diag(w.copy())
   details.append(v.reset_index().assign(**f))
   for name in list(v)[1:]:rows.append(dict(**f,measure=name,**stats(v[name])))
 pd.concat(details,ignore_index=True).to_parquet(P/'attribution.parquet',index=False)
 x=pd.DataFrame(rows);x['holm_exploratory']=holm(x.p)
 x.to_csv(R/'attribution.csv',index=False)
 print(x.query("market=='USA' & view=='RESEARCH' & H==5")[['measure','n','mean','t','holm_exploratory']].round(5).to_string(index=False))
if __name__=='__main__':run()
