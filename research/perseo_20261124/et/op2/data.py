from base import *
import multiprocessing as mp,os,warnings
warnings.filterwarnings('ignore',message='All-NaN slice encountered')
def measure(i,b,ids):
    # Nessuna esclusione sulla base dell'esito. Acquisto a controvalore di vigilia.
    j=ids;pc=e['pc'][i,j];px=e['op'][i,j];out=e['op'][b,j]
    cash=5000*fx[i-1];rate=.0015
    def cap(t):return np.floor(.10*np.nan_to_num(np.minimum(e['med'][t,j],e['vol'][t,j])))
    want=np.floor(.95*cash/pc)
    qty=np.where(e['ok'][i,j]&(px<=pc*1.02),np.minimum(want,cap(i)),0)
    assert (qty>=0).all()
    paid=np.where(qty>0,1+qty*px*(1+rate),0.)
    assert np.all(paid<=cash+1.e-8)
    ok=(qty==0)|(e['ok'][b,j]&(qty<=cap(b)))
    dvd=e['div'][i+1:b+1,j].sum(0)
    value=np.where(qty>0,qty*(out*(1-rate)+dvd)-1,0.)
    ret=((cash-paid+value)/cash*fx[i]/fx[b]-1)*100
    assert np.isfinite(ret).all()
    return ret,qty>0,ok,qty,want
def past(t,c,div,turn,pc,med,fx):
    p=c[t-63:t+1];v=div[t-63:t+1];r=(p[1:]+v[1:])/p[:-1]-1
    adv=turn[t-20:t+1].mean(0)
    price=pc[t+1];cap=med[t+1];target=np.floor(.95*5000*fx[t]/price)
    ok=(np.isfinite(r).sum(0)>=60)&np.isfinite(c[t])&(np.isnat(listing)|(listing<=d[t].to_datetime64()))&(target>=1)&(np.floor(cap*.10)>=target)
    j=np.flatnonzero(ok)
    r=r[:,j];rr=np.nan_to_num(r)
    logr=np.log1p(rr)
    vol=np.nanstd(r[-21:],axis=0,ddof=1)*np.sqrt(21)*100
    x=rr[-21:]-rr[-21:].mean(0)
    x/=np.maximum(np.linalg.norm(x,axis=0),1e-12)
    z=np.exp(logr.cumsum(0));dd=(z/np.maximum.accumulate(np.maximum(1,z),axis=0)-1).min(0)
    f=np.stack([logr[-n:].sum(0) for n in (5,21,63)]+[(rr[-n:]>0).mean(0) for n in (5,21,63)]+[vol,np.nanstd(r,axis=0),adv[j],dd],axis=1)
    return j,f,x,adv[j]
def prepare(g):
    mask=masks[g];states=[];monthly=[]
    for t,(idx,f,x,adv) in arrays.items():
        valid=np.flatnonzero(mask[idx]);gr=groups[idx[valid]]
        ii=np.lexsort((idx[valid],-adv[valid],gr));sl=valid[ii[np.r_[True,np.diff(gr[ii])!=0]]] if len(ii) else ii
        j=idx[sl];n=len(j)
        if n<2:
            if t in anchors:monthly.append(dict(t=t,n=n))
            continue
        a=f[sl];z=x[:,sl];corr=(z.sum(1)@z-(z*z).sum(0))/(n-1)
        state=np.array([np.median(a[:,0]),np.std(a[:,0]),np.median(a[:,6]),corr.mean()])
        if t in weekly:states.append(np.r_[t,state])
        if t not in anchors:continue
        i=t+1;b=anchors[t]
        X=rank(np.column_stack([a,corr]))
        r,entered,exitok,qty,want=measure(i,b,j)
        assert np.isfinite(X).all() and np.isfinite(state).all() and (state[2]>0)
        y=rank(r)
        monthly.append(dict(t=t,n=n,i=i,b=b,j=j,state=state,X=X,y=y,r=r,entered=entered,ok=exitok,qty=qty,want=want))
    weeks=np.array(states);dic={'weeks':weeks};rows=[]
    for h,v in enumerate(monthly):
        t=v['t'];n=v['n'];i=t+1
        rows.append(dict(area=m,gruppo=g,mese=d[i].strftime('%Y-%m'),t=t,n=n,settimane=int((weeks[:,0]<t).sum()),maturati=sum(1 for u in monthly[:h] if u['n']>=2 and u['b']<=t)))
        for k,a in v.items():dic[f'{h}_{k}']=a
    dic['nmonths']=len(monthly)
    np.savez_compressed(P/'panel'/f'{key(m,g)}.npz',**dic)
    return rows
if __name__=='__main__':
    (P/'panel').mkdir(exist_ok=True)
    records=[];checks=[]
    for m in AREAS:
        e,d,names,fx=loadmk(m)
        c,div,turn,u=inputs(m,d,names)
        groups=u.gruppo17.to_numpy();listing=pd.to_datetime(u.listing,errors='coerce').to_numpy()
        masks={g:(np.ones(len(names),bool) if g=='FULL' else u[g].to_numpy(bool)) for g in G}
        for k in range(1,16):assert (masks[f'{k:02d}A']!=masks[f'{k:02d}B']).all()
        mo=e['mo'];anchors={i-1:b for i,b in zip(mo,mo[1:]) if i>=64}
        weekly=set(range(63,mo[-1]-1,5));events=sorted(weekly|set(anchors))
        arrays={t:past(t,c,div,turn,e['pc'],e['med'],fx) for t in events}
        for t in list(anchors)[::12]:
            check=past(t,c[:t+1],div[:t+1],turn[:t+1],e['pc'][:t+2],e['med'][:t+2],fx[:t+1])
            for a,b in zip(check,arrays[t]):np.testing.assert_array_equal(a,b)
            checks.append(dict(area=m,t=t,data=d[t].date(),titoli=len(check[0]),errori=0))
        with mp.get_context('fork').Pool(int(os.getenv('OP2_WORKERS','5'))) as pool:
            for rows in pool.imap(prepare,G):records+=rows
        print(m,'ok',flush=True)
        del arrays,c,turn,e,div
    save(records,'copertura');save(checks,'prefissi_dati')
