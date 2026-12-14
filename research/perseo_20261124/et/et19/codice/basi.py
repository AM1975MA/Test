from geometria import *
from scipy.stats import norm
def prova_armonica():
    rng=np.random.default_rng(20261214);out=[];geometry=[]
    for p in (10,21,42):
        for tag in ['completa','lacune','bordo']:
            t=np.arange(-62,1)
            if tag=='lacune': t=np.delete(t,np.r_[np.arange(12,21),[1,6,40,52,55,59]])
            if tag=='bordo':t=t[-48:]
            G,H,Q,U,F,tr=quadratura(t,p);J,R=qrpos(H)
            angle=.81;G1,H1,Q1,U1,F1,tr1=quadratura(t,p,angle)
            P=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
            assert np.max(abs(F@G-np.eye(2)))<1e-12
            assert np.max(abs(J@R-H))<1e-12
            assert np.linalg.norm(H-U)<=np.linalg.norm(H-J)+1e-10
            assert np.max(abs(U1-U@P))<1.e-12
            assert np.max(abs(F-np.linalg.solve(R,J.T)))<1.e-12
            geometry.append(dict(P=p,support=tag,n=len(t),kappa=np.linalg.cond(H),error_U=np.max(abs(U.T@U-np.eye(2))),qr_vs_polar=np.max(abs(F-np.linalg.solve(R,J.T))),polar_cov=np.linalg.norm(U1-U@P),qr_rotation=np.linalg.norm(qrpos(H1)[0]-J@P),minimal=np.linalg.norm(H-U),qr_raw=np.linalg.norm(H-J)))
            N=4096;x=rng.uniform(-np.pi,np.pi,(2,N));desired=np.angle(np.exp(1j*(x[1]-x[0])))
            sinusoids=np.cos(x[:,:,None]+2*np.pi*t/p)
            trend=rng.normal(size=(2,N,1))+rng.normal(size=(2,N,1))*t/63
            for scale in [0.,.5,2.]:
                y=sinusoids+trend+scale*rng.normal(size=(2,N,len(t)))
                yt=y-(y@Q)@Q.T
                def phase(b):
                    z=b[...,0]+1j*b[...,1]
                    return np.angle(z[1]*z[0].conj())
                for method,L in [('diretta',G),('QR_coordinate',J),('polare_coordinate',U),('QR_fisica',J@np.linalg.inv(R.T)),('polare_fisica',F.T),('locale',None)]:
                    if method=='locale':
                        idx=np.searchsorted(t,-3)
                        est=phase(np.stack([yt[:,:,-1],yt[:,:,idx]-yt[:,:,-1]],axis=-1))
                    else:est=phase(yt@L)
                    delta=np.angle(np.exp(1j*(est-desired)))
                    err=abs(delta)*180/np.pi
                    out.append(dict(P=p,support=tag,noise=scale,method=method,n=N,mean_abs_deg=err.mean(),median_deg=np.median(err),p95_deg=np.quantile(err,.95),max_deg=err.max(),wrong_side=(np.cos(desired)*np.cos(est)<0).mean()))
    save(pd.DataFrame(out),'fase_nota.csv');save(pd.DataFrame(geometry),'geometria.csv')
def prove_pol():
    vals=[];t=np.linspace(-1,0,21)
    for deg in [0,1,2]:
        Q,L,h=polinomio(np.ones(21,bool).tobytes(),deg)
        x=np.vander(t,deg+1,increasing=True)
        for k,r in enumerate(L):
            vals.append(dict(grado=deg,derivata=k,leverage=h,noise_gain=np.linalg.norm(r)*[1,1/20,2/400][k],corr_v=(r@L[0])/np.linalg.norm(r)/np.linalg.norm(L[0]),ortho=np.max(abs(Q.T@Q-np.eye(deg+1))),err=np.max(abs(x@L-Q@Q.T))))
    save(pd.DataFrame(vals),'polinomi.csv')
    s=np.array([.01+.003*t+.002*t*t]);v=moto(s)[0]
    np.testing.assert_allclose(v[[0,2,3]],[.01,.003/20,.004/400],atol=1.e-15)
    a=np.random.default_rng(99).normal(size=(2000,21));u=a@Q;res=a-u@Q.T
    np.testing.assert_allclose((a*a).sum(1),(u*u).sum(1)+(res*res).sum(1),atol=1e-12)
def rumore():
    rng=np.random.default_rng(20261215);out=[]
    for sim in ['iid','drift','shock']:
        W=rng.normal(size=(4500,86))*.01
        if sim=='drift':W+=.001
        if sim=='shock':W[:,-1]*=7
        t=calcola(W,extra=False)
        old=t['prev'].to_numpy();net=t.netta.to_numpy()
        Z=simulate(W)
        for P in [10,21,42]:
            a=fase(Z,P)
            p=np.exp(1j*a['angolo'])
            out.append(dict(null=sim,P=P,n=len(t),mean_cos=p.real.mean(),mean_sin=p.imag.mean(),mean_w=a['peso'].mean(),mean_raw=a['grezza'].mean(),sd_raw=a['grezza'].std(),mean_adj=a['netta'].mean(),sd_adj=a['netta'].std(),q95_abs_adj=np.quantile(abs(a['netta']),.95)))
    save(pd.DataFrame(out),'rumore.csv')
def prefix():
    data=pd.read_csv(O/'segnali.csv.gz',parse_dates=['date'],dtype={'h':str},float_precision='round_trip').query('h=="5"')
    rows=[]
    for m in M:
        days,names,cl,op,vol=dati(m)
        for cut in list(pd.to_datetime(['2024-06-14','2025-06-30']))+[days[days.year==k][0] for k in range(2022,2027)]:
            z=data[(data.market==m)&(data.date<=cut)].copy()
            if z.empty: continue
            n=days.searchsorted(cut,side='right');i=days.get_indexer(z.date);j=names.get_indexer(z.ticker)
            u=take(returns(cl[:n]),i,j)
            alt=cl.copy();alt[n:]=np.where(np.arange(len(cl)-n)[:,None]%2==0,1e9,1.e-6)
            v=take(returns(alt),i,j)
            np.testing.assert_array_equal(u,v)
            f=calcola(u,extra=False)
            k=MAIN+['pura','tangente','inerzia','prev','angolo','trend','V','R','A','J']
            np.testing.assert_allclose(f[k],z[k],atol=2e-12,rtol=0,equal_nan=True)
            rows.append(dict(market=m,cut=cut,n=len(z),err=np.nanmax(abs(f[k].to_numpy()-z[k].to_numpy()))))
    save(pd.DataFrame(rows),'prefissi.csv')
def signcheck():
    x=np.random.default_rng(11).normal(0,.01,(200,86));v=x[:,-24:-3].mean(1)
    y=x[:,-3:].copy();ds=[]
    for signs in product([-1,1],repeat=3):
        x[:,-3:]=v[:,None]+(y-v[:,None])*np.array(signs)
        ds.append(fase(simulate(x),21)['netta'])
    assert np.max(abs(np.mean(ds,0)))<2.e-12
    save(pd.DataFrame([{'n':len(x),'maxabs':np.max(abs(np.mean(ds,0)))}]),'simmetria.csv')
if __name__=='__main__':
    prova_armonica();prove_pol();rumore();signcheck();prefix()
