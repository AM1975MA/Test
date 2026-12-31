"""Riscontro separato di G1 sul rischio con gli stessi 90 campioni dipendenti."""
from analisi import *
from dati import data,panel,build
def run(m):
    e,f,t=data(m);R,turn=panel(e);bm=int(e['bm'])
    assert (t.groupby('gruppo17')[groups[1:]].nunique().max().max()==1)
    with np.load(P/(m+'_mappa.npz')) as w:I=w['ids'];hh=w['hh']
    # Le metà W17 non dividono le famiglie. Si condivide solo l'ID del loro rappresentante.
    ret=np.zeros((len(hh),I.shape[1],88));idx=np.zeros((len(hh),88))
    for a,h in enumerate(hh):
        if h+22>=len(R):continue
        use=I[a]>=0
        ret[a,use]=np.nan_to_num(R[h-65:h+23,I[a,use]].T,posinf=0,neginf=0)
        idx[a]=R[h-65:h+23,bm]
    bad=np.flatnonzero((I<0).all(1)&(hh+22<len(R)))
    records=[]
    for group in groups:
        d=read(m,group)
        with np.load(P/(m+'_'+group+'_links.npz')) as w:L=w['labels']
        fallback={}
        if group!='FULL' and len(bad):
            a0,l0,i0,k0=build(e,f,t[group].to_numpy(bool),hh[bad],R,turn)
            np.testing.assert_array_equal(l0,L[bad])
            for z,j0 in enumerate(bad):
                fallback[j0]=np.nan_to_num(R[hh[j0]-65:hh[j0]+23,i0[z,l0[z]>=0]].T,posinf=0,neginf=0)
        u=np.where(d['use2']&np.isfinite(idx).all(1))[0];k=d['K'][u]
        a=np.zeros((len(u),12,88))
        for i,j in enumerate(u):
            b=L[j]>=0;assert j in fallback or (I[j,b]>=0).all()
            cnt=np.bincount(L[j,b]);np.testing.assert_equal(cnt,d['X'][j,:k[i],32])
            # Medie per famiglia in gruppi disgiunti.
            v=fallback[j] if j in fallback else ret[j,b];s=L[j,b].argsort(kind='stable')
            a[i,:k[i]]=np.add.reduceat(v[s],np.r_[0,cnt.cumsum()[:-1]],axis=0)/cnt[:,None]
        def cov(x):
            z=x-x.mean(2,keepdims=True)
            return (z@z.transpose(0,2,1))/x.shape[2]
        V=cov(a[:,:,:60]);F=cov(a[:,:,67:88])
        def rho(V):
            v=V.diagonal(axis1=1,axis2=2)
            return V/np.maximum(np.sqrt(v[:,:,None]*v[:,None,:]),1e-14)
        i,j=np.triu_indices(12,k=1);ok=j<k[:,None]
        r=rho(V)[:,i,j];r0=(r*ok).sum(1)/ok.sum(1)
        p=V[:,i,i];q=V[:,j,j];risk=F[:,i,i]+F[:,j,j]+2*F[:,i,j]
        vs=p+q+2*V[:,i,j];vc=p+q+2*np.sqrt(p*q)*r0[:,None]
        def rank(v):return norm(rankdata(np.where(ok,v,np.inf),axis=1),ok)
        def pair(x,y):return (rank(x)*rank(y)).sum(1)/ok.sum(1)
        ic=pair(vs,risk);base=pair(vc,risk);vol=pair(p+q,risk)
        assert np.isfinite(ic).all()
        market=idx[u,None,:]
        prev=market[:,:,:60];beta=((prev-prev.mean(2,keepdims=True))*a[:,:,:60]).sum(2,keepdims=True)/((prev-prev.mean(2,keepdims=True))**2).sum(2,keepdims=True)
        z=a-beta*market;back=rho(cov(z[:,:,:60]))[:,i,j];front=rho(cov(z[:,:,67:88]))[:,i,j]
        corr_ic=pair(back,front)
        persistent=ok&(back<0)&(rho(cov(z[:,:,:30]))[:,i,j]<0)&(rho(cov(z[:,:,30:60]))[:,i,j]<0)
        # Coppie dei rappresentanti liquidi scelti prima della finestra futura.
        reps=d['X'][u,:,31].astype(int)
        assert np.all(e['ok'][hh[u,None]-1,reps][np.arange(12)<k[:,None]])
        series=R[hh[u,None,None]+np.arange(-65,23), reps[:,:,None]]
        live=np.isfinite(series[:,:,67:88]).all(2)
        series=np.nan_to_num(series,posinf=0,neginf=0)
        E0=cov(series[:,:,:60]);E1=cov(series[:,:,67:88])
        ep=E0[:,i,i];eq=E0[:,j,j];corr_rep=rho(E0)[:,i,j]
        ef=E1[:,i,i]+E1[:,j,j]+2*E1[:,i,j]
        cmean=(corr_rep*ok).sum(1)/ok.sum(1)
        direct=pair(ep+eq+2*E0[:,i,j],ef)
        simple=pair(ep+eq,ef)
        cmn=pair(ep+eq+2*np.sqrt(ep*eq)*cmean[:,None],ef)
        mixed=pair(ep+eq+2*np.sqrt(ep*eq)*r,ef)
        proxy=pair(vs,ef)
        comb=pair(ep+eq+np.sqrt(ep*eq)*(r+corr_rep),ef)
        corr_rep_ic=pair(r,rho(E1)[:,i,j])
        clean=((live[:,i]&live[:,j])|~ok).all(1)
        for tag,mask in parts(m,d).items():
            if tag not in ['intero','2022-24','ordinari22','forti13']:continue
            s=mask[u];p1=persistent[s];y=front[s]<0
            records.append(dict(area=m,gruppo=group,periodo=tag,n=s.sum(),vol=vol[s].mean(),comune=base[s].mean(),specifica=ic[s].mean(),
                 differenza=(ic-base)[s].mean(),ic_residua=corr_ic[s].mean(),persistent_neg=p1.sum(),negative=(y&p1).sum(),
                 normali=(y&ok[s]).sum()/ok[s].sum(),diretta=direct[s].mean(),vol_etf=simple[s].mean(),media_etf=cmn[s].mean(),
                 gruppi_su_etf=proxy[s].mean(),rho_gruppi_su_etf=corr_rep_ic[s].mean(),
                 mista=mixed[s].mean(),metameta=comb[s].mean(),complete=(clean&s).sum(),
                 senza_lacune=(mixed-direct)[s&clean].mean() if (s&clean).any() else np.nan))
            if group=='FULL':
                dv=np.c_[mixed-direct,proxy-direct,direct-cmn,comb-direct,direct-simple][s]
                l,up,pv=simband(dv)
                for q,col in enumerate(['mista','proxy','base','metameta','vsvol']):
                    records[-1].update({col+'_diff':dv[:,q].mean(),col+'_inf':l[q],col+'_sup':up[q]})
    return records
if __name__=='__main__':
    out=[]
    for m in ['TR','USA','EU']:
        out+=run(m);print(m,len(out),flush=True)
    save(out,'rischio_panieri')
    t=pd.DataFrame(out)
    ref=pd.read_csv('g1/rischio.csv')
    for b in t[t.gruppo=='FULL'].itertuples():
        r=ref[(ref.area==b.area)&(ref.periodo==b.periodo)].iloc[0]
        np.testing.assert_allclose([r.vs_comune,r.residua,r.solo_vol],[b.differenza,b.ic_residua,b.vol],atol=1.e-7)
    print(t[t.gruppo!='FULL'].groupby(['area','periodo']).differenza.agg(['median',lambda v:(v>0).sum()]))
