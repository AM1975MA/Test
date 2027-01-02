"""PR2 - motore G3, controlli storici, attribuzione per mese."""
import sys,os
from pathlib import Path
assert __debug__
sys.path.insert(0,'g3')
sys.path.insert(0,'f23/audit')
sys.path.insert(0,'pr2')
import verifica
assert Path(verifica.__file__).resolve()==Path('pr2/verifica.py').resolve()
from rapido import area,compiled,load,S,key,file,ctx,verify,G,verifica,getclosurevars,np,pd
S.update(v1=(1,.01,15,10),v2=(2,.01,15,10))
SC=['c1','c2','v1','v2','s1','s2']
AREAS=['TR','USA','EU']
OUT=Path('pr2/out')
PR=Path('private')
A=['Z','I150','G6B']
C=['R','L','P21']
months=pd.period_range('2020-01',periods=82,freq='M').astype(str).to_numpy()
strong=pd.read_csv(PR/'f13/rientri/mesi_forti.csv').query("area=='TR' and regola=='H'")
M13=np.isin(months,strong.mese)
M22=(months>='2022-01')&(months<='2023-11')&(months!='2022-07')
M47=~(M13|M22)
assert [m.sum() for m in [M13,M22,M47]]==[13,22,47]
ref=pd.read_csv('pr2/pr1.csv')
def save(rows,name,priv=False):
    pd.DataFrame(rows).to_csv((PR if priv else OUT)/(name+'.csv'),index=False,float_format='%.12g')
def sim(e,g):
    fast,check,ids,w,q,*_=compiled(e,g)
    inp=getclosurevars(fast).nonlocals['inp']
    b=getclosurevars(check).nonlocals
    def run(sc,z,i=ids,x=w,audit=False,python=False):
        inp[13]=np.ascontiguousarray(i,'i')
        inp[14]=np.ascontiguousarray(x,float)
        y,o,c=fast(sc,np.ascontiguousarray(z,float))
        if audit:
            v=verifica.conto(e,sc,0,i,x,z,b['br'],b['cp'],b['dist'],y,o)
            assert v['errore_max']<1e-6
        if python:
            lag,f,bp,slip=S[sc]
            yy,oo,*_=e['sim'](e['m'],i,x,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(y)-1,
                lag=lag,volume=f,bp=bp,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=z,bm=int(e['bm']))
            verify(y,o,yy,oo)
        return y,o
    return run,ids,w,q
def plans(z):
    s=z.sum(1)
    b=z[:,1]
    assert set(b)<={0.,.25,.5,.75}
    ib=np.minimum(1.5*b,s)
    bb=np.where(b==.25,0,ib)
    return dict(Z=z,I150=np.c_[s-ib,ib],G6B=np.c_[s-bb,bb])
def calendar(ids,w,q):
    pair=np.sort(np.where(w>0,ids,-1),axis=1)
    swap=np.r_[False,np.any(pair[1:]!=pair[:-1],axis=1)]
    move=np.r_[False,np.diff(q[:,1])!=0]
    t=np.arange(len(q))
    age=t-np.maximum.accumulate(np.where(swap|move,t,0))
    return np.flatnonzero(age%5==0),swap,move
def perf(x):return np.expm1(x.sum())*100
def monthly(y,mo):return np.diff(np.log(y[mo]))
def risk(y,mo):
    dd=y/np.maximum.accumulate(y)-1
    t=np.arange(len(y));age=t-np.maximum.accumulate(np.where(dd>=0,t,0))
    r=np.diff(y)/y[:-1]
    return dict(saldo=y[-1],calo=dd.min()*100,vol=r.std(ddof=1)*np.sqrt(252)*100,
        sharpe=r.mean()/r.std(ddof=1)*np.sqrt(252),sotto_max=age.max(),
        stallo=(age[mo[24]+1:mo[60]+1]>=63).sum())
def summary(e,sc,g,k,y,o,baseline):
    mo=e['mo']
    z=monthly(baseline,mo);x=monthly(y,mo);diff=x-z
    def delta(m):return perf(x[m])-perf(z[m])
    i=np.where(M47)[0];keep=i[np.argsort(diff[i])[:-3]]
    j=np.where(M13)[0];p=j[np.argmin(diff[j])]
    rec=dict(area=e['m'],gruppo=g,sc=sc,mod=k,**risk(y,mo),
        r47=perf(x[M47]),r13=perf(x[M13]),r22=perf(x[M22]),d47=delta(M47),d13=delta(M13),d22=delta(M22),
        d47_senza3=delta(keep),d47_fino23=delta(M47&(months<'2024-01')),d47_dal24=delta(M47&(months>='2024-01')),
        n47_piu=(diff[M47]>1e-10).sum(),n47_meno=(diff[M47]<-1e-10).sum(),
        peggior13=months[p],min13_pp=100*np.min(np.exp(x[j])-np.exp(z[j])),
        persi13=(diff[M13]<-1e-10).sum(),calo13_fattore=100*np.expm1(diff[M13].sum()),
        ordini=len(o),spese=o['fee'].sum(),rotazione=np.sum(np.abs(o['qty']*o['price'])/y[o['day']]),
        delta_saldo_pct=100*(y[-1]/baseline[-1]-1))
    rec['congiunto']=int(rec['d47']>1e-8 and rec['d13']>=-1e-8)
    rec['strettamente']=int(rec['congiunto'] and not rec['persi13'])
    if k in A and g=='FULL':
        row=ref[(ref.area==e['m'])&(ref.sc==sc)&(ref['mod']==k)].iloc[0]
        np.testing.assert_allclose([row.saldo,row.calo,row.forti,row.ord22,row.restanti47],
            [y[-1],rec['calo'],rec['r13'],rec['r22'],rec['r47']],atol=.0001,rtol=0)
    return rec
def ledger(e,ids,w,q,sc,y,o):
    n=len(y);lag=int(sc[1]);bm=int(e['bm'])
    ix,j=np.unique(o['id'],return_inverse=True)
    purch=np.zeros((n,len(ix)))
    np.add.at(purch,(o['day'],j),o['qty'])
    qty=np.cumsum(purch,axis=0)
    assert qty.min()>=0 and np.all(qty==np.floor(qty))
    pos=qty*e['op'][:,ix]
    fees=np.bincount(o['day'],weights=o['fee'],minlength=n)
    cash=10000-np.cumsum(np.bincount(o['day'],weights=o['qty']*o['price']+o['fee'],minlength=n))
    pre=np.vstack([np.zeros((1,len(ix))),qty[:-1]])
    rights=np.cumsum((pre*e['div'][:,ix]).sum(1))
    np.testing.assert_allclose(y,np.r_[10000,cash[:-1]]+rights+(pre*e['op'][:,ix]).sum(1),rtol=0,atol=1.e-6)
    assert cash.min()>-1.e-6
    a=np.arange(n-lag-1);t=a+lag
    return dict(giorno=e['days'][t],piano=e['days'][a],nav=y[t],indice_q=q[a,1],attiva_q=q[a,0],
       peso_indice=pos[t][:,ix==bm].sum(1)/y[t],peso_attivo=pos[t][:,ix!=bm].sum(1)/y[t],liquido=cash[t],oneri=fees[t],diritti=rights[t],
       acquisti=np.bincount(o['day'],weights=np.maximum(0,o['qty']*o['price']),minlength=n)[t],
       vendite=np.bincount(o['day'],weights=np.maximum(0,-o['qty']*o['price']),minlength=n)[t])
def full(m,e,qs,ids,w,run,items):
    mat={};rows=[];ms=[]
    mo=e['mo']
    assert np.array_equal(e['days'][mo[:-1]].astype('datetime64[M]').astype(str),months)
    for sc in SC:
        if 'Z' not in items:mat[sc+'Z']=np.load(PR/(m+'_base.npz'))[sc+'Z']
        for k in items:
            q=qs[k]
            y,o=run(sc,q,audit=True,python=True)
            if k=='Z' and sc[0]!='v':
                tok=key('FULL',sc,'Z')
                verify(y,o,e['ref'][tok],e['orders'][tok])
            mat[sc+k]=y;mat[sc+k+'o']=o
            z=mat[sc+'Z']
            a=summary(e,sc,'FULL',k,y,o,z)
            r=monthly(y,mo);b=monthly(z,mo)
            for i,(u,v) in enumerate(zip(r,b)):
                ms.append(dict(area=m,sc=sc,mod=k,mese=months[i],blocco=13 if M13[i] else 22 if M22[i] else 47,
                     rendimento=100*np.expm1(u),Z=100*np.expm1(v),delta_pp=100*(np.exp(u)-np.exp(v)),delta_log_pb=1e4*(u-v)))
            l=ledger(e,ids,w,q,sc,y,o)
            pd.DataFrame(l).to_csv(PR/f'{m}_{sc}_{k}.csv',index=False,float_format='%.12g')
            for j in ('peso_indice','peso_attivo'):a[j]=l[j].mean()*100
            rows.append(a)
    for k in items:mat[k+'_q']=qs[k]
    mat.update(mo=mo,days=e['days'],ids=ids,w=w)
    np.savez_compressed(PR/(m+('_base' if 'Z' in items else '_test')+'.npz'),**mat)
    return rows,ms
if __name__=='__main__':
    rows=[];ms=[]
    for m in AREAS:
        e=area(m)
        run,ids,w,q=sim(e,'FULL')
        r,s=full(m,e,plans(q),ids,w,run,A)
        rows+=r;ms+=s
        print(m,len(r),'ok',flush=True)
    save(rows,'riferimenti')
    save(ms,'mesi_base')
