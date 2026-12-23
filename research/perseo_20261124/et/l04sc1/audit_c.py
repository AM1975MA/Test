"""L04SC1c. Revisione TR da eseguire dalla directory madre con python sc/audit_c.py."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd
from scipy.special import expit
from scipy.optimize import minimize
import io,zipfile
from audit_sc import verify,load_and_check,measure,score
verify()
df,_,base=load_and_check()
ref=np.load('priv2/TR.npz')
data=np.load('privsc/TR.npz')
np.testing.assert_array_equal(data['keys'],base['keys'])
for model in ['S','R','O']:
    df[model+'score']=data['scores'][:,list(data['labels']).index(model)]
    df[model]=df[model+'score'].ge(0)
assert np.all(df.R==df['Rscore'].ge(0))
np.testing.assert_array_equal(base['score'][:,:2],df[['Sscore','Rscore']])
flags=ref['bits'] & (1<<list(ref['groups']).index('cat'))!=0
assert flags[-1].all()

def perimetro(mask):
    d=df[mask].copy()
    size=d.groupby('month').id.transform('size')
    order=d.Oscore.abs().groupby(d.month).rank(ascending=False,method='first')
    high=order<=np.ceil(size/2)
    d['OR']=d.O.where(high,d.R)
    d['OS']=d.O.where(high,d.S)
    count=d.groupby('month').O.transform('sum')
    d['quotaR']=d.groupby('month').Rscore.rank(ascending=False,method='first')<=count
    assert (d.groupby('month').quotaR.sum()==d.groupby('month').O.sum()).all()
    return d,high

def test():
    sets={'full':['R','O','S','OR','OS','quotaR'],'half':['R','O','S']}
    store={}
    rows=[]
    for bid,mask in zip([100*k+j for k in range(3) for j in range(71,101)]+[0],flags):
        d,high=perimetro(mask)
        for tag,labs in sets.items():
            keep=high if tag=='half' else pd.Series(True,index=d.index)
            c=measure(d,keep,labs)
            rates=score(c.sum(0))
            b=rates.mean(1)
            for j,label in enumerate(labs):
                rows.append([bid,tag,label,keep.sum(),(keep&d.y.abs().ge(.03)).sum(),*rates[j],b[j],b[j]-b[0],b[j]-b[1]])
            if not bid:store[tag]=c
    out=pd.DataFrame(rows,columns='basket scope model n extreme up down BA dR dO'.split())
    other=pd.concat([pd.read_csv(f) for f in ['sc/cover.csv','privsc/cover_baskets.csv']])
    other=other.query("m=='TR' and g=='cat' and scope in ['full','half']")
    keys=['basket','scope','model']
    cols=['n','extreme','up','down','BA','dR','dO']
    q=out.set_index(keys)[cols].sort_index()
    r=other.set_index(keys)[cols].sort_index()
    assert q.index.equals(r.index)
    np.testing.assert_allclose(q,r,atol=1.e-7,rtol=0)
    print("TR · 34 mesi e 90 panieri sovrapposti. La soglia è interna a ciascun piano e insieme di candidati. Selezione per |O| decrescente, arrotondamento per eccesso e parità in ordine originale, prima dei rendimenti futuri.")
    print("Catalogo, metà superiore e copertura piena. OR applica O sulla metà superiore e R sull'altra.")
    print(out[out.basket==0].round(5).to_string(index=False))
    print("Panieri. Differenze appaiate e conteggi a favore rispetto a R e O.")
    top=out[out.basket!=0].groupby(['scope','model']).agg(BA=('BA','median'),dR=('dR','median'),dO=('dO','median'),winsR=('dR',lambda z:(z>1e-10).sum()),winsO=('dO',lambda z:(z>1e-10).sum()),plus3R=('dR',lambda z:(z>=3).sum()))
    print(top.round(5).to_string())
    bands=pd.read_csv('sc/cover_bands.csv')
    rng=np.random.default_rng(230128)
    for L in (3,6):
        starts=rng.integers(34,size=(20000,int(np.ceil(34/L))))
        ix=np.column_stack([(starts[:,j]+i)%34 for j in range(starts.shape[1]) for i in range(L)])[:,:34]
        for tag,c in store.items():
            def dif(a):
                b=score(a).mean(-1)
                return b-b[...,[0]]
            omit=np.array([dif(c[np.arange(34)//12!=j].sum(0)) for j in range(3)])
            diff=dif(c[ix].sum(axis=1))
            lo,hi=np.quantile(diff,[.00625,.99375],axis=0)
            for j in ([1] if tag=='half' else [3,4,5]):
                model=sets[tag][j]
                line=bands[(bands.scope==tag)&(bands.block==L)&(bands.model==model)].iloc[0]
                np.testing.assert_allclose([lo[j],hi[j],*omit[:,j]],line[['lo','hi','omit24','omit25','omit26']].to_numpy(dtype=float),atol=1e-7,rtol=0)
    print("Confermate tutte le 819 righe considerate e le otto bande con esclusione annuale. La correzione per quattro contrasti non corregge la scelta esplorativa della regola.")
test()
def rebuild():
    import warnings
    with zipfile.ZipFile('data/ETF/Perseo_Q_Ricerca_20261213.zip') as archive:
        q=np.load(io.BytesIO(archive.read('inputs/Perseo_F29/frozen/corrette/TR.npz')))
        dates=pd.DatetimeIndex(q['dates'])
        names=pd.Index(q['names'])
        op,cl,vol=[q[k].astype(float) for k in ['open','close','volume']]
        for label in ['d_variazioni','d_ottobre_locale']:
            patch=pd.read_csv(archive.open('prova/data/'+label+'.csv'),float_precision='round_trip')
            for r in patch[patch.market=='TR'].itertuples():
                d=dates.get_loc(r.day);t=names.get_loc(r.ticker)
                cl[d,t]=r.close
                if r.uso=='scambi':
                    op[d,t]=r.open
                    vol[d,t]=r.volume
    cl[cl<=0]=np.nan
    op[op<=0]=np.nan
    frames=[]
    errors=[]
    with zipfile.ZipFile('data/ETF/Perseo_ET165.zip') as z:
        for j in range(3,58):
            a=np.load(io.BytesIO(z.read(f'et165/TR{j}.npz')))
            ids=a['tick'];cut=int(a['first'])
            # Feature estratte solo dalle 253 chiusure che precedono il piano.
            lp=np.log(cl[cut-253:cut,ids])
            r=lp[1:]-lp[:-1]
            def order(k):
                b=r[-k:]
                return np.nanmean((b-np.nanmean(b,axis=0))*np.linspace(-1.,1.,k)[:,None],axis=0)/np.maximum(np.nanstd(b,axis=0),1e-6)
            sd=np.maximum(np.nanstd(r[-60:],axis=0),1e-6)
            r5=lp[-1]-lp[-6];r20=lp[-1]-lp[-21]
            raw=pd.DataFrame(np.column_stack([order(20),order(252),-r5/sd,-r20/sd,(4*r5-r20)/sd]))
            xp=(raw.fillna(raw.median()).fillna(0.).rank()-.5)*2/len(ids)-1
            X=np.column_stack([np.ones(len(ids)),xp.to_numpy()])
            if j>=24:
                block=[]
                for prev,ix,x in frames:
                    if prev+19>=cut:continue
                    y=cl[prev+19,ix]/op[prev,ix]-1
                    keep=np.isfinite(y)&(np.abs(y)>=.03)&(vol[prev:prev+20,ix]>0).all(axis=0)
                    targets=y[keep]>0
                    if not targets.any() or targets.all():continue
                    weights=np.where(targets,.5/targets.sum(),.5/(~targets).sum())
                    block.append(np.column_stack([x[keep],targets,weights]))
                train=np.vstack(block)
                F=train[:,:6];Y=train[:,6];W=train[:,7]/len(block)
                def loss(b):
                    log=F@b
                    val=W@(np.logaddexp(log,0)-Y*log)+.025*(b[1:]@b[1:])
                    grad=(W*(expit(log)-Y))@F
                    grad[1:]+=.05*b[1:]
                    return val,grad
                fit=minimize(loss,np.zeros(6),jac=True,method='BFGS',options={'gtol':1.e-12})
                assert np.max(abs(fit.jac))<1e-8
                scoreO=expit(X@fit.x)-.5
                d=df[df.month==j-24]
                np.testing.assert_array_equal(d.id,ids)
                errors.extend(np.abs(scoreO-d.Oscore))
                assert ((scoreO>=0)==d.O).all()
                k=(len(ids)+1)//2
                assert set(np.argsort(-abs(scoreO),kind='stable')[:k])==set(np.argsort(-abs(d.Oscore.to_numpy()),kind='stable')[:k])
            frames.append((cut,ids,X))
    print(f"Riaddestramento indipendente O con BFGS su TR. {len(errors)} segni identici e medesima metà superiore del catalogo per 34 rinnovi. Massimo scarto assoluto di punteggio {max(errors):.3g}.")
with np.errstate(invalid='ignore',divide='ignore'):
    rebuild()
