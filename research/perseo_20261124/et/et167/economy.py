from score import *
import zipfile,io
sys.path.insert(0,'et166')
from data import load,prices
def test(m):
 F=load('forecast');F=F[F.ok&(F.market==m)]
 with zipfile.ZipFile('private/ETF/Perseo_Q_Ricerca_20261213.zip') as ar:
  op=pd.read_csv(ar.open('prova/out/e_apertura.csv')).query('market==@m')
 dates,names,*_=prices(m)
 S=np.load(D/f'pred_{m}.npz')['score'];B=np.load(f'et165/pred_{m}_B.npy')[:,2]
 off=bpos=0;rng=np.random.default_rng(167);rows=[];legs=[];weak=[]
 for j in range(24,58):
  p=np.load(f'et165/{m}{j}.npz');q=np.load(f'et166/{m}{j}.npz')
  g=p['g'];ids=p['tick'];K=p['yb'].shape[1]
  L,N=p['yi'].shape;symbols=names[ids];dt=q['ymd'][0]
  P=S[off:off+L*N].reshape(L,N,-1);off+=L*N;grp=B[bpos:bpos+L*K].reshape(L,K);bpos+=L*K
  vol,beta=p['risk'].T
  y=np.expm1(q['end']);Z=q['Z'];fam=F[F.date==dt].sort_values('ticker').family_id.values
  assert np.array_equal(symbols,F[F.date==dt].sort_values('ticker').ticker.values)
  # Within the top lagging group, preselect the weakest standardized member.
  for t in range(L):
   ix=np.where(p['B'][t,:,0]<=0)[0]
   if len(ix)<2:continue
   k=ix[grp[t,ix].argmax()]
   u=np.where(g==k)[0];a=y[t];z=Z[t,:,0]
   candidates=u[z[u]<=-1]
   if not len(candidates):continue
   best=candidates[z[candidates].argmin()]
   others=u[(fam[u]!=fam[best])&np.isfinite(a[u])]
   if not len(others) or not np.isfinite(a[best]):continue
   r=others[(abs(beta[others]-beta[best])<=.25)&(abs(np.log(vol[others]/vol[best]))<=np.log(1.25))]
   weak.append([j,t,q['ymd'][t],symbols[best],a[best],a[others].mean(),a[r].mean() if len(r) else np.nan])
  holdings=op[op.date==dt].sort_values('weight',ascending=False)
  assert holdings.weight.sum()<=1.00001
  held=symbols.get_indexer(holdings.ticker)
  assert (held>=0).all(),(m,j,holdings.ticker)
  sets=['mean_weak','pca_weak',*models];M=len(sets);DRAWS=1000
  changes=np.zeros(M+DRAWS);gross=np.zeros_like(changes);miss=np.zeros_like(changes)
  blocked=np.zeros((M+DRAWS,N),bool);available=0
  for i,w in zip(held,holdings.weight):
   ok=(g==g[i])&~np.isin(fam,fam[held])&(abs(beta-beta[i])<=.25)&(abs(np.log(vol/vol[i]))<=np.log(1.25))
   pool=np.r_[i,np.flatnonzero(ok)];available+=w*(len(pool)>1)
   scores=np.column_stack([-Z[0,:,1],-Z[0,:,0],P[0]])[pool].T
   scores=np.where(np.isfinite(scores)&~blocked[:M,pool],scores,-np.inf)
   select=pool[scores.argmax(1)]
   for l in [0,1]:
    if scores[l].max()<1:select[l]=i
   draws=pool[np.where(blocked[M:,pool],-1,rng.random((DRAWS,len(pool)))).argmax(1)]
   sel=np.r_[select,draws];assert not blocked[np.arange(len(sel)),sel].any()
   for val in np.unique(sel):
    blocked[np.ix_(sel==val,fam==fam[val])]=True
   diff=y[0,sel]-y[0,i];changed=sel!=i
   gross+=w*np.nan_to_num(diff);miss+=w*(~np.isfinite(diff)&changed);changes+=w*changed
   for l,key in enumerate(sets):legs.append([dt,key,symbols[i],symbols[sel[l]],w,len(pool),y[0,i],y[0,sel[l]]])
  net=gross-.003*changes
  for l,key in enumerate(sets+['rnd'+str(k) for k in range(DRAWS)]):
   rows.append([j,key,gross[l],net[l],changes[l],miss[l],available,holdings.weight.sum()])
 assert len(S)==off and len(B)==bpos
 df=pd.DataFrame(rows,columns='j model gross net turnover missing support invested'.split())
 df.to_csv(D/f'paths_{m}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 pd.DataFrame(legs,columns='date model original selected weight pool held chosen'.split()).to_csv(D/f'legs_{m}.csv',index=False)
 pd.DataFrame(weak,columns='j t date ticker ret others matched'.split()).to_csv(D/f'weak_{m}.csv',index=False)
 rr=df[df.model.str.startswith('rnd')].groupby('model').net.mean()
 out=[]
 for k in sets:
  h=df[df.model==k];d=h.net.to_numpy();lo,hi=ci(d[bootstrap()].mean(1))
  out.append([k,(h.turnover>0).sum(),h.turnover.mean(),h.missing.sum(),h.support.sum()/h.invested.sum(),h.gross.mean()*1e4,d.mean()*1e4,lo*1e4,hi*1e4,rr.mean()*1e4,(rr>=d.mean()).sum()])
 pd.DataFrame(out,columns='model plans weight missing coverage gross net lo hi random reached'.split()).to_csv(D/f'accounts_{m}.csv',index=False)
if __name__=='__main__':test(sys.argv[1])
