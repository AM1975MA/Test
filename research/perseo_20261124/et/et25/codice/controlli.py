"""Verifiche indipendenti dirette, casi mal condizionati anche a 48 cifre."""
from punteggi import *
import mpmath as mp
from decimal import Decimal,localcontext
def big(X,t,x0):
    # Momenti a 55 cifre per addizione e prodotto. Poi algebra a 48 cifre.
    mp.mp.dps=48
    with localcontext() as ctx:
        ctx.prec=55
        Z=np.vectorize(Decimal.from_float,otypes=[object])(np.column_stack([X,t,np.ones(len(X))]))
        g=mp.matrix([[mp.mpf(str(a)) for a in v] for v in Z.T@Z])/len(X)
    mu=g[39:40,:39]
    a=g[:39,:39]-mu.T*mu
    s=mp.diag([1/max(mp.sqrt(max(a[k,k],0)),mp.mpf('1e-6')) for k in range(36)]+[1]*3)
    v=s*a*s
    z=(mp.matrix([x0.tolist()])-mu[:,:36])*s[:36,:36]
    C=v[:17,:17];D=v[:17,17:36]
    b=(C+mp.eye(17))**-1*v[:17,36:]
    p=(C+mp.mpf('1e-8')*mp.eye(17))**-1*D
    W=mp.eye(39);W[:17,17:36]=-p;W[:17,36:]=-b
    u=W.T*v*W
    sd=mp.diag([1/max(mp.sqrt(max(u[k,k],0)),mp.mpf('1e-6')) for k in range(17,36)])
    E=sd*u[17:36,17:36]*sd;F=sd*u[17:36,36:]
    r=(z[:,17:]-z[:,:17]*p)*sd
    base=mu[:,36:]+z[:,:17]*b
    out=[base]
    for i,j in [(0,4),(4,11),(11,14),(14,19),(0,19)]:
        out.append(base+r[:,i:j]*(E[i:j,i:j]+(j-i)*mp.eye(j-i))**-1*F[i:j,:])
    out.append(mu[:,36:]+z*(v[:36,:36]+mp.eye(36))**-1*v[:36,36:])
    pp=np.array([list(v) for v in out],float)
    pp[:,0]=np.clip(pp[:,0],.01,.99)
    return pp
def alt(X,t,x0):
    mu=X.mean(0);sd=np.maximum(X.std(0),1e-6)
    Z=(X-mu)/sd;z=(x0-mu)/sd
    y0=t.mean(0);Y=t-y0;n=len(Z)
    def ridge(A,B,lam=1):
        return np.linalg.solve(A.T@A+np.eye(A.shape[1])*lam*n,A.T@B)
    b=ridge(Z[:,:17],Y);base=y0+z[:17]@b
    p=ridge(Z[:,:17],Z[:,17:],1e-8)
    E=Z[:,17:]-Z[:,:17]@p
    dev=np.maximum(E.std(0),1e-6)
    E=E/dev;r=(z[17:]-z[:17]@p)/dev
    out=[base]
    for s in BLOCKS:
        out.append(base+r[s]@ridge(E[:,s],Y-Z[:,:17]@b,E[:,s].shape[1]))
    out.append(y0+z@ridge(Z,Y))
    pp=np.array(out);pp[:,0]=np.clip(pp[:,0],.01,.99)
    return pp
def main():
    report=[];ext=[];rng=np.random.default_rng(20261214)
    allpred=pd.concat([pd.read_csv(x) for x in sorted((RES/'previsioni').glob('*.csv.gz'))],ignore_index=True)
    assert not allpred.duplicated(['market','ticker','date']).any()
    for m in MK:
        a,ix,X=dati25(m);d,names,cl,op=dati(m)
        mo=a['mo'][ix];i=a['i'][ix];j=a['j'][ix]
        month,nx=calendario(d)
        assert np.all((d[i-1]<d[i])&(mo>=0)&(mo<=57))
        for h in HOR:
            now=np.load(DEST/f'{m}_{h}.npz')
            f=now['singolo'];tr=now['train'];ed=now['endtr']
            taken=tr>0
            assert np.all(tr[taken]>=252) and np.all(month[ed[taken]]<3*(mo[taken]//3))
            assert np.all(np.isnan(f[~taken])) and np.isfinite(f[taken]).all()
            worst=0;cnt=0;prefix=0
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
                table=allpred[allpred.market==m].set_index(['ticker','date'])
                tv=table.loc[pd.MultiIndex.from_arrays([names[j[ok]],d[i[ok]].strftime('%Y-%m-%d')])]
                assert len(tv)==len(table)==ok.sum()
                np.testing.assert_allclose(tv[['L_p','G_p','G_r','G_abs']],f[ok][:,[0,5,5,5],[0,0,1,2]],rtol=1.e-8)
                for r,metric in enumerate(['Brier','MSE']):
                    obs=(actual>0) if r==0 else actual
                    tab=pd.DataFrame(dict(j=j,month=mo,score=(f[:,0,r].astype(float)-obs)**2-(f[:,5,r].astype(float)-obs)**2))
                    gain=tab[taken&np.isfinite(actual)].groupby(['j','month']).score.mean().groupby('month').mean().mean()
                    b=pd.read_csv(RES/'bande.csv')
                    ref=b.query("market==@m and contrasto=='GL' and metrica==@metric").delta.iloc[0]
                    np.testing.assert_allclose(gain,ref,rtol=1.e-8)
            for q in Q:
                pos=np.flatnonzero(taken&(mo>=q)&(mo<q+3))
                k=rng.choice(pos)
                jj=j[k];cut=np.flatnonzero(month>=q)[0]
                l,r=np.searchsorted(a['j'],[jj,jj+1])
                z=np.arange(l,r)
                z=z[(a['i'][z]+h<cut)&np.isfinite(y[z])]
                assert len(z)==tr[k] and ed[k]==a['i'][z[-1]]+h
                pp=alt(X[z],targets(y[z]),X[ix[k]])
                err=abs(pp-f[k]).max();worst=max(err,worst);cnt+=pp.size
                np.testing.assert_allclose(pp,f[k],rtol=1.e-6,atol=2.e-8)
                if h==21:
                    obs=cl[:i[k],jj]
                    obs=obs[(obs>0)&np.isfinite(obs+op[:i[k],jj])]
                    ax=np.stack(assi(obs[:,None],False)['N'][:3],-1)
                    x0,y0,z0=ax[[-1,-4,-7],0]
                    np.testing.assert_allclose(np.r_[x0,y0,z0,geo(x0[None],y0[None],z0[None])[0]],X[ix[k],8:],atol=2.e-8,rtol=1.e-8)
                    prefix+=1
            if m=='TR' and h==21:
                for jj,q in [(52,2),(52,3),(576,15),(1416,14),(1807,17)]:
                    pos=np.flatnonzero((j==jj)&(mo>=3*q)&(mo<3*q+3))
                    k=pos[np.argmax(abs(f[pos,2,1]))]
                    cut=np.flatnonzero(month>=3*q)[0]
                    z=np.flatnonzero((a['j']==jj)&(a['i']+h<cut)&np.isfinite(y))
                    pp=big(X[z],targets(y[z]),X[ix[k]])
                    err=abs(pp-f[k]).max()
                    np.testing.assert_allclose(pp,f[k],rtol=2.e-5,atol=1.e-6)
                    ext.append([m,names[jj],q,str(d[i[k]].date()),len(z),pp[2,1],pp[5,1],err])
            report.append([m,h,len(ix),taken.sum(),(taken&np.isfinite(actual)).sum(),cnt,worst,prefix])
        print(m,'ok',flush=True)
    salva(pd.DataFrame(report,columns='market h origini emesse esiti valori_verificati max_err prefissi'.split()),'verifiche.csv')
    salva(pd.DataFrame(ext,columns='market ticker q data n V_r G_r max_err'.split()),'riscontro48.csv')
if __name__=='__main__':main()
