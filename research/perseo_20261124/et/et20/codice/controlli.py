from fase import *
from piani import leggi as reload_t
def synthetic():
    # prove di ricostruzione dei tre toni simultanei
    rng=np.random.default_rng(20261221);out=[];tab=[];sensitivity=[]
    n=4096
    f=2*np.pi*np.arange(-62,1)[:,None]/np.array(PP)
    x=rng.uniform(-np.pi,np.pi,(2,n,3));ref=np.exp(1j*(x[1]-x[0]))
    y=np.cos(f+x[:,:,None,:]).sum(-1)
    y+=rng.normal(size=(2,n,1))+rng.normal(size=(2,n,1))*np.arange(63)/63
    noise=rng.normal(size=y.shape)
    for tag,std,shock in [('pulito',0,0),('medio',.5,0),('forte',2,0),('cuspide',.5,12)]:
        a=y+noise*std
        a[1,:,-1]+=shock
        u,w=harmonic(a,qual=True)
        cross=u[1]*u[0].conj()
        jack=np.stack([harmonic(a[1],j)*harmonic(a[0],j).conj() for j in range(9)])
        st=abs(jack.mean(0))
        for k,period in enumerate(PP):
            e=abs(np.degrees(np.angle(cross[:,k]*ref[:,k].conj())))
            if tag=='pulito':assert e.max()<1.e-9
            for q,mask in [('tutte',np.ones(n,bool)),('stabili',st[:,k]>=.8),('instabili',st[:,k]<.8)]:
                if mask.any():out.append(dict(test=tag,P=period,group=q,n=mask.sum(),error=e[mask].mean(),q95=np.percentile(e[mask],95),wrong=(cross[mask,k].real*ref[mask,k].real<0).mean(),stability=st[mask,k].mean()))
    save(pd.DataFrame(out),'toni.csv')
    # riferimento costante ignoto, prove numeriche di invarianza e di variazione differenziale
    a=np.exp(1j*rng.uniform(-np.pi,np.pi,(n,3)))
    b=a[:,None,:]*np.exp(1j*rng.normal(size=(n,9,3))*.45)
    v=invariant(a,b);z=b[:,0]-b[:,1:].mean(1)
    for shift in [0,15,30,45,63.258,90,120,180]:
        r=np.exp(1j*np.deg2rad(shift))
        for lab,q in [('costante',a*r),('variabile',a)]:
            rel=invariant(q,b*r);x=(b[:,0]*r-(b[:,1:]*r).mean(1))
            if lab=='costante':assert abs(v-rel).max()<2.e-12
            tab.append(dict(angle=shift,type=lab,worst=abs(v-rel).max(),flipI=(v.real*rel.real<0).mean(),flipD=(z.real*x.real<0).mean()))
    save(pd.DataFrame(tab),'fase_verifica.csv')
    # stabilità del moto estratto e del suo residuo in caso di un unico shock recente
    w=rng.standard_t(5,(1200,86))*.008
    base=None
    for factor in [1,3,7,12]:
        W=w.copy();W[:,-1]*=factor
        p,q=paths(W)
        u=singolo(p,q);t=mult(p,q,'B',1)
        pc,qc=clipped(p,q);t['Bc']=mult(pc,qc,'B',1).B
        t=t.join(u)
        if base is None:base=t.copy()
        for field in ['D','I','B','Bc','ampV','ampR']:
            assert np.isfinite(t[field]).all()
            sensitivity.append(dict(shock=factor,signal=field,flip=(base[field]*t[field]<0).mean(),mad=abs(base[field]-t[field]).mean(),maxabs=abs(t[field]).max()))
    save(pd.DataFrame(sensitivity),'impulsi.csv')
def checks():
    rows=[];econ=[];cross=[]
    df=pd.read_csv(O/'episodi.csv',float_precision='round_trip')
    for m in M:
        a=carica(m);g=reload_t(m)
        for tag in ['T00','Archivio']:
            q=g[(g.src==tag)&g.same86&g.D.notna()&g.B.notna()&g.S.notna()]
            sub=q.iloc[np.linspace(0,len(q)-1,12,dtype=int)].copy().reset_index(drop=True)
            for k,t in sub.iterrows():
                i,j=t.i,t.j
                one=sub.iloc[[k]].reset_index(drop=True).copy()
                raw=a[2][:i,j]
                alt=np.r_[raw,np.repeat(99.,len(a[0])-i)]
                W=raw[-86:][None]
                # Verifica della stessa finestra dopo troncamento e perturbazione del futuro
                one['j']=0
                np.testing.assert_equal(W,window(alt[:,None],one))
                np.testing.assert_equal(W,window(raw[:,None],one))
                p,r=paths(W)
                limited=tuple(u[:i] if l!=1 else u for l,u in enumerate(a))
                one['j']=j
                z=scores(p,r,one,limited)
                names=['D','I','T','B','S','Bc','Sc','ampR','ampV']
                diff=np.max(abs(t[names].astype(float).to_numpy()-z[names].to_numpy()))
                assert diff<1.e-9,diff
                if k==1:
                    scaled=scores(p*np.array([3,.02]),r*np.array([3,.02]),one,limited)
                    np.testing.assert_allclose(z[['D','B','I']],scaled[['D','B','I']],atol=2.e-11,rtol=0.)
                rows.append(dict(market=m,src=tag,day=t.date,ticker=t.ticker,diff=diff))
        # controllo indipendente con due portafogli costruiti sui prezzi
        d=df[df.market==m]
        i=a[0].get_indexer(pd.to_datetime(d.date));j=a[1].get_indexer(d.tickerA);k=a[1].get_indexer(d.tickerB)
        idx=a[0].get_indexer(pd.to_datetime(d.end))
        assert min(idx-i)>0 and min(j)>=0 and min(k)>=0
        v=a[5][idx,j]/a[5][i,j];r=a[5][idx,k]/a[5][i,k]
        init=(v+r)*.5;test=(.5+d.w)*v+(.5-d.w)*r-4*abs(d.w)*.0015
        err=abs(test-init-d.net)
        assert err.max()<1.e-12
        econ.append(dict(market=m,n=len(d),err=err.max()))
        # Riscontro indipendente delle 12 differenze di frequenza per mese.
        h=g[(g.src=='Archivio')&g.retM.notna()&(abs(g.trend)>1.e-12)].copy()
        h['dir']=np.sign(h.trend)
        h['yy']=(h.trend*h.retM>0).astype(float)
        for name in ['D','I','B','S']:
            tmp=h[abs(h[name])>1.e-12]
            t=tmp.groupby(['mo','dir',tmp[name]>0]).yy.agg(['mean','count']).unstack()
            t=t[t['count'].min(1,skipna=False)>=2]
            s=(t['mean'][True]-t['mean'][False]).groupby('mo').mean()
            b=pd.read_csv(O/'pannello.csv',dtype={'h':str})
            rr=b[(b.market==m)&(b['sample']=='base')&(b.signal==name)&(b.h=='M')&(b.metric=='cont')].iloc[0]
            assert rr.nm==len(s) and abs(rr.delta-s.mean())<1.e-12
            cross.append(dict(market=m,signal=name,n=len(s),err=abs(rr.delta-s.mean())))
    for tag,d in [('prefissi',rows),('conti',econ),('incrocio',cross)]:save(pd.DataFrame(d),tag+'.csv')
if __name__=='__main__':synthetic();checks()
