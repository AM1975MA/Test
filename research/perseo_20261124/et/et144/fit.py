import sys,hashlib
sys.path.insert(0,'et143')
from panel import panel,features,markets,np,pd,Path,LogisticRegression
def build():
    f=panel()
    p=pd.concat([pd.read_csv(x,float_precision='round_trip') for x in Path('et131/lock').glob('prob*.csv.gz')]).set_index('row')
    f['P']=p.P.reindex(f.index)
    f['q']=f.p+f.down
    f['rankR']=pd.read_csv('et132/b/orders.csv.gz').set_index('row').R.reindex(f.index)
    assert (f.R==(f.rankR<=10)).all()
    g=f.groupby(['market','date'])
    assert (g.rankR.nunique()==g.size()).all()
    f['pct']=(g.gain.rank()-.5)/g.gain.transform('count')
    f['tail']=f.up|f.dn
    f['pos']=f.gain>0
    f['neg']=f.gain<0
    f['loss']=-f.gain
    return f
X=features+['P','q']
def model(g,v,y,log):
    x=g[X].values
    w=10/g.groupby('date').row.transform('size').values
    mu=np.average(x,axis=0,weights=w)
    sd=np.sqrt(np.average((x-mu)**2,axis=0,weights=w))
    norm=lambda b:np.clip((b-mu)/np.where(sd<1e-10,1,sd),-3,3)
    a,z=norm(x),norm(v[X].values)
    t=g[y].astype(float).values
    if log:
        val=LogisticRegression(C=.25,tol=1e-10,max_iter=500).fit(a,t,sample_weight=w).predict_proba(z)[:,1]
    else:
        h=np.c_[np.ones(len(a)),a]
        val=np.c_[np.ones(len(z)),z]@np.linalg.solve((h.T*w)@h+np.diag([0]+[4]*len(X)),h.T@(w*t))
        val=np.clip(val,0,1 if y=='pct' else np.inf)
    return val,np.average(t,weights=w)
if __name__=='__main__':
    f=build()
    out=[];lock=[]
    for m in markets:
        a=f[f.market==m]
        for d,v in a[a.date>='2024'].groupby('date'):
            h=a[a.valid&(a.end<d)&(a.date<d)]
            assert h.end.max()<d
            b=v[['row','market','date','rankR','p','down','P','sign','q']].copy()
            for k,g,y,log in [('A',h,'tail',1),('B',h[h['tail']],'up',1),('C',h,'pct',0),('win',h,'pos',1),('lose',h,'neg',1),('plus',h[h.pos],'gain',0),('minus',h[h.neg],'loss',0)]:
                b[k],b['base_'+k]=model(g,v,y,log)
            b['AB']=b.A*b.B
            b['fall']=b.A*(1-b.B)
            b['D']=(b.win*b.plus-b.lose*b.minus)/np.maximum(1,b.win+b.lose)
            b['base_D']=b.base_win*b.base_plus-b.base_lose*b.base_minus
            assert not b.isna().any().any()
            lock.append([m,d,len(v),len(h),h.date.nunique(),h.end.max(),h['tail'].sum(),hashlib.sha256(b.to_csv(index=False).encode()).hexdigest()])
            out.append(b)
    pd.DataFrame(lock,columns='market date N train months last_end extremes sha256'.split()).to_csv('et144/lock.csv',index=False)
    pd.concat(out).to_csv('et144/pred.csv.gz',index=False,compression={'method':'gzip','mtime':0})
