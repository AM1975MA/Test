"""F08. Ridge mensili, ciclo interno su soli risultati maturi, esportazione delle previsioni."""
import warnings,sys,time
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
assert __debug__
warnings.filterwarnings('ignore',category=RuntimeWarning,message='.*(All-NaN slice|Mean of empty slice|Degrees of freedom).*')
P,U=map(Path,sys.argv[1:3])
G=['FULL']+[f'{j:02}{side}' for j in range(1,16) for side in 'AB']
M=list('RDGCA')
# Formule della famiglia W10/W19 e proiezioni W28, con indicatori dalla sola finestra fisica.
def rank(x):
 z=rankdata(x,nan_policy='omit')
 return np.nan_to_num((z/np.nanmean(z)-1)*np.sqrt(3))
def feature(x):
 r=np.diff(x,axis=0);ok=np.isfinite(x[-1])&(np.isfinite(r).sum(0)>=100)
 z=[x[-1]-x[-1-k] for k in (5,21,63,126)]
 z+=[np.nanstd(r[-21:],0),np.nanstd(r,0),x[-1]-np.nanmax(x[-63:],0),np.nanmean(np.minimum(r,0)**2,0)**.5,np.nanmean(r[-63:]>0,0)]
 return ok,np.column_stack(z)
def allarga(hist,old):
    assert len(hist)==127
    seen=np.isfinite(hist);count=seen.sum(0)
    dense,raw=old
    ext=(seen[-1]&(count>=21)&seen[:8].any(0))&~dense
    val=raw.copy()
    if ext.any():
        good=seen[:,ext];x=hist[:,ext];t=np.arange(127)[:,None]
        first=good.argmax(0)
        pos=np.maximum.accumulate(np.where(good,t,-1),axis=0)
        ix=np.arange(ext.sum())
        prev=np.maximum(pos,first)
        prices=x[prev,ix]
        d=np.diff(prices,axis=0)/np.sqrt(np.maximum(1,np.diff(prev,axis=0)))
        d[np.diff(prev,axis=0)==0]=np.nan
        # Rendimenti per intervalli osservati. Gli estremi di decisione sono già chiusi.
        changes=[prices[-1]-prices[-1-j] for j in (5,21,63,126)]
        z=changes+[np.nanstd(d[-21:],0),np.nanstd(d,0),prices[-1]-prices[-63:].max(0),
            np.nanmean(np.minimum(d,0)**2,0)**.5,np.nanmean(np.where(np.isfinite(d[-63:]),d[-63:]>0,np.nan),0)]
        val[ext]=np.column_stack(z)
    return dense,dense|ext,val,np.where(ext,np.sqrt(count/127.),1.)
def normal(features):
    r=rankdata(features,axis=0,nan_policy='omit')
    return np.nan_to_num((r/np.nanmean(r,axis=0)-1)*np.sqrt(3))
def on_reference(features,dense):
    # La parte densa deve coincidere bit per bit con il ranking W23.
    a=features[dense];res=np.zeros_like(features)
    res[dense]=normal(a)
    for k in range(features.shape[1]):
        ref=np.sort(a[np.isfinite(a[:,k]),k])
        z=features[:,k];ok=(~dense)&np.isfinite(z)
        if len(ref) and ok.any():
            lo=ref.searchsorted(z[ok]);hi=ref.searchsorted(z[ok],'right')
            # Midrank all'interno di un gruppo pari, interpolazione negli interstizi.
            res[ok,k]=((lo+hi+1)/(len(ref)+1)-1)*np.sqrt(3)
    return res

def state(x,idx,mask):
    b=x[:,idx];r=np.diff(b);a=np.nanstd(r[-21:]);c=np.nanstd(r)
    mov=x[-1,mask]-x[-22,mask];f=mov[np.isfinite(mov)]
    return [int(b[-1]>b[-64]) if np.isfinite(b[-1]+b[-64]) else -1,
        int(a>c) if np.isfinite(a+c) else -1,int(np.mean(f>0)>.5) if len(f) else -1]
def performance(y,s):
    ok=np.isfinite(y)
    top=np.argsort(-s,axis=0,kind='stable')[:2]
    rel=rankdata(y,nan_policy='omit');rel=(2*rel-ok.sum()-1)/(ok.sum()-1)
    yy=rel[ok];xx=rankdata(s[ok],axis=0);xx-=xx.mean(0)
    ic=(yy@xx)/(np.linalg.norm(yy)*np.linalg.norm(xx,axis=0))
    return np.stack((ic,rel[top].mean(0),100*np.expm1(y[top]).mean(0),100*np.expm1(y[top[0]]),100*np.expm1(y[top[1]])),axis=1)
def train(m,g,banco,log,offset,mo,keep,bm,n=82):
    hs=mo[:n]+1
    features=[];stati=[];mature=[];gram=[];rhs=[];valid=[];voti=[]
    ws=[];co=[];pair=[];chosen=[];dates=[];used=[];segnali={};report=[];lengths=[];scor=[];ids0=[]
    nextj=0
    for t,h in enumerate(hs):
        v=h+offset
        dense,ext,raw,quality=banco[t]
        ids=np.flatnonzero(ext & keep);local=dense[ids]
        x=on_reference(raw[ids],local)
        assert np.isfinite(x).all()
        stati.append(state(log[v-127:v],bm,dense&keep))
        while nextj<t and hs[nextj]+26<=h:
            j=nextj;nextj+=1
            r=hs[j]+offset
            jids,jx=features[j]
            assert r+21<=v-5
            label=log[r+21]-log[r]
            y=label[jids];ok=np.isfinite(y);q=ok.sum()
            if q>10:
                z=jx[ok]-jx[ok].mean(0)
                mature.append(j);gram.append(z.T@z/q);rhs.append(z.T@rank(y[ok])/q)
            if j in segnali:
                a,b=segnali[j]
                scores=performance(label[a],b[:,:4])[:,:2].mean(1)
                if np.isfinite(scores).all():valid.append(j);voti.append(scores)
        features.append((ids[local],x[local]))
        if len(mature)<12:continue
        jt=np.array(mature);s=np.asarray(stati)
        use=(s[jt]>=0)&(s[t]>=0)
        diff=(use&(s[jt]!=s[t])).sum(1)
        age=(t-jt)/12
        W=np.exp2(-np.stack([np.zeros_like(age),age,diff,age+diff]))
        W/=W.sum(1,keepdims=True)
        mat=(W@np.asarray(gram).reshape(len(jt),81)).reshape(4,9,9)
        coef=np.linalg.solve(mat+.1*np.eye(9), (W@np.asarray(rhs))[...,None])[:,:,0]
        val=np.zeros(82,bool);val[valid[-12:]]=True
        if valid:assert hs[valid[-1]]+21<=h-5
        win=0
        if len(valid)>=6:
            u=np.mean(voti[-12:],axis=0)
            win=int(np.flatnonzero(u>=u.max()-1.e-12)[0])
        w=np.zeros((5,82));w[:4,jt]=W;w[4]=w[win]
        coef=np.vstack((coef,coef[win]))
        pred=(x@coef.T)*quality[ids,None]
        pred[:,4]=pred[:,win]
        leaders=ids[np.argsort(-pred,axis=0,kind='stable')[:2].T]
        assert keep[leaders].all() and np.isfinite(pred).all()
        segnali[t]=(ids,pred)
        dates.append(t);co.append(coef);ws.append(w);pair.append(leaders);used.append(val);chosen.append(win)
        lengths.append(len(ids));ids0.append(ids);scor.append(pred)
        report.append([t,h,len(jt),hs[jt[-1]]+21,h-hs[jt[-1]]-21,len(ids),val.sum(),win])
    return dict(t=np.array(dates),h=hs[dates],coef=np.array(co),pesi=np.array(ws),coppie=np.array(pair),stato=np.array(stati),
                scelta=np.array(chosen),validazione=np.array(used),audit=np.array(report),ids=np.concatenate(ids0),
                score=np.concatenate(scor),ends=np.cumsum([0]+lengths))
def run(m):
    t0=time.time()
    with np.load(U/f'{m}_mercato.npz') as z:days=z['days'];mo=z['mo'];bm=int(z['bm'])
    with np.load(P/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        k=pd.DatetimeIndex(raw['dates']).get_indexer(days);assert np.all(np.diff(k)==1)
        o=k[0];log=np.log(raw['close'][:k[-1]+1]);names=raw['names']
    groups=pd.read_csv(P/'W17/privato/universo.csv',keep_default_na=False).query("market==@m")
    np.testing.assert_array_equal(names,groups.ticker.values)
    def bank(n,l):return [allarga(x,feature(x)) for h in mo[:n]+1+o for x in [l[h-127:h]]]
    ta=bank(82,log);stats=[];ver=[];outcomes=[]
    for g in G:
        keep=np.ones(len(names),bool) if g=='FULL' else groups[g].to_numpy(bool)
        z=train(m,g,ta,log,o,mo,keep,bm)
        with np.load(P/f'F02/privato/pred_{g}_{m}.npz') as old:
            for field in ['ids','ends']:np.testing.assert_array_equal(z[field],old[field])
            np.testing.assert_array_equal(keep,old['keep'])
            np.testing.assert_array_equal(z['audit'][:,:3],old['audit'][:,:3])
            np.testing.assert_array_equal(z['audit'][:,3:5],old['audit'][:,4:6])
            np.testing.assert_array_equal(z['coppie'][:,0],old['top'][:,0,0])
            ec=abs(z['coef'][:,0]-old['beta'][:,0,:9]).max()
            ep=abs(z['score'][:,0]-old['scores'][:,0]).max()
            assert max(ec,ep)<1e-10,(m,g,ec,ep)
        tagli=0
        if g=='FULL':
            for n in [36,48,72]:
                l=log[:o+mo[n]]
                z0=train(m,g,bank(n,l),l,o,mo,keep,bm,n)
                for f,u in z0.items():np.testing.assert_array_equal(z[f][:len(u)],u,err_msg=f)
                tagli+=1
        np.savez_compressed(U/f'{m}_{g}_fit.npz',**z)
        ver.append(dict(area=m,gruppo=g,revisioni=len(z['t']),punteggi=len(z['ids']),errore_coef=ec,errore_score=ep,embargo=z['audit'][:,4].min(),tagli=tagli))
        # La valutazione esterna legge il futuro solo a previsioni esportate e congelate, mai oltre il campione.
        for r,(t,h) in enumerate(zip(z['t'],z['h'])):
            start,end=z['ends'][r:r+2]
            ix=z['ids'][start:end]
            perf=np.full((5,5),np.nan)
            if h+21<mo[-1]:
                y=log[o+h+21,ix]-log[o+h,ix]
                perf=performance(y,z['score'][start:end])
            for i,a in enumerate(M):
                one,two=z['coppie'][r,i]
                old=z['coppie'][r-1,i] if r else None
                outcomes.append(dict(area=m,gruppo=g,t=t,giorno=str(days[h])[:10],modello=a,scelta=M[z['scelta'][r]],validi=z['validazione'][r].sum(),
                    eff=1/(z['pesi'][r,i]**2).sum(),var_coef=np.linalg.norm(z['coef'][r,i]-z['coef'][r-1,i]) if r else np.nan,
                    cambio=int(set(old)!=set([one,two])) if r else np.nan,diversa_R=int(set([one,two])!=set(z['coppie'][r,0])),
                    IC=perf[i,0],qualita=perf[i,1],coppia=perf[i,2],primo=perf[i,3],secondo=perf[i,4]))
        if g=='FULL' or g.endswith('B'):print(m,g,len(z['t']),ec,ep,round(time.time()-t0,1),flush=True)
    pd.DataFrame(ver).to_csv(U/f'{m}_replica.csv',index=False)
    pd.DataFrame(outcomes).to_csv(U/f'{m}_pronostici.csv',index=False,float_format='%.12g')
if __name__=='__main__':
    for m in sys.argv[3:] or ['TR','USA','EU']:run(m)
