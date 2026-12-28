"""F02. Preparazione incrementale con segmenti fisicamente disgiunti e classi Microsoft Qlib."""
from pathlib import Path
import os,sys,time,itertools,hashlib
import qlib,lightgbm
import warnings
warnings.filterwarnings('ignore',message='Only training set found.*',category=UserWarning)
from qlib.data.dataset import DatasetH
from qlib.data.dataset.weight import Reweighter
from qlib.contrib.model.linear import LinearModel
from qlib.contrib.model import gbdt
from qlib.contrib.data.loader import Alpha158DL
import numpy as np,pandas as pd
from scipy.stats import rankdata
root=Path.cwd()
sys.path.insert(0,str(root/'W31'))
import avvio as a
from avvio import C,K,AA,U,M,A,P,groups,model
Q=root/'F02/privato'
models=['R','RA','L','LA','PRIMO','SECONDO','DUE']
alphas=(.1,.01,1.)
terms,names=Alpha158DL.get_feature_config({'rolling':dict(windows=[10,30,60],include=['MA','STD','SUMP'])})
assert names==[k+str(n) for k in ['MA','STD','SUMP'] for n in [10,30,60]]
def extra(log):
    assert log.shape[0]==127
    prices=np.exp(log[-61:]);diff=np.diff(prices,axis=0)
    return np.column_stack([np.nanmean(prices[-j:],0)/prices[-1] for j in (10,30,60)]+
           [np.nanstd(prices[-j:],0,ddof=1)/prices[-1] for j in (10,30,60)]+
           [np.nansum(np.maximum(diff[-j:],0),0)/(np.nansum(abs(diff[-j:]),0)+1.e-12) for j in (10,30,60)])
class Month(DatasetH):
    # Nessun gestore globale, scaler o cache condivisa. La prova non ha una colonna label.
    def __init__(self,x,y,test,idx,ix):
        self.segments={'train':True,'test':True}
        self.t=pd.DataFrame(np.column_stack([x,y]),index=idx,columns=pd.MultiIndex.from_arrays([['feature']*x.shape[1]+['label'],list(range(x.shape[1]))+[0]]))
        self.v=pd.DataFrame(test,index=ix)
    def prepare(self,segment,col_set,data_key):
        if segment=='train':
            assert col_set==['feature','label'] and data_key=='learn'
            return self.t
        assert segment=='test' and col_set=='feature' and data_key=='infer'
        return self.v
class EqualDates(Reweighter):
    def __init__(self,w):self.w=w
    def reweight(self,d):
        assert len(d)==len(self.w)
        return pd.Series(self.w,index=d.index)
class Log:
    # Cambia solo la registrazione delle metriche di Qlib. Nessuna connessione a server di esperimenti.
    def __init__(self):self.loss=[]
    def log_metrics(self,step,**kwargs):self.loss.append(float(next(iter(kwargs.values()))))
def fit(hist,x,ix):
    n=len(hist)
    target=np.concatenate([q[2] for q in hist])
    wt=np.concatenate([np.full(len(q[2]),1./(len(q[2])*n)) for q in hist])
    assert abs(wt.sum()-1)<1.e-12
    cohort=np.concatenate([q[3] for q in hist])
    idx=pd.MultiIndex.from_arrays([cohort,np.concatenate([q[4] for q in hist])],names=['datetime','instrument'])
    data=np.concatenate([q[0] for q in hist]);raw=np.concatenate([q[1] for q in hist])
    assert idx[-1][0]<ix[0][0] and np.isfinite(target).all() and np.isfinite(x).all()
    bets=[];score=[];loss=[]
    for p in (9,18):
        ds=Month(data[:,:p],target,x[:,:p],idx,ix)
        co=[];pred=[]
        for alpha in alphas:
            reg=LinearModel(estimator='ridge',alpha=alpha,fit_intercept=False).fit(ds,reweighter=EqualDates(wt))
            co.append(reg.coef_);pred.append(reg.predict(ds).values)
        score.append(np.stack(pred,1));bets.append(np.stack(co))
    for p in (9,18):
        ds=Month(raw[:,:p],target,x[:,:p],idx,ix)
        gbdt.R=Log()
        tree=gbdt.LGBModel(loss='mse',num_boost_round=24,early_stopping_rounds=0,num_threads=1,
            num_leaves=5,min_data_in_leaf=45,max_bin=31,learning_rate=.075,seed=20261228,deterministic=True,force_col_wise=True)
        tree.fit(ds,verbose_eval=0,reweighter=EqualDates(wt*len(wt)))
        pred=tree.predict(ds).values;assert len(gbdt.R.loss)==24
        loss.append(np.array(gbdt.R.loss)[[0,7,15,23]])
        score.append(np.stack([tree.model.predict(x[:,:p],num_iteration=j,num_threads=1) if j<24 else pred for j in (16,24,8)],1))
    return np.stack(score),bets,np.array(loss)
def rr(x):
    v=rankdata(x,axis=0,nan_policy='omit')
    return np.nan_to_num((v/np.nanmean(v,0)-1)*np.sqrt(3))
def universe(g,m,old,save=True,limit=82,days=None):
    if days is None:days=model.market(m).days
    mo=np.flatnonzero(~days.to_period('M').duplicated())
    keep=U[f'{g}_{m}_B'];cc=len(keep)
    _,l,_,o=C.raw[m]
    events=[];hist=[];preds=[];first=[];audit=[];loss=[];beta=[];elig=[];top=[];lens=[];where=[];repeated=0
    if limit<82:l=l[:o+mo[limit]]
    for i,day in enumerate(mo[:limit]+1):
        h=day+o
        dense,ext,raw,quality=AA.bank[m][i]
        ids=np.flatnonzero(ext&keep);local=dense[ids]
        v=AA.on_reference(np.column_stack([raw[ids],extras[m][i][ids]]),local)
        xx=v[local];idtrain=ids[local]
        while events and events[0][0]+26<=h:
            j,xj,fj=events.pop(0)
            yt=l[j+21,xj]-l[j,xj]
            ok=np.isfinite(yt)
            if ok.sum()<=10:continue
            u=fj[ok]
            hist.append((u-u.mean(0),u,rr(yt[ok]),np.repeat(days[j-o].to_datetime64(),len(u)),xj[ok],j+21))
        events.append((h,idtrain,xx))
        if len(hist)<12:continue
        pos=len(audit)
        assert old['I'][pos]==day and old['timing'][pos][1]==hist[-1][-1] and hist[-1][-1]<=h-5
        ix=pd.MultiIndex.from_arrays([np.repeat(days[day].to_datetime64(),len(ids)),ids],names=['datetime','instrument'])
        r,bb,cost=fit(hist,v,ix)
        if i==47:
            # Nuovo fit davanti al taglio fisico. Nessun recupero di parametri.
            xx2=AA.allarga(l[:h][-127:],P.feature(l[:h][-127:]))
            v2=AA.on_reference(np.column_stack([xx2[2][ids],extra(l[:h][-127:])[ids]]),local)
            assert np.array_equal(v,v2)
            r2,bb2,c2=fit(hist,v2,ix)
            np.testing.assert_equal(r2,r);np.testing.assert_equal(cost,c2)
            repeated+=1
        ref=old['betas'][pos];err=np.max(abs(bb[0]-ref))
        oracle=v[:,:9]@ref.T
        err2=abs(oracle-r[0]).max()
        assert max(err,err2)<1.e-10
        w=r*quality[ids,None]
        canon=oracle*quality[ids,None]
        rank=np.argsort(-w,1,kind='stable')
        other=np.argsort(-canon,0,kind='stable')
        mismatch=int((rank[0]!=other).sum())
        if mismatch:
            assert abs(np.take_along_axis(canon,rank[0],0)-np.take_along_axis(canon,other,0)).max()<1.e-10
            rank[0]=other
        pa=ids[rank[:,:2,:]].transpose(0,2,1)
        assert keep[pa].all()
        audit.append([i,day,len(hist),sum(len(q[2]) for q in hist),hist[-1][-1]-o,h-hist[-1][-1],len(idtrain),len(ids),err,err2,mismatch])
        lens.append(len(ids));where.append(ids);preds.append(w[:,:,0].T);loss.append(cost);top.append(pa);beta.append(np.concatenate(bb,axis=1))
    if limit==82:assert len(audit)==len(old['I']) and repeated==1
    assert min(r[5] for r in audit)>=5
    info=dict(audit=audit,beta=beta,loss=loss,top=top,ends=np.cumsum([0]+lens),ids=np.concatenate(where),scores=np.concatenate(preds),mo=mo,days=days.values,keep=keep)
    if save:np.savez_compressed(Q/f'pred_{g}_{m}.npz',**info)
    return info
def init():
    global extras
    a.setup();AA.bank={};extras={}
    for m in M:
        z=model.market(m);l=C.raw[m][1];o=C.raw[m][3]
        hs=np.flatnonzero(~z.days.to_period('M').duplicated())[:-1]+1+o
        AA.bank[m]=[AA.allarga(l[h-127:h],K.feats[m][i]) for i,h in enumerate(hs)]
        extras[m]=[extra(l[h-127:h]) for h in hs]
    pd.DataFrame(dict(formula=terms,nome=names)).to_csv(Q.parent/'alpha.csv',index=False)
def job(g):
    st=time.time()
    pp,pred=a.select(g);K.s11(g,pred)
    for m in M:
        k=U[f'{g}_{m}_B']
        K.ridge(m,pp[m],k)
        info=universe(g,m,pp[m])
        tar=AA.estendi(g,m,pp[m],k,info['mo'])[1]
        np.testing.assert_equal(np.array(info['top'])[:,0],tar)
        print(g,m,len(tar),np.array(info['audit']).max(0)[-3:],round(time.time()-st,1),flush=True)
if __name__=='__main__':
    assert qlib.__version__=='0.9.7' and lightgbm.__version__=='4.6.0'
    init()
    todo=sys.argv[1:] or groups
    with a.mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:pool.map(job,todo,chunksize=1)
