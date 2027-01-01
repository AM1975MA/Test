"""Previsioni presequenziali. Un solo vettore di addestramento per data, mai per scenario."""
from esiti import *
NAMES=['Z','RQ','D','N','S','P','M','G9','F']
def fit9(x,h,mat):
    n=len(h);ready=np.isfinite(mat).all((1,2))
    t=mat.mean(1);prob=(mat[:,:,3]>1e-7).mean(1)
    actual=np.c_[t[:,1],t[:,2],prob,t[:,0],t[:,3]];actual[~ready]=np.nan
    pred=np.full((n,3,4),np.nan);sel=np.full((n,4),-1)
    out=np.full((n,5),np.nan);avg=out.copy();sev=np.full(n,np.nan);noE=np.zeros(n,bool)
    for i,day in enumerate(h):
        u=(h+23<day)&ready
        if u.sum()<12:continue
        X=x[u];mu=X.mean(0);sd=X.std(0);sd[sd<1.e-7]=1.
        X=((X-mu)/sd).clip(-5,5);z=((x[i]-mu)/sd).clip(-5,5)
        v=actual[u,:4];y0=v.mean(0);x0=X.mean(0);X=X-x0
        K=X.T@X;rhs=X.T@(v-y0)
        pred[i]=[y0+(z-x0)@np.linalg.solve(K+np.eye(len(z))*l*len(X),rhs) for l in LAM]
        pred[i,:,:2]=np.maximum(pred[i,:,:2],0);pred[i,:,2]=np.clip(pred[i,:,2],0.,1.)
        valid=u&np.isfinite(pred[:,0,0])
        if valid.sum()<4:continue
        score=((pred[valid]-actual[valid,None,:4])**2).mean(0)
        sel[i]=score.argmin(0)
        out[i,:4]=pred[i,sel[i],np.arange(4)]
        b=mat[u,:,2]+mat[u,:,3];positive=b[b>1.e-7]
        prior=positive.mean() if len(positive) else 0
        num=actual[u,4].sum();den=actual[u,2].sum()
        sev[i]=(num+5*prior)/(den+5)
        if den==0:out[i,2]=0.;noE[i]=True
        out[i,4]=out[i,2]*sev[i]
        avg[i]=actual[u].mean(0)
    return dict(pre=out,base=avg,vero=actual,scelta=sel,senzaE=noE,gravita=sev)
def scores(a):
    x,h,mat=(a[k] for k in ['x','h','mat'])
    b=fit9(x,h,mat);u=fit9(x[:,:13],h,mat)['pre']
    c,o,p,d,f=b['pre'].T;c0,o0,_,_,f0=b['base'].T
    g9=c-o-2*f
    return dict(Z=np.full(len(h),-1.),RQ=a['rq'].astype(float),D=d,N=c-o,S=c-o-f,P=c0-o0-2*f0,
                M=u[:,0]-u[:,1]-2*u[:,4],G9=g9,F=np.where(a['rq'],g9,-1.),**b)
def run():
    rows=[];costs=[];logs=[]
    for m in AREAS:
        with np.load(f'sim8/{m}_mercato.npz') as e:mo=e['mo'];days=e['days']
        for g in G:
            a=load(P9/f'{m}_{g}_costi.npz');b=scores(a);h=a['h']
            np.savez_compressed(P9/f'{m}_{g}_stime.npz',**b)
            if g=='FULL':
                for months in [36,48,72]:
                    k=mo[months];ix=h<k;v={t:w[ix].copy() for t,w in a.items()}
                    v['mat'][h[ix]+23>=k]=np.nan
                    t=scores(v)
                    for tag in [*NAMES,'pre','base','scelta','gravita','senzaE']:
                        np.testing.assert_array_equal(t[tag],b[tag][ix])
                for i,day in enumerate(h):
                    logs.append(dict(area=m,data=days[day],maturi=(h+23<day).sum(),**{tag:b[tag][i] for tag in NAMES},
                             **{k:b['pre'][i,j] for j,k in enumerate(['cambio_pb','ordinario_pb','prob_E','diretto_pb','eccezionale_pb'])}))
            valid=np.isfinite(b['G9'])&a['ok']
            for j,target in enumerate(['C','O','prob_E','D','E']):
                obs=b['vero'][valid,j];est=b['pre'][valid,j];base=b['base'][valid,j]
                mse=lambda z:np.mean((z-obs)**2)
                costs.append(dict(area=m,gruppo=g,componente=target,n=len(obs),senza_E_nel_passato=b['senzaE'][valid].sum(),media=obs.mean(),
                       stima=est.mean(),errore_quadratico=mse(est),errore_media=mse(base),abilita_pct=100*(1-mse(est)/mse(base)) if mse(base)>0 else np.nan))
            for s,sc in enumerate(CAL):
                month=np.searchsorted(mo,h,side='right')-1
                for period in (['intero','triennio','ord22','forti'] if g=='FULL' else ['intero']):
                    sel=valid&MASK[period][month];d,c,o,f,gain=a['mat'][sel,s].T
                    if not len(c):continue
                    for tag in NAMES:
                        take=b[tag][sel]>0
                        loss=np.where(take,o+f,c)
                        rows.append(dict(area=m,gruppo=g,scenario=sc,periodo=period,modello=tag,n=len(c),attese=take.sum(),
                            attese_utili=(take&(c>1.e-7)).sum(),scelte_corrette=((take&(c>1.e-7))|(~take&(d< -1.e-7))).sum(),
                            cambi_errati=(~take&(c>1.e-7)).sum(),rialzi_a_rischio=(f>1.e-7).sum(),rialzi_persi=(take&(f>1.e-7)).sum(),
                            costo_cambio_pb=(c*~take).mean(),costo_ordinario_pb=(o*take).mean(),costo_rialzo_pb=(f*take).mean(),
                            costo_medio_pb=loss.mean(),peggiore_pb=loss.max(),netto_su_Z_pb=(d*take).mean()))
        print(m,flush=True)
    t=tab(costs,'errori_tutti',True);tab(t[t.gruppo=='FULL'],'errori')
    tab(t[t.gruppo!='FULL'].groupby(['area','componente'],as_index=False).agg(abilita_mediana=('abilita_pct','median'),migliori=('abilita_pct',lambda r:(r>0).sum()),definiti=('abilita_pct','count')),'errori_meta')
    z=tab(rows,'scelte_tutte',True)
    tab(z[(z.gruppo=='FULL')&((z.scenario=='c1')|((z.modello.isin(['Z','G9','RQ','S']))&(z.periodo=='intero')))],'scelte')
    tab(logs,'registro_previsioni',True)
if __name__=='__main__':run()
