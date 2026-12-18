import sys
sys.path[:0]=['et148','et145']
from learn import *
from assi import assi,lag
P=Path('et149')
def write(x,n):x.to_csv(P/(n+'.csv'),index=False,float_format='%.10g')
def load(m):
    d=dict(np.load(O/(m+'_daily.npz')))
    day=d['day'];dates,names,c,v=raw(m)
    with zipfile.ZipFile(os.environ['PERSEO_Q']) as f:
        op=np.load(io.BytesIO(f.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))['open'].astype(float)
        if m!='USA':
            t,u=[pd.read_csv(f.open('prova/data/'+n+'.csv'),float_precision='round_trip') for n in ('d_variazioni','d_ottobre_locale')]
            a=pd.concat([t,u[u.market.eq('TR')]]).query("market==@m and uso=='scambi'")
            op[dates.get_indexer(pd.to_datetime(a.day)),names.get_indexer(a.ticker)]=a.open.values
    i=dates.get_indexer(day);j=names.get_indexer(d['tick'])
    assert min(i)>=0 and min(j)>=0
    return c[:,j],op[np.ix_(i,j)],i
def build(m):
    d=inputs(m);day=d['day'];T,N=d['mask'].shape
    c,op,i=load(m)
    _,y,ok=target(d,5)
    gain=np.full((T,N),np.nan)
    with np.errstate(divide='ignore',invalid='ignore'):
        gain[:-5]=c[i[5:]]/op[1:-4]-1
    gain[~ok|~np.isfinite(gain)|(gain<=-1)]=np.nan
    feat=np.empty((T,N,6),np.float32)
    for start in range(0,N,72):
        sl=slice(start,start+72);b=c[:,sl]
        g=assi(b,False);x,s,_,jerk=g['N']
        a=lag(x,3);r=lag(s,3)
        omega=np.where(np.hypot(a,r)*np.hypot(x,s)>1e-12,np.arctan2(a*s-r*x,a*x+r*s)/3,np.nan)
        l=np.log(np.where(b>0,b,np.nan));signal=pd.DataFrame(l-lag(l))
        sd=np.maximum(.005,g['sig'])
        va=np.log(np.maximum(.001,signal.rolling(10,min_periods=8).std().values)/sd)
        z=[jerk,omega,va,(l-lag(l,3))/(sd*np.sqrt(3)),(l-lag(l,10))/(sd*np.sqrt(10)),(lag(l,3)-lag(l,8))/(sd*np.sqrt(5))]
        feat[:,sl,:]=np.nan_to_num(np.clip(np.stack(z,axis=2)[i],-3,3),nan=0)
    valid=d['valid']&(d['fam']>=0)
    active=d['mask']*valid
    phases=np.zeros((T,N,4),np.uint16)
    for k,b in enumerate(bits):
        on=(active&b)>0
        count=np.zeros(N,int);known=np.zeros(N,bool)
        for t in range(T):
            new=on[t]&(count==0)
            known[new]=False
            if t>=2:known[new]=valid[t-1,new]&valid[t-2,new]
            count+=on[t]
            count[~valid[t]|(~on[t]&(~on[t-1] if t else True))]=0
            idx=np.flatnonzero(on[t])
            phases[t,idx,np.where(known[idx],np.minimum(3,count[idx]),0)]|=int(b)
    assert np.array_equal(np.bitwise_or.reduce(phases,axis=2),active)
    np.savez_compressed(P/(m+'_panel.npz'),gain=gain.astype('f'),feat=feat,phases=phases)
    print(m,valid.sum(),np.isfinite(gain[valid]).sum(),flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:list(pool.map(build,markets))
