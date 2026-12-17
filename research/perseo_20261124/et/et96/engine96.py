"""ET96. One intervention from the common UNICA state, until its next native plan."""
from pathlib import Path
from contextlib import contextmanager
from types import SimpleNamespace as NS
import sys, tempfile, copy, gzip, json
import numpy as np,pandas as pd
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'et93'))
import forecast as old
r=old.r
import conto as c
import azioni as az
O=H/'out';O.mkdir(exist_ok=True)
K=['market','date'];ID=K+['side'];M=r.M
F=['share','vol','mom21','mom63','draw']
Y=['add','loss','avoid','give']
def put(a,key):
    pd.DataFrame(a).to_csv(O/(key+'.csv'),float_format='%.17g',index=False)
def get(key):return pd.read_csv(O/(key+'.csv'),float_precision='round_trip')
def pack(a,name):
    b=gzip.compress(a.to_csv(index=False,float_format='%.17g').encode(),mtime=0)
    if len(b)>390000:
        h=len(a)//2
        pack(a.iloc[:h],name+'_a');pack(a.iloc[h:],name+'_b')
    else:(O/(name+'.csv.gz')).write_bytes(b)
def unpack(name):return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(name+'*.csv.gz'))],ignore_index=True)
@contextmanager
def data(m):
    if m=='EU':
        from eu_clock import install
        install()
    root=c.src.R
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        for k in ('plans','project','macro.csv','inputs'):(tmp/k).symlink_to(root/k)
        (tmp/'corrette').mkdir()
        raw=r.z.carica(m)
        np.savez(tmp/'corrette'/f'{m}.npz',**raw)
        c.src.R=tmp
        try:
            ctrl=c.controls(m)[0]
            pk,tape=ctrl['UNICA']
            px=pd.DataFrame(raw['close'],columns=raw['names'],index=pd.DatetimeIndex(raw['dates']))
            prior=px.ffill().shift().reindex(index=pk.days,columns=pk.q['tickers']).to_numpy()
            yield NS(m=m,pk=pk,tape=tape,days=pk.days,q=pk.q,ctrl=ctrl,names=pd.Index(pk.q['tickers']),prior=prior,raw=raw)
        finally:c.src.R=root
def eligible(w):
    return min(w)>0 and min(w)/sum(w)>=.25-1e-12
def tilt(w,side):
    a=w.copy()
    if eligible(w) and side:
        dw=.10*sum(w)*side
        a[0]+=dw;a[1]-=dw
        assert min(a)>=.15*sum(a)-1e-12 and abs(sum(a)-sum(w))<1e-12
    return a
def planrows(h,db):
    rows=[];meta={}
    for t in (t for t in db.values() if t.m==h.m):
        k=h.days.get_loc(t.dt)
        j=h.names.get_indexer(t.selected)
        assert k>=0 and min(j)>=0 and h.q['events'][k] and all(h.q[f'd{u+1}'][0,k]==v for u,v in enumerate(j))
        w=h.tape[k,j];ok=k>0 and eligible(w) and t.ok[t.slots].all()
        before=t.fx[t.slots][:,[0,2,3,5]]
        feat=np.r_[(w[0]-w[1])/sum(w) if sum(w) else 0,before[0]-before[1]]
        amt=.1*sum(w)
        meta[k]=dict(date=t.dt,j=j,ok=ok,amt=amt)
        for side in (1,-1):
            b=int(side<0);d=1-b
            rows.append(dict(market=h.m,date=t.dt,month=t.mo,side=side,buy=t.selected[b],sell=t.selected[d],
                  buy0=w[b],sell0=w[d],amount=amt,eligible=ok,last_price=t.xday,latest_plan=t.prev,
                  **dict(zip(F,side*feat))))
    return pd.DataFrame(rows),meta
def quote(h,k,j,units,free,bu,su,executed,executed_f,cd,locks,force,controller):
    names=h.names;last=h.prior[k,:-2]
    owned=units[:-2]*c.INITIAL
    needed=np.union1d(np.flatnonzero(owned>0),j)
    if not np.all(np.isfinite(last[needed])&(last[needed]>0)):return 'quote',np.nan,{}
    oldv=owned[needed]*last[needed]
    cash=c.INITIAL*(free+bu+su+units[-2:].sum())
    val=cash+oldv.sum()
    if val<=0:raise ValueError('bad capital')
    gate=copy.copy(controller);gate.release=controller.release.copy();gate.lag=0
    if hasattr(gate,'until'):gate.until=controller.until.copy()
    caps=gate.availability(k,locks>=k)[j]
    if np.min(caps)<1-1.e-12:return 'locked',val,{}
    w=h.tape[k,j];alts=np.array([tilt(w,b) for b in (0,1,-1)])
    weights=np.c_[alts,1-alts.sum(axis=1)]
    gap=np.tile(np.r_[h.q['gap'][k-1,j],0.],(3,1))
    tar,f,_=az.restrictions(weights,gap,h.q['ud1'][k-1],h.q['uneg'][k-1],h.q['g'][k],cd,h.q['recovery'][k],np.zeros_like(weights,bool))
    reb=(np.max(abs(tar-np.r_[executed[j],executed[-2:].sum()]),axis=1)>1.e-12)|(abs(f-executed_f)>1.e-12)|bool(force or free>1.e-14)
    if np.any(np.abs(np.delete(executed[:-2],j))>1.e-12):reb[:]=True
    target=np.zeros((3,len(needed)));target[:,np.searchsorted(needed,j)]=tar[:,:2]*f[:,None]
    fees=np.zeros(3);orders=np.zeros(3)
    if reb.any():
        _,fees[reb],orders[reb]=az.budgets(np.full(reb.sum(),val),np.tile(oldv,(reb.sum(),1)),target[reb])
    return 'ok',val,{s:((fees[i]-fees[0])/val,fees[i],int(orders[i])) for i,s in enumerate((0,1,-1))}
class Observe:
    def __init__(self,h,meta,predict=None,rule='keep',sc='base',omit=()):
        self.h=h;self.meta=meta;self.decisions=[];self.predict=predict;self.rule=rule;self.lag=c.CASES[sc][1];self.omit=omit
        self.active=0;self.pair=None
    def step(self,k,*state):
        h=self.h;n=k+self.lag
        if n>=len(h.days):return
        if h.q['events'][k]:
            self.active=0
            if k in self.meta:
                t=self.meta[k];self.pair=t['j']
                reason,val,fees=quote(h,k,self.pair,*state) if t['ok'] else ('weights_or_history',np.nan,{})
                if reason=='ok':
                    cost={s:fees[s][0] for s in (1,-1)}
                    if self.predict is not None and t['date'] not in self.omit:
                        self.active=self.predict(t['date'],cost,val,self.rule)
                for side in (1,-1):
                    self.decisions.append(dict(market=h.m,date=t['date'],side=side,reason=reason,prevalue=val,
                        cost=fees.get(side,(np.nan,))[0],quoted_fee=fees.get(side,(0,np.nan))[1],
                        keep_fee=fees.get(0,(0,np.nan))[1],choice=self.active))
        if self.active:
            j=self.pair
            before=h.tape[k,j]
            self.tape[n,j]=tilt(before,self.active)
            assert abs(self.tape[n].sum()-1)<1.e-10 and (self.tape[n,-2:]==h.tape[k,-2:]).all()
def alternate(h,k,j,side,end):
    tape=h.tape.copy()
    for i in range(k,end):
        assert all(h.q[f'd{slot+1}'][0,i]==v for slot,v in enumerate(j))
        tape[i,j]=tilt(tape[i,j],side)
    return c.run_native(h.pk,tape,'base')
def pnl(obj,h,start,end):
    o=obj['fills']
    a=o[(o.date>=h.days[start])&(o.date<h.days[end])]
    z=h.names.get_indexer(a.ticker)
    assert (z>=0).all()
    gross=np.bincount(z,weights=a.notional.values*(h.q['O'][end,z]/a.price.values-1.),minlength=len(h.names))
    return gross,a.fee.sum(),len(a)
def measure(h,base,test,t,k,j,side,e,scope):
    buy,sell=j if side==1 else j[::-1]
    a,cost,n=pnl(test,h,k,e);b,keep,p=pnl(base,h,k,e)
    val=base['nav'].iat[k]
    gain=(a-b)/val
    fee=(cost-keep)/val
    real=(test['nav'].iat[e]-base['nav'].iat[e])/val
    err=abs(gain.sum()-fee-real);assert err<1e-10
    raw=h.raw;idx=pd.Index(raw['names']).get_indexer(t.selected)
    ids=pd.DatetimeIndex(raw['dates']).get_indexer(h.days[[k,e]])
    assert min(ids)>=0 and min(idx)>=0
    x=raw['open'][np.ix_(ids,idx)];v=raw['volume'][np.ix_(ids,idx)]
    valid=np.isfinite(x).all() and (x>0).all() and np.isfinite(v).all() and (v>0).all()
    ret=x[1]/x[0]-1 if valid else [np.nan,np.nan]
    bi=int(side<0);si=1-bi
    g=gain[buy];d=gain[sell]
    return dict(market=h.m,date=t.dt,side=side,scope=scope,end=h.days[e].strftime('%Y-%m-%d'),days=e-k,
               valid=valid,orders=n,keep_orders=p,fee=fee,paid=cost,kept=keep,net=real,add=max(0,g),loss=max(0,-g),
               avoid=max(0,d),give=max(0,-d),other=gain.sum()-g-d,error=err,ret_buy=ret[bi],ret_sell=ret[si],
               fixed=.1*h.tape[k,j].sum()*(ret[bi]-ret[si]))
def generate(m,db):
    with data(m) as h:
        f,meta=planrows(h,db)
        observer=Observe(h,meta)
        base=c.run_native(h.pk,h.tape,'base',observer)
        reference=old.unpack('nav_'+m)
        np.testing.assert_allclose(base['nav'],reference.UNICA_base,rtol=0,atol=1.e-7)
        g=f.merge(pd.DataFrame(observer.decisions).drop(columns='choice'),on=ID,validate='1:1')
        assert len(g)==164
        out=[]
        for i,(k,info) in enumerate(meta.items()):
            t=db[m,info['date'][:7]]
            if g.loc[g.date==t.dt,'reason'].iat[0]!='ok':continue
            next_events=np.flatnonzero(h.q['events'][k+1:])
            if not len(next_events):
                assert pd.isna(t.native);continue
            end=k+1+int(next_events[0]);assert h.days[end]==pd.Timestamp(t.native)
            j=info['j']
            for side in (1,-1):
                test=alternate(h,k,j,side,end)
                assert np.max(abs(test['nav'].values[:k+1]-base['nav'].values[:k+1]))<1e-7
                out.append(measure(h,base,test,t,k,j,side,end,'native'))
                if isinstance(t.end,str):out.append(measure(h,base,test,t,k,j,side,h.days.get_loc(t.end),'monthly'))
            if i%20==0:print(m,'clock',i,flush=True)
        return g,pd.DataFrame(out)
if __name__=='__main__':
    db=r.panel()
    outputs=[generate(m,db) for m in M]
    put(pd.concat([x[0] for x in outputs]),'inputs')
    put(pd.concat([x[1] for x in outputs]),'targets')
    print('ET96 complete',flush=True)
