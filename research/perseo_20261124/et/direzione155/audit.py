import os,sys
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
sys.path.insert(0,'et154')
from panel154 import *
from sklearn.metrics import roc_auc_score
D=Path('direzione155')
def put(a,k):pd.DataFrame(a).to_csv(D/(k+'.csv'),index=False,float_format='%.12g')
f=build().reset_index(drop=True)
p=rd('et155/panel.csv.gz')
sel=rd('et155/decisions.csv')
key=['m','date','ticker']
f=f.merge(sel[key+['idx']],how='left',on=key,validate='1:1')
features=f[cols].copy()
adj=features.copy()
for col,k in [('r5',5),('r21',21),('r63',63),('draw',63)]:
    adj[col]=features[col]/(features.vol63.clip(lower=.005)*np.sqrt(k))
pct=f.groupby(['m','date'])[cols].rank(pct=True)
pct['missing']=features['missing']
res=[];clip=[]
for m,g in f.groupby('m'):
 for dt,t in g[g.date>='2024'].groupby('date'):
    h=g[(g.end<dt)&g.ret.notna()]
    assert h.end.max()<dt and (t.prior<dt).all()
    y=h.ret.values<0
    v=t[key+['ret','R','idx','vol63']].copy()
    v['n']=len(h);v['last']=h.end.max();v['freq']=y.mean()
    for name,a in [('units',features),('z',features),('vol',adj),('pct',pct)]:
        u,b=a.loc[h.index],a.loc[t.index]
        if name=='units':
            mu=u.mean().fillna(0);x=u.fillna(mu).values;z=b.fillna(mu).values
        else:x,z=scale(u,b)
        if name=='z':
            for j,c in enumerate(cols):clip.append([m,dt,c,len(t),b[c].isna().sum(),(abs(z[:,j])>=4).sum(),u[c].mean(),u[c].std(ddof=0)])
        v[name]=LogisticRegression(C=.1,max_iter=400,tol=1e-7).fit(x,y).predict_proba(z)[:,1]
    res.append(v)
a=pd.concat(res).merge(p[key+['plain','n','last']],on=key+['n','last'],validate='1:1')
print(len(a),abs(a.z-a.plain).max(),a.idx.notna().sum(),flush=True)
assert len(a)==37519 and abs(a.z-a.plain).max()<1e-7 and a.idx.notna().sum()==191
a.to_csv(D/'pred.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.15g')
put(pd.DataFrame(clip,columns='m date feature n absent limit mean sd'.split()),'scale')
rng=np.random.default_rng(155)
out=[];monthly=[]
for m,g in a.groupby('m'):
 for scope,b in [('all',g),('R10',g[g.R<=10]),('UNICA',g[g.idx.notna()])]:
    b=b.dropna(subset=['ret']);N=b.date.nunique()
    boot=((rng.integers(N,size=(5000,(N+2)//3,1))+np.arange(3))%N).reshape(5000,-1)[:,:N]
    for k in ['freq','units','z','vol','pct']:
        s=[]
        for dt,t in b.groupby('date'):
            y=(t.ret<0).astype(int);prob=t[k]
            auc=roc_auc_score(y,prob) if y.nunique()==2 else np.nan
            err=lambda j:np.mean((y-t[j])**2)
            monthly.append([m,scope,k,dt,len(t),err(k),auc])
            s.append([err(k),auc,err(k)-err('z'),err(k)-err('freq')])
        w=np.array(s);low,hi=np.quantile(w[boot,2].mean(1),[.025,.975])
        out.append([m,scope,k,len(b),N,np.isfinite(w[:,1]).sum(),*np.nanmean(w,0),low,hi])
put(pd.DataFrame(out,columns='m scope model n months mixed brier auc deltaZ deltaFreq low high'.split()),'summary')
put(pd.DataFrame(monthly,columns='m scope model date n brier auc'.split()),'monthly')
