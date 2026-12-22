"""EQ02. Stima trimestrale DIN. Eseguire da lab con python -B eq02/din.py B o C."""
import os,sys
for key in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
    os.environ[key]="1"
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
import pandas as pd
sys.path[:0]=['et182','et185']
import model as md, metodi as met

T=Path('tmp02')
OUT=Path('eq02/out')
START=met.START

class Book(md.Broker):
    """Il periodo prima del primo piano è interamente liquido."""
    def run(self,ids,w,*args,**kwargs):
        neg=ids<0
        assert np.all(w[neg]==0)
        ids[neg]=self.shape[1]-2
        return super().run(ids,w,*args,**kwargs)

def paths(tag, smoke=False):
    """I soli dati comuni di EQ01 qui impiegati sono barre, calendario e segnali deterministici."""
    with np.load('tmpstock/q.npz') as src:
        q={k:np.ascontiguousarray(src[k]) for k in ('dates','tickers','C','O','L','PC','observed',
            'low_observed','gap','width','recover')}
        if smoke:
            q.update({k:src[k] for k in ('dist','cooldown_rule','recovery','g','ud1','uneg')})
        else:
            q['dist']=np.ascontiguousarray(np.load(T/f'dist_{tag}.npy'),dtype='f8')
            with np.load(T/f'rischio_{tag}.npz') as risk:
                for k in ('g','ud1','uneg'):
                    q[k]=np.ascontiguousarray(risk[k],dtype='f8')
                q['cooldown_rule']=np.asarray(risk['cooldown_rule'],dtype='u1')
                if 'recovery' in risk:
                    q['recovery']=np.ascontiguousarray(risk['recovery'],dtype=bool)
                else:
                    assert 1 not in q['cooldown_rule']
    assert q['dist'].shape==q['C'].shape and np.isfinite(q['dist']).all()
    days=pd.DatetimeIndex(q['dates'])
    with np.load(T/f'dev_{tag}.npz') as rk:
        np.testing.assert_array_equal(q['tickers'][:-3],rk['tickers'])
        ix=np.ascontiguousarray(rk['ix'],dtype=np.int64)
        cut=np.ascontiguousarray(rk['cut'],dtype=np.int64)
        plans=np.ascontiguousarray(rk['N'],dtype='f8')
        mode=np.ascontiguousarray(rk['n'],dtype='u1')
    n=len(days)
    cash=len(q['tickers'])-2
    assert (ix==cut+1).all() and (np.diff(ix)>0).all()
    assert len(ix)==58 and plans.shape[:2]==(21,58) and mode.shape==(21,n)
    assert np.all((plans[:,:,:2]>=0)&(plans[:,:,:2]<cash))
    plans[:,:,:2]=np.where(plans[:,:,:2]==cash-1,cash,plans[:,:,:2])
    q['risk_mode']=np.zeros(n,np.uint8)
    q['events']=np.isin(np.arange(n),ix)
    book=Book(q,'SPY')
    assert np.shares_memory(book._buffers[5],q['risk_mode'])
    z=NS(m='USA',days=days,q=q,book=book,cash=cash,n=n,start=days.get_loc('2022-01-03'),
         ix=ix,cut=cut,test=np.ones(len(ix),bool),stamp=days[ix].to_period('M').asi8,first=ix[0],
         end=np.r_[ix[1:],n-1],prev=[q[x].ctypes.data for x in ('C','low_observed','width','recover')],
         nocap=np.ones(n),empty=np.zeros(len(ix),np.uint8),unit=np.ones(len(ix)))
    np.testing.assert_array_equal(z.stamp,np.arange(START-24,START+34))
    old_m,old_c=md.market,md.choices
    md.market=lambda m:z
    md.choices=lambda m,k:(plans,mode)
    try:
        return [md.path('USA',j,'NO_CLUSTER') for j in range(len(plans))]
    finally:
        md.market,md.choices=old_m,old_c

def events(t):
    """ET185/motore.py, evento. Una sola coppia dal catalogo completo per piano."""
    z=t.z; ix=np.flatnonzero(z.test)
    # P e V originali usano E14 con tetto e shock. I G sono esperimenti isolati
    # rispetto a R3, senza tetto e shock. Inizializziamo qui la versione E14 di ET182.
    ref=md.run(t,'E0000')['nav']
    x=md.features(t)
    dat=np.full((len(ix),24),np.nan)
    dat[:,:6]=x
    dat[:,9]=z.stamp[ix]
    dat[:,11]=0
    dat[:,14:16]=t.ids[ix]
    dat[:,19]=t.info[ix,0]
    def custom(weights):
        u=NS(**vars(t));u.info=t.info.copy();u.info[z.test,1]=weights
        return md.run(u,'E0000',cap=False,shock=False)['nav']
    base=custom(.5)
    weights=np.full(len(ix),.5)
    flip=z.empty.copy()
    for a,k in enumerate(ix):
        start,end=z.ix[k],z.end[k]
        dat[a,16:18]=z.days[start].toordinal(),z.days[z.cut[k]].toordinal()
        if end+1>=z.n:
            dat[a,10]=dat[a,18]=999999
            continue
        dat[a,10]=z.days[end+1].to_period('M').ordinal
        dat[a,18]=z.days[end+1].toordinal()
        j,h=t.ids[k]
        if max(j,h)>=z.cash or not z.q['observed'][np.ix_([start,end],[j,h])].all():
            continue
        s=np.log(z.q['O'][end,[j,h]]/z.q['O'][start,[j,h]])
        dat[a,8]=s[1]-s[0]
        dat[a,6]=1. if dat[a,8]>1.e-12 else 0. if dat[a,8]<-1.e-12 else .5
        flip[k]=1
        inv=md.run(t,'E0000',flip=flip)['nav']
        flip[k]=0
        assert np.allclose(inv[:start+1],ref[:start+1],rtol=0,atol=1.e-7)
        dat[a,7]=np.log(inv[end]/ref[end])
        for b,w in enumerate((2/3,1/3,.75,.25)):
            weights[a]=w
            nav=custom(weights)
            weights[a]=.5
            np.testing.assert_array_equal(nav[:start+1],base[:start+1])
            dat[a,20+b]=np.log(nav[end+1]/base[end+1])
    return dat

def hybrid(train,test,wt,mixed):
    # Le due sorgenti si distinguono nel secondo stimatore per dominio.
    local=train[:,11]==0
    stock=met.fit(train[local],test,wt[local])
    if not mixed:
        return stock
    weights=wt.copy()
    for block in (local,~local):
        weights[block]/=weights[block].sum()
    return .5*(stock+met.fit(train,test,weights))

def forecast(dev,features,mixed):
    B,H=features.shape[:2]
    targets=np.full((B,H,24),np.nan)
    targets[:,:,:6]=features
    targets[:,:,[9,16,17]]=dev[:,[9,16,17]]
    targets[:,:,11]=0
    # Il catalogo è la sola fonte dei target azionari. Gli altri sono solo valutati.
    np.testing.assert_array_equal(features[0],dev[:,:6])
    targets[0]=dev
    dat=targets.reshape(-1,24)
    history=dev.copy()
    if mixed:
        source=np.load('tmp185/coppie_train.npz')
        x=source['x']
        assert np.array_equal(source['r'],[i for i in range(1,301) if (i-1)%100<70])
        old=x[x[:,:,11]==0].copy()
        old[:,11]=1
        history=np.r_[history,old]
    pred=np.full((len(dat),20),np.nan)
    # Segnaposti di controllo ET185 usati soltanto nell'asserzione di disponibilità.
    pred[:,:2]=[.5,0.]
    valid=np.isfinite(dat[:,:6]).all(1)
    eligible=np.isfinite(history[:,[0,1,2,3,4,5,6,7,20,21,22,23]]).all(1)
    logs=[]
    for q in range(START-12,START+34,3):
        qd=pd.Period(ordinal=q,freq='M')
        test=(dat[:,9]>=q)&(dat[:,9]<q+3)
        cut=int(dat[test,17].min())
        tr=eligible&(history[:,10]<q)&(history[:,18]<=cut)
        train=history[tr]
        nstock=np.unique(train[train[:,11]==0,9]).size
        netf=np.unique(train[train[:,11]==1,9]).size
        if nstock<9 or (mixed and netf<9):
            assert q<START
            continue
        assert np.max(train[:,18])<qd.start_time.toordinal() and np.min(dat[test,16])>cut
        use=test&valid
        e=dat[use]
        wt=met.pesi(train)
        Hhat=hybrid(train,e,wt,mixed)
        pred[use,8:10]=Hhat[:,:2]
        pred[use,12:16]=Hhat[:,2:]
        if q>=START:
            groups=train[:,9].astype(int)//3
            loo=[]
            for g in np.unique(groups):
                keep=groups!=g
                loo.append(hybrid(train[keep],e,wt[keep],mixed)[:,2:])
            pred[use,16:20]=np.std(loo,axis=0)*np.sqrt(len(loo)-1)
        # Ricalibrazione sul dominio di destinazione con le sole previsioni allora osservabili.
        good=tr[:H]&np.isfinite(pred[:H,8])
        n=np.sum(good)
        w=met.pesi(dev[good]) if n else np.array([])
        rec=dict(trimestre=str(qd),cutoff=str(pd.Timestamp.fromordinal(cut).date()),
                 ultimoEsito=str(pd.Timestamp.fromordinal(int(train[:,18].max())).date()),
                 mesiAzioni=nstock,mesiETF=netf,mesiCal=int(n),nETF=int((train[:,11]==1).sum()))
        for j,key,anchor in ((0,'P',.5),(1,'V',0.)):
            intercept,slope=met.cal(pred[:H,8+j][good]-anchor,dev[good,6+j]-anchor,w,n)
            pred[use,10+j]=anchor+intercept+slope*(pred[use,8+j]-anchor)
            rec['ib'+key]=intercept
            rec['slope'+key]=slope
        pred[use,10]=np.clip(pred[use,10],0,1)
        if q>=START:logs.append(rec)
    mask=dev[:,9]>=START
    assert mask.sum()==34
    pred=pred.reshape(B,H,20)
    assert np.isfinite(pred[:,mask,10:20][valid.reshape(B,H)[:,mask]]).all()
    weights=met.policies(targets,pred)[:,met.DINAM.index('DIN'),:][:,mask]
    assert weights.shape==(B,34) and np.isfinite(weights).all()
    return weights,pred[:,mask],pd.DataFrame(logs)

def run(tag='B',smoke=False):
    assert tag in ('B','C')
    ns=paths(tag,smoke)
    dev=events(ns[0])
    x=np.stack([md.features(t) for t in ns])
    w,p,logs=forecast(dev,x,tag=='C')
    # Una perturbazione di tutti gli esiti da luglio 2025
    # non deve cambiare le decisioni già prese per quel trimestre.
    other=dev.copy()
    future=other[:,10]>=pd.Period('2025-07',freq='M').ordinal
    other[np.ix_(future,[6,7,20,21,22,23])]=.12345
    wp,pp,_=forecast(other,x,tag=='C')
    np.testing.assert_array_equal(wp[:,:21],w[:,:21])
    np.testing.assert_array_equal(pp[:,:21],p[:,:21])
    print('DIN',tag,'pesi',w.shape,'verifica cronologica fino a settembre 2025, mesi iniziali',int(logs.mesiAzioni.iat[0]),flush=True)
    if not smoke:
        OUT.mkdir(exist_ok=True,parents=True)
        np.save(T/f'din_{tag}.npy',np.ascontiguousarray(w))
        np.savez_compressed(T/f'din_audit_{tag}.npz',dev=dev,pred=p,features=x)
        logs.to_csv(OUT/f'din_{tag}.csv',index=False)
    return w

if __name__=='__main__':
    run(sys.argv[1], '--smoke' in sys.argv)
