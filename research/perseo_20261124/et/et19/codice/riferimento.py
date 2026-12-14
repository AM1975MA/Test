from ultima import *
def coord(W):
    a=sliding_window_view(W[:,3:],21,axis=-1)
    p=mod(W)[:,:,-23:]
    R=np.full((len(W),10,63),np.nan)
    V=R.copy()
    w=2.**(np.arange(-20,1)/7);w/=w.sum()
    z=-w.copy();z[-1]+=1;z/=np.linalg.norm(z)
    def ev(t):
        shp=t.shape[:-1]
        ar=t.reshape(-1,21)
        x,m=np.unique(z*ar,axis=0,return_inverse=True)
        e=x.sum(1)
        return t@w,(e*abs(e)-proj(x))[m].reshape(shp)
    v,r=ev(a[:,:60])
    V[:,:,:60]=v[:,None,:];R[:,:,:60]=r[:,None,:]
    V[:,:,60:],R[:,:,60:]=ev(sliding_window_view(p,21,axis=-1))
    u,_,_,_=proietta(V,R,21)
    test,_,_,_=proietta(1000*V,1.e-3*R,21)
    np.testing.assert_allclose(u,test,atol=1.e-10,rtol=0)
    d=u[:,0]-u[:,2:].mean(1)
    t=np.arange(-20,1);om=2*np.pi/21
    H=w@np.exp(1j*om*t)
    xx=np.cos(np.arange(-82,1)*om+.4)
    avg=sliding_window_view(xx,21)@w
    uc,_,_,_=proietta(avg[None,:],xx[-63:][None,:],21)
    assert abs(uc[0]*H/abs(H)-1)<1.e-11
    return pd.DataFrame(dict(raw=d.real,imag=d.imag,adjusted=(d*H/abs(H)).real,phase=np.angle(H),scale_error=np.max(abs(u-test),1)))
def main():
    X=pd.read_csv(O/'casi_F.csv.gz',dtype={'h':str},float_precision='round_trip')
    w0=X[K].drop_duplicates()
    out=[]
    for m in M:
        days,names,cl,op,vol=dati(m)
        g=w0[w0.market==m].copy().reset_index(drop=True)
        W=take(returns(cl),days.get_indexer(pd.to_datetime(g.date)),names.get_indexer(g.ticker))
        modes=np.full((len(W),3),np.nan)
        for ix,b in gruppi(np.isfinite(W[:,-21:])):
            q=polinomio(b.tobytes(),2)[0]
            modes[ix]=W[ix,-21:][:,b]@q
        g[['q0','q1','q2']]=modes
        full=np.isfinite(W[:,3:]).all(1)
        d=coord(W[full])
        d.index=g.index[full]
        out.append(g.join(d))
    x=X.merge(pd.concat(out),on=K,validate='m:1')
    np.testing.assert_array_equal(np.sign(x.q0),np.sign(x.trend))
    y=x[x.raw.notna()]
    np.testing.assert_allclose(y.raw,y.exp7_D_pura,atol=1e-10,rtol=0)
    print(y.groupby(['scope','market','h']).size())
    x['inv']=x.trend*x.ret<0;x['up']=x.ret>0;x['no_slow']=x['cont']&~x.slow
    x['frenata']=x.decel;x['inversione']=x.inv
    x['neg']=-x.exp7_D_pura
    save(x[K+['scope','h','mo','q0','q1','q2','exp7_D_pura','raw','imag','adjusted','phase','scale_error','frenata','inversione','no_slow']],'assi_G.csv.gz')
    out=[];tabs=[];octs=[]
    for scope,g in x.groupby('scope'):
        parts=[];arr=[]
        for (m,h),p in g.groupby(['market','h']):
            for metric in ['frenata','inversione','no_slow','slow']:
                tt,z,ms=stats(p,['neg'],metric)
                parts.append(tt.assign(scope=scope,market=m,h=h));arr.append(z)
            for tag,sub in [('tutte',p),('complete',p[p.raw.notna()])]:
                if not len(sub):continue
                for field in (['raw','adjusted'] if tag=='complete' else ['exp7_D_pura']):
                    a=sub[field]>0
                    tabs.append(dict(scope=scope,market=m,h=h,sample=tag,field=field,n=len(sub),npos=a.sum(),nneg=(~a).sum(),changes=((sub.exp7_D_pura>0)!=a).sum(),delta=sub['cont'][a].mean()-sub['cont'][~a].mean(),hit=(sub.trend*sub.ret*sub[field]>0).sum()))
            for dim in [2,3,4]:
                axes=['q0','exp7_D_pura','q1','q2'][:dim]
                signs=np.sign(p[axes].to_numpy())
                codes=[''.join('+' if s>0 else '-' if s<0 else '0' for s in row) for row in signs]
                for code,s in p.groupby(codes):
                    octs.append(dict(scope=scope,dim=dim,market=m,h=h,code=code,n=len(s),months=s.mo.nunique(),continued=s['cont'].sum(),up=s.up.sum(),braked=s.decel.sum(),reversed=s.inv.sum()))
        t=pd.concat(parts,ignore_index=True);a=np.concatenate(arr,axis=1)
        for b in [6,3,12]:out.append(ci(t,boot(t,a,b),b,'G'))
    save(pd.concat(out),'bande_G.csv')
    save(pd.DataFrame(octs),'regioni_G.csv')
    save(pd.DataFrame(tabs),'ritardo_G.csv')
    print(pd.DataFrame(tabs).query("scope=='Piano' and h=='M'").to_string(index=False))
    print(pd.concat(out).query("scope=='Piano' and h=='M' and block==6 and metric=='frenata'").to_string(index=False))
    print(pd.DataFrame(octs).query("scope=='Piano' and h=='M'").groupby(['dim','market']).n.agg(['min','median','max','count']))
if __name__=='__main__':main()
