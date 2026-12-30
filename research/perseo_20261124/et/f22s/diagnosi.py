"""F22S. Verifica predittiva su eventi storici comuni di F22. Eseguire dalla radice della replica."""
from pathlib import Path
import numpy as np,pandas as pd,sys
sys.path.insert(0,str(Path('f22').resolve()))
from modelli import stima,NUOVE,scegli
from criteri import G
assert __debug__
out=Path('f22s')
names=['Scala','Residuo','Continuita','Rischio','Insieme']
def signal(d):
    norm=np.linalg.norm(d)
    return d.sum()/norm if norm>1e-12 else 0.
def info(z,op,ok,bm):
    h,_,a,b=map(int,z[:4])
    v=np.zeros(8)
    def valid(n,ix):
        if h<n+1:return False
        mat=op[h-n-1:h,ix]
        return ok[h-n-1:h,ix].all() and (mat>0).all() and np.isfinite(mat).all()
    def dif(n,ix):
        return np.diff(np.log(op[h-n-1:h,ix]),axis=0)
    if not valid(21,[a,b]):
        if valid(5,[a,b]):
            x=dif(5,[a,b]);v[0]=signal(x[:,1]-x[:,0])
        return v,0,0
    x=dif(21,[a,b]);d=x[:,1]-x[:,0]
    v[:2]=[signal(d[-5:]),signal(d)]
    width=abs(d).sum()
    if width>1e-12:v[4:6]=[d.sum()/width,abs(d).max()/width]
    s=d.std(ddof=1);v[6]=100*s
    if s>1e-12:v[7]=np.log(max(d[-5:].std(ddof=1)/s,1e-8))
    ready=0
    if valid(84,[a,b,bm]):
        x=dif(84,[a,b,bm])
        m=x[:-21,2];m=m-m.mean()
        if m@m>1e-14:
            beta=m@(x[:-21,1]-x[:-21,0])/(m@m)
            resid=d-beta*x[-21:,2]
            v[2:4]=[signal(resid[-5:]),signal(resid)]
            ready=1
    return np.clip(v,-3.,3.),1,ready
def independent(k,mask):
    use=np.zeros(len(k),bool);start=0
    for j in np.flatnonzero(mask):
        if k[j]>=start:use[j]=True;start=k[j]+10
    return use
def bands(t,loss):
    # Riduzione MSE rispetto a F22. Il ricampionamento mantiene interi i mesi anche vuoti.
    mat=np.zeros((82,6));np.add.at(mat,t,loss)
    def score(mm):
        return 100*(1-mm[...,1:]/mm[...,:1])
    s=score(mat.sum(axis=0)); rows=[]
    for b in [3,6,12]:
        rng=np.random.default_rng(20261212)
        i=rng.integers(82,size=(12000,(82+b-1)//b))
        j=((i[:,:,None]+np.arange(b))%82).reshape(12000,-1)[:,:82]
        rep=score(mat[j].sum(1)); assert np.isfinite(rep).all()
        sd=rep.std(0,ddof=1);assert np.all(sd>1e-10)
        m=np.max(abs(rep-s)/sd,axis=1);z=np.quantile(m,.95,method='higher')
        for q,n in enumerate(names):
            rows.append(dict(gruppo=n,blocco=b,riduzione=s[q],min95=s[q]-z*sd[q],max95=s[q]+z*sd[q],p_adj=(1+(m>=abs(s[q]/sd[q])).sum())/12001))
    pd.DataFrame(rows).to_csv(out/'bande.csv',index=False,float_format='%.10g')
def gain(base,loss):
    return 100*(1-loss/base) if base>1e-12 else np.nan
def process(m,g,sc,op,ok,bm,mo,H):
    with np.load(f'sim22/{m}_{g}_{sc}_fit.npz') as data:
        z,x,y,st,p,w,rami,azioni=(data[k] for k in ('z','x','y','st','pred','test','rami','azioni'))
    k=z[:,1].astype(int);t=np.searchsorted(mo,k,'right')-1
    np.testing.assert_allclose((rami[:,1:,-1]-rami[:,:1,-1])/z[:,4:5],y[:,:2],atol=1.e-14)
    tr=(t>=24)&(t<60);strong=H[1:]/H[:-1]>=1.10
    mature=np.isfinite(p).all(1)&np.isfinite(y).all(1)
    assert (t[mature]>=0).all() and (t[mature]<82).all()
    # Controllo dell'intercetta media alla data del piano
    for i in np.flatnonzero(mature):
        cutoff=mo[np.searchsorted(mo,z[i,0],'right')-1]
        past=(k+15<=cutoff)&np.isfinite(y).all(1)
        assert past.sum()>=12 and np.all(k[past]+10<=cutoff-5)
        np.testing.assert_allclose(y[past].mean(0),w[i,0],atol=1.e-13)
    a,aa,ab=zip(*(info(zi,op,ok,bm) for zi in z))
    X=np.stack(a); aa=np.array(aa);ab=np.array(ab)
    features=[X[:,j:j+2] for j in range(0,8,2)]+[X]
    preds=[w[:,0]]
    for n,extra in enumerate([None]+features):
        xx=x if extra is None else np.column_stack((x,extra))
        fit=stima(z,xx,y,mo)
        pred=fit['pred']
        if n==0:np.testing.assert_allclose(p,pred,rtol=0,atol=1.e-12)
        assert np.array_equal(np.isfinite(pred),np.isfinite(p))
        if g=='FULL':
            for end in (24,36,47,48,60,72):
                mask=z[:,0]<mo[end];u=y[mask].copy()
                u[z[mask,1]+10>mo[end]]=np.nan
                reduced=stima(z[mask],xx[mask],u,mo,end)
                np.testing.assert_allclose(reduced['pred'],pred[mask],atol=1.e-12,rtol=0)
        preds.append(pred)
    # Il segno di y[0] è attesa meno intero. Si inverte per esprimere il premio del cambio.
    errors=(np.stack(preds,axis=1)[:,:,:2]-y[:,None,:2])*1.e4
    q=np.array([[scegli('P',s,r) for s,r in zip(st,pr)] for pr in preds]).T
    assert np.array_equal(q[:,1],azioni[:,NUOVE.index('P')])
    delta=1e4*np.where(q==1,0.,np.where(q==0,y[:,:1],y[:,1:2]))
    if (m,g,sc)==('TR','FULL','c1'):
        bands(t[mature],errors[mature,1:,0]**2)
    for window,mask in [('82',t>=0),('36',tr),('ordinari',(t>=24)&(t<47)&~strong[t]),('fuori36',~tr)]:
        for state,calm in [('tutte',t>=0),('calma',st[:,0]==1)]:
            avail=mask&calm&np.isfinite(y).all(1)
            use=mature&avail
            for separate in [0,1] if g=='FULL' else [0]:
                sel=independent(k,use) if separate else use
                if not sel.any():continue
                mse=(errors[sel]**2).mean(0);mae=abs(errors[sel]).mean(0)
                for j,name in enumerate(['Media','F22']+names):
                    dq=delta[sel,j]-delta[sel,1]
                    rows.append(dict(area=m,paniere=g,ritardo=sc,finestra=window,stato=state,separati=separate,gruppo=name,
                        disponibili=avail.sum(),n=sel.sum(),validi21=aa[sel].sum(),validi84=ab[sel].sum(),
                        mse=mse[j,0],rmse_pb=np.sqrt(mse[j,0]),mae_pb=mae[j,0],
                        vs_F22=gain(mse[1,0],mse[j,0]),vs_media=gain(mse[0,0],mse[j,0]),
                        meta_vs_F22=gain(mse[1,1],mse[j,1]),meta_vs_media=gain(mse[0,1],mse[j,1]),
                        cambi_p=(q[sel,j]!=q[sel,1]).sum(),azione_vs_P_pb=dq.mean(),azione_vs_intero_pb=delta[sel,j].mean(),
                        attese=(q[sel,j]==0).sum(),meta=(q[sel,j]==.5).sum(),
                        premio_intero_pb=-1e4*y[sel,0].mean(),deviazione_pb=1e4*y[sel,0].std(ddof=0)))
rows=[]
for m in ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as data:op,ok,bm,mo=(data[k] for k in ('op','ok','bm','mo'))
    with np.load(f'sim3/{m}_nav.npz') as H:
        for g in G:
            for sc in ['c1','c2']:process(m,g,sc,op,ok,int(bm),mo,H[f'lungo_{g}_c1_H'][mo])
    print(m,len(rows),flush=True)
d=pd.DataFrame(rows)
full=d.loc[d.paniere=='FULL']
full.to_csv(out/'cataloghi.csv',index=False,float_format='%.10g')
halves=d.loc[d.paniere!='FULL'].copy()
halves['ok_f22']=halves.vs_F22>1.e-9
halves['ok_entrambi']=halves.ok_f22&(halves.vs_media>1.e-9)
halves['ok_azione']=halves.azione_vs_P_pb>1.e-9
agg=halves.groupby(['area','ritardo','finestra','stato','gruppo']).agg(panieri=('paniere','size'),migliorano=('ok_f22','sum'),mediana_vs_F22=('vs_F22','median'),mediana_vs_media=('vs_media','median'),entrambi=('ok_entrambi','sum'),azione_migliore=('ok_azione','sum'),mediana_pb=('azione_vs_P_pb','median'))
agg.to_csv(out/'panieri.csv',float_format='%.10g')
assert (agg.panieri==30).all()
print('OK')
