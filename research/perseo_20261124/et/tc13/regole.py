"""TC13. Segnali alla chiusura e conto TC09 con un solo insieme di ordini."""
import sys
sys.path.insert(0,'../t11')
from motivo import *
from collections import defaultdict
import functools
OUT=Path('../t13/out'); PRIV=Path('../t13/priv')
for path in [OUT,PRIV]:path.mkdir(parents=True,exist_ok=True)
entries=['F_PC','SoloP_A','T_A','F_A']
refs=['F7M','F8M','F9M']
a_set=['Conferma','Voti','Persistenza','Unanime','Rapido']
b_set=['Scala7','Scala8','Scala9','Progressivo','Primo']
c_set=[x+'_'+s for x in ('Conferma','Voti','Progressivo','F8M') for s in ('debole','continua','doppio')]
lab=refs+a_set+b_set+c_set
primary=['F8M','Conferma','Voti','Scala8','Progressivo']
def save(rows,k):
    pd.DataFrame(rows).to_csv(OUT/(k+'.csv'),index=False,float_format='%.13g')
def engine(m,rounding='base',execplan=None):
    # Allargo solo le colonne della selezione, prima dei limiti e dei controlli di rischio.
    src=inspect.getsource(tc.markets)
    old=Path('x3/motore.py').read_text()
    assert old.count('for i in (0,1):')==1 and old.count('ids.shape==w.shape==(n,2)')==1
    adapted=old.replace('ids.shape==w.shape==(n,2)','ids.shape==w.shape and ids.shape[0]==n and ids.shape[1] in (2,4)').replace('for i in (0,1):','for i in range(ids.shape[1]):')
    if rounding!='base':
        mode={'vicino':'lambda x: int(np.floor(x+0.5))','alto':'lambda x: int(np.ceil(x))'}[rounding]
        assert adapted.count('floor(.95*prev')==2
        adapted=adapted.replace('floor(.95*prev','('+mode+')(.95*prev')
    if execplan is not None:
        assert rounding=='base'
        for part in ('tar.get(j,0.)','tar[j]'):
            before=f'floor(.95*prev*({part}*f)/pc[k,j])'
            assert adapted.count(before)==1
            adjusted=f'EXEC13(h,prev*({part}*f)/pc[k,j])'
            adapted=adapted.replace(before,f'({adjusted} if ACTIVE13[h] else {before})')
        src=src.replace("env={'capital':10000.}","env={'capital':10000.,'ACTIVE13':execplan.on,'EXEC13':execplan.size}")
    src=src.replace("Path('x3/motore.py').read_text()","adapted").replace("start,cap):","start,cap,W=None):").replace("sim(m,ids,w,mode","sim(m,ids,w if W is None else W,mode")
    env=dict(vars(tc),adapted=adapted,execplan=execplan);exec(src,env)
    return env['markets'](m)[-1]
def policy(g,i,F,z,r,fast,relative,prev):
    # i giorni alternativi già disposti. Le sequenze hanno esattamente i+1 elementi.
    if not i:return np.ones(2)
    assert len(F)==i+1
    pos=F>0
    votes=pos.astype(int)+(z>0)+(r>1e-12)
    hit=pos[-1]
    if g in refs:return float(i<int(g[1]) or not hit)*prev
    if g.startswith('Scala'):
        n=int(g[-1]);return np.minimum(prev,sum(i<t or not hit for t in (n-2,n,n+2))/3)
    conf=pos[max(1,i-2):].sum()>=2
    vote=votes[-1]>=2
    if g=='Progressivo':
        # Frazioni irreversibili. Numero di conferme nelle ultime cinque, fino a tre.
        return np.minimum(prev,1-min(3,(votes[max(1,i-4):]>=2).sum())/3)
    if g=='Primo':
        if conf:return np.zeros(2)
        return np.minimum(prev,[float(not vote),1.])
    checks={'Conferma':conf,'Voti':vote,'Persistenza':i>=2 and vote and votes[-2]>=2,
      'Unanime':votes[-1]==3,'Rapido':conf or (fast[-1]>0 and relative[-1]>1.e-12)}
    return prev*float(not checks[g])
def mix(g,F,z,r,fast,relative,n,shift=0):
    # shift=-1 anticipo solo diagnostico, non selezionabile. Per sfasamento +1 si ritarda la quota intera.
    result=np.zeros((n,2));prev=np.ones(2)
    for i in range(n-2):
        prev=policy(g,i,F[:i+1],z[:i+1],r[:i+1],fast[:i+1],relative[:i+1],prev)
        result[i]=prev
        if prev.max()==0:break
    if shift:
        result[1:-2]=result[np.clip(np.arange(1,n-2)-shift,0,n-1)]
    assert np.all(np.diff(result,axis=0)<=0)
    return result
class Market:
    def __init__(self,m):
        self.m=m
        e,d,ix,j,w,q,fx,cap,mo,months,base,sim,plan=pack(m)
        self.e=e;self.d=d;self.ix=ix;self.w=w;self.j=j;self.q=q;self.fx=fx;self.cap=cap;self.mm=mo[9:];self.mt=self.mm-ix;self.names=months[9:];self.plan=plan
        assert len(self.names)==22 and self.mt[-1]==len(fx)-1
        self.go=engine(m)
        self.sim=sim
        self.raw=np.load(f'p11/{m}_conti.npz')
        self.past=pd.read_parquet('p11/previsioni.parquet',columns=['area','azione','eta','mese','stima','vetoP','F']).query("area==@m and eta==0 and azione=='A'").sort_values('mese')
        assert np.array_equal(self.past.stima,d[self.mm[:-1]-1])
        self.alarm=self.past.vetoP.to_numpy()
        with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as raw:
            t=pd.DatetimeIndex(raw['dates']).get_indexer(d);assert t.min()>=0 and np.all(np.diff(t)==1)
            c=raw['close'][t]
        x=np.clip(np.where((c[1:]>0)&(c[:-1]>0),(c[1:]+e['div'][1:])/c[:-1]-1,np.nan),-.4,.4)
        frame=pd.DataFrame(np.vstack([x[0]*np.nan,x]))
        pad=lambda v: np.pad(np.nan_to_num(v.to_numpy()),((0,0),(0,2)))
        self.r={i:pad(np.expm1(np.log1p(frame).rolling(i,min_periods=max(3,int(.8*i))).sum())) for i in (3,5)}
        self.r[21]=pad(np.sign(frame).rolling(21,min_periods=16).mean())
        a=pd.read_parquet('p10/caratteristiche.parquet',columns=['area','data','rialzi','etf5']).query('area==@m')
        assert np.array_equal(a.data,d)
        self.f=a.rialzi.to_numpy();self.z5=a.etf5.to_numpy()
        for v,y in [(21,self.f),(5,self.z5)]:np.testing.assert_allclose((self.r[v][np.arange(len(d))[:,None],j]*w).sum(1)[self.mm[0]-1:],y[self.mm[0]-1:],atol=1.e-10)
        np.testing.assert_array_equal(self.f[self.mm[:-1]-1],self.past.F.to_numpy())
        self.z={s:self.raw[s+'_Z'] for s in S};self.ib={s:self.raw[s+'_I150'] for s in S}
        self.rz={s:self.ret(v) for s,v in self.z.items()}
        self.strong=self.rz['c1']>=np.log(1.1);self.union=np.logical_or.reduce([r>=np.log(1.1) for r in self.rz.values()])
        self.si={};self.count=0
        self.previous=pd.read_csv('../t12/out/vicini.csv').query("area==@m")
        for sc in S:
            for a in ('Z','I150'):
                v,o=self.sim(j,sc,a)
                np.testing.assert_array_equal(v/fx,self.raw[sc+'_'+a])
                np.testing.assert_array_equal(o,self.raw[sc+'_'+a+'_ordini'])
    def ret(self,v):return np.diff(np.log(v[self.mt]))
    @functools.lru_cache(None)
    def signal(self,k,age,u):
        h,b=self.mm[u]-1,self.mm[u+1];sl=slice(h,b-1)
        if k.startswith('F_') and self.f[h]>0 or k=='SoloP_A' and self.alarm[u]:return
        a=self.plan(h,b,age,k.split('_')[-1])
        if a is None:return
        z=self.j[sl];wt=self.w[sl];t=np.arange(h,b-1)[:,None]
        def val(v,p):return (self.r[v][t,p]*wt).sum(1)
        z3=val(3,z);F=self.f[sl];z5=self.z5[sl];dF=val(21,a)[0]-F[0]
        return h,a,F,z5,z5-val(5,a),z3,z3-val(3,a),dF
    def decisions(self,k,g,age=0,shift=0):
        name,_,guard=g.partition('_')
        dec={}
        for u in range(len(self.names)):
            t=self.signal(k,age,u)
            if t is None:continue
            h,a,F,z5,r,z3,r3,dF=t
            if (guard in ('debole','doppio') and z5[0]>0) or (guard in ('continua','doppio') and dF<=1e-12):continue
            b=mix(name,F,z5,r,z3,r3,len(a),shift)
            length=np.count_nonzero(b.max(1)>0)
            dec[u]=(h,a[:length],b[:length])
        return dec
    def compose(self,dec):
        # Due colonne di Z e due della scelta alternativa. Il motore somma gli ETF ripetuti.
        ids=np.column_stack([self.j,self.j]);W=np.column_stack([self.w,0*self.w])
        for h,a,b in dec.values():
            sl=slice(h,h+len(a));ids[sl,2:]=a
            W[sl,:2]=self.w[sl]*(1-b);W[sl,2:]=self.w[sl]*b
        np.testing.assert_allclose(W.sum(1),self.w.sum(1),atol=1.e-14)
        return ids,W
    def run(self,dec,sc,rule='Z',full=False):
        ids,W=self.compose(dec)
        mask=W>0
        key=(sc,rule,hashlib.sha256(ids[mask].tobytes()+W.tobytes()).digest())
        if key not in self.si or full:
            y,o,*_=self.go(ids,sc,rule,self.ix,self.cap,W);v=y/self.fx
            self.count+=1
            if rule=='Z':np.testing.assert_array_equal(v[:self.mt[0]+1],self.z[sc][:self.mt[0]+1])
            if full:
                err,mincash,book=tc.audit(self.e,o,self.ix,y,sc,self.cap)
                if key in self.si:np.testing.assert_array_equal(self.si[key],v)
                self.si[key]=v
                return v,o,book,err,mincash,ids,W
            self.si[key]=v
        return self.si[key]
def cp(x):return np.expm1(x.sum())*100 if len(x) else np.nan
def stats(t,v,sc,f8):
    z=t.z[sc];r=t.ret(v);a=t.rz[sc];dl=r-a
    top=np.argsort(t.rz['c1'])[-3:]
    res=dict(saldo=v[-1],vsZ=v[-1]-z[-1],vsI=v[-1]-t.ib[sc][-1],dd=100*(v/np.maximum.accumulate(v)-1).min(),stallo=eta(v).max(),tre=cp(r[top])-cp(a[top]))
    for prefix,m in [('',t.strong),('proprio_',a>=np.log(1.1)),('unione_',t.union),('cinque_',t.rz['c1']>=np.log(1.05))]:
        y=dl[m];ordinary=dl[~m];o=cp(r[~m]);ok=v[-1]>z[-1]+1e-7 and ordinary.sum()>1.e-10;f=ordinary.sum()>=(t.ret(f8)[~m]-a[~m]).sum()-1.e-10
        allok=len(y)>0 and y.min()>=-1.e-10 and y.sum()>=-1.e-10
        data=dict(n=int(m.sum()),ordinari=o,dOrd=o-cp(a[~m]),vsF8ord=o-cp(t.ret(f8)[~m]),ord_sotto=(ordinary< -1.e-10).sum(),
          picchi=cp(r[m]),dPicchi=cp(r[m])-cp(a[m]),sotto=(y< -1.e-10).sum() if len(y) else np.nan,
          minimo=100*(np.exp(r[m])-np.exp(a[m])).min() if len(y) else np.nan,
          saldo_ord=int(ok),ord_F8=int(f),aggregato=int(ok and y.sum()>=-1.e-10) if len(y) else np.nan,
          ogni=int(allok) if len(y) else np.nan,pieno=int(ok and allok) if len(y) else np.nan,rigoroso=int(ok and f and allok) if len(y) else np.nan)
        res.update({prefix+k:v for k,v in data.items()})
    return res
