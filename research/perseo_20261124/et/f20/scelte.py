"""F20. Verifica di affidabilità sulle sole previsioni interne concluse."""
import numpy as np
from precedente import features,train
DAYS=np.array([0,1,3,5],int)
RULES='BELVP'
def stima(z,x,y,mo,fam,limit=82):
    # F19 si ricostruisce anche per valutare posizioni nuove nei conti esterni.
    old,fn=train(z,x,y,mo,fam,limit)
    h,k,a,b=z[:,:4].astype(int).T
    mt=np.searchsorted(mo,h,'right')-1
    n=len(z);p=x.shape[1];r=y[:,1:]
    coef=np.zeros((limit,2,p,6));count=old['count']
    pred=np.full((n,3,6),np.nan);pred[:,0]=old['pred'][:,2,1:]
    mean=np.zeros((limit,3));rmse=np.zeros((limit,3,3));bias=rmse.copy()
    loss=np.full((limit,3),np.nan);choice=np.zeros(limit,int)
    for t,first in enumerate(mo[:limit]):
        tr=np.flatnonzero((k+15<=first)&np.isfinite(r).all(1))
        va=tr[np.isfinite(pred[tr,0,0])]
        assert tuple(count[t,:2])==(len(tr),len(va))
        if len(tr)<12:continue
        X=x[tr];Y=r[tr]
        mean[t]=Y[:,:3].mean(0)
        for i,hl in enumerate([252.,63.]):
            w=np.exp2((k[tr]-first)/hl)
            H=X.T*w
            coef[t,i]=np.linalg.solve(H@X+np.diag([0.]+[30.]*(p-1)),H@Y)
        if len(va)>=8:
            ix=va[-24:]
            error=r[ix,None,:3]-pred[ix,:,:3]
            assert np.isfinite(error).all()
            loss[t]=np.average((error**2).mean(2),weights=np.exp2((k[ix]-first)/126.),axis=0)
            choice[t]=loss[t].argmin()
            recent=error[-12:]
            rmse[t]=np.sqrt((recent**2).mean(0))
            bias[t]=recent.sum(0)/(len(recent)+8)
        for j in np.flatnonzero(mt==t):pred[j,1:]=x[j]@coef[t]
    out=dict(z=z,x=x,y=y,count=count,coef=coef,pred=pred,mean=mean,rmse=rmse,bias=bias,loss=loss,choice=choice)
    def predict(t,xx,a,b):
        if count[t,0]<12:return np.zeros((3,6))
        return np.vstack([fn(t,xx,a,b)[2,1:],xx@coef[t]])
    return out,predict

def accel(e,h,j):
    # Rendimenti reali senza il troncamento usato dalle variabili di Ridge.
    if h<=21 or not all(e['ok'][h-u,j] for u in (1,6,22)):return False,0.
    op=e['op'];last=op[h-1,j]
    r21=last/op[h-22,j]-1
    r5=last/op[h-6,j]-1
    return r21>=.10 and r5>max(0.,5*r21/21),r5

def proponi(t,p,q,e,h,a,b):
    # 0..4 decisioni BELVP, 5..6 indicatori accelerazione, 7 esperto, 8 proposta iniziale F19.
    ha,sa=accel(e,h,a);hb,sb=accel(e,h,b)
    if q['count'][t,0]<12:return (0,0,0,0,0,int(ha),int(hb),-1,0)
    idx=q['choice'][t]
    best=np.column_stack((np.zeros(3),p[:,3:])).argmax(1)
    raw=p[:,:3];floor=np.maximum(0.,q['mean'][t])
    good=(raw>floor+1.e-12)&(p[:,3:]>0)
    B=int(DAYS[best[0]]) if best[0] and good[0,best[0]-1] else 0
    E=L=V=0
    if q['count'][t,1]>=8:
        valid=good&(raw+q['bias'][t]>floor+.25*q['rmse'][t]+1.e-12)
        allow=lambda i:int(DAYS[best[i]]) if best[i] and valid[i,best[i]-1] else 0
        E=allow(0);L=allow(idx);V=L
        if hb and (not ha or sb>sa):V=0
        elif ha and (not hb or sa>sb):
            V=int(DAYS[np.argmax(np.r_[0.,np.where(valid[idx],p[idx,3:],0.)])])
    return (B,E,L,V,V,int(ha),int(hb),int(idx),int(DAYS[best[0]]))

def decisione(e,name,month,model,record=None):
    q,predict=model;col=RULES.index(name)
    def callback(z):
        h,k,a,b=z[:4];t=month[h]
        pr=predict(t,features(e,z),a,b)
        wait=proponi(t,pr,q,e,h,a,b)[col]
        if record is not None:record.append((*z,wait))
        return wait
    return callback

def comuni(e,model,month):
    q,predict=model
    steps=[]
    for j,z in enumerate(q['z']):
        h,k,a,b=map(int,z[:4]);t=month[h]
        pred=predict(t,q['x'][j],a,b)
        if q['count'][t,0]>=12:np.testing.assert_allclose(q['pred'][j],pred,rtol=0,atol=1.e-13)
        steps.append(proponi(t,pred,q,e,h,a,b))
    return np.array(steps,dtype=int).reshape(-1,9)
