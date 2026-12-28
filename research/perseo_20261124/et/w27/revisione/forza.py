"""Verifica W27B. Usa solo il risolutore del controllo SVD, non il motore da verificare."""
import stime as audit
from stime import np,pd,PATH,KEY,mp,L
VAR=['B','BF','L','LF','LP','LR']
# Colonne m21, vol, m63, f21, f63, media21, media63, rank21, rank63.
audit.COLUMNS=[np.array(col) for col in [[0,1],[0,1,3,4],[0,1,2],[0,1,2,3,4],[0,1,2,5,6],[0,1,2,7,8]]]
M=np.arange(len(VAR))
def fields(d,s):
    # Il pannello è rettangolarizzato solo in memoria per ottenere i ranghi dei pari.
    z=d[['m21','vol','m63']].values
    T=d.t.values
    names,ids=np.unique(d.settore,return_inverse=True)
    X=np.full((len(T),9),np.nan);X[:,:3]=z
    skip=np.where(names==s)[0][0]
    for j,k in enumerate([0,2]):
        panel=np.full((58,len(names)),np.nan)
        panel[T,ids]=z[:,k]
        peers=panel.copy()
        peers[:,skip]=np.nan
        # Ogni serie è confrontata con tutti i settori validi, tranne sé stessa e s.
        for u in range(len(names)):
            values=np.delete(peers,u,axis=1)
            rows=ids==u
            n=np.isfinite(values).sum(axis=1)
            n=np.where(n,n,np.nan)
            subtotal=np.nansum(values,axis=1)/n
            X[rows,5+j]=subtotal[T[rows]]
        X[:,3+j]=X[:,k]-X[:,5+j]
        for t,arr in enumerate(peers):
            pool=np.sort(arr[np.isfinite(arr)])
            pos=np.flatnonzero((T==t)&np.isfinite(X[:,k]))
            v=X[pos,k]
            # Rango medio tra gli altri. Una linea non esclusa appartiene a pool.
            own=(ids[pos]!=skip).astype(int);n=len(pool)-own
            left=pool.searchsorted(v,'left');right=pool.searchsorted(v,'right')
            X[pos,7+j]=(left+right-own)/(2*np.where(n,n,np.nan))
    return X

def run(item):
    (area,g),d=item
    date=lambda name:d[name].to_numpy(dtype='datetime64[D]').astype(int)
    tm=d.t.values;sec=d.settore.values;dip=d.m21.values<0
    cut=date('taglio')
    result=[]
    for s in np.unique(sec[(tm>=24)&dip]):
        X=fields(d,s)
        for hr,ret,stop in [('mese','y','fine'),('5s','y5','fine5')]:
            end=date(stop)
            known=(sec!=s)&dip&np.isfinite(d[ret].values)
            outcome=(d[ret].values>0).astype(float)
            inner=[]
            for j in np.unique(tm[dip]):
                now=tm==j;asof=cut[now][0]
                fit=known&(end<=asof)
                if np.unique(tm[fit]).size<8 or np.unique(outcome[fit]).size!=2:continue
                val=known&now
                ext=(sec==s)&dip&now&(j>=24)
                if not val.any() and not ext.any():continue
                assert not (sec[fit|val]==s).any() and tm[fit].max()<j
                z=np.r_[np.flatnonzero(val),np.flatnonzero(ext)]
                p=audit.ridge(X[fit],outcome[fit],X[z])
                if ext.any():
                    assert ext.sum()==1
                    prev=[row for row in inner if row[1]<=asof][-6:]
                    if len(prev)==6:
                        loss=np.mean([row[2] for row in prev],axis=0)
                        pick=loss.argmin(1)
                        result.append([area,g,j,s,hr,outcome[fit].mean(),fit.sum(),end[fit].max(),
                                       *[row[0] for row in prev],*p[-1,M,pick],*L[pick],*loss.ravel()])
                if val.any():
                    inner.append([j,end[val].max(),np.mean((p[:val.sum()]-outcome[val,None,None])**2,axis=0)])
    return result

PROBS=['p'+str(i) for i in M];LAM=['l'+str(i) for i in M]
LOSS=[f'brier_{i}_{l}' for i in M for l in L]
V=['v'+str(i) for i in range(6)]
def compute():
    df=pd.read_csv(PATH/'pannello.csv.gz',float_precision='round_trip')
    assert df.groupby(['area','g']).ngroups==93 and not df.duplicated(KEY[:-1]).any()
    with mp.Pool(3) as pool:
        out=[r for rows in pool.imap(run,df.groupby(['area','g'])) for r in rows]
    return pd.DataFrame(out,columns=KEY+['freq','n','last']+V+PROBS+LAM+LOSS).set_index(KEY).sort_index()

def verify(a):
    def read(name):
        return pd.read_csv(PATH/(name+'.csv.gz'),float_precision='round_trip').set_index(KEY).sort_index()
    b=read('stime_B')
    c=read('tarature_B')
    old=read('stime')
    for table in (b,c,old):
        assert table.index.is_unique and a.index.equals(table.index)
    assert read('omessi_B').index.equals(read('omessi').index)
    np.testing.assert_equal(a[V].values,c[V].values)
    np.testing.assert_equal(a[['freq','n']+LAM].values,b[['freq','n']+LAM].values)
    np.testing.assert_equal(a['last'].values,b.maturazione.to_numpy(dtype='datetime64[D]').astype(int))
    np.testing.assert_equal(a[['l0','l1']].values,old[['l0','l2']].values)
    np.testing.assert_allclose(a[['p0','p1']].values,old[['p0','p2']].values,atol=1.e-10,rtol=0.)
    prob=a[PROBS].values
    data=pd.DataFrame(index=a.index)
    data['err_prob']=np.max(np.abs(prob-b[PROBS].values),axis=1)
    data['err_loss']=np.max(np.abs(a[LOSS].values-c[LOSS].values),axis=1)
    data['err_segno']=np.sum((prob>=.5)!=(b[PROBS].values>=.5),axis=1)
    data['insieme']=np.where(data.index.get_level_values('g')=='FULL','intero','panieri')
    data['n']=len(PROBS)
    data['r']=np.where(data.index.get_level_values('orizzonte')=='mese',b.y,b.y5)
    summaries=data.groupby(['area','orizzonte','insieme']).agg(casi=('n','size'),valutabili=('r','count'),stime=('n','sum'),
                   max_errore_p=('err_prob','max'),max_errore_brier_interno=('err_loss','max'),segni_discordi=('err_segno','sum'))
    print(summaries.to_string())
    assert data.err_prob.max()<1.e-10 and data.err_loss.max()<1.e-10 and data.err_segno.sum()==0
    summaries.to_csv('W27/revisione/forza.csv',float_format='%.1e')
    err=(prob-(data.r.values>0)[:,None])**2
    vars=['livello','scarti','altri','percentili']
    data[vars]=err[:,[0,2,2,2]]-err[:,[2,3,4,5]]
    z=data[data.r.notna()].groupby(['area','orizzonte','insieme','t','g'])[vars].mean().groupby(level=[0,1,2,3]).mean()
    full=z.groupby(level=[0,1,2]).mean()
    pre=z[z.index.get_level_values('t')<48].groupby(level=[0,1,2]).mean()
    print('Tutti i mesi');print(full.to_string());print('Fino al 2025');print(pre.to_string())
    ref=pd.read_csv('W27/riepiloghi/sintesi_B.csv').set_index(['area','orizzonte','insieme','periodo'])
    for period,values in [('totale',full),('pre26',pre)]:
        other=ref.xs(period,level='periodo').reindex(values.index)[vars]
        np.testing.assert_allclose(values,other,atol=1.e-11,rtol=0.)
    history=z.xs('panieri',level='insieme').unstack([0,1]).reindex(range(24,58))
    a=history.to_numpy()
    obs=np.nanmean(a,axis=0)
    gen=np.random.default_rng(2782)
    draws=[]
    for _ in range(100):
        starts=gen.integers(0,34,size=(100,6,1))
        idx=((starts+np.arange(6))%34).reshape(100,36)[:,:34]
        draws.extend(np.nanmean(a[idx],axis=1))
    draws=np.array(draws);assert draws.shape==(10000,24) and np.isfinite(draws).all()
    sd=draws.std(axis=0,ddof=1)
    crit=np.quantile(np.max(np.abs((draws-obs)/sd),axis=1),.95)
    print('Soglia di controllo',crit)
    tab=pd.DataFrame({'media':obs,'inf':obs-crit*sd,'sup':obs+crit*sd},index=history.columns)
    print(tab.to_string())

if __name__=='__main__':
    verify(compute())
