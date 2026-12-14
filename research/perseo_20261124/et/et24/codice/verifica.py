"""Riscontro indipendente con matrici centrate esplicite e barre troncate."""
from stima import *
from dati import term,profilo,calc,sw,phasegrid
def main():
    report=[]
    for m in MK:
        a=carica(m);d,names,cl,op=dati(m)
        ix=np.load(OUT/f'{m}_indici.npy')
        mo=a['mo'][ix];i=a['i'][ix];j=a['j'][ix]
        month,nx=calendario(d)
        rng=np.random.default_rng(413)
        assert np.all((d[i-1]<d[i])&(mo>=0)&(mo<=57))
        for h in HOR:
            pred=np.load(OUT/f'{m}_{h}.npz')
            f=pred['singolo'];tr=pred['train'];ed=pred['endtr']
            taken=tr>0
            assert np.all(tr[taken]>=252)
            assert np.all(month[ed[taken]]<3*(mo[taken]//3))
            assert np.all(np.isnan(f[~taken])) and np.isfinite(f[taken]).all()
            mean=0;worst=0;cnt=0;prefix=0
            y=a['r'+str(h)]
            end=i+h;finite=end<len(d)
            actual=np.full(len(ix),np.nan)
            actual[finite]=op[end[finite],j[finite]]/op[i[finite],j[finite]]-1.
            np.testing.assert_equal(y[ix],actual)
            if h==21:
                k=nx[i];ok=k>=0
                expected=np.full(len(ix),np.nan)
                expected[ok]=op[k[ok],j[ok]]/op[i[ok],j[ok]]-1.
                np.testing.assert_equal(a['rM'][ix],expected)
                tab=pd.DataFrame(dict(j=j,month=mo,score=(f[:,1,0].astype(float)-(actual>0))**2-(f[:,5,0].astype(float)-(actual>0))**2))
                gain=tab[taken&np.isfinite(actual)].groupby(['j','month']).score.mean().groupby('month').mean().mean()
                q=pd.read_csv(RES/'bande.csv')
                ref=q.query("market==@m and contrasto=='CB' and metrica=='Brier'").delta.iloc[0]
                np.testing.assert_allclose(gain,ref,rtol=1.e-8)
            for q in Q:
                pos=np.flatnonzero(taken&(mo>=q)&(mo<q+3))
                k=rng.choice(pos)
                jj=j[k];cut=np.flatnonzero(month>=q)[0]
                l,r=np.searchsorted(a['j'],[jj,jj+1])
                z=np.arange(l,r)
                z=z[(a['i'][z]+h<cut)&np.isfinite(y[z])]
                assert len(z)==tr[k] and ed[k]==a['i'][z[-1]]+h
                x=features(a,z);x0=features(a,ix[[k]])[0];target=targets(y[z]);mu=target.mean(0)
                allp=[mu]
                for ids in GROUPS:
                    X=x[:,ids];std=np.where(ids<27,np.maximum(X.std(0),1e-6),1.)
                    avg=X.mean(0);Z=(X-avg)/std
                    coef=np.linalg.solve(Z.T@Z+np.eye(len(ids))*len(z),Z.T@(target-mu))
                    allp.append(mu+(x0[ids]-avg)/std@coef)
                pp=np.array(allp);pp[:,0]=np.clip(pp[:,0],.01,.99)
                err=abs(pp-f[k]).max();worst=max(err,worst);cnt+=pp.size
                np.testing.assert_allclose(pp,f[k],rtol=1.e-6,atol=2.e-8)
                if h==21:
                    obs=cl[:i[k],jj]
                    obs=obs[(obs>0)&np.isfinite(obs+op[:i[k],jj])]
                    ax,states,sig=profilo(obs[:,None])
                    slope=np.polyfit(np.arange(21.),np.log(obs[-21:]),1)[0]
                    assert np.sign(slope)==np.sign(ax[-1,0,0])
                    group=sw(np.diff(np.log(obs[-105:])),21)[None]
                    ch=calc(group,False);u,w=phasegrid(ch)[:2]
                    np.testing.assert_allclose(term(u,w)[0],x0[14:25],atol=3e-9,rtol=1.e-8)
                    assert states[-1,0]==a['state'][ix[k]] and states[-4,0]==a['prev'][ix[k]]
                    prefix+=1
            report.append([m,h,len(ix),taken.sum(),(taken&np.isfinite(actual)).sum(),cnt,worst,prefix])
        print(m,'ok')
    t=pd.DataFrame(report,columns='market h origini emesse esiti valori_verificati max_err prefissi_extra'.split())
    salva(t,'verifiche.csv')
if __name__=='__main__':main()
