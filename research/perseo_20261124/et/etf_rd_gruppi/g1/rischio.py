"""Diagnosi successiva su tutti i cataloghi integrali. Rischio e trasmissione per ritardo."""
from analisi import *
from dati import data,panel
from scipy.stats import rankdata
def corr(x):
    a=x-x.mean(0)
    return (a/np.linalg.norm(a,axis=0).clip(min=1e-14)).T@(a/np.linalg.norm(a,axis=0).clip(min=1e-14))
def ic(a,b):
    if len(a)<3 or min(np.ptp(a),np.ptp(b))<1e-10:return np.nan
    return np.corrcoef(rankdata(a),rankdata(b))[0,1]
def area(m):
    e,f,_=data(m);r,_=panel(e);bm=int(e['bm']);z=read(m,'FULL');sel=parts(m,z)
    with np.load(P/(m+'_mappa.npz')) as w:I=w['ids'];L=w['labels']
    life=[];risk=[];signs=[]
    for i in np.flatnonzero(z['use2']):
        h=z['h'][i];k=z['K'][i];a=I[i]>=0;j=I[i,a];g=L[i,a]
        x=z['X'][i,:k]
        assert len(np.unique(f[j]))==len(j)
        np.testing.assert_array_equal(x[:,32],np.bincount(g))
        d=r[h-65:h+23,j]
        assert np.isfinite(d[:65]).all()
        w=np.eye(k)[g]/np.bincount(g)[None,:]
        rr=np.nan_to_num(d,posinf=0,neginf=0)@w
        market=r[h-65:h+23,bm]
        if not np.isfinite(market).all():continue
        X=rr[:60];Y=rr[67:88]
        assert Y.shape[0]==21
        Z=np.c_[np.ones(88),market]
        b=np.linalg.lstsq(Z[:60],X,rcond=None)[0]
        np.testing.assert_allclose(x[:,5],b[1],atol=1.e-9)
        res=rr-Z@b
        raw=corr(X);eigen=np.linalg.eigvalsh(raw)/k
        np.testing.assert_allclose(eigen[-1],x[0,34],atol=1.e-8)
        np.testing.assert_allclose(np.exp(-eigen@np.log(eigen.clip(min=1.e-13)))/k,x[0,33],atol=1.e-8)
        # Intervallo 1, apertura h−1 a h. Intervallo 3, prima variazione negoziabile in c1.
        for lag in range(1,12):
            target=res[64+lag]
            life.append([i,lag,ic(x[:,11],target),ic(x[:,29],target),ic(np.roll(x[:,11],-int(1+(7*i+11)%(k-1))),target)])
        ij=np.triu_indices(k,1)
        p,q=ij
        V=X.std(0);C=raw[ij];F=corr(Y)[ij]
        naive=(V[p]**2+V[q]**2)/4
        cross=V[p]*V[q]/2
        future=((Y[:,p]+Y[:,q])/2).var(0)
        ca=corr(res[:60])[ij];cb=corr(res[67:88])[ij]
        persistent=(corr(res[:30])[ij]<0)&(corr(res[30:60])[ij]<0)&(ca<0)
        def mean(v,mask):return v[mask].mean() if mask.any() else np.nan
        risk.append([i,ic(C,F),ic(ca,cb),ic(naive,future),ic(naive+cross*C.mean(),future),ic(naive+cross*C,future),
           ((C-F)**2).mean(),((C.mean()-F)**2).mean(),((ca-cb)**2).mean(),((ca.mean()-cb)**2).mean(),
           (cb<0).mean(),mean(cb<0,persistent),mean(cb,persistent),mean(F,persistent),mean(cb,ca>=0),
           np.sum(persistent),len(p),np.sum(persistent&(cb<0)),np.sum(persistent&(F<0)),np.sum(C<0),np.sum((C<0)&(F<0))])
    daily=pd.DataFrame(life,columns=['i','lag','andata','inverso','placebo'])
    rsk=pd.DataFrame(risk,columns='i grezza residua solo_vol comune specifica mse_rho mse_comune mse_res mse_res_comune quota_neg quota_neg_persist media_persist grezza_persist media_altri persist coppie restano_neg grezze_neg neg_prima neg_ancora'.split())
    out=[];delay=[];nonov=[]
    for name in ['intero','2022-24']+(['ordinari22','forti13'] if m=='TR' else []):
        risk=rsk[sel[name][rsk.i.to_numpy()]]
        v=risk.dropna(subset=['solo_vol','comune','specifica','grezza','residua'])
        delta=np.c_[v.grezza,v.residua,v.specifica-v.comune,v.specifica-v.solo_vol]
        l,u,p=simband(delta)
        vals=risk.mean(numeric_only=True).to_dict();vals.pop('i')
        for field in risk.columns[-6:]:vals[field]=risk[field].sum()
        rec=dict(area=m,periodo=name,n=len(risk),n_ic=len(v),**vals)
        for j,key in enumerate(['rank_grezza','rank_residua','vs_comune','vs_vol']):
            rec.update({key:delta[:,j].mean(),key+'_lo':l[j],key+'_hi':u[j]})
        out.append(rec)
        a=daily[sel[name][daily.i.to_numpy()]]
        mat=a.pivot(index='i',columns='lag',values='andata').dropna().to_numpy()
        ll,uu,pp=simband(mat)
        for lag,x in a.groupby('lag'):
            delay.append(dict(area=m,periodo=name,lag=lag,n=len(x),ic=x.andata.mean(),inverso=x.inverso.mean(),placebo=x.placebo.mean(),
                 inf=ll[lag-1],sup=uu[lag-1],p=pp[lag-1]))
    for off in range(5):
        d=rsk[rsk.i%5==off]
        t=z['use2']&(np.arange(len(z['h']))%5==off)
        nonov.append(dict(area=m,fase=off,origini=len(d),rischio_vs_comune=(d.specifica-d.comune).mean(),
            anticorr_ic=d.residua.mean(),deltaIC21=(z['ic2'][t,1]-z['ic2'][t,0]).mean()))
    return out,delay,nonov
if __name__=='__main__':
    a=[];b=[];c=[]
    for m in ['TR','USA','EU']:
        aa,bb,cc=area(m);a+=aa;b+=bb;c+=cc
    save(a,'rischio');save(b,'ritardi');save(c,'disgiunti')
