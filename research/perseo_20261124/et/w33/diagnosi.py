"""Esiti letti solo a simulazioni ultimate. Osservazioni per posto e revisione, comprese sovrapposizioni."""
from confronto import *
def leggi(m):
    _,ap=prev.loadmarket(m)
    diag=[];rischio=[];at=[];check=[];med=[]
    for g in gruppi:
        with np.load(q/f'run_{g}_{m}.npz') as u:
            mo=u['mo'];end=mo[-1];ids=u['ids'];pos=u['pesi'];w=pos[1];stop=u['stop']
            val=u['v0'];late=u['v1'];dates=pd.DatetimeIndex(u['dates'])
            high=u['danger'];rel=u['rel'];rot=u['mask'];rr=u['rot'];dec=u['choice'];tmax=u['last']
        with np.load(q/f'stime_{g}_{m}.npz') as a:
            tr=a['tr'];ix=a['ix'];f=a['f'];null=a['null'];mix=a['mix'];old10=a['w32'];alt=a['cand'];slot=a['slot']
        assert np.all(tr[:,3]+5<=tr[:,0]) and np.all(tr[:,4]<=52) and np.all(tr[:,2]>=26)
        assert np.all(tr[tr[:,4]<13,5]==1) and np.all(tr[tr[:,4]>=13,5]==tr[tr[:,4]>=13,6:].argmin(1))
        assert np.all((mo[:-1]-tmax)[tmax>=0]>=18)
        # Ricalcolo dei ranghi da zero con libretto interno realmente troncato e pandas.
        for j,i in enumerate(tmax):
            if i<0:assert (dec[j]==0).all();continue
            assert i==mo[j-1]
            first=mo[max(j-37,0)]
            idx=[nomi.index(k) for k in rosa];c=[]
            for y in [val,late]:
                s=y[idx,first:i+1]
                rets=np.diff(s,axis=1)/s[:,:-1]
                ann=(s[:,-1]/s[:,0])**(365.2425/(dates[i]-dates[first]).days)-1
                dd=(1-s/np.maximum.accumulate(s,axis=1)).max(1)
                sr=rets.mean(1)/np.sqrt((np.minimum(0.,rets)**2).mean(1))
                c.append(pd.DataFrame(dict(C=ann/dd,S=sr,G=ann)).rank(ascending=False))
            z=c[0]+c[1]
            assert dec[j,0]==idx[(2*z.C+z.S).idxmin()] and dec[j,1]==idx[z.G.idxmin()]
        check.append([m,g,len(tr),int((tmax>=0).sum()*2),int((mo[:-1]-tmax)[tmax>=0].min())])
        row,col=np.nonzero((ix[:,None]+10<=end)&(w[ix]>0)&np.isfinite(mix))
        t=ix[row];l=ids[t,col]
        path=ap[t[:,None]+np.arange(11),l[:,None]]
        ok=np.isfinite(path).all(1)&(path>0).all(1)
        pre=f[row,col];bench=null[row,col]
        y=outcomes(path.T)
        # Riscontro indipendente sulla definizione di attraversamento e sulla censura.
        for j in np.flatnonzero(ok):
            v=path[j];t0=next((k for k in range(1,6) if v[k]/v[0]-1<=-.04),None)
            assert y[j,0]==int(t0 is not None)
            if t0 is not None:
                dur=next((k for k in range(1,6) if v[t0+k]>=v[0]),6)
                assert y[j,2]==(dur<=5) and y[j,3]==dur
        for a,label in enumerate(labels+['mix','w32']):
            v=y[:,min(a,4)];pr=pre[:,a] if a<5 else mix[row,col] if a==5 else old10[row,col]
            b=bench[:,min(a,4)]
            valid=np.isfinite(v+pr+b)
            e=pr[valid]-v[valid];h=b[valid]-v[valid]
            scale=100 if a in (1,4,5,6) else 1
            err=lambda x:np.mean(x**2) if a in (0,2) else np.sqrt(np.mean(x**2))*scale
            diag.append([m,g,label,len(e),np.mean(pr[valid])*scale,np.mean(v[valid])*scale,err(e),err(h),int(err(e)<err(h)),(np.sign(pr[valid])==np.sign(v[valid])).mean() if a>=4 else np.nan])
        prob=pre[:,0];event=high[row,col];wk=mix[row,col]<np.log(1.0035)
        for label,flag in [('tutte',ok),('basso',prob<.10),('medio',(prob>=.10)&(prob<.25)),('alto',prob>=.25),('scudo',event),('riduci',event&wk),('mantenute',~(event&wk)),('relativa',rel[row,col]),('ampiezza',pre[:,1]>=.04)]:
            j=ok&flag;returns=100*np.expm1(y[j,4])
            rischio.append([m,g,label,j.sum(),100*np.mean(prob[j]),100*np.mean(y[j,0]),100*np.mean(pre[j,1]),100*np.mean(y[j,1]),int(np.nansum(y[j,0])),100*np.nanmean(y[j,2]),np.nanmean(y[j,3]),np.mean(returns),np.median(returns),np.sum(returns>0)])
        r=np.flatnonzero(rot[ix]&(ix+10<=end));t=ix[r]
        first=ids[t,slot[r]];second=rr[t,slot[r]]
        assert (first!=second).all() and (second==alt[r]).all()
        before=100*(ap[t+10,first]/ap[t,first]-1);after=100*(ap[t+10,second]/ap[t,second]-1)
        match=np.isfinite(before+after)
        at.append([m,g,len(r),match.sum(),np.mean(before[match]),np.mean(after[match]),np.sum((after[match]>before[match]+.35)&(after[match]>.35)),rot.sum()])
    return diag,rischio,at,check
if __name__=='__main__':
    with mp.get_context('fork').Pool(3) as pool:tabs=list(zip(*pool.map(leggi,aree)))
    for parts,n,key in zip(tabs,['qualita','eventi','rotazioni','audit'],[
        'area gruppo modello casi previsto esito errore errore_media batte_media segno',
        'area gruppo fascia casi prob_attesa perdita_pct calo_atteso calo_reale eventi ripresa_pct tempo media10 mediana10 rialzi',
        'area gruppo segnali validi vecchio10 nuovo10 successi sedute','area gruppo stime scelte distacco']):
        a=pd.DataFrame(sum(parts,[]),columns=key.split());save(n,a);print(n,a.shape)
