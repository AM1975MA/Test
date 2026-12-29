"""Verifica autonoma F17. Uso con asserzioni attive: verifica.py sim3 sim8 sim13r sim17 DEST"""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
from contextlib import ExitStack
from pathlib import Path
import numpy as np
import csv,sys
assert __debug__
AREE=('TR','USA','EU')
GRUPPI=['FULL']+['%02d%s'%(i,b) for i in range(1,16) for b in 'AB']
ROSA='ZRabijgu'

def pari(x,z):
    x,z=map(np.asarray,(x,z))
    assert x.shape==z.shape and np.array_equal(x,z,equal_nan=True)
def errore(x,z):
    x,z=map(np.asarray,(x,z))
    assert x.shape==z.shape and not np.isinf(x).any() and not np.isinf(z).any()
    pari(np.isnan(x),np.isnan(z))
    e=np.max(abs(x[np.isfinite(x)]-z[np.isfinite(z)]),initial=0.)
    assert e<=2.e-11,e
    return e

def calendario(days):
    m=days.astype('datetime64[M]')
    b=np.where(np.r_[True,m[1:]!=m[:-1]])[0]
    pari(m[b],np.arange('2020-01','2026-12',dtype='datetime64[M]'))
    assert b[-1]==len(m)-1 and str(days[-1].astype('datetime64[D]'))=='2026-11-02'
    return b

def dati(a,e,H,Z,ordZ):
    h=a['h'];k=a['k'];pari(k,h+1)
    t=a['legs'];j=t[:,2].astype(int);price=e['pc'][k,j];size=price*t[:,4]
    pari(h,t[:,0]);pari(k,t[:,1])
    raw=[np.ones(len(t)),np.zeros(len(t)),np.minimum(3,100/size),t[:,5]==0,j==int(e['bm'])]
    # Il capitale precedente si ricava dagli eseguiti di Z, prima delle operazioni del giorno.
    cash=10000.;pos={};i=0;cap=[]
    for b in k:
        while i<len(ordZ) and ordZ[i]['day']<b:
            line=ordZ[i];i+=1
            id=int(line['id']);q=line['qty'];cash-=q*line['price']+line['fee']
            pos[id]=pos.get(id,0.)+q
            if pos[id]==0:del pos[id]
        cap.append(cash+sum(q*e['pc'][b,p] for p,q in pos.items()))
    raw[1]=20*size/np.array(cap)
    assert (raw[1]<=1+1e-10).all()
    for b in [None,H,Z]:
        for r,scale in ([(1,.02),(5,.04),(21,.08),(63,.15)] if b is None else [(5,.04),(21,.08)]):
            old=np.maximum(0,h-1-r);now=np.maximum(h-1,0)
            den=e['op'][old,j] if b is None else b[old];num=e['op'][now,j] if b is None else b[now]
            use=(den>0)&(num>0)&(h>r)
            raw.append(np.clip((np.divide(num,den,out=np.ones(len(k)),where=use)-1)/scale,-3,3))
    X=np.column_stack(raw);Y=np.full((len(k),2),np.nan);f=e['op'][k,j];l=e['op'][k+1,j]
    ok=e['ok'][k,j]&e['ok'][k+1,j]&(f>0)&(l>0)
    Y[ok,0]=(l[ok]+e['div'][k+1,j][ok]-f[ok])/price[ok]
    Y[ok,1]=(Y[ok,0]*size[ok]>1)
    return X,Y,max(errore(a['turn'],size),errore(a['y'],Y),errore(a['x'],X),errore(a['c'],1./size))

def ridge(X,Y,w,lam):
    # Centrare le colonne e ripristinare l'intercetta senza penalizzarla.
    ym=np.average(Y,axis=0,weights=w)
    if lam==0:return np.vstack((ym,np.zeros((X.shape[1]-1,2))))
    xm=np.average(X[:,1:],axis=0,weights=w)
    U=X[:,1:]-xm;v=Y-ym
    a=U.T*w
    bet=np.linalg.solve(a@U+lam*np.eye(U.shape[1]),a@v)
    return np.vstack((ym-xm@bet,bet))

def stime(a,e,H,Z,ordZ,mo):
    X,Y,ed=dati(a,e,H,Z,ordZ)
    h=a['h'];k=a['k']
    cursor=0;learn=[];validita=[];conta=[];scelte=[]
    tutti=np.full((len(k),4,2),np.nan);scelto=np.full_like(Y,np.nan)
    beta=np.full((len(mo)-1,X.shape[1],2),np.nan);sig=np.full(len(mo)-1,np.nan)
    for t,(b,fin) in enumerate(zip(mo,mo[1:])):
        while cursor<len(k) and k[cursor]+6<=b:
            if np.isfinite(Y[cursor]).all():
                learn.append(cursor)
                if np.isfinite(tutti[cursor]).all():validita.append(cursor)
            cursor+=1
        check=validita[-60:]
        conta.append([len(learn),len(check),k[learn[-1]]+1 if learn else -1])
        ix=[-1,-1];scelte.append(ix)
        if len(learn)<24:continue
        assert k[learn[-1]]+1<=b-5
        mod=[]
        for lam in (0,100,10,30):
            w=np.exp2((k[learn]-b)/126.) if lam==30 else np.ones(len(learn))
            mod.append(ridge(X[learn],Y[learn],w,lam))
        if len(check)>=12:
            loss=np.square(tutti[check]-Y[check,None,:]).mean(axis=0)
            for u in range(2):
                ix[u]=next(i for i,v in enumerate(loss[:,u]) if v-loss[:,u].min()<=1.e-12)
                beta[t,:,u]=mod[ix[u]][:,u]
            sigma=np.sqrt(loss[ix[0],0])
        else:
            beta[t]=np.mean(mod,axis=0)
            sigma=np.std(Y[learn,0])
        sig[t]=max(.001,sigma)
        b0,b1=np.searchsorted(h,[b,fin]);sl=slice(b0,b1)
        for i,v in enumerate(mod):tutti[sl,i]=X[sl]@v
        tutti[sl,:,1]=np.clip(tutti[sl,:,1],0,1)
        scelto[sl]=X[sl]@beta[t]
        scelto[sl,1]=np.clip(scelto[sl,1],0,1)
    pari(conta,a['count']);pari(scelte,a['sel'])
    es=max(errore(beta,a['coeff']),errore(scelto,a['pred']),errore(sig,a['sig']),errore(tutti,a['cand']))
    return dict(obiettivi=len(h),etichette=int(np.isfinite(Y[:,0]).sum()),previsioni=int(np.isfinite(scelto[:,0]).sum()),
                mesi_stima=int(np.isfinite(sig).sum()),errore_dati=ed,errore_stime=es)

def mesi(gruppo,mo,nav,H,fees,archivio):
    n=len(mo)-1;nc=len(ROSA)
    def ref(x):return archivio[gruppo+'_'+x]
    utile=[];forti=[];prof=[];costi=[];chiusi=0
    diario=[];wlog=[];sel=[]
    for t,oggi in enumerate(mo[:-1]):
        while chiusi<n and mo[chiusi+1]+5<=oggi:
            b,e=mo[chiusi:chiusi+2];u=nav[:,:,e]/nav[:,:,b]
            r=np.log(u)
            hh=H[e]/H[b]
            forte=hh>=1.10
            if forte:
                util=-2*np.maximum(0,np.log(max(hh,u[0,0]))-r[0])
            else:
                z=nav[0,:,:e+1]
                vecchio=(z[:,-63:].max(axis=1)<z.max(axis=1)) if e>=63 else np.zeros(nc,bool)
                util=np.where(r[0]>=0,r[0],1.5*r[0])-.01*vecchio
            utile.append(util);forti.append(forte)
            prof.append(u/u[:,:1])
            costi.append(fees[chiusi])
            chiusi+=1
        w=np.zeros(n);nw=sum(forti)
        score=np.zeros(nc);risp=np.zeros(nc)
        if chiusi:
            rec=np.exp2(np.arange(chiusi)/12.)
            w[:chiusi]=.5*(1./chiusi+rec/rec.sum())
            score=np.average(utile,weights=w[:chiusi],axis=0)
            fee=np.average(costi,weights=w[:chiusi],axis=0)
            risp=fee[0]-fee
        ok=np.ones(nc,bool)
        if nw:
            fattori=np.prod(np.asarray(prof)[forti],axis=0)
            ok=np.all(fattori>=.99*np.exp(-1.e-12),axis=0)
        low=risp>1e-12;low[0]=True
        indices=[]
        for amm,vals in [(np.ones(nc,bool),score),(low,score+risp/4),(ok&low,score+risp/4)]:
            j=0
            if nw>=2 and chiusi>=12:
                top=max(vals[amm])
                j=next(a for a in range(nc) if amm[a] and vals[a]>=top-1.e-12)
            indices.append(j)
        sel.append(indices);wlog.append(w)
        diario.append(np.r_[chiusi,mo[chiusi] if chiusi else -1,nw,score,risp,low,ok,low&ok])
    pari(sel,ref('scelte'))
    em=max(errore(fees,ref('costi')),errore(wlog,ref('pesi')),errore(diario,ref('voti')))
    return dict(mesi=n,scelte=n*3,errore_mesi=em)

def run(L,F,B,U,D):
    D.mkdir(parents=True,exist_ok=True)
    rows=[]
    for m in AREE:
        with ExitStack() as st:
            def get(path,k):return st.enter_context(np.load(path/f'{m}_{k}.npz'))
            src=get(F,'mercato')
            e={k:src[k] for k in ('days','bm','op','pc','ok','div','med')}
            mo=calendario(e['days']);pari(mo,src['mo'])
            l=get(L,'nav');z=get(B,'nav');o=get(B,'ordini')
            u=get(U,'nav');a=get(U,'ordini');p=get(U,'pesi')
            for n in (l,z,u):pari(e['days'],n['days'])
            for g in GRUPPI:
                def key(i,c=1):return f'lungo_{g}_c{c}_{i}'
                H=l[key('H')]
                v=np.array([[(z if j=='Z' else u)[key(j,c)] for j in ROSA] for c in (1,2)])
                oz=o[key('Z')]
                with np.load(U/f'{m}_{g}_fit.npz') as s:r=stime(dict(s),e,H,v[0,0],oz,mo)
                fees=[]
                for idx,j in enumerate(ROSA):
                    events=oz if j=='Z' else a[key(j)]
                    mesi_esec=np.searchsorted(mo,events['day'],side='right')-1
                    spesa=np.bincount(mesi_esec,weights=events['fee'],minlength=len(mo)-1)
                    fees.append(spesa/v[0,idx,mo[:-1]])
                result=mesi(g,mo,v,H,np.array(fees).T,p)
                rows.append(dict(area=m,gruppo=g,**r,**result,discrepanze=0))
        print(m,'OK',flush=True)
    assert len(rows)==93
    with open(D/'verifica.csv','w',encoding='utf-8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        out.writeheader();out.writerows(rows)
    print('Totali',{k:sum(r[k] for r in rows) for k in ('obiettivi','etichette','previsioni','mesi_stima','mesi','scelte','discrepanze')})
    print('Scarti massimi',{k:max(r[k] for r in rows) for k in ('errore_dati','errore_stime','errore_mesi')})

if __name__=='__main__':run(*map(Path,sys.argv[1:]))
