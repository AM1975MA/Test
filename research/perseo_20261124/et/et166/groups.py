from fit import *
def ci(x,idx):
 agg=x.groupby(idx).agg(['sum','count']).reindex(range(24,58),fill_value=0).values
 rng=np.random.default_rng(166)
 ix=((rng.integers(0,34,(2000,12,1))+np.arange(3))%34).reshape(2000,-1)[:,:34]
 b=agg[ix].sum(1)
 return np.quantile(b[:,0]/b[:,1],[.025/6,1-.025/6])
def groups(m):
 rng=np.random.default_rng(1166);rows=[];matches={k:[] for k in models};off=0
 scores=np.load(D/f'pred_{m}.npy')
 for j in range(24,58):
  p=np.load(f'et165/{m}{j}.npz');q=np.load(D/f'{m}{j}.npz')
  g=p['g'];y=p['yb'];L,K=y.shape;lag=p['B'][:,:,0]<=0
  z=scores[off:off+L*K].reshape(L,K,-1);off+=L*K
  risk=np.vstack([np.nanmedian(p['risk'][g==i],axis=0) for i in range(K)])
  for t in range(L):
   ix=np.where(lag[t])[0];v=y[t,ix];valid=np.isfinite(v)&(v!=0)
   if valid.sum()<2:continue
   for l,name in enumerate(models):
    k=ix[np.argmax(z[t,ix,l])];val=y[t,k]
    if not np.isfinite(val) or val==0:continue
    vol,beta=risk[k];ok=valid&(ix!=k)&(abs(risk[ix,1]-beta)<=.25)&(abs(np.log(risk[ix,0]/vol))<=np.log(1.25))
    if ok.any():matches[name].append(rng.choice(v[ok],1000))
    rows.append([j,t,int(p['first'])+t,q['ymd'][t],name,k,val,int(val>0),np.mean(v[valid]>0),val-v[valid].mean(),ok.sum()])
 d=pd.DataFrame(rows,columns='j t day dt model group y hit expected lift choices'.split())
 d.to_csv(D/f'group_{m}.csv',index=False)
 ref=d.query("model=='base'").set_index('day')
 if m=='EU':assert len(ref)==718 and ref.hit.sum()==399
 out=[]
 for model,h in d.groupby('model'):
  a=h.set_index('day');delta=a.hit-ref.hit;lo,hi=ci(delta,ref.j)
  supported=h[h.choices>0];rand=np.array(matches[model]);pb=(supported.y.mean()-rand.mean())*1e4
  out.append([model,len(h),h.hit.mean(),h.expected.mean(),h.lift.mean()*1e4,delta.mean(),lo,hi,len(supported)/len(h),pb,(rand.mean(0)>=supported.y.mean()).sum()])
 pd.DataFrame(out,columns='model n hit expected pb delta lo hi coverage matched_pb reached'.split()).to_csv(D/f'group_summary_{m}.csv',index=False)
if __name__=='__main__':groups(sys.argv[1])
