import sys
sys.path.insert(0,'et154')
from panel154 import *
from scipy.special import ndtri
D=Path('et156')
f=build().reset_index(drop=True)
key=['m','date','ticker']
s=rd('et153/history.csv').query('plan')[key+['weight']]
f=f.merge(s,on=key,how='left',validate='1:1')
assert (f.date<f.end).all() and (f.prior<f.date).all()
g=f.groupby(['m','date'])
assert g.end.nunique().max()==1 and g.R.nunique().eq(g.size()).all()
f['med']=g.ret.transform('median')
f['rankY']=(g.ret.rank()-.5)/g.ret.transform('count')
z=f[cols].copy()
p=g[cols].rank(pct=True)
c=(g[cols].rank()-.5)/g[cols].transform('count')
u=c.apply(ndtri)
for a in [p,c,u]:a['missing']=z.missing
hy=p.assign(levelvol=z.vol63,levelq=z.p+z.down,level21=z.r21)
pred=[];audit=[]
for m,block in f.groupby('m'):
 for dt,t in block.groupby('date'):
    h=block[(block.end<dt)&block.ret.notna()]
    audit.append([m,dt,len(t),t.ret.count(),t.ticker.nunique(),t.weight.count(),t.missing.sum(),t.r63.isna().sum(),len(h),h.end.max(),t.prior.max()])
    if h.date.nunique()<4:continue
    assert h.end.max()<dt
    v=t[key+['end','prior','family_id','R','ORIG','weight','ret','med','r63','missing','vol63']].copy()
    v['last']=h.end.max();v['n']=len(h)
    for k,a in [('Z',z),('P',p),('M',c),('G',u),('H',hy)]:
        x,b=scale(a.loc[h.index],a.loc[t.index])
        assert np.isfinite(x).all() and np.isfinite(b).all()
        for target,y in [('A',h.ret<0),('L',h.ret<h.med)]:
            v[target+'freq']=y.mean()
            v[target+k]=LogisticRegression(C=.1,max_iter=400,tol=1e-7).fit(x,y.values).predict_proba(b)[:,1]
        if k=='P':v['ridge']=Ridge(alpha=20).fit(x,h.rankY).predict(b)
    pred.append(v)
 print(m,dt,flush=True)
a=pd.concat(pred)
b=a[a.date>='2024'].merge(rd('direzione155/pred.csv.gz')[key+['n','last','z','pct','ret']],on=key+['last','n'],validate='1:1')
assert len(b)==37519 and b.weight.count()==191 and np.allclose(b.ret_x,b.ret_y,equal_nan=True)
print('replica',len(b),abs(b.AZ-b.z).max(),abs(b.AP-b.pct).max())
assert max(abs(b.AZ-b.z).max(),abs(b.AP-b.pct).max())<1e-7
pd.DataFrame(audit,columns='m date eligible observed unique holders missing151 missing63 mature last prior'.split()).to_csv(D/'audit.csv',index=False)
a.to_csv(D/'pred.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.16g')
