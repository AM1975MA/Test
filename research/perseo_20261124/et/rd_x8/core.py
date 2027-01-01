"""X8. Esecuzione dalla cartella tmp8. Solo informazioni disponibili a t per la scelta."""
from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib
sys.path[:0]=['tc09','x7']
import conto as tc
from panel import features
from scipy.stats import rankdata
from scipy.sparse.csgraph import connected_components
P=Path('../private8');O=Path('../x8/out')
P.mkdir(exist_ok=True);O.mkdir(exist_ok=True)
assert __debug__
def save(rows,k):
    pd.DataFrame(rows).to_csv(O/(k+'.csv'),index=False,float_format='%.12g')
def keep(path,a,h):
    return pd.read_parquet(f'replica6/privati6/{a}_{h}{path}.parquet',columns=(('data j adv valido alto anno mom21' if not path else 'data j valido alto freq mom beta vol').split()))
def ranks(m,h,dt):
    # Nessuna colonna di rendimento futuro o di ammissibilità ex post.
    a,b=keep('',m,h),keep('_b',m,h)
    assert a[['data','j','alto','valido']].equals(b[['data','j','alto','valido']])
    a=a.join(b[['freq','mom','beta','vol']])
    dates=pd.read_parquet(f'replica6/privati6/{m}_giorni_b.parquet',columns=[]).index
    f=features(a,dates)
    pred=pd.read_parquet(f'private7/pred_{m}_{h}.parquet')
    assert not pred.duplicated(['data','j']).any() and np.isfinite(pred[list('ABCD')]).all().all()
    z=pd.DataFrame(index=dt)
    z['n']=pd.Series(f['w'].sum(1),index=dates)
    z['ampia']=pd.Series(f['states'][:,0],index=dates)
    z['attivo']=pd.Series(f['varia']&np.isfinite(f['states'][:,0]),index=dates).reindex(dt,fill_value=False)
    z['modelli']=dt.isin(pred.data)
    sel=(dates.isin(dt)&f['varia']&np.isfinite(f['states'][:,0]))
    ii,jj=np.where(sel[:,None]&f['w'])
    tab=pd.DataFrame(dict(data=dates[ii],j=f['ids'][ii,jj].astype(int),F=f['x'][ii,jj,3],M=f['x'][ii,jj,0]))
    tab['U']=.5*(tab.F+tab.M)
    tab['R']=np.where(f['states'][ii,0]>0,tab.F,tab.M)
    # Conferma della scelta con ordinamento diretto su dati originari.
    for name in ['F','M','U','R']:
        t=top(tab,name)
        for k in (0,1):z[name+str(k)]=t[k]
    for name in 'ABCD':
        t=top(pred,name)
        for k in (0,1):z[name+str(k)]=t[k]
    for k in ['F','M','U','R','A','B','C','D']:
        assert np.array_equal(z[k+'0'].notna(),z['attivo' if k in 'FMUR' else 'modelli'])
    v=a[a.valido&a.data.isin(dt)].copy()
    broad=v.mom21.gt(0).groupby(v.data).mean()
    assert v.mom21.notna().all()
    np.testing.assert_array_equal(z.loc[broad.index,'ampia'],(broad>.5).astype(float))
    u=v[v.alto&np.isfinite(v[['anno','freq','mom','beta','vol']]).all(axis=1)]
    for src,k in [('freq','F'),('mom','M')]:
        t=top(u[u.data.isin(z.index[z.attivo])],src)
        np.testing.assert_array_equal(z.loc[t.index,[k+'0',k+'1']],t)
    return z
def top(tab,k):
    t=tab.sort_values(['data',k,'j'],ascending=[True,False,True]).groupby('data').head(2).copy()
    t['r']=t.groupby('data').cumcount()
    return t.pivot(index='data',columns='r',values='j')
def tr_aux(dt,names):
    """X8T, controllo ausiliario sull'universo a un anno. Nessun input da X5."""
    with np.load('data/fonte/conto_TR/assi.npz') as a:
        np.testing.assert_array_equal(a['names'],names);np.testing.assert_array_equal(a['dates'],dt)
    with np.load('data/fonte/conto_TR/barre.npz') as b:
        o,l,hi,c,v,div,sp,obs=np.moveaxis(b['raw'],2,0)
        assert np.all((sp==1)|~np.isfinite(sp))
    valid=(obs==1)&(o>0)&(c>0)&(hi>=l)&(l>0)&(v>0)&(o<=hi*1.00001)&(o>=l*.99999)&(c<=hi*1.00001)&(c>=l*.99999)
    c=np.where(valid,c,np.nan);div=np.nan_to_num(div)
    ar=pd.DataFrame(np.where(valid,v*c,0)).rolling(21).mean().to_numpy()
    r=(c+div)/np.roll(c,1,axis=0)-1;r[0]=np.nan
    cash=div.cumsum(0)
    u=pd.read_csv('data/fonte/W17/privato/universo.csv').query("market=='TR'").set_index('ticker').loc[names]
    assert u.ammesso.all() and u.gruppo17.notna().all()
    after=pd.to_datetime(u.listing,errors='coerce').to_numpy()
    gr=pd.factorize(u.gruppo17)[0]
    z=pd.DataFrame(index=dt,columns=['n','ampia','attivo','modelli']+[s+str(i) for s in 'FMUR' for i in [0,1]])
    z['attivo']=False;z['modelli']=False
    count=pd.DataFrame(np.isfinite(r)).rolling(252).sum().to_numpy()
    for t in range(252,len(dt)):
        sel=np.flatnonzero((ar[t]>=1e6)&(count[t]==252)&(np.isnat(after)|(dt[t].to_datetime64()>=after)))
        if len(sel)<10:continue
        def lead(ids,g):
            i=np.lexsort((ids,-ar[t,ids],g));return ids[i[np.r_[True,np.diff(g[i])!=0]]]
        j=lead(sel,gr[sel]);block=r[t-62:t+1,j]
        ok=np.ptp(block,0)>0;j=j[ok];block=block[:,ok]
        if len(j)<10:continue
        x=block-block.mean(0);x/=np.linalg.norm(x,axis=0)
        lab=connected_components(x.T@x>.98,directed=False)[1]
        j=lead(j,lab);z.loc[dt[t],'n']=len(j)
        if len(j)<10:continue
        def ret(a,b):return (c[b,j]+cash[b,j]-cash[a,j])/c[a,j]-1
        mom=ret(t-252,t-21);freq=np.sign(r[t-251:t-20,j]).mean(0)
        wide=(np.expm1(np.log1p(r[t-20:t+1,j]).sum(0))>0).mean()>.5
        if np.ptp(mom)==0 or np.ptp(freq)==0:continue
        std=lambda a:(rankdata(a)-rankdata(a).mean())/rankdata(a).std()
        z.loc[dt[t],['attivo','ampia']]=[True,int(wide)]
        for tag,sc in dict(F=freq,M=mom,U=std(freq)+std(mom),R=freq if wide else mom).items():
            z.loc[dt[t],[tag+'0',tag+'1']]=j[np.lexsort((j,-sc))[:2]]
    for col in z:
        if col not in ['attivo','modelli']:z[col]=pd.to_numeric(z[col])
    return z
def plan(z,ids,w,h,phase,k,anchor=0):
    a=ids.copy();f=np.zeros(len(ids),bool)
    sel=np.arange(anchor+phase,len(ids)-2,h)
    pairs=z[[k[0]+'0',k[0]+'1']].to_numpy(dtype=float)
    for t in sel:
        v=pairs[t]
        if not np.isfinite(v).all():continue
        assert v[0]!=v[1]
        b=min(t+h,len(ids));s=slice(t,b)
        if k.endswith('2'):
            a[s,1]=np.where(w[s,1]>0,np.where(v[0]==ids[s,0],v[1],v[0]),ids[s,1])
            f[s]=w[s,1]>0
        else:
            a[s]=np.where(w[s]>0,v,ids[s]);f[s]=w[s].sum(1)>0
    return a,f
def check(m):
    e,dt,ix,names,ids,w,q,run=tc.markets(m)
    fx=tc.rates(m,dt);cap=round(10000*fx[0],2);rows=[];cover=[]
    with np.load(f'p09/{m}_conti.npz') as b:
        np.testing.assert_array_equal(fx,b['fx2020'])
        for h in (5,21):
            z=ranks(m,h,dt);z.to_parquet(P/f'seg_{m}_{h}.parquet')
            for k in ['attivo','modelli']:
                valid=z[k]
                cover.append(dict(area=m,H=h,gruppo=k,prima=dt[valid][0].date(),ultima=dt[valid][-1].date(),date=valid.sum(),
                  n_22_24=valid[dt.year.isin([2022,2023,2024])].sum(),n_22_23=valid[dt.year.isin([2022,2023])].sum()))
            # Un taglio non cambia i nomi già decisi anche nel ciclo aperto.
            for k in ['R','R2','F','A','B']:
                t=len(dt)-90
                whole=plan(z,ids,w,h,0,k)[0]
                early=plan(z.iloc[:t],ids[:t],w[:t],h,0,k)[0]
                np.testing.assert_array_equal(early[:-2],whole[:t-2])
        full=plan(z,ids,w,21,0,'F',anchor=ix)[0]
        with np.load(f'p09/{m}_piani.npz') as old:
            np.testing.assert_array_equal(full,old['PC'])
        for sc in tc.S:
            for k in ['Z','I150','PC']:
                y,o,*_=run(full if k=='PC' else ids,sc,'I150' if k=='I150' else 'Z',0,cap)
                tok='2020_'+sc+'_'+k
                np.testing.assert_array_equal(y,b[tok]);np.testing.assert_array_equal(o,b[tok+'_ordini'])
                err,mc,_=tc.audit(e,o,0,y,sc,cap)
                rows.append(dict(area=m,scenario=sc,metodo=k,sedute=len(y),ordini=len(o),scarto_nav=abs(y-b[tok]).max(),scarto_contabile=err))
    if m=='TR':
        z=tr_aux(dt,names);z.to_parquet(P/'seg_T.parquet');v=z.attivo
        cover.append(dict(area='TR',H=0,gruppo='X8T',prima=dt[v][0].date(),ultima=dt[v][-1].date(),date=v.sum(),
              n_22_24=v[dt.year.isin([2022,2023,2024])].sum(),n_22_23=v[dt.year.isin([2022,2023])].sum()))
    return rows,cover
if __name__=='__main__':
    rows=[];coverage=[]
    for m in ['USA','EU','TR']:
        x,y=check(m);rows+=x;coverage+=y
        print(m,len(x),'ok',flush=True)
    save(rows,'audit');save(coverage,'copertura')
    print(pd.DataFrame(coverage).to_string(index=False))
