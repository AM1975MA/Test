from train import *
scores='P sign q lv B144 Raw Res VS VU Acc Jerk Phase Oct Full Dbase D'.split()
def data():
    f=load()
    p=pd.read_csv('et145/pred.csv.gz',float_precision='round_trip').set_index('row')
    assert set(p.index)==set(f[f.date>='2024'].index) and p.index.is_unique
    a=f.loc[p.index].copy()
    for c in p:
        if c in a:assert (a[c]==p[c]).all()
        else:a[c]=p[c]
    return a
def save(d,k):
    d.to_csv('et145/'+k+'.csv',index=False,float_format='%.10g')
def groupstats(g,i,j):
    x=g[scores].values
    delta=x[i]-x[j]
    cnt=np.isfinite(delta).sum(axis=0)
    val=np.nansum(.5+.5*np.sign(delta),axis=0)/np.maximum(cnt,1)
    return dict(pairs=len(i),names=len(np.union1d(i,j)),lv_pairs=cnt[3],**dict(zip(scores,np.where(cnt,val,np.nan))))
def run(a):
    rows=[];states=[];coverage=[]
    for (m,d),v in a.groupby(['market','date']):
        g=v[v.valid]
        coverage.append(dict(m=m,date=d,N=len(v),valid=len(g),ext=g['tail'].sum(),assigned=(v.oct>0).sum(),vol=v.lv.count(),VU=v[['V','U']].notna().all(axis=1).sum(),geometry=v[features].notna().all(axis=1).sum()))
        for k in [0,50,20,10,5,2]:
            b=g if not k else g[g.rankR<=k]
            for lim in ([0,.02,.05,1] if not k else [.05,1]):
                i,j=pairs(b,lim)
                rows.append(dict(m=m,date=d,k=k,lim=lim,valid=len(b),ext=b['tail'].sum(),**groupstats(b,i,j)))
        i,j=pairs(g)
        for suf in ('','z'):
            o=g['oct'+suf].values;prev=g['prev'+suf].values
            for n in range(1,10):
                ok=o>0
                if n==9:ok=ok&(prev>0)
                hit=o==n if n<9 else g['step'+suf].values==1
                u=g[hit]
                use=ok[i]&ok[j]&(hit[i]!=hit[j])
                states.append(dict(m=m,date=d,zone=int(bool(suf)),state=n,N=len(u),up=u.up.sum(),dn=u.dn.sum(),up_rate=u.up.mean(),dn_rate=u.dn.mean(),ret=u.gain.mean(),pct=u.pct.mean(),win=hit[i[use]].sum(),pairs=use.sum(),score=hit[i[use]].mean() if use.any() else np.nan))
    x=pd.DataFrame(rows);s=pd.DataFrame(states)
    save(pd.DataFrame(coverage),'coverage');save(x,'monthly');save(s,'states')
    h=x.groupby(['m','k','lim'])
    save(h[['valid','ext','names','pairs','lv_pairs']].sum().join(h.P.count().rename('months')).join(h[scores].mean()).reset_index(),'results')
    h=s.groupby(['m','zone','state'])
    save(h[['N','up','dn','pairs','win']].sum().join(h[['score','pct']].count().add_suffix('_months')).join(h[['up_rate','dn_rate','ret','pct','score']].mean()).reset_index(),'octants')
    return x,s
def bands(x,s):
    rng=np.random.default_rng(145);out=[]
    for l in [3,6,12]:
        idx=((rng.integers(34,size=(12000,(33+l)//l,1))+np.arange(l))%34).reshape(12000,-1)[:,:34]
        w=np.array([np.bincount(i,minlength=34) for i in idx])
        for m,h in x[x.lim==.05].groupby('m'):
            t=h[h.k==0].set_index('date').sort_index()
            assert len(t)==34 and t.index.str[:7].nunique()==34
            a=dict(P=t.P-.5,sign=t.sign-.5,Res_Raw=t.Res-t.Raw,D=t.D-.5)
            for c in list(groups)+['Full']:a[c+'_Res']=t[c]-t.Res
            for c in ['P','sign','Full','Dbase']:a['D_'+c]=t.D-t[c]
            for n in (8,9):a['O8' if n==8 else 'step']=s[(s.m==m)&(s.zone==0)&(s.state==n)].set_index('date').score-.5
            e={}
            for k,b in h[h.k>0].groupby('k'):
                v=b.set_index('date');e[str(k)+'_D']=v.D-.5;e[str(k)+'_D_P']=v.D-v.P
            for fam,d in [('main',a),('E',e)]:
                u=pd.DataFrame(d).reindex(t.index)
                n=u.count().values;mu=u.mean().values
                den=w@u.notna().values.astype(float)
                with np.errstate(invalid='ignore'):boot=(w@u.fillna(0).values)/den
                keep=n>=24
                ok=np.isfinite(boot[:,keep]).all(axis=1)
                half=np.full(len(n),np.nan)
                if keep.any():
                    sd=boot[ok][:,keep].std(axis=0,ddof=1)
                    assert min(sd)>0
                    q=np.quantile(np.max(abs((boot[ok][:,keep]-mu[keep])/sd),axis=1),.95)
                    half[keep]=sd*q
                for i,c in enumerate(u):out.append([m,fam,l,c,n[i],mu[i],mu[i]-half[i],mu[i]+half[i],12000-ok.sum()])
    save(pd.DataFrame(out,columns='m family block metric months delta low high omitted'.split()),'bands')
if __name__=='__main__':bands(*run(data()))
