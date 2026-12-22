"""EQ10. Ricalcolo dai prefissi delle letture. Ordine dei panieri ET201, catalogo alla fine."""
import numpy as np,pandas as pd,sys
sys.path.insert(0,'eq08')
import etf
from regole import peak
a=dict(np.load('tmp08/TR_input.npz'))
p=dict(np.load('tmp08/TR_piani.npz'))
r=np.load('tmp09/TR.npz')
z=np.load('tmp201/piani_TR.npz')
d=pd.DatetimeIndex(a['dates'])
ix=z['ix'];ms=z['mesi'][24:];start=ms[0]
q=np.load('tmp/prices_TR.npz')
eq=np.testing.assert_array_equal
eq(d,q['dates']);eq(a['names'],q['tickers'][:-2]);eq(ms,r['m'])
eq(a['pairs'],p['picks'][0]);eq(a['pairs'],p['picks'][1]);eq(a['pairs'],r['picks'])
idx=np.r_[1:91,0]
masks=np.vstack([np.ones(1848,bool),np.load('tmp/mask_TR.npy')])[z['r'][:91]]
eq(masks,a['masks'][idx]);assert z['r'][90]==0
for k in ['ids','w','mode','alert']:
 x=z[k][:91];y=np.load('tmp192/piani_TR.npz')[k]
 if k!='alert':x=x[:,[0,4]];y=y[:,[0,4]]
 eq(x,y)
orig=pd.read_csv('et12/dati/piani.csv').query("market=='TR' and date<'2026-11-02'")
eq(d[ix].strftime('%Y-%m-%d'),orig.date)
assert (orig.known<orig.date).all() and ((orig.prior<orig.date)|(orig.prior.isna()&(orig.date=='2020-01-02'))).all()
hist=pd.read_csv('et201/out/cronologia.csv').query("area=='TR'")
assert (hist.ultimoEsito<=hist.cutoff).all() and (hist.cutoff<hist.trimestre+'-01').all()
ev=pd.read_csv('et186/out/calendario_TR.csv');ks=ev.k.to_numpy()
al=np.load('tmp201/avvisi_TR.npz')
eq(ks,al['ks']);eq(z['alert'][:91],al['alert'][:91])
assert (ev.chiusura<ev.lettura).all() and np.isin(np.nonzero(z['alert'][:91])[2],al['dates']).all()
trail=[]
for h in al['dates']:
 first=d.searchsorted(d[h].replace(day=1))
 last=(ks[ks+5<first]+5).max()
 assert last<first<=h
 trail.append([d[h],d[h-1],d[last],d[first]])
pd.DataFrame(trail,columns=['lettura','chiusura','ultimo_esito_ammesso','prima_seduta']).to_csv('eq10/avvisi.csv',index=False)
b=int(a['bm']);assert a['names'][b]=='IE00B5BMR087'
c=pd.Series(np.where(a['closed'][:,b],a['C'][:,b],np.nan)).ffill().values
eq(c[start-128:],a['C'][start-128:,b])
E=np.ones(len(d));sig=[]
for h in range(start-1,len(d)):
 x=np.diff(np.log(c[h-127:h]));u=x[-21:].std(ddof=1);v=x.std(ddof=1)
 E[h]=min(1.,.5*(u/v)**2) if np.isfinite(u+v) and v>0 else .5
 sig.append([d[h],d[h-1],u,v,E[h]])
pd.DataFrame(sig,columns=['segnale','ultima_chiusura','vol21','vol126','lambda']).to_csv('eq10/intensita.csv',index=False,float_format='%.12g')
np.testing.assert_allclose(E[p['plans']],r['factors'][6,:,0],atol=1e-14)
times=pd.read_csv('eq08/date_TR.csv')
assert (times.pair_known<times.origin).all() and (times.origin<=times.plan).all() and (times.last_rank<times.plan).all()
offset=0;rows=[]
W=np.stack([p['weights'][0],p['weights'][1],r['weights'][3],r['weights'][6]])
for j,(k,stamps,tape,*_) in enumerate(etf.records(a,d)):
 assert np.all(stamps<k) and k==p['plans'][j]
 assert list(d[stamps].strftime('%Y-%m-%d'))==times.closes[j].split()
 eq(tape,p['tape'][offset:offset+len(tape)])
 offset+=len(tape)
 xx=tape[:,a['pairs'][:,j],:]
 H=peak(xx[:,:,:,1:].mean((2,3)));A=(1-.75*peak(tape[:,0,2]))*(1-.375*peak(xx[:,:,:,1].mean(2)))
 target=np.stack([1-.75*H,A,1-.375*H,1-.75*E[k]*H])
 np.testing.assert_allclose(W[:,:,j],np.repeat(target[:,:,None]/2,2,axis=2),atol=1e-14,rtol=0)
 rows.append([d[k],d[k-1],times.pair_known[j],len(stamps)-1,E[k],*target[:,0]])
assert offset==176 and len(rows)==34
pd.DataFrame(rows,columns=['piano','ultimo_dato','coppia_nota','settimane','lambda','D3','EQ08_A','EQ09_B','EQ09_E']).to_csv('eq10/piani.csv',index=False,float_format='%.12g')
np.savez_compressed('tmp10/segnali.npz',picks=a['pairs'][idx],weights=W[:,idx],plans=p['plans'],E=E,masks=masks)
print('OK',offset,'letture',len(trail),'date O_7',len(hist),'aggiornamenti DIN',sum(ix>=start),'piani ET')
