"""F03. Riaddestramento indipendente da F29, controllo dei predittori F02."""
import os
for name in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[name]='1'
import numpy as np, lightgbm as gb
import csv, io, hashlib, warnings, zipfile, time, sys, multiprocessing as mp
from pathlib import Path
assert gb.__version__=='4.6.0' and __debug__
warnings.filterwarnings('ignore',category=RuntimeWarning)
F02=Path(sys.argv[1]) # ZIP
F29=Path(sys.argv[2]) # cartella contenente i tre pannelli .npz
OUT=Path(sys.argv[3])
OUT.mkdir(parents=True,exist_ok=True)
panels={'TR':'efd915f3940f7031f71cbba37f79c54eacc35ddc37388d096f8465fce332c66c',
        'USA':'25690866890e0c40a1b3ee0c9b2f8c79bf6751a4d840be3ac3b6c451ebbd28e6',
        'EU':'a9919a2209505154ca8d06ab91a7be02463bffac739823615d1296ffe6659f51'}
GROUPS=['FULL']+[f'{j:02}{c}' for j in range(1,16) for c in 'AB']
def verify():
    with F02.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='98e85aa6b095ef436bd48f5a8d0294d30ac0b8bc836e2f1fd69f9658233340ba'
def read(tag,g,m):
    with zipfile.ZipFile(F02) as f:
        name=f'F02/privato/{tag}_{g}_{m}.npz'
        sha=dict(line.split('  ')[::-1] for line in f.read('F02/privati.sha256').decode().splitlines())
        buf=f.read(name)
        assert hashlib.sha256(buf).hexdigest()==sha[name]
        with np.load(io.BytesIO(buf)) as z:return dict(z)
def panel(m):
    p=F29/(m+'.npz')
    with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==panels[m]
    with np.load(p) as z:
        cal=z['dates']; log=np.log(z['close'])
    days=read('pred','FULL',m)['days']
    off=cal.searchsorted(days[0]);assert off>=127 and np.array_equal(cal[off:off+len(days)],days)
    dates=np.r_[0,np.flatnonzero(np.diff(days.astype('datetime64[M]').astype(int)))+1]
    assert len(dates)==83
    return days,log,off,dates
def save(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def features(x):
    assert len(x)==127
    seen=np.isfinite(x); n=seen.sum(0); r=np.diff(x,axis=0)
    d=seen[-1]&(np.isfinite(r).sum(0)>=100)
    e=seen[-1]&(n>=21)&seen[:8].any(0)&~d
    def raw(y,delta,adj=False):
        up=delta[-63:]>0
        if adj:up=np.where(np.isfinite(delta[-63:]),up,np.nan)
        return np.column_stack([*(y[-1]-y[-1-j] for j in (5,21,63,126)),
            np.nanstd(delta[-21:],0), np.nanstd(delta,0), y[-1]-np.nanmax(y[-63:],0),
            np.nanmean(np.minimum(delta,0)**2,0)**.5, np.nanmean(up,0)])
    a=raw(x,r)
    if e.any():
        h=np.maximum.accumulate(np.where(seen[:,e],np.arange(127)[:,None],seen[:,e].argmax(0)),0)
        xx=np.take_along_axis(x[:,e],h,axis=0); steps=np.diff(h,axis=0)
        a[e]=raw(xx,np.where(steps>0,np.diff(xx,axis=0)/np.sqrt(steps),np.nan),True)
    p=np.exp(x[-61:]); change=np.diff(p,axis=0)
    extra=np.column_stack([*(np.nanmean(p[-k:],0)/p[-1] for k in (10,30,60)),
        *(np.nanstd(p[-k:],0,ddof=1)/p[-1] for k in (10,30,60)),
        *(np.nansum(np.maximum(change[-k:],0),0)/(np.nansum(abs(change[-k:]),0)+1.e-12) for k in (10,30,60))])
    return d,d|e,np.column_stack([a,extra]),np.where(e,np.sqrt(n/127.),1.)
def norm(vals,dense):
    out=np.zeros_like(vals)
    for k,v in enumerate(vals.T):
        ok=np.isfinite(v);ref=np.sort(v[dense&ok])
        if len(ref):out[ok,k]=((ref.searchsorted(v[ok])+ref.searchsorted(v[ok],'right')+1)/(len(ref)+1)-1)*np.sqrt(3)
    return out
def objective(y):
    s=np.sort(y)
    return ((s.searchsorted(y)+s.searchsorted(y,'right')+1)/(len(y)+1)-1)*np.sqrt(3)
def trees(x,y,wt,z):
    tracker={}
    ds=gb.Dataset(x,label=y,weight=wt)
    fit=gb.train(dict(objective='mse',metric='l2',verbosity=-1,num_leaves=5,
            min_data_in_leaf=45,max_bin=31,learning_rate=.075,seed=20261228,
            deterministic=True,force_col_wise=True,num_threads=1),ds,num_boost_round=24,
            valid_sets=[ds],callbacks=[gb.record_evaluation(tracker)])
    pred=np.column_stack([fit.predict(z,num_iteration=n,num_threads=1) for n in (16,24,8)])
    loss=np.asarray(tracker['training']['l2'])[[0,7,15,23]]
    return pred, loss
def area(m):
    global market,days,log,off,mo,bank
    market=m;days,log,off,mo=panel(m)
    bank=[features(log[:off+j][-127:]) for j in mo[:-1]+1]
def run(g):
    m=market;start=time.monotonic();p=read('pred',g,m);assert np.array_equal(p['days'],days) and np.array_equal(p['mo'],mo)
    waiting=[];mature=[];out=[];k=0
    for i,day in enumerate(mo[:-1]+1):
        d,e,f,q=bank[i];ids=np.flatnonzero(e&p['keep']);train=d[ids]
        x=norm(f[ids],train)
        while waiting and waiting[0][0]+26<=day:
            h,ix,f0=waiting.pop(0)
            y=log[off+h+21,ix]-log[off+h,ix]
            valid=np.isfinite(y)
            if valid.sum()>10:mature.append((h+21, f0[valid], objective(y[valid])))
        waiting.append((day,ids[train],x[train]))
        if len(mature)<12:continue
        X=np.concatenate([v[1] for v in mature]);T=np.concatenate([v[2] for v in mature])
        wt=np.concatenate([np.full(len(v[2]),1./(len(v[2])*len(mature))) for v in mature])*len(T)
        assert abs(wt.mean()-1)<1e-12 and day-mature[-1][0]>=5
        rec=[i, day,len(mature),len(T),mature[-1][0],day-mature[-1][0],train.sum(),len(ids)]
        assert np.array_equal(p['audit'][k,:8],rec)
        sl=slice(*p['ends'][k:k+2]);assert np.array_equal(p['ids'][sl],ids)
        for t,n in enumerate([9,18]):
            est,loss=trees(X[:,:n],T,wt,x[:,:n]);est*=q[ids,None]
            names=ids[np.argsort(-est,axis=0,kind='stable')[:2].T]
            diff=abs(est[:,0]-p['scores'][sl,t+2])
            lossdiff=abs(loss-p['loss'][k,t])
            pair=names!=p['top'][k,t+2]
            out.append(dict(area=m,gruppo=g,data=str(days[day])[:10],modello=['L','LA'][t],
                    campioni=len(T),sezioni=len(mature),distacco=day-mature[-1][0],punteggi=len(ids),
                    err_score=diff.max(),non_identici=int((diff!=0).sum()),oltre_tol=int((diff>1.e-10).sum()),
                    coppie_diverse=pair.any(1).sum(),posti_diversi=pair.sum(),err_loss=lossdiff.max(),
                    loss1=loss[0],loss24=loss[-1],calo=int(loss[-1]<loss[0])))
        k+=1
        if k==1 and g=='FULL':print('prima verifica',out,flush=True)
    assert k==len(p['audit'])
    print(m,g,k,max(r['err_score'] for r in out),sum(r['coppie_diverse'] for r in out),round(time.monotonic()-start,2),flush=True)
    save('fit_'+m+'_'+g+'.csv',out)
    return out
if __name__=='__main__':
    verify()
    for m in (sys.argv[4:] or list(panels)):
        area(m)
        with mp.get_context('fork').Pool(3) as pool:
            result=pool.map(run,GROUPS,chunksize=1)
        save('fit_'+m+'.csv',[r for batch in result for r in batch])
