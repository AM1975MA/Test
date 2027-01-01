"""Due scelte con un passato identico. Il differenziale è calcolato sul patrimonio totale."""
import sys
sys.path.insert(0,'g8')
from orizzonti import *
V9=Path('g9');P9=Path('g9priv')
def tab(data,name,priv=False):
    df=pd.DataFrame(data);df.to_csv((P9 if priv else V9)/(name+'.csv'),index=False,float_format='%.12g');return df
def state(y,h):
    dd,age=times(y)
    return np.column_stack([dd[h-1],age[h-1],np.log(y[h-1]/y[np.maximum(0,h-64)])])
def one(e,g,fac):
    m=e['m'];a=load(R/f'{m}_{g}_eventi.npz');x8=load(R/f'{m}_{g}_scenari.npz')
    h=a['h'];ok=h+23<len(e['days']);assert np.all(np.diff(h)>0)
    fast,py,_=cover(e,g,fac);blank=np.full_like(a['swap'],-1)
    mat=np.full((len(h),4,5),np.nan);rq=conditions(a,x8)['RQ']
    full=g=='FULL'
    if full:ref=load(R/f'{m}_conto.npz')
    for s,sc in enumerate(CAL):
        lag=S[sc][0];z,o,_=fast(sc,blank)
        if sc=='c1':x=np.c_[a['x'][:,:13],state(z,h)]
        if full:verify(z,o,ref[sc+'Z'],ref[sc+'Zo'])
        for i in np.flatnonzero(ok):
            t=h[i];b=a['end'][i];k=t+lag;j=k+21
            plan=blank.copy();plan[t:b]=a['swap'][t:b]
            w,wo,cc=fast(sc,plan)
            assert np.array_equal(w[:k+1],z[:k+1])
            assert abs(1e4*np.log(w[t+11]/z[t+11])-x8[sc][i])<1.e-7
            if full and i in [0,len(h)//2]:
                assert o[o['day']<k].tobytes()==wo[wo['day']<k].tobytes()
                py(sc,plan,w,wo)
            D=1.e4*np.log(w[j]/z[j]);gain=z[j]/z[k]-1;C=max(D,0.);B=max(-D,0.)
            E=B if gain>=.10 else 0.
            mat[i,s]=D,C,B-E,E,gain
    np.testing.assert_allclose(mat[:,:,0],mat[:,:,1]-mat[:,:,2]-mat[:,:,3],rtol=0,atol=1.e-9)
    assert np.isfinite(x).all()
    np.savez_compressed(P9/f'{m}_{g}_costi.npz',h=h,ok=ok,mat=mat,x=x,rq=rq)
    rows=[]
    for s,sc in enumerate(CAL):
        mo=np.searchsorted(e['mo'],h,side='right')-1
        for p in (['intero','triennio','ord22','forti'] if full else ['intero']):
            sel=ok&MASK[p][mo];d,c,b,f,gain=mat[sel,s].T
            rows.append(dict(area=m,gruppo=g,scenario=sc,periodo=p,proposte=MASK[p][mo].sum(),mature=len(d),cambio_errato=(c>1.e-7).sum(),
                        rialzo_Z=(gain>=.10).sum(),rialzo_perso=(f>1.e-7).sum(),ordinario_perso=(b>1.e-7).sum(),pari=(abs(d)<=1.e-7).sum(),
                        C_pb=c.mean() if len(d) else np.nan,O_pb=b.mean() if len(d) else np.nan,E_pb=f.mean() if len(d) else np.nan,
                        costo_E_se_positivo_pb=f[f>1.e-7].mean() if (f>1.e-7).any() else np.nan,netto_attesa_pb=d.mean() if len(d) else np.nan))
    return rows
if __name__=='__main__':
    configure();fac=factories();start=time.time();rows=[]
    for m in AREAS:
        e=area(m)
        for g in G:
            rows+=one(e,g,fac)
            if g in ['FULL','05B','10B','15B']:print(m,g,round(time.time()-start,1),flush=True)
    t=tab(rows,'esiti_tutti',True);tab(t[t.gruppo=='FULL'],'esiti')
    tab(t[t.gruppo!='FULL'].groupby(['area','scenario'],as_index=False).agg(casi_med=('mature','median'),eventi_E_med=('rialzo_perso','median'),senza_E=('rialzo_perso',lambda z:(z==0).sum()),C_med=('C_pb','median'),E_med=('E_pb','median'),O_med=('O_pb','median')),'esiti_meta')
