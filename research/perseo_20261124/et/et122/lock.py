"""ET114–117. Freeze decisions before reading their outcomes."""
from pathlib import Path
import pandas as pd,numpy as np,gzip
H=Path(__file__).resolve().parent
O=H/'out'
O.mkdir(exist_ok=True)
K=['market','date']
ID=K+['side']
markets=['USA','EU','TR']
def read(n,name):
    return pd.read_csv(H.parent/f'et{n}/out'/name,float_precision='round_trip')
def put(x,k):
    b=pd.DataFrame(x).to_csv(index=False,float_format='%.17g')
    if k.startswith(('nav_','orders_','choices_')):
        (O/(k+'.csv.gz')).write_bytes(gzip.compress(b.encode(),mtime=0))
    else:(O/(k+'.csv')).write_text(b)
def get(k):return read(122,k+'.csv')
import sys,json
sys.path.insert(0,str(H.parent/'et119'))
import freeze as f
from freeze import z,M,quarter,old,copy,ID
fields=['persist','accel','asym','regular','peer','trend']
groups={'N':[],'noA':[6,7],'noB':[8],'noC':[9],'noD':[10],'noE':[11]}
rules=['OP','OS','NP','NS']
def safe(x,y):return np.divide(x,y,out=np.zeros_like(x),where=y>1e-12)
def buildx(t,raw,days,names,group,fam):
    r=copy(t);r.names=t.ix.append(names[~names.isin(t.ix)])
    k=days.get_loc(t.dt)
    h=r.window=raw['close'][k-64:k,names.get_indexer(r.names)].astype(float)
    r.fx,r.ok,r.obs,r.obs21=old.risk.features(h,t.n)
    r.X,r.longobs=old.features(r,raw,days,names)
    np.testing.assert_allclose(r.X[:t.n],t.X[:t.n])
    d=np.diff(np.log(np.where(h>0,h,np.nan)),axis=0)
    ref=np.nanmedian(d[:,:t.n],axis=1);ref[np.isfinite(d[:,:t.n]).sum(1)<10]=np.nan
    rel=d-ref[:,None];x=np.nan_to_num(rel);sig=np.exp(r.X[:,0])
    blocks=x.reshape(3,21,-1).sum(1)
    miss=(np.isfinite(rel).reshape(3,21,-1).sum(1)<14).any(0)
    per=np.where(miss,0,np.sign(blocks).mean(0))
    acc=np.where(miss,0,(blocks[2]-blocks[0])/sig/np.sqrt(42))
    a=x[-21:];asym=safe((a*abs(a)).sum(0),(a*a).sum(0))
    path=x.cumsum(0);path-=path.mean(0)
    time=np.arange(-31.,32.);slope=(time@path)/(time@time)
    regular=safe(slope**2*(time@time),(path**2).sum(0))
    trend=safe(slope*62,np.std(path-time[:,None]*slope,axis=0))
    g=pd.DataFrame(dict(g=group.reindex(r.names).values,f=fam.loc[r.names].values,v=r.X[:,1]))
    g['u']=g.v.where(g.index<t.n)
    def agg(k,fn):return g.groupby(k).u.transform(fn)
    num=agg('g','count')-agg(['g','f'],'count')
    peer=g.v-(agg('g','sum')-agg(['g','f'],'sum'))/num.where(num>0)
    r.Z=np.column_stack([r.X,per,acc,asym,regular,peer.fillna(0),trend])
    r.miss=miss;r.nopeer=peer.isna().values
    assert np.isfinite(r.Z[r.ok,6:]).all()
    return r
def train(hist,q):
    blocks=[];freq=[];ys=[];ss=[]
    for t in hist:
        if not (t.fit and isinstance(t.end,str) and t.end<q):continue
        ok=t.V&t.ok[:t.n];ext=abs(t.returns)>=.05
        freq.append(ext[ok].mean())
        ys.extend(t.returns[ok]);ss.extend(np.exp(t.X[:t.n,0][ok])*np.sqrt(21))
        sel=ok&ext&np.isfinite(t.X[:t.n]).all(1)
        if sel.any():blocks.append((t.Z[:t.n][sel],t.returns[sel]>=.05,np.full(sel.sum(),1/sel.sum()),t.end))
    u=np.array(ys);s=np.array(ss)
    rec=dict(market=t.m,cut=q,prior=np.mean(freq),last=max(a[3] for a in blocks),n=len(blocks))
    for j,b in enumerate([u>=.05,u<=-.05,abs(u)<.05]):
        rec['mu'+str(j)]=u[b].mean()
        rec['scale'+str(j)]=((u[b]-[.05,-.05,0][j])/s[b]).mean()
    for j,data in enumerate([u,u/s]):
        rec['lo'+str(j)],rec['hi'+str(j)]=np.quantile(data,[.1,.9])
    X,y,w=[np.concatenate(c) for c in list(zip(*blocks))[:3]];w/=len(blocks)
    models={}
    for key,drop in groups.items():
        models[key]=[]
        for ix in [list(range(6)),[0,1,2]]:
            cols=ix+[j for j in range(6,12) if j not in drop]
            fit=old.logit(X[:,cols],y,w)
            models[key].append((cols,fit))
    return models,rec
def emit(r,models):
    out={}
    for key,pair in models.items():
        pred=np.full(len(r.names),np.nan)
        for i,(cols,fit) in enumerate(pair):
            b=r.ok&(np.isfinite(r.X[:,3])==(i==0))
            v=np.clip((r.Z[b][:,cols]-fit.mu)/fit.sd,-5,5)
            pred[b]=1/(1+np.exp(-fit.b[0]-v@fit.b[1:])) if fit.b is not None else fit.freq
        out[key]=pred
    return pd.DataFrame(out)
def matches(a,ratio=.05,dp=.01):
    # All permitted unordered pairs, before any use of outcomes.
    i,j=np.triu_indices(len(a),1)
    fam=a.family_id.values;lv=a.lv.values;p=a.amp.values
    dist=abs(lv[i]-lv[j])
    ok=(fam[i]!=fam[j])&(dist<=np.log1p(ratio))&(abs(p[i]-p[j])<=dp)
    return i[ok],j[ok],dist[ok]
def data122():
    a=f.unpack('forecast_')
    b=np.concatenate([np.load(x) for x in sorted(O.glob('pred*.npy'))])
    assert len(b)==a.ok.sum()
    a[['lv','miss','nopeer',*groups]]=np.nan
    a.loc[a.ok,['lv','miss','nopeer',*groups]]=b
    a['amp']=a.p+a.down;a['V']=a.pvol/a.amp;a['O']=a.sign;a['month']=a.date.str[:7]
    return a
def choices():
    a=data122();plans=read(96,'predictions.csv').query('side==1')[K+['side','buy','sell','amount','buy0','sell0']]
    plans=plans.merge(read(102,'plans.csv')[K+['allowed']],on=K,validate='1:1').set_index(K)
    ro=[];pairs=[]
    for key,d in a.groupby(K,sort=False):
        rep=d[d.rep&d.ok].copy();rep['P_N']=rep.N*rep.amp;rep['P_O']=rep.p
        for model in 'ON':
            for base in [model,'V']:
                top=rep.nlargest(10,'P_'+model if base!='V' else 'lv')
                sig=set(top.nlargest(2,model).ticker)
                for j,name in enumerate(top.ticker):
                    ro.append((*key,model,base,name,j+1,name in sig))
        row=plans.loc[key]
        h=d.set_index('ticker').loc[[row.buy,row.sell]]
        assert h.f7.all()
        for rule in rules:
            y=h[rule[0]]*(h.amp if rule[1]=='P' else 1)
            plans.loc[key,rule]=int(np.sign(y.iloc[0]-y.iloc[1])) if row.allowed and y.notna().all() else 0
        for k,r,p in [('tight',.02,.005),('main',.05,.01),('wide',.1,.02)]:
            i,j,dist=matches(d[d.ok],r,p)
            import hashlib
            pairs.append((*key,k,len(i),hashlib.sha256(np.c_[i,j].astype('<i4').tobytes()).hexdigest()))
    put(plans.reset_index(),'plans');put(pd.DataFrame(ro,columns=K+['model','base','ticker','pos','S']),'lists')
    put(pd.DataFrame(pairs,columns=K+['case','count','sha256']),'pairs')
def main():
    db=old.build();a=f.unpack('forecast_');g=z.source('inputs/Perseo_F29/frozen/project/u91/risultati/panieri_attivi.csv.gz')
    sys.path.insert(0,str(z.Q/'inputs/Perseo_F29/frozen/project/u92'))
    from bars import metadata
    coefs=[];stats=[];out=[]
    for m in M:
        raw=z.carica(m);days=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names'])
        group=g[g.market==m].set_index('ticker').gruppo
        fam=metadata(m).family
        hist=[buildx(t,raw,days,names,group,fam) for t in db.values() if t.m==m]
        for q in sorted({quarter(t.dt) for t in hist if t.dt>='2022'}):
            mods,rec=train(hist,q);stats.append(rec)
            refs,_=old.train(hist,q)
            for k,mm in mods.items():
                for cols,v in mm:coefs.append([m,q,k,cols,v.mu.tolist(),v.sd.tolist(),v.b.tolist() if v.b is not None else v.freq])
            for t in hist:
                if quarter(t.dt)!=q:continue
                d=a[(a.market==m)&(a.date==t.dt)]
                assert t.names.equals(pd.Index(d.ticker)) and t.xday<t.dt and rec['last']<q
                np.testing.assert_allclose(d.sign,old.emit(t,refs).extended,atol=1.e-12)
                pred=emit(t,mods)
                out.append(pd.DataFrame(np.c_[t.X[:,0],t.miss,t.nopeer,pred],index=d.index)[t.ok])
        print(m,flush=True)
    b=pd.concat(out).sort_index();assert b.index.equals(a[a.ok].index)
    for i,x in enumerate(np.array_split(b.to_numpy(),20)):np.save(O/f'pred{i:02}.npy',x)
    (O/'models.json.gz').write_bytes(gzip.compress(json.dumps(coefs,separators=(',',':')).encode(),mtime=0))
    put(stats,'parameters');choices()
if __name__=='__main__':main()
