from fit import *
def bootstrap():
 return ((np.random.default_rng(167).integers(0,34,(2000,12,1))+np.arange(3))%34).reshape(2000,-1)[:,:34]
def ci(d):return np.nanquantile(d,[.025/6,1-.025/6])
def ba(a):return (np.diagonal(a,axis1=-2,axis2=-1)/np.maximum(1,a.sum(-1))).mean(-1)
def runscore(m):
 z=np.load(D/f'pred_{m}.npz');C=z['decision'];S=z['score']
 off=0;rows=[];cms=[];episodes=[];rawhist=[];counts=[];epfit=[];years=[]
 for j,day,x,y,r,p,q in panels(m):
  L,N=y.shape;v=x[:,:,0];d=r[:,:,1];side=np.sign(v)
  windows=np.lib.stride_tricks.sliding_window_view(v,6,axis=0)
  first=(d==1)&(r[:,:,4]==1)
  mask=first[:-5]&np.isfinite(windows).all(-1)
  future=windows[mask][:,1:]*side[:-5][mask,None]
  labels=np.where(future[:,-1]<=-1,3,np.where(future[:,-1]<1,0,np.where(future.min(1)<1,1,2)))
  feat=x[:-5][mask][:,:16]
  if j>=24:
   # Origins used in training end strictly within their own previous plan.
   H=np.vstack(rawhist);Y=H[:,0].astype(int);A=H[:,1:];mu=np.nanmean(A,0);A=np.nan_to_num(A-mu);sd=A.std(0).clip(1e-8);A/=sd
   T=np.eye(4)[Y];freq=T.mean(0)
   for k in [1,16]:
    B=A[:,:k];w=np.linalg.solve(B.T@B+len(B)*.01*np.eye(k),B.T@(T-freq))
    pred=(np.nan_to_num((feat-mu)/sd)[:,:k]@w+freq)
    epfit.append([j,k,len(H),len(labels),((pred-np.eye(4)[labels])**2).sum(),((np.eye(4)[labels]-freq)**2).sum()])
   for sign in [-1,1]:
    u=side[:-5][mask]==sign
    for cat,name in enumerate(['return','false','persist','opposite']):
     b=u&(labels==cat);ret=y[:-5][mask][b]
     episodes.append([j,sign,name,b.sum(),np.isfinite(ret).sum(),np.nansum(ret)])
   counts.append([j,first.sum(),mask.sum()])
  rawhist.append(np.column_stack([labels,feat]))
  if j<24:continue
  yr=int(q['ymd'][0][:4]);years.append(yr)
  rel=p['yi'];ok=np.isfinite(y)
  cc=C[off:off+y.size].reshape(L,N,-1);off+=y.size
  cm=[]
  for k,model in enumerate(models):
   mat=np.bincount(3*label(y[ok])+cc[:,:,k][ok],minlength=9).reshape(3,3)
   cm.append(mat)
  cms.append(cm)
  def add(key,k,mask):
   a=mask&ok;b=a&np.isfinite(rel)
   rows.append([j,yr,key,k,mask.sum(),a.sum(),y[a].sum(),(y[a]>0).sum(),(y[a]>.003).sum(),rel[b].sum(),b.sum(),(rel[b]>0).sum()])
  for k in range(8):add('state',k,r[:,:,0]==k)
  for sign in [-1,1]:
   for k,a in enumerate([d==1,(d>=2)&(d<=3),(d>=4)&(d<=5),d>=6]):
    add('duration',sign*(k+1),a&(side==sign))
   for k,a in enumerate([r[:,:,2]<1.5,(r[:,:,2]>=1.5)&(r[:,:,2]<2),r[:,:,2]>=2]):
    add('depth',sign*(k+1),a&(side==sign)&(d>0))
   for k in range(4):add('extreme_state',sign*(k+1),(side==sign)&(d>0)&(r[:,:,0]==k+4*(sign>0)))
  for k in range(3):add('decision',k,cc[:,:,3]==k)
 assert off==len(C)
 df=pd.DataFrame(rows,columns='j year type key signals n ret up win rel nr beat'.split())
 df.to_csv(D/f'byplan_{m}.csv',index=False)
 s=df.groupby(['type','key']).sum(numeric_only=True)
 s['pb']=s.ret/s.n*10000;s['positive']=s.up/s.n;s['relpb']=s.rel/s.nr*10000;s['beats']=s.beat/s.nr
 s[['signals','n','pb','positive','relpb','beats']].to_csv(D/f'states_{m}.csv')
 pd.DataFrame(episodes,columns='j side episode n valid ret'.split()).to_csv(D/f'episodes_{m}.csv',index=False)
 pd.DataFrame(counts,columns='j first assessed'.split()).to_csv(D/f'counts_{m}.csv',index=False)
 pd.DataFrame(epfit,columns='j features train n brier neutral'.split()).to_csv(D/f'epfit_{m}.csv',index=False)
 cm=np.array(cms);np.save(D/f'cm_{m}.npy',cm)
 b=ba(cm[bootstrap()].sum(1));point=ba(cm.sum(0));res=[]
 for i,model in enumerate(models):
  a=cm[:,i].sum(0);lo,hi=ci(b[:,i]-b[:,1]);res.append([model,point[i],point[i]-point[1],lo,hi,*[ba(cm[np.array(years)==yr,i].sum(0)) for yr in [2024,2025,2026]],*a.ravel()])
 pd.DataFrame(res,columns='model ba delta lo hi Y24 Y25 Y26 SS SH SB HS HH HB BS BH BB'.split()).to_csv(D/f'classes_{m}.csv',index=False)
if __name__=='__main__':runscore(sys.argv[1])
