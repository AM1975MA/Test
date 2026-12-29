"""Calcolo distinto dei piani e del selettore mensile, indipendente dal motore di esecuzione."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from contextlib import ExitStack
assert __debug__
L,F,A,U,OUT=map(Path,sys.argv[1:6]);OUT.mkdir(exist_ok=True,parents=True)
def main(m):
    records=[]
    with ExitStack() as st:
        def leggi(root,k):return st.enter_context(np.load(root/f'{m}_{k}.npz'))
        old=leggi(F,'piani');zplan=leggi(A,'piani');p=leggi(U,'piani');weights=leggi(U,'pesi')
        prev=leggi(L,'nav');znav=leggi(A,'nav');nav=leggi(U,'nav')
        days=nav['days'];mm=days.astype('datetime64[M]')
        mo=np.r_[0,np.flatnonzero(mm[1:]!=mm[:-1])+1]
        assert len(mo)==83
        signal=pd.read_csv(U/f'{m}_settimane.csv')
        using=pd.read_csv(U/f'{m}_decisioni.csv')
        for g in signal.gruppo.unique():
            a=signal[signal.gruppo==g].sort_values('h')
            b=using[using.gruppo==g].sort_values('t')
            src=[(prev if k=='H' else znav if k=='Z' else nav)[f'lungo_{g}_c1_{k}'] for k in 'HZJGE']
            market=prev[f'lungo_{g}_c1_I'];h=src[0]
            state=[];scores=np.zeros((5,82,2))
            for t,(left,right) in enumerate(zip(mo,mo[1:])):
                j=left-1
                def behind(n):return j>=n and h[j]/h[j-n]<market[j]/market[j-n]
                state.append([j>=63 and market[j]>market[j-63],behind(63),behind(21),left>0 and np.argmax(h[:left][::-1])>=63])
                feats=[np.log(v[right])-np.log(v[left]) for v in src]
                for i,x in enumerate(feats):
                    missed=max(0.,max(feats[:2])-x)
                    if h[right]/h[left]>=1.1:missed+=max(0.,feats[0]-x)
                    scores[i,t]=[x-missed,x]
            np.testing.assert_array_equal(state,b[['positivo','dietro63','dietro21','stallo']].to_numpy())
            errors=[];validations=[];delay=[]
            for t,day in enumerate(mo[:-1]):
                used=[i for i in range(t) if day-mo[i+1]>=5]
                vote=np.zeros((5,2));w=np.zeros(82)
                if used:
                    decay=2.**((np.array(used)-t)/12)
                    for i,k in zip(used,decay):
                        mismatches=sum(x!=y for x,y in zip(state[i],state[t]))
                        w[i]=(1/len(used)+k/decay.sum())/(2**mismatches)
                    w=w/sum(w)
                    delay.append(day-mo[used[-1]+1])
                    vote=np.einsum('ijk,j->ik',scores[:,used],w[used])
                errors.append(max(abs(w-weights[g+'_pesi'][t])))
                tab=weights[g+'_stime'][t]
                assert tab[0]==len(used) and tab[1]==(mo[used[-1]+1] if used else -1)
                errors.append(abs(vote.T.ravel()-tab[2:]).max())
                def pick(candidates,col):
                    if len(used)<12:return 1
                    hi=max(vote[i,col] for i in candidates)
                    return next(i for i in candidates if hi-vote[i,col]<=1e-12)
                ids=[1,0,2,3,4]
                validations.append([pick(ids,0),pick(ids,1),pick(ids[:-1],0),pick(ids[:-2],0)])
            assert max(errors)<1.e-11
            np.testing.assert_array_equal(validations,weights[g+'_scelte'])
            np.testing.assert_array_equal(np.array(list('HZJGE'))[np.array(validations)],b[list('FNKV')].to_numpy())
            ids=old[g+'_H_ids'];bw=old[g+'_H_w'];nh=len(ids)
            plans={'H':(ids,bw,np.tile([1.,0.],(nh,1)))}
            zid,w,q=[zplan[g+'_Z_'+k] for k in ('ids','w','q')]
            plans['Z']=(zid,w,q)
            jq=q.copy();activations=0
            for t,(left,right) in enumerate(zip(mo,mo[1:])):
                if all(state[t][:3]) and sum(q[left])==1:
                    jq[left:right]=[.5,.5] if q[left,1]==0 else [.25,.75]
                    activations+=1
            assert activations==b.sostegno.sum()
            # L'ultima apertura è il solo saldo finale. Nella matrice della quota
            # di partenza resta l'ultima decisione mensile, senza invio di ordini.
            if all(state[-1][:3]) and sum(q[mo[-2]])==1:
                jq[-1]=[.5,.5] if q[-1,1]==0 else [.25,.75]
            plans['J']=(zid,w,jq)
            marks=set(a.h[a.segnale==1]);unusual=set(a.h[a.extra==1])
            for k in 'GDRE':
                x=(q if k=='R' else jq).copy()
                for left,right in zip(mo,mo[1:]):
                    value=x[left,1]
                    if value==0:continue
                    for day in range(left,right):
                        if day in marks or (k=='E' and day in unusual):
                            value=0 if k=='D' else max(0,value-.25)
                        x[day]=[1-value,value]
                plans[k]=(zid,w,x)
            for i,k in enumerate('FNKV'):
                result=[x.copy() for x in plans['H']]
                for t,r in enumerate(validations):
                    jj=slice(mo[t],mo[t+1] if t<81 else nh)
                    for x,y in zip(result,plans['HZJGE'[r[i]]]):x[jj]=y[jj]
                plans[k]=result
            for k in 'JGDREFNKV':
                for key,val in zip(('ids','w','q'),plans[k]):
                    np.testing.assert_array_equal(val,p[g+'_'+k+'_'+key])
            records.append(dict(area=m,gruppo=g,revisioni=len(b),scelte=4*len(b),vincolate=(b.n<12).sum(),piani=9*nh,
                          attesa_min=min(delay),scarto_massimo=max(errors),errori=0))
    assert len(records)==31
    pd.DataFrame(records).to_csv(OUT/f'verifica_piani_{m}.csv',index=False)
    print(m,len(records),max(r['scarto_massimo'] for r in records),flush=True)
for m in sys.argv[6:] or ['TR','USA','EU']:main(m)
