"""F02. Graduatorie emesse, scelta per posizione ed elaborazione ex novo dei segnali di conto."""
from pathlib import Path
import numpy as np,pandas as pd,sys,os,time
from scipy.stats import rankdata
root=Path.cwd()
sys.path.insert(0,str(root/'W31'))
import avvio as a
from avvio import C,K,AA,U,M,A,P,groups,model
Q=root/'F02/privato'
models=['R','RA','L','LA','PRIMO','SECONDO','DUE']
def pick(cand,other):return np.where(cand[:,:,0]!=other,cand[:,:,0],cand[:,:,1])
def choose(pred,l,offset,n):
    t=pred['audit'][:n,1].astype(int)
    book=[];log=[];hist=[[] for _ in range(3)];pending=[]
    for i,day in enumerate(t):
        while pending and pending[0][0]+26<=day:
            h,choices,ids=pending.pop(0)
            assert h+21<=day-5
            z=l[h+offset+21,ids]-l[h+offset,ids]
            score=np.full(l.shape[1],np.nan)
            ok=np.isfinite(z);score[ids[ok]]=P.ranking.rank(z[ok])
            for j,v in enumerate(choices):hist[j].append((h+21,score[v]))
        prev=pred['top'][i];fixed=prev[0]
        def winner(j):
            if not hist[j]:return np.zeros(3,int),np.zeros(3,int)
            y=np.stack([value for h,value in hist[j][-36:]])
            common=np.isfinite(y).all(1);cnt=common.sum(0)
            r=np.where(common[:,None,:],y,0.).sum(0)/np.maximum(cnt,1)
            return np.where(cnt>=12,r.argmax(0),0),cnt
        use=[];kount=[]
        for j in range(3):
            use0,nobs=winner(j);use.append(use0);kount.append(nobs)
        one=pick(prev,fixed[:,1])
        two=pick(prev,fixed[:,0])
        first=one[use[0],np.arange(3)]
        second=two[use[1],np.arange(3)]
        after=pick(prev,first)
        together=after[use[2],np.arange(3)]
        comb=[np.c_[first,fixed[:,1]],np.c_[fixed[:,0],second],np.c_[first,together]]
        allpairs=np.concatenate([prev,comb])
        assert (allpairs[:,:,0]!=allpairs[:,:,1]).all() and pred['keep'][allpairs].all()
        book.append(allpairs)
        ids=pred['ids'][slice(*pred['ends'][i:i+2])]
        pending.append((day,(one,two,after),ids))
        log.append([day,hist[0][-1][0] if hist[0] else -1,*np.ravel(use),*np.ravel(kount)])
    return np.array(book),np.array(log)
def local(b,l,offset,pairs):
    est=[];labels=[];last=b['mo'][-1]
    for i,day in enumerate(b['audit'][:,1].astype(int)):
        h=day+offset
        sl=slice(*b['ends'][i:i+2]);ids=b['ids'][sl];x=b['scores'][sl]
        y=l[h+21]-l[h] if day+21<last else np.full(l.shape[1],np.nan)
        labels.append(np.expm1(y[pairs[i,:,0,:]]))
        y=y[ids];ok=np.isfinite(y);r=np.expm1(y[ok]);fields=[]
        for score in x.T:
            if len(r)<10:fields.append([np.nan]*12);continue
            f=score[ok];q=rankdata(f);bins=np.array_split(np.argsort(-f,kind='stable'),10)
            fields.append([np.corrcoef(f,r)[0,1],np.corrcoef(q,rankdata(r))[0,1],*[np.mean(r[k]) for k in bins]])
        est.append(fields)
    return dict(local=labels,ic=est)
def build(m,p,pred,first):
    z=model.market(m);lib=C.getlib(m,p,pred)
    raw=A.assembly(m,z,p);w=A.vote(raw)['D'];pre=raw[:first,9:]
    w[:first,:9]=0.;w[:first,9:]=a.distinct(pre)
    assert not np.any(lib[1][:9,:first])
    v=A.finalvote(lib,w,z.cash,C.ensemble(lib,z.cash)[2:])
    return a.banda(a.layers(v,1,0,True),0)
def job(g):
    st=time.time()
    pp,pred=a.select(g);K.s11(g,pred)
    for m in M:
        with np.load(Q/f'pred_{g}_{m}.npz') as ar:b=dict(ar)
        v=pp[m];ix=v['I'];mo=b['mo'];cut=mo[48];n=int((ix<cut).sum());keep=b['keep']
        np.testing.assert_equal(ix,b['audit'][:,1]);np.testing.assert_equal(keep,U[f'{g}_{m}_B'])
        _,l,_,o=C.raw[m]
        pairs,log=choose(b,l,o,len(ix))
        small={k:b[k][:n] for k in ['audit','top']};small.update(keep=keep,ends=b['ends'][:n+1],ids=b['ids'][:b['ends'][n]])
        pairs0,log0=choose(small,l[:o+cut],o,n)
        np.testing.assert_equal(pairs0,pairs[:n]);np.testing.assert_equal(log0,log[:n])
        assert np.all((log[:,1]<0)|(log[:,1]<=ix-5))
        plans=[]
        for j in range(7):
            pl=build(m,dict(v,pair=np.ascontiguousarray(pairs[:,j])),pred,ix[0])
            assert np.r_[keep,True,True][pl[0]].all()
            # Sostituzione dell'intera graduatoria successiva al taglio.
            perm=pairs[:,j].copy();perm[n:]=pairs[n:,(j+1)%7,:,::-1]
            short=build(m,dict(v,pair=perm),pred,ix[0])
            for x,y in zip(pl,short):np.testing.assert_equal(x[:cut],y[:cut])
            plans.append(pl)
        with np.load(root/f'W31/privato/seg_{g}_{m}.npz') as ref:
            for k,x in zip(A.fields,plans[0]):np.testing.assert_equal(x,ref['BP_'+k])
            np.testing.assert_equal(keep,ref['keep']);np.testing.assert_equal(b['days'],ref['dates'])
        data={k:np.stack(x) for k,x in zip(A.fields,zip(*plans))}
        np.savez_compressed(Q/f'seg_{g}_{m}.npz',**data,**local(b,l,o,pairs),pairs=pairs,log=log,mo=mo,days=b['days'],keep=keep,ix=ix)
        print(g,m,'identico BP',len(ix),len(plans),round(time.time()-st,1),flush=True)
if __name__=='__main__':
    a.setup()
    with a.mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:pool.map(job,sys.argv[1:] or groups,chunksize=1)
