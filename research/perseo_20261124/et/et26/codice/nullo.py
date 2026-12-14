from base import *
from assi import assi
lib=ctypes.CDLL(str(OUT/'sim.so'))
lib.run.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*3
lib.run.restype=None
rep=500
ab=['VR','VA','RV','RA','AV','AR','Vf','Rf','Af']
dates=pd.date_range('2004-01-01','2026-11-02')
signs=np.ones((rep,len(dates)),np.int8)
signs[1:]=np.random.default_rng(20261215).integers(0,2,size=(rep-1,len(dates)),dtype='i1')*2-1
allm=[];lines=[];check=[];series=[]
for m in MK:
    d,nm,c=raw(m);rd=dates.get_indexer(d);assert min(rd)>=0
    agg=np.zeros((rep,9,21));tot=0
    for j,ticker in enumerate(nm):
        ix=np.flatnonzero(np.isfinite(c[:,j]))
        l=max(0,d[ix].searchsorted('2022-01-01')-189)
        ix=ix[l:]
        first=max(189,d[ix].searchsorted('2022-01-01'))
        n=len(ix);N=n-21-first
        series.append([m,ticker,max(0,N),int(N>=252)])
        if N<252:continue
        assert d[ix[-22]]<pd.Timestamp('2026-11-01')
        dx=np.diff(np.log(c[ix,j]),prepend=np.log(c[ix[0],j])).astype('d')
        sg=np.ascontiguousarray(signs[:,rd[ix]])
        rs=np.empty((rep,9,21))
        lib.run(rep,n,first,dx.ctypes.data,sg.ctypes.data,rs.ctypes.data)
        assert np.isfinite(rs).all(),(m,ticker)
        if tot%100==0 or tot<3:
            for k in (0,1,499):
                p=np.cumsum(dx*sg[k]);aa=assi(np.exp(p[:,None]),False)['N']
                inputs=dict(zip('VRA',[w[:,0] for w in aa]))
                I=np.arange(first,n-21);err=0
                for a,pair in enumerate(ab):
                    for h in (1,5,7,21):
                        f=p[I+h]-p[I] if pair[1]=='f' else inputs[pair[1]][I+h]
                        rho=np.corrcoef(inputs[pair[0]][I],f)[0,1]
                        err=max(err,abs(rho-rs[k,a,h-1]))
                assert err<1.e-7,(m,ticker,k,err)
                check.append([m,ticker,k,err])
        agg+=rs;tot+=1
        best=np.argmax(abs(rs[0]),axis=1)
        sel=rs[:,np.arange(9),best];mx=abs(rs).max(2)
        null=rs[1:].mean(0);lag0=np.argmax(abs(null),axis=1)
        peak95=np.quantile(mx[1:],.95,axis=0)
        for a,pair in enumerate(ab):
            lines.append([m,ticker,N,pair,best[a]+1,sel[0,a],null[a,best[a]],lag0[a]+1,null[a,lag0[a]],peak95[a],(mx[:,a]>=mx[0,a]).mean()])
        if tot%200==0:print(m,tot,flush=True)
    allm.append(agg/tot);print(m,tot,flush=True)
v=np.stack(allm,axis=1)
np.save(OUT/'sim.npy',v)
mu=v.mean(0);sd=v.std(0,ddof=1);z=abs((v-mu)/sd);maxz=z.max((1,2,3))
p=(maxz[:,None,None,None]>=z[0]).mean(0);crit=np.quantile(maxz,.95,method='higher')
center=v[1:].mean(0);rows=[];peaks=[]
for i,m in enumerate(MK):
    for j,pair in enumerate(ab):
        x=v[0,i,j];y=center[i,j];u=abs(x).argmax();w=abs(y).argmax()
        peaks.append([m,pair,u+1,x[u],y[u],w+1,y[w],p[i,j,u],p[i,j].min(),sum(p[i,j]<=.05)])
        for k in range(21):
            rows.append([m,pair,k+1,x[k],y[k],mu[i,j,k]-crit*sd[i,j,k],mu[i,j,k]+crit*sd[i,j,k],p[i,j,k]])
for name,r,cols in [('nulli',rows,'market pair lag reale nullo inf sup p_max'),('picchi',peaks,'market pair lag rho nullo_stesso_lag lag_nullo rho_nullo p_picco p_min significativi'),('strumenti_nulli',lines,'market ticker n pair lag rho nullo_stesso_lag lag_nullo rho_nullo picco_assoluto_95 p_grezzo'),('replica_nulli',check,'market ticker replica errore_max'),('copertura',series,'market ticker origini usato')]:
    save(pd.DataFrame(r,columns=cols.split()),RES/(name+('.csv.gz' if name=='strumenti_nulli' else '.csv')))
