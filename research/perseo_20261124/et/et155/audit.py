from base import *
from sklearn.metrics import mean_pinball_loss,roc_auc_score
p=rd(Z/'panel.csv.gz');d=rd(Z/'decisions.csv')
assert len(d)==201 and d.valid.sum()==191
rows=[];tags=[]
for m in M:
    h=rd('et154/universe.csv').query('m==@m').dropna(subset=['ret'])
    g=p[p.m==m]
    for date,z in g.groupby('date'):
        old=h[h.end<date]
        assert (z.n==len(old)).all() and (z['last']==old.end.max()).all() and (z.prior<date).all()
    v=d[d.m==m]
    for scope,t in [('all',g.merge(v[['date','weight','idx']],on='date')),('UNICA',v)]:
        t=t.dropna(subset=['ret']).copy()
        t['impact']=t.ret*t.weight
        t['tag']=np.select([t.impact<=-.01,t.impact<0,t.impact<.01],[0,1,2],default=3)
        if scope=='all':tags.append(t[['m','date','ticker','idx','weight','impact','tag']])
        u=g.dropna(subset=['ret']) if scope=='all' else t
        r=dict(m=m,scope=scope,observed=len(u),slots=len(t),cross=u.cross.sum(),coverage=((u.ret>=u.q10)&(u.ret<=u.q90)).mean())
        for j in range(4):r['tag'+str(j)]=(t.tag==j).sum()
        for k in ['plain','risk']:
            r[k+'Error']=100*abs(t.impact[(t[k]>.5)!=(t.ret<0)]).sum()/abs(t.impact).sum()
            r[k+'Auc']=roc_auc_score(u.ret<0,u[k])
        for k in ['q','h']:
            for n in [10,50,90]:
                r[k+str(n)]=mean_pinball_loss(u.ret,u[k+str(n)],alpha=n/100)
            r[k]=np.mean([r[k+str(n)] for n in [10,50,90]])
        rows.append(r)
pd.concat(tags).to_csv(Z/'tags.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.15g')
a=pd.DataFrame(rows);save(a,'audit');print(a.round(5).to_string(index=False))
