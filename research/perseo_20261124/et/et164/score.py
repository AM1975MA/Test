from fit import *
from scipy.stats import rankdata
def score(m):
 rng=np.random.default_rng(164)
 P=np.load(D/f'pred_{m}.npy');assert np.isfinite(P).all()
 cal=pd.read_csv(D/f'calendar_{m}.csv');off=0;rows=[];rand=[];mom=[];drop=[]
 for j in range(24,58):
  p=np.load(D/f'{m}{j}.npz');Y=p['Y'];N=cal.n[j];L=cal.days[j]
  assert N*L==len(Y)
  for a in range(L):
   sl=slice(a*N,(a+1)*N);q=P[off:off+N].astype(float);off+=N
   ok=np.isfinite(Y[sl,0]);y=Y[sl][ok]
   if len(y)<2:continue
   z=q[ok]
   rank=rankdata(z,axis=0);rank-=rank.mean(0)
   truth=rankdata(y,axis=0);truth-=truth.mean(0)
   norm=np.sqrt((rank**2).sum(0)*(truth**2).sum(0))
   ic=(rank*truth[:,None,:]).sum(0)/np.where(norm==0,np.nan,norm)
   k=int(np.ceil(N/10))
   top=np.argsort(-q[:,:,0],axis=0)[:k]
   tv=Y[sl,0][top];count=np.isfinite(tv).sum(0)
   # Uniform draws before the availability mask, equivalent to random subsets
   idx=rng.random((1000,N),dtype=np.float32).argpartition(k-1,axis=1)[:,:k]
   rv=Y[sl,0][idx];rc=np.isfinite(rv).sum(1)
   random=np.nansum(rv,axis=1)/np.where(rc>0,rc,np.nan)
   rand.append(random)
   left=y[:,0,None]-np.cumsum(y[:,1:4],axis=1)
   mom.append([j,len(y),*np.sum(np.column_stack([y[:,0],left])**2,axis=0)])
   for b,name in enumerate(models):
    row=dict(j=j,year=cal.date[j][:4],a=a,model=name,n=len(y),k=k,scored=count[b],top=np.nansum(tv[:,b])/max(count[b],1) if count[b] else np.nan,avg=y[:,0].mean(),random=np.nanmean(random))
    for t,key in enumerate(['total','market','broad','narrow','rest']):
     use=y[:,t]!=0;up=y[:,t]>0;positive=z[:,b,t]>0
     row.update({key:ic[b,t],key+'up':sum(up),key+'down':sum(use&~up),key+'tp':sum(up&positive),key+'tn':sum(use&~up&~positive)})
    rows.append(row)
 assert off==len(P)
 rr=pd.DataFrame(rows);r=np.array(rand);out=[]
 pd.DataFrame(mom,columns='j valid total exM exG exS'.split()).to_csv(D/f'variance_{m}.csv',index=False)
 rr.to_csv(D/f'daily_{m}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 np.save(D/f'random_{m}.npy',r.astype('f'))
 for name,g in rr.groupby('model',sort=False):
  for yr,h in [('overall',g),*list(g.groupby('year'))]:
   row=dict(m=m,year=yr,model=name,n=h.n.sum(),days=len(h),coverage=h.scored.sum()/h.k.sum(),lift=(h.top-h.avg).mean()*10000,top=h.top.mean()*10000,control=h.random.mean()*10000)
   if yr=='overall':row['beat']=np.mean(np.nanmean(r,axis=0)>=h.top.mean())
   for key in ['total','market','broad','narrow','rest']:
    row[key]=h[key].mean()
    row[key+'_ba']=50*(h[key+'tp'].sum()/h[key+'up'].sum()+h[key+'tn'].sum()/h[key+'down'].sum())
   out.append(row)
 pd.DataFrame(out).to_csv(D/f'score_{m}.csv',index=False)
 starts=rng.integers(0,34,(2000,12));ix=((starts[:,:,None]+np.arange(3))%34).reshape(2000,-1)[:,:34]
 b=rr[rr.model=='raw'].reset_index(drop=True);summary=[]
 for name in ['ex_market','ex_broad','residual','all']:
  x=rr[rr.model==name].reset_index(drop=True)
  for metric in ['total','rest','top']:
   delta=x[metric]-b[metric];gg=delta.groupby(b.j).agg(['sum','count']).to_numpy()
   zz=gg[ix].sum(1);lo,hi=np.quantile(zz[:,0]/zz[:,1],[.025/3,1-.025/3])
   summary.append([m,name,metric,delta.mean(),lo,hi,int((gg[:,0]>0).sum())])
 pd.DataFrame(summary,columns='m model metric delta low high months_positive'.split()).to_csv(D/f'intervals_{m}.csv',index=False)
if __name__=='__main__':score(sys.argv[1])
