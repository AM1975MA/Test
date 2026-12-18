from models import *
from scipy.stats import spearmanr
def save(x,k):
    x.to_csv('et146/'+k+'.csv',index=False,float_format='%.10g')
def data():
    f=get()
    p=pd.read_csv('et146/pred.csv.gz',float_precision='round_trip').set_index('row')
    a=f.loc[p.index].copy()
    for c in p:
        if c in a and c not in geom:assert (a[c]==p[c]).all()
        else:a[c]=p[c]
    ref=pd.read_csv('et145/pred.csv.gz',float_precision='round_trip').set_index('row')
    a['orig']=ref.D
    return a
def mean(x):return np.mean(x) if len(x) else np.nan
def hit(x,i,j):return .5+.5*np.sign(x[i]-x[j])
def state(o,p,k):
    return {'O'+str(k):(o==k,o>0),'in'+str(k):((o==k)&(p!=k),(o>0)&(p>0)),'stay'+str(k):((o==k)&(p==k),(o>0)&(p>0)),'out'+str(k):((o!=k)&(p==k),(o>0)&(p>0))}
def stability(b,i,j,values,key,ref):
    fam=b.family_id.values
    out=[]
    for u in np.union1d(fam[i],fam[j]):
        ok=(fam[i]!=u)&(fam[j]!=u)
        row=dict(**key,excluded=u,lost=(~ok).sum(),n=ok.sum(),total=values[ok].sum())
        if ref is not None:
            v=ref.loc[u].reindex(b.row).value.values
            row['refit']=hit(v,i[ok],j[ok]).sum()
        out.append(row)
    return out
def ordinary(b):
    i,j=np.triu_indices(len(b),1);q=b.q.values;y=b.gain.values
    ok=(abs(q[i]-q[j])<=.05)&(y[i]!=y[j])
    r=np.sign(y[i[ok]]-y[j[ok]])
    o={'allpairs':ok.sum()}
    for c in ['D','P','sign']:
        x=b[c].values
        o['all_'+c]=mean(.5+.5*np.sign(x[i[ok]]-x[j[ok]])*r)
        o['rho_'+c]=spearmanr(x,y).statistic if len(y)>1 else np.nan
    return o
def run(a):
    rows=[];states=[];families=[];transitions=[];refs=[];vs=[]
    ref=pd.read_csv('et146/refit.csv.gz',float_precision='round_trip').set_index(['excluded','row']).sort_index()
    cols=['orig','D','P','sign']+['omit_'+k for k in drop]+list(add)
    for (m,d),v in a.groupby(['market','date']):
        g=v[v.valid]
        for k in [0,20,50,10,5,2]:
            b=g if not k else g[g.rankR<=k]
            key=dict(m=m,date=d,k=k)
            i,j=pairs(b)
            x=b[cols].values
            s=hit(x,i,j)
            assert np.array_equal(s[:,0],s[:,1])
            r=dict(**key,n=len(b),pairs=len(i),names=len(np.union1d(i,j)),**dict(zip(cols,s.mean(axis=0) if len(i) else [np.nan]*len(cols))))
            for c in ['top','high']:
                u=b[c].values;ok=u[i]==u[j]
                spec=hit(b['spec_'+c].values,i,j)
                r.update({c+'_n':ok.sum(),c+'_only':mean(spec[ok]),c+'_base':mean(s[ok,1]),c+'_mix':mean(np.where(ok,spec,s[:,1]))})
            if k in [0,20]:
                for lim,label in [(.02,'tight'),(1,'free')]:
                    l,h=pairs(b,lim)
                    r[label]=mean(hit(b.D.values,l,h));r[label+'_n']=len(l)
                if k==20:r.update(ordinary(b))
                families+=stability(b,i,j,s[:,1],dict(**key,method='D'),None)
                if m=='USA' and k==20:
                    ids=np.unique(a[a.market=='USA'].family_id)
                    for u in ids:
                        ok=(b.family_id.values[i]!=u)&(b.family_id.values[j]!=u)
                        z=ref.loc[u].reindex(b.row).value.values
                        sc=hit(z,i[ok],j[ok])
                        assert np.isfinite(sc).all()
                        refs.append(dict(**key,excluded=u,n=ok.sum(),refit=mean(sc),D=mean(s[ok,1])))
                for zone in ('','z'):
                    o=b['oct'+zone].values;p=b['prev'+zone].values
                    masks={**state(o,p,4),**state(o,p,8)}
                    masks.update({'O'+str(t):(o==t,o>0) for t in range(1,9)})
                    for name,(flag,avail) in masks.items():
                        ok=avail[i]&avail[j]&(flag[i]!=flag[j])
                        h=b[flag&avail]
                        score=mean(flag[i[ok]])
                        states.append(dict(**key,zone=int(bool(zone)),state=name,n=len(h),up=h.up.sum(),dn=h.dn.sum(),up_rate=h.up.mean(),dn_rate=h.dn.mean(),ret=h.gain.mean(),pct=h.pct.mean(),pairs=ok.sum(),score=score,D=mean(s[ok,1]),P=mean(s[ok,2])))
                        if not zone:
                            r[name]=score
                            if name=='O4':families+=stability(b,i[ok],j[ok],flag[i[ok]],dict(**key,method='O4'),None)
                    for t in range(1,9):
                        if t==4:continue
                        ok=((o[i]==4)&(o[j]==t))|((o[j]==4)&(o[i]==t))
                        vs.append(dict(**key,zone=int(bool(zone)),other=t,pairs=ok.sum(),score=mean(o[i[ok]]==4)))
                    code=(p*10+o).astype(int);valid=(p>0)&(o>0)
                    ok=valid[i]&valid[j]&(code[i]!=code[j])
                    wins=np.bincount(code[i[ok]],minlength=89)
                    losses=np.bincount(code[j[ok]],minlength=89)
                    size=np.bincount(code[valid],minlength=89)
                    for l in range(1,9):
                        for t in range(1,9):
                            idx=10*l+t;n=wins[idx]+losses[idx]
                            transitions.append(dict(**key,zone=int(bool(zone)),prev=l,now=t,n=size[idx],pairs=n,score=wins[idx]/n if n else np.nan))
            rows.append(r)
    x=pd.DataFrame(rows);st=pd.DataFrame(states)
    save(x,'monthly');save(st,'states_monthly');save(pd.DataFrame(refs),'refit_monthly')
    for tbl,c,n in [(st,['state'],'states'),(pd.DataFrame(vs),['other'],'opponents'),(pd.DataFrame(transitions),['prev','now'],'moves')]:
        h=tbl.groupby(['m','k','zone']+c)
        totals=[j for j in ['n','up','dn','pairs'] if j in tbl]
        rest=[j for j in ['up_rate','dn_rate','ret','pct','score','D','P'] if j in tbl]
        save(h[totals].sum().join(h[rest].mean()).join(h.score.count().rename('months')).reset_index(),n)
    h=x.groupby(['m','k']);cnt=['n','pairs','names']+[c for c in x if c.endswith('_n')]+['allpairs']
    save(h[cnt].sum().join(h.mean(numeric_only=True).drop(columns=cnt)).join(h.D.count().rename('months')).reset_index(),'results')
    aggregate(x,pd.DataFrame(families),pd.DataFrame(refs),st)
    return x
def aggregate(x,f,refs,st):
    rows=[];periods=[];months=[]
    for (m,k),b in x[x.k.isin([0,20])].groupby(['m','k']):
        b=b.set_index('date').sort_index()
        for p in ['2024','2025','2026','first','last']:
            u=b.iloc[:17] if p=='first' else b.iloc[17:] if p=='last' else b[b.index.str.startswith(p)]
            periods.append(dict(m=m,k=k,period=p,pairs=u.pairs.sum(),months=u.D.count(),O4months=u.O4.count(),**u[['P','sign','D','O4','O8','in4','stay4','top_mix','high_mix','rho_D','all_D']].mean()))
        for d in b.index:
            a=b.drop(d)
            months.append(dict(m=m,k=k,date=d,D=a.D.mean(),O4=a.O4.mean(),diff=(a.D-a.P).mean()))
        for method in ['D','O4']:
            sub=f[(f.m==m)&(f.k==k)&(f.method==method)]
            for j,g in sub.groupby('excluded'):
                h=b[method].copy()
                h.loc[g.date]=g.total.values/np.where(g.n>0,g.n,np.nan)
                rows.append(dict(m=m,k=k,method=method,excluded=j,pairs_lost=g.lost.sum(),months=h.count(),value=h.mean(),change=h.mean()-b[method].mean()))
    save(pd.DataFrame(rows),'families');save(pd.DataFrame(periods),'periods');save(pd.DataFrame(months),'omit_month')
    h=refs.groupby('excluded')
    save(h[['n']].sum().join(h[['D','refit']].mean()).join(h.D.count().rename('months')).reset_index(),'refit')
def bands(x):
    rng=np.random.default_rng(146);out=[]
    for l in [3,6,12]:
        idx=((rng.integers(34,size=(12000,(33+l)//l,1))+np.arange(l))%34).reshape(12000,-1)[:,:34]
        w=np.array([np.bincount(i,minlength=34) for i in idx])
        for m,h in x[x.k.isin([0,20])].groupby('m'):
            fams={c:{} for c in 'ABCDE'}
            for k,b in h.groupby('k'):
                v=b.set_index('date').sort_index()
                assert len(v)==34
                for c in drop:fams['A'][k,c]=v.D-v['omit_'+c]
                for c in ['O4','O8','in4','stay4']:fams['B'][k,c]=v[c]-.5
                for c in add:fams['C' if c in geom+['AllGeom'] else 'B'][k,c]=v[c]-v.D
                for c in ['top_mix','high_mix']:fams['D'][k,c]=v[c]-v.D
                for c in ['P','sign','chance']:fams['E'][k,c]=v.D-(v[c] if c!='chance' else .5)
            for fam,d in fams.items():
                u=pd.DataFrame(d)
                n=u.count().values;mu=u.mean().values
                den=w@u.notna().values.astype(float)
                with np.errstate(invalid='ignore'):boot=(w@u.fillna(0).values)/den
                keep=n>=24
                ok=np.isfinite(boot[:,keep]).all(axis=1)
                half=np.full(len(n),np.nan)
                if keep.any():
                    sd=boot[ok][:,keep].std(axis=0,ddof=1)
                    nz=sd>1e-12
                    if nz.any():
                        q=np.quantile(np.max(abs((boot[ok][:,keep][:,nz]-mu[keep][nz])/sd[nz]),axis=1),.95)
                        half[keep]=np.where(nz,sd*q,np.nan)
                for i,(k,c) in enumerate(u):out.append([m,k,fam,l,c,n[i],mu[i],mu[i]-half[i],mu[i]+half[i],12000-ok.sum()])
    save(pd.DataFrame(out,columns='m k family block metric months delta low high omitted'.split()),'bands')
if __name__=='__main__':bands(run(data()))
