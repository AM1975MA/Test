from score import *
out=[]
for m in ['USA','EU','TR']:
 s=pd.read_csv(D/f'classes_{m}.csv');df=pd.read_csv(D/f'byplan_{m}.csv')
 x=df.query("type=='extreme_state'").copy()
 a=x.groupby(['year','key'])[['n','ret','rel','nr']].sum()
 a['pb']=a.ret/a.n*1e4;a['relpb']=a.rel/a.nr*1e4
 a.to_csv(D/f'stability_{m}.csv')
 print(m,a.xs(-3,level=1)[['n','pb','relpb']].round(2).values)
 d=pd.read_csv(D/f'paths_{m}.csv.gz').query("model=='pca_weak'")
 for i,k in enumerate(models):
  r=s[s.model==k].iloc[0,8:].to_numpy(dtype=float).reshape(3,3)
  u=pd.read_csv(D/f'direction_{m}.csv').query('k==@i').sum()
  out.append([m,k,r[1,1]/r[1].sum(),(r[0,0]/r[0].sum()+r[2,2]/r[2].sum())/2,
   (u.neg/u.nneg+u.pos/u.npos)/2 if u.nneg else np.nan,d.net.nlargest(1).mean()*10000,d.net.nsmallest(33).mean()*10000])
pd.DataFrame(out,columns='market model hold_recall average_outer_recall sign_ba weak_best_pb weak_without_best_pb'.split()).to_csv(D/'extra.csv',index=False)
