from etichette import *
import etichette as et
exec(src('et201/pesi201.py','def reg(','def weekly('))
def din(B,R,stop=None):
 code=src('et185/metodi.py','def pesi(')
 code=code.replace('range(START-12,START+34,3)','range(START,END,3)').replace('  assert d[plan,17].min()', '  if not plan.any():continue\n  assert d[plan,17].min()')
 code=code.replace(' assert np.isfinite(g[(month>=START)&valid]).all()','')
 code=code.replace(';cut=d[plan&main,17].min()', '\n  if not plan.any():continue\n  cut=d[plan&main,17].min()')
 env=dict(globals(),START=pd.Period('2020-01').ordinal,END=pd.Period('2026-11').ordinal,AREE=M)
 exec(code,env)
 x=np.concatenate([np.load(B/f'etichette{m}.npy') for m in M],axis=1)
 if stop:
  o=pd.Timestamp(stop).toordinal()
  x=x[:,x[0,:,16]<=o].copy()
  x[(x[:,:,18]>o),6:9]=np.nan
  x[(x[:,:,18]>o),20:]=np.nan
 pred,l=env['forecast'](x,210)
 ok=np.isfinite(pred[:,:,10]);pred[~ok]=np.nan
 # Nessuna stima disponibile => 50/50.
 w=env['policies'](x,pred)[:,7][:,x[0,:,11]==2]
 if stop:return w
 assert (l.ultimoEsito<=l.cutoff).all() and (l.cutoff<l.trimestre+'-01').all()
 l.to_csv(R/'din.csv',index=False)
 np.save(B/'din.npy',w)
 print(l.iloc[[0,-1],:7].to_string(index=False),flush=True)
def weekly(z,ids,std,last=None):
 q=z.q;n=last or z.n;days=z.days[:n]
 wk=days.to_period('W-SUN');ix=z.ix[z.test]
 ks=np.arange(ix[0],n);ks=ks[(wk[ks]!=wk[ks-1])|np.isin(ks,ix)]
 pi=ix.searchsorted(ks,side='right')-1
 a=ids[:,pi];b=std[:,pi]
 mo=days[ks].to_period('M')
 grant=(mo==days[ix[pi]].to_period('M'))&(mo==(days[ks]+pd.Timedelta(days=7)).to_period('M'))&(ks!=ix[pi])
 f=z.f
 frame=pd.DataFrame(np.log(np.where(f['low_observed'][:70+n,:z.cash],f['C'][:70+n,:z.cash],np.nan)))
 full=np.stack([col.values[ks+69] for col in [frame.diff(5),frame.diff(21),frame.diff(63),frame.diff().rolling(21,min_periods=18).std(),frame-frame.rolling(21,min_periods=18).max()]],-1)
 u=full[np.arange(len(ks))[None,:,None],a]
 X=np.concatenate([u,u-u.mean(2,keepdims=True),np.broadcast_to(full[:,list(q['tickers']).index(q['bm'].item())][None,:,None,:],u.shape)],-1)
 # Nessun esito di verifica entra nel fit.
 j=ks[None,:,None];e=(ks+5).clip(max=n-1)[None,:,None];c=a[:210]
 rr=q['O'][e,c]/q['O'][j,c]-1
 rr[~(q['observed'][e,c]&q['observed'][j,c])]=np.nan
 Y=np.where(np.isfinite(rr).all(2,keepdims=True),(rr>0)&(rr-rr[:,:,::-1]>=.03),np.nan)
 pred=np.full(a[210:].shape,np.nan);thr=np.full(len(ks),np.nan);log=[]
 for mon in mo.unique():
  first=days.searchsorted(mon.start_time);take=ks+5<first;te=(mo==mon)&grant
  if not te.any() or not take.any():continue
  lab=np.broadcast_to(ks[take][None,:,None],(210,take.sum(),2))
  yh,_,cut,nn,nk=reg(X[:210,take],Y[:,take],lab,X[210:,te],True)
  assert days[ks[take].max()+5]<mon.start_time
  pred[:,te]=yh;thr[te]=cut
  log.append([days[first],days[ks[take].max()+5],days[ks[te].min()],nn,nk,cut])
 a=a[210:];b=b[210:]
 flags=np.where((pred.max(-1)>thr)&(pred[:,:,0]!=pred[:,:,1]),np.where(pred[:,:,0]>pred[:,:,1],a[:,:,0]+1,a[:,:,1]+1),0)
 same=(np.sort(a,axis=-1)==np.sort(b,axis=-1)).all(-1)
 alerts=np.zeros((91,2,n),np.int32)
 alerts[:,0,ks]=np.where(same,flags,0);alerts[:,1,ks]=flags
 return alerts,pd.DataFrame(log,columns='mese ultimo_esito lettura righe date soglia'.split())
def piani(B,R):
 collega();z=ambiente('TR',B)
 w=np.load(B/'din.npy')
 ix=z.ix[z.test];n=z.n
 targets=np.full((91,5,n,2),z.cash,np.int64);wt=np.zeros_like(targets,float);md=np.zeros(targets.shape[:-1],np.uint8)
 aa=[];bb=[];audit=[]
 for h,r in enumerate(TRAIN+TEST):
  a=path('TR',r,'NO_CLUSTER');b=path('TR',r,'D')
  aa.append(a.ids[z.test]);bb.append(b.ids[z.test])
  if h<210:continue
  a.info[z.test,1]=w[h]
  for k,t,rule in [(0,b,'U0000'),(4,a,'E0000')]:
   i=h-210
   ids,y=run(t,rule,output=True)
   targets[i,k],wt[i,k],md[i,k]=ids,y,t.mode
   if i==90:
    for j,d in enumerate(ix):audit.append([z.days[d],k,w[h,j] if k else t.info[z.test,1][j],*y[d]])
 np.savez(B/'o7_input.npz',a=aa,b=bb)
 al,l=weekly(z,np.array(aa),np.array(bb))
 l.to_csv(R/'o7.csv',index=False)
 pd.DataFrame(audit,columns='data serie quota primo secondo'.split()).to_csv(R/'quote.csv',index=False)
 np.savez_compressed(B/'piani.npz',ids=targets,w=wt,mode=md,alert=al,ix=z.ix,r=TEST)
 print('avvisi',np.count_nonzero(al[90],axis=1),flush=True)
if __name__=='__main__':
 warnings.filterwarnings('ignore',category=RuntimeWarning)
 tag=sys.argv[1];B=T/tag;R=O/tag
 if not (B/'din.npy').exists():din(B,R)
 piani(B,R)
