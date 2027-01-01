"""G8D. Le previsioni interne sono riusate solo se l'esito è già osservato."""
from cambio import *
LAM=np.array([10.,1.,.1])
MODELS=['Z','A','P','M','L','ML','G8','placebo']
def fit(x,y,h):
    pred=np.full((len(y),3),np.nan);sel=np.full(len(y),-1);best=np.full(len(y),np.nan)
    for i,day in enumerate(h):
        valid=(h+11<day)&np.isfinite(y)
        if valid.sum()<12:continue
        X=x[valid];mu=X.mean(0);sd=X.std(0);sd[sd<1.e-7]=1.
        X=((X-mu)/sd).clip(-5,5);z=((x[i]-mu)/sd).clip(-5,5)
        v=y[valid].clip(-500,500);u=v.mean();X0=X.mean(0);X=X-X0
        K=X.T@X;rhs=X.T@(v-u)
        pred[i]=[u+(z-X0)@np.linalg.solve(K+np.eye(len(z))*l*len(X),rhs) for l in LAM]
        ready=valid&np.isfinite(pred[:,0])
        if ready.sum()<4:continue
        score=((pred[ready]-y[ready,None])**2).mean(0)
        sel[i]=score.argmin();best[i]=pred[i,sel[i]]
    return best,sel
def predict(x,y,h):
    res={};lams={}
    for key,idx in [('M',slice(0,5)),('L',slice(5,13)),('ML',slice(0,13)),('G8',slice(None)),('placebo',slice(None))]:
        a=y if key!='placebo' else y*np.random.default_rng(20270101).choice([-1.,1.],len(y))
        res[key],lams[key]=fit(x[:,idx],a,h)
    P=np.full(len(h),np.nan)
    for i in np.flatnonzero(np.isfinite(res['G8'])):
        past=(h+11<h[i])&np.isfinite(y);P[i]=y[past].clip(-500,500).mean()
    res.update(P=P,Z=np.full(len(h),-1.),A=np.ones(len(h)))
    return res,lams
def swapplan(data,score):
    plan=np.full_like(data['swap'],-1)
    for t,b,take in zip(data['h'],data['end'],score>0):
        if take:plan[t:b]=data['swap'][t:b]
    return plan
def main():
    rows=[];runs=[]
    for m in AREAS:
        e=area(m)
        for g in G:
            a=load(R/f'{m}_{g}_eventi.npz');x=a['x'];y=a['y'];h=a['h']
            res,idx=predict(x,y,h)
            if g=='FULL':
                for months in [36,48,72]:
                    d=e['mo'][months];ix=h<d
                    check,_=predict(x[ix],np.where(h[ix]+11<d,y[ix],np.nan),h[ix])
                    for tag in MODELS:np.testing.assert_array_equal(check[tag],res[tag][ix])
            valid=np.isfinite(res['G8'])&np.isfinite(y)
            full=dict(area=m,gruppo=g)
            for tag in MODELS:
                rand=res[tag];s=(rand>0);sel=s&valid;u=y[valid];z=rand[valid]
                acted=abs(u)>1.e-7
                rows.append(dict(**full,modello=tag,disponibili=len(h),valutabili=valid.sum(),attese=sel.sum(),attese_corrette=(y[sel]>1.e-7).sum(),
                    corrette=((z[acted]>0)==(u[acted]>0)).sum(),diverse=acted.sum(),
                    media_attese_pb=y[sel].mean() if sel.any() else np.nan,media_su_tutte_pb=(u*(z>0)).mean(),
                    errori_rms_pb=np.sqrt(np.mean((z-u)**2)) if tag not in ['Z','A'] else np.nan))
            np.savez_compressed(R/f'{m}_{g}_stime.npz',**res,**{'reg_'+k:v for k,v in idx.items()})
            if g=='FULL':
                for i,t in enumerate(h):
                    runs.append(dict(area=m,evento=i+1,data=e['days'][t],ultimo_esito=int(max(h[h+11<t]+11,default=-1)),maturi=(h+11<t).sum(),**{tag:res[tag][i] for tag in MODELS},esito=y[i]))
        print(m,flush=True)
    save(runs,'pronostici',True);d=save(rows,'previsioni_tutte',True)
    save(d[d.gruppo=='FULL'],'previsioni')
    save(d[d.gruppo!='FULL'].groupby(['area','modello'],as_index=False).agg(media_mediana_pb=('media_su_tutte_pb','median'),positive=('media_su_tutte_pb',lambda v:(v>0).sum()),attese_med=('attese','median')),'previsioni_meta')
if __name__=='__main__':main()
