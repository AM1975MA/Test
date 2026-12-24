from select11 import *
from sklearn.metrics import roc_auc_score
def eq(a,b):np.testing.assert_allclose(a,b,rtol=0,atol=2e-8,equal_nan=True)
def rate(a,t):
    u=np.unique(t);return np.mean([np.mean(a[t==j]) for j in u]) if len(u) else np.nan
def stats(v,y,p):
    return rate((p[v]-y[v])**2,t[v]),np.nanmean([roc_auc_score(y[idx],p[idx]) if len(set(y[idx]))==2 else np.nan for idx in [v&(t==i) for i in range(34)]])
co=pd.read_csv('p11/components.csv');ab=pd.read_csv('p11/absolute.csv');p10=pd.read_csv('p10/summary.csv')
tick=pd.read_csv('Perseo_L04P11_ticker.csv',sep=';',decimal=',')
log=[];nopt=0;nscore=0
for m in areas:
    q,s,old,tt,ids,Y,original,z,trace=prepare(m);o=load('priv11/'+m+'_locked.npz')
    t=o['month'];cut=q['cut'];v=tt>=21;y=original[v];yy=Y[v];h=o['h'];aa=o['ab'];p=o['comp'];target=y==2
    assert np.array_equal(old['ids'],o['ids']) and np.array_equal(old['month'],t) and len(set(zip(t,o['ids'])))==len(t)
    assert np.array_equal(h[:,0],old['label'][:,0]) and np.all((h[:,0:1]==1)==(h==1))
    eq(aa[:,0],old['p'][:,0,2]/(old['p'][:,0,0]+old['p'][:,0,2]))
    ret=np.load('priv3/y'+m+'.npy')
    np.testing.assert_array_equal(y,np.select([~np.isfinite(ret),ret<=-.03,ret>=.03],[-1,0,2],default=1))
    opt=pd.read_csv('p11/choices_'+m+'.csv');stack=pd.read_csv('p11/stack_'+m+'.csv')
    for j in range(21,55):
        va=cut[tt]<=cut[j]-20;assert (tt[va]<j).all()
        for i,k in enumerate(components):
            row=opt[(opt.origin==j)&(opt.model==k)].iloc[0];g=Y[:,min(i,2)]
            idx=va&(g>=0);assert cut[tt[idx]].max()+19==row.last_label<cut[j]
            a=z[k][idx];u=g[idx];w=1/np.bincount(tt[idx])[tt[idx]]
            losses=[np.average(np.logaddexp(0,np.where(u==1,-a,a)/T),weights=w) for T in (1.,.75,1.5)]
            assert (1.,.75,1.5)[np.argmin(losses)]==row['T']
            eq(expit(z[k][tt==j]/row['T']),p[t==j-21,i]);nopt+=1
        idx=va&((original==0)|(original==2));u=(original[idx]==2);w=1/np.bincount(tt[idx])[tt[idx]];w/=w.sum()
        for i,(k,cols) in enumerate(combos.items(),1):
            row=stack[(stack.origin==j)&(stack.model==k)].iloc[0]
            x=np.column_stack([np.ones(len(tt))]+[z[c] for c in cols]);b=np.array([row.intercept]+[row[c] for c in cols])
            a=expit(x@b)
            grad=x[idx].T@(w*(a[idx]-u))+.02*np.r_[0,b[1:]]
            assert abs(grad).max()<2e-6
            def ba(th):
                return .5*(np.average(a[idx][u]>=th,weights=w[u])+np.average(a[idx][~u]<th,weights=w[~u]))
            assert max(ba(i/100) for i in range(35,66,5))-ba(row.threshold)<1.e-9
            eq(a[tt==j],aa[t==j-21,i]);pred=np.where(h[t==j-21,0]==1,1,2*(a[tt==j]>=row.threshold))
            np.testing.assert_array_equal(pred,h[t==j-21,i]);nopt+=1
    e=(y==0)|(y==2);loc=s['local'][cut[tt[v]],ids[v]]
    r=load('priv2/'+m+'.npz');bits=(r['bits'][-1]&(1<<list(r['groups']).index('A2_dec')))!=0
    for scope,mask in [('cat',y>=0),('local',loc),('extreme',e),('A2',bits&(y>=0))]:
        for i,k in enumerate(components):
            u=yy[:,min(i,2)];a=co[(co.period=='total')&(co.area==m)&(co.scope==scope)&(co.model==k)].iloc[0]
            eq(stats(mask&(u>=0),u,p[:,i]),[a.Brier,a.AUC]);nscore+=1
        for i,k in enumerate(modes):
            a=ab[(ab.period=='total')&(ab.area==m)&(ab.scope==scope)&(ab.model==k)].iloc[0]
            eq(stats(mask&e,target,aa[:,i]),[a.Brier,a.AUC])
            w=1/np.bincount(t[mask])[t[mask]];pred=h[mask,i];ev=e[mask];right=w@(ev&(pred==y[mask]))
            eq([right/(w@ev),right/(w@(pred!=1))],[a.recall,a.precision]);nscore+=1
            if scope=='cat':
                f=tick[tick.area==m];assert len(f)==len(set(o['ids'])) and f.validi.sum()==mask.sum()
                for col,n in [('colti',a.nn+a.pp),('opposti',a.np+a.pn),('persi',a.nc+a.pc),('falsi',a.cn+a.cp)]:assert f[k+'_'+col].sum()==n
                if k=='P10':
                    pre=p10[(p10.area==m)&(p10.scope=='cat')&(p10.model=='P10')].iloc[0]
                    eq([a.Brier,a.AUC,a.recall,a.precision],[pre.signBrier,pre.signAUC,pre.signedRecall,pre.signedPrecision])
    for (model,seed),d in pd.DataFrame(trace).groupby(['model','seed']):
        log.append(dict(area=m,model=model,seed=seed,epochs=len(d),updates=d.steps.iloc[-1],first=d.trainLL.iloc[0],epoch8=d.trainLL.iloc[7],last=d.trainLL.iloc[-1]))
    print(m,'verified',flush=True)
write(log,'learning')
print(nopt,'choices',nscore,'summaries',len(tick),'ticker rows')
