"""ET131 · L04. Fit to prior discordant pairs only. No allocation layer is called."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys, hashlib, gzip, glob
from scipy.special import expit, logit
from scipy.optimize import minimize
sys.path.insert(0,'et126')
from build import data, many, rd, ID, M, key, annual_key
L=Path('et131/lock');O=Path('et131/out')
L.mkdir(exist_ok=True);O.mkdir(exist_ok=True)
feat=['r5','r16','r42','persist','accel','intra']
def save(t,p):
    pd.DataFrame(t).to_csv(p,index=False,float_format='%.17g')
def digest(x):
    return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def panel():
    a=many('et119/out/forecast_*.gz')
    a['row']=np.arange(len(a))
    b=np.concatenate([np.load(x,allow_pickle=False) for x in sorted(Path('et122/out').glob('pred*.npy'))])
    assert len(a)==120814 and a.ok.sum()==len(b) and not a.duplicated(ID).any()
    a.loc[a.ok,['lv','N','noA']]=b[:,[0,3,4]]
    a['A']=a.p+a.down
    a['O']=a.sign
    a['V']=a.pvol/a.A
    a['neutral']=.5
    a['cut']=a.date.map(annual_key)
    opt=rd('et130/lock/scelte.csv').query("layer=='L04'")
    assert len(opt)==174 and (opt['last'].fillna('')<opt.cut).all()
    a=a.merge(opt[key+['selected']],on=key,how='left',validate='m:1')
    assert set(a.selected)==set(['N','O','N0','O0','neutral'])
    a['E']=np.select([a.selected.eq(k) for k in ['N','O','N0','O0','neutral']],
             [a.N,a.O,.5*a.N+.25,.5*a.O+.25,.5],default=np.nan)
    w=rd('et130/lock/scelte.csv').query("layer=='L03'")
    assert (w['last'].fillna('')<w.cut).all()
    a=a.merge(w[key+['selected']].rename(columns={'selected':'lambda'}),on=key,how='left',validate='m:1')
    corr=rd('et130/lock/residui.csv').set_index(['market','cut'])
    idx=corr.index.get_indexer(pd.MultiIndex.from_frame(a[['market','cut']]))
    assert idx.min()>=0 and np.array_equal(a.row,np.arange(len(a)))
    a['A130']=np.clip(a.A+a['lambda'].astype(float)*corr.to_numpy()[idx,np.minimum(9,(10*a.A.fillna(0)).astype(int))],0,1)
    assert np.isfinite(a.loc[a.ok,['A','A130','N','O','E','V','lv','noA']]).all().all()
    return a
def history():
    return many('et119/out/outcome_*.gz')
def design(s,d):
    k=pd.DatetimeIndex(d['dates']).get_loc(s.date.iloc[0])
    names=pd.Index(d['names']).get_indexer(s.ticker)
    assert names.min()>=0 and k>=64 and str(pd.Timestamp(d['dates'][k-1]).date())<s.date.iloc[0]
    x=d['close'][k-64:k,names];op=d['open'][k-63:k,names]
    close=np.log(np.where(x>0,x,np.nan)); op=np.log(np.where(op>0,op,np.nan))
    reps=s.rep.to_numpy();use=s.ok.to_numpy()
    def relative(r):
        part=r[:,reps]
        med=np.nanmedian(part,axis=1)
        med[np.isfinite(part).sum(1)<10]=np.nan
        return (r-med[:,None])[:,use]
    ret=relative(np.diff(close,axis=0))
    assert (np.isfinite(ret).sum(0)>=42).all() and (np.isfinite(ret[-21:]).sum(0)>=14).all()
    vol=np.exp(s.lv.to_numpy()[use])
    np.testing.assert_allclose(np.maximum(1e-6,np.nanstd(ret,axis=0,ddof=1)),vol,rtol=1e-10,atol=1e-12)
    z=[np.nansum(a,axis=0)/(vol*np.sqrt(len(a))) for a in [ret[-5:],ret[-21:-5],ret[:-21]]]
    blocks=ret.reshape(3,21,-1)
    miss=(np.isfinite(blocks).sum(1)<14).any(0)
    b=np.nansum(blocks,1)
    z.extend([np.where(miss,0,np.sign(b).mean(0)),np.where(miss,0,(b[2]-b[0])/(vol*np.sqrt(42)))])
    sr=(relative(close[1:]-op)-relative(op-close[:-1]))[-21:]
    short=np.isfinite(sr).sum(0)<14
    z.append(np.where(short,0,np.nansum(sr,0)/(vol*np.sqrt(21))))
    u=np.clip(np.stack(z,axis=1),-3.,3.)
    c=np.c_[np.ones(len(u)),s.lv.to_numpy()[use],s.A.to_numpy()[use]]
    res=u-c@np.linalg.lstsq(c,u,rcond=None)[0]
    assert np.max(abs(c.T@res))/len(res)<1e-8
    scale=res.std(0)
    X=np.clip((res-res.mean(0))/np.where(scale>1e-10,scale,1.),-3.,3.)
    assert np.isfinite(X).all()
    return X,dict(prev=str(pd.Timestamp(d['dates'][k-1]).date()),miss_block=miss.sum(),miss_intra=short.sum(),xhash=digest(X.round(10)))
def disjoint(i,j,a,labels):
    lv=a.lv.to_numpy();p=a.A.to_numpy()
    dist=((lv[i]-lv[j])/np.log(1.05))**2+((p[i]-p[j])/.01)**2
    chosen=[];seen=set()
    for k in np.lexsort((j,i,dist)):
        u,v=labels[i[k]],labels[j[k]]
        if u not in seen and v not in seen:
            chosen.append(k);seen.update([u,v])
    return np.array(chosen,int)
def pairs(a):
    lv=a.lv.to_numpy();p=a.A.to_numpy();f=a.family_id.to_numpy()
    # Enumerate unordered eligible pairs before using any return labels.
    i,j=np.triu_indices(len(a),1)
    v=abs(lv[i]-lv[j]);ok=(f[i]!=f[j])&(v<=np.log1p(.10))&(abs(p[i]-p[j])<=.02)
    i,j=i[ok],j[ok]
    dp=abs(p[i]-p[j]); v=v[ok]
    tight=(v<=np.log1p(.02))&(dp<=.005)
    main=(v<=np.log1p(.05))&(dp<=.01)
    out={'wide':(i,j),'tight':(i[tight],j[tight])}
    i,j=i[main],j[main];out['main']=i,j
    m=a.rep.to_numpy()[i]&a.rep.to_numpy()[j]
    out['reps']=i[m],j[m]
    pp=a.A130.to_numpy()
    m=abs(pp[i]-pp[j])<=.01
    out['L03both']=i[m],j[m]
    m=disjoint(i,j,a,f)
    out['blind']=i[m],j[m]
    return out
def orient(i,j,tag):
    b=tag[i]*tag[j]==-1
    return np.where(tag[i[b]]==1,i[b],j[b]),np.where(tag[i[b]]==1,j[b],i[b])
def fit(hist,offset):
    if len(hist)<6:return np.zeros(6)
    dx=np.concatenate([t[1] for t in hist])
    dh=np.concatenate([t[2] for t in hist])*offset
    w=np.concatenate([np.full(len(t[1]),1/(len(hist)*len(t[1]))) for t in hist])
    assert abs(w.sum()-1)<1e-12
    def objective(b):
        v=dh+dx@b
        return w@np.logaddexp(0.,-v)+.5*b@b, b-dx.T@(w*expit(-v))
    r=minimize(objective,np.zeros(6),jac=True,method='BFGS',options={'gtol':1e-10})
    assert np.linalg.norm(r.jac)<1.e-7
    return r.x
def writeprob(t):
    assert not t.row.duplicated().any()
    # Derived forecasts only. No original prices, volume or security identifiers.
    for k,sub in enumerate(np.array_split(np.arange(len(t)),12)):
        b=t.iloc[sub].to_csv(index=False,float_format='%.17g').encode()
        z=gzip.compress(b,mtime=0)
        assert len(z)<310000
        (L/f'prob_{k:02d}.csv.gz').write_bytes(z)
def freeze():
    a=panel();result=[];records=[];fits=[];matches=[]
    # Only mature rows are consulted in the training loop.
    labels=history()
    assert a[ID].equals(labels[ID])
    for m in M:
        d=data(m);available=[];past=[]
        for q,tr in a[a.market==m].groupby('cut',sort=True):
            carry=[]
            for dt,row,x,h,i,j in available:
                t=labels.iloc[row]
                if not (t.complete.all() and t.end.nunique()==1 and t.end.iloc[0]<q):
                    carry.append((dt,row,x,h,i,j));continue
                end=t.end.iloc[0]
                assert dt<end<q
                tag=t.up.to_numpy().astype(int)-t.dn.to_numpy().astype(int)
                assert np.all(t.valid.to_numpy()[tag!=0])
                u,v=orient(i,j,tag)
                if len(u):past.append((end,x[u]-x[v],h[u]-h[v]))
            available=carry
            assert all(p[0]<q for p in past)
            coef={}
            for name,offset in [('P',1),('D',0)]:
                coef[name]=fit(past,offset)
                fits.append(dict(market=m,cut=q,model=name,last=max([t[0] for t in past],default=''),months=len(past),
                                 pairs=sum(len(t[1]) for t in past),**dict(zip(feat,coef[name]))))
            for dt,s in tr.groupby('date'):
                g=s[s.ok].reset_index(drop=True)
                X,meta=design(s,d)
                h=.5*logit(g.N.to_numpy())
                ps=pd.DataFrame(dict(row=g.row.to_numpy(),P=expit(h+X@coef['P']),H=expit(h),D=expit(X@coef['D'])))
                assert np.isfinite(ps.values).all()
                result.append(ps)
                records.append(dict(market=m,date=dt,n=len(g),**meta))
                sets=pairs(g)
                for k,(i,j) in sets.items():
                    matches.append(dict(market=m,date=dt,sample=k,pairs=len(i),sha256=digest(np.c_[i,j].astype('<i4'))))
                available.append((dt,g.row.to_numpy(),X,h,*sets['main']))
    t=pd.concat(result).sort_values('row')
    assert np.array_equal(t.row,a.row[a.ok]) and len(records)==174
    writeprob(t)
    for rows,f in [(records,'clock'),(matches,'matches'),(fits,'fit')]:save(rows,L/(f+'.csv'))
    print('locked',len(t),len(records),len(fits),len(matches))
if __name__=='__main__':freeze()
