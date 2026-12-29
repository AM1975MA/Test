"""Riscontro del filtro, del segnale trasmesso e dell'attribuzione mensile."""
import sys
import numpy as np,pandas as pd
from pathlib import Path
assert __debug__
X,T,L,Z,W,D,A,O=map(Path,sys.argv[1:9]);O.mkdir(exist_ok=True,parents=True)
G=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
univ=pd.read_csv(X/'W17/privato/universo.csv')
q=[];conti=[];cop=[]
for m in ('TR','USA','EU'):
    with np.load(T/f'{m}_mercato.npz') as db:
        o,v,ok,median,mo,days=[db[j] for j in ('op','vol','ok','med','mo','days')]
    with np.load(W/f'{m}_filtro.npz') as p:
        am,score,pick=p['ammessi'],p['score'],p['picks']
    names=univ[univ.market==m]
    check=[]
    for t,b in enumerate(mo[:-1]):
        if b<64:
            assert not am[t].any() and not np.isfinite(score[t]).any() and (pick[:,t]<0).all()
            continue
        ix=np.arange(b-64,b);px=o[ix];vol=v[ix]
        good=ok[ix]&(vol>0)&np.isfinite(vol)&(px>0)&np.isfinite(px)
        money=np.sum(np.where(good,px*vol,0.)[-21:],axis=0)
        expected=(good[1:].sum(0)>=50)&good[-1]&(px[-1]<=9500)&(median[b]*.01>=1)&(money>=21e6)
        np.testing.assert_array_equal(expected,am[t])
        runs=good[:-1]&good[1:];use=expected&good[0]&good[-6]&(runs.sum(0)>=49)
        np.testing.assert_array_equal(use,np.isfinite(score[t]))
        if use.any():
            sub=px[:,use];logpx=np.log(np.where(sub>0,sub,1.))
            sig=np.nanstd(np.where(runs[:,use],np.diff(logpx,axis=0),np.nan),axis=0,ddof=1)
            val=(logpx[-1]-logpx[0]-.5*(logpx[-1]-logpx[-6]))/(np.maximum(.002,sig)*np.sqrt(63))
            np.testing.assert_allclose(val,score[t,use],atol=2.e-11,rtol=0.)
        check.append(t)
    with np.load(Z/f'{m}_piani.npz') as a,np.load(W/f'{m}_piani.npz') as f,np.load(L/f'{m}_nav.npz') as nav:
        month=np.searchsorted(mo[1:],np.arange(len(days)),side='right').clip(max=81)
        for j,g in enumerate(G):
            within=np.ones(len(names),bool) if not j else names[g].values
            for t in check:
                ids=np.where(within&am[t]&np.isfinite(score[t]))[0]
                best=sorted(ids,key=lambda i:(-score[t,i],i))[:2]
                assert np.array_equal((best+[-1,-1])[:2],pick[j,t])
            with np.load(W/f'{m}_{g}_fit.npz') as az:
                h=az['h'];pred=az['pred'];fr=az['base']
            H=nav[f'lungo_{g}_c1_H'];I=nav[f'lungo_{g}_c1_I']
            ids,w,mix=[a[g+'_Z_'+k] for k in ['ids','w','q']]
            sid=f[g+'_S_ids'];assert np.array_equal(sid[:,0],ids[:,0])
            work=ids.copy();weights={k:mix.copy() for k in 'ACDBRML'}
            for i,b in enumerate(h):
                if not np.isfinite(pred[i,0]):continue
                end=h[i+1] if i+1<len(h) else len(days)
                wk=np.arange(b,end);wk=wk[mix[wk].sum(1)==1]
                flat=pred[i,:4].argmax()==1
                risk=pred[i,4]>.5
                veto=H[b-1]>H[b-6] or pred[i,5]>fr[i,5]+1.e-12
                fade=I[b-1]>I[b-6] and I[b-1]<=I[b-22] and pred[i,6]>.50
                if flat:
                    for day in wk[w[wk,1]>0]:
                        for r in pick[j,month[day]]:
                            if r>=0 and r!=ids[day,0]:
                                work[day,1]=r
                                break
                for rule,cond in zip('CDBRML',[flat,risk,risk and not veto,fade,risk and not veto,risk and not veto]):
                    if cond:weights[rule][wk,0]-=.25
                for rule,cond in zip('AML',[flat,flat and not (risk and not veto),flat and not risk and not veto]):
                    if cond:weights[rule][wk[mix[wk,1]<.75]]+=np.array([-.25,.25])
            np.testing.assert_array_equal(work,sid)
            for k,wt in weights.items():np.testing.assert_array_equal(wt,f[g+'_'+k+'_q'])
            q.append(dict(area=m,gruppo=g,revisioni_filtro=len(check),sedute=len(days),specialisti=8,
                    secondi_diversi=(work[:,1]!=ids[:,1]).sum(),errori=0))
    events=pd.read_csv(W/f'{m}_opportunita.csv').query("gruppo=='FULL'")
    h=pd.read_csv(A/'mensili.csv').query('area==@m')
    e=events.merge(h[['t','forte','Z','P','S']],on='t').query('24<=t<47 and forte==0')
    cop.append(e[['area','mese','platea','validi','media','p10','p50','p90','positivi','Z','P','S']])
    for src,regole in [(W,'ACSDBRMLPGN'),(D,'UVWXYE')]:
        with np.load(src/f'{m}_nav.npz') as ar:
            for k in regole:
                y=ar[f'lungo_FULL_c1_{k}'][mo]
                np.testing.assert_allclose(100*(y[1:]/y[:-1]-1),h[k],rtol=0.,atol=1.e-7)
print('filtro, scelta, conti',len(q),flush=True)
pd.DataFrame(q).to_csv(O/'trasmissione.csv',index=False)
pd.concat(cop).to_csv(O/'opportunita_mensili.csv',index=False,float_format='%.10g')
