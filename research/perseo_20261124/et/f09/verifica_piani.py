"""Seconda implementazione del voto e del piano giornaliero. Nessun import dal simulatore."""
from pathlib import Path
import numpy as np,pandas as pd,sys
assert __debug__
L,F,U,OUT=map(Path,sys.argv[1:5]);OUT.mkdir(exist_ok=True,parents=True)
def score(v,h,mo):
    dec=[]
    for a,b in zip(mo,mo[1:]):
        ys=v[:b+1]
        age=np.argmax(ys[::-1])
        x=np.log(ys[b])-np.log(ys[a])
        y=np.log(h[b])-np.log(h[a])
        gain=1.5*x if x<0 else x
        if age>=63:gain-=.01
        if h[b]>=1.1*h[a] and y>x:gain-=y-x
        dec.append((gain,x))
    return np.array(dec)
def main(m):
    records=[]
    with np.load(F/f'{m}_mercato.npz') as z:days=z['days']
    mm=days.astype('datetime64[M]')
    mo=np.r_[0,np.flatnonzero(mm[1:]!=mm[:-1])+1]
    assert len(mo)==83
    signal=pd.read_csv(L/f'{m}_decisioni.csv')
    using=pd.read_csv(U/f'{m}_decisioni.csv')
    with np.load(F/f'{m}_piani.npz') as old,np.load(U/f'{m}_piani.npz') as p,np.load(U/f'{m}_pesi.npz') as weights,np.load(L/f'{m}_nav.npz') as reference,np.load(U/f'{m}_nav.npz') as nav:
        for g in signal.gruppo.unique():
            a=signal[signal.gruppo==g].sort_values('t');b=using[using.gruppo==g].sort_values('t')
            assert len(a)==len(b)==82
            src=[(reference if k in 'HL' else nav)[f'lungo_{g}_c1_{k}'] for k in 'HLPQ']
            ages=np.array([np.argmax(src[0][:i][::-1]) if i else 0 for i in mo[:-1]])
            st=ages>=63
            np.testing.assert_array_equal(ages,b.eta)
            l=a.I_L.to_numpy()>0
            signal63=a.mercato63.to_numpy()
            state=np.c_[st,signal63>0,l]
            scores=np.array([score(y,src[0],mo) for y in src])
            errors=[];validations=[];delay=[]
            for t,day in enumerate(mo[:-1]):
                used=[i for i in range(t) if day-mo[i+1]>=5]
                vote=np.zeros((4,2));w=np.zeros(82)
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
                validations.append([pick(range(4),0),pick(range(4),1),pick((0,1,3),0)])
            assert max(errors)<1.e-11
            np.testing.assert_array_equal(validations,weights[g+'_scelte'])
            np.testing.assert_array_equal(np.array(list('HLPQ'))[np.array(validations)],b[['Z','Y','X']].to_numpy())
            ids=old[g+'_H_ids'];bw=old[g+'_H_w'];nh=len(ids)
            month=np.minimum(np.searchsorted(mo,np.arange(nh),side='right')-1,81)
            # Ricostruzione delle alternative a partire dalla previsione mensile e dall'uscente.
            plans={};q=np.tile([1.,0.],(nh,1))
            plans['H']=(ids,bw,q)
            with np.load(U/f'{m}_{g}_fit.npz') as z:fit=dict(z)
            for k,letter in enumerate('BMU'):
                rep=ids.copy();pair=ids.copy();equal=bw.copy()
                for r,h in enumerate(fit['h']):
                    end=fit['h'][r+1] if r+1<len(fit['t']) else nh
                    sl=slice(h,end);i,j=fit['ends'][r:r+2]
                    vals=fit['score'][i:j,k];univ=fit['ids'][i:j];top=univ[np.argmax(vals)]
                    saved=fit['coppie'][r,k];assert saved[0]==top
                    pair[sl]=saved;equal[sl]=.5
                    for day in range(h,end):
                        x,y=ids[day];wa,wb=bw[day]
                        if top in (x,y) or wb<=0 or wa<wb:continue
                        pos=np.searchsorted(univ,y)
                        if pos<len(univ) and univ[pos]==y and vals.max()>vals[pos]:rep[day,1]=top
                plans['H'+letter]=(rep,bw,q)
                if letter=='B':plans['B']=(pair,equal,q)
            ql=a[['H_L','I_L']].to_numpy()[month];qq=ql.copy()
            qq[(st&(signal63<=0))[month]]=[.5,0]
            pp=ids.copy();pp[st[month]]=plans['HB'][0][st[month]]
            plans['L']=(ids,bw,ql);plans['P']=(pp,bw,q);plans['Q']=(ids,bw,qq)
            for j,k in enumerate('ZYX'):
                result=[x.copy() for x in plans['H']]
                for t,r in enumerate(validations):
                    jj=month==t
                    for x,y in zip(result,plans['HLPQ'[r[j]]]):x[jj]=y[jj]
                plans[k]=result
            for k in ['B','HB','HM','HU','P','Q','Z','Y','X']:
                for key,val in zip(('ids','w','q'),plans[k]):
                    np.testing.assert_array_equal(val,p[g+'_'+k+'_'+key])
            records.append(dict(area=m,gruppo=g,revisioni=len(b),scelte=3*len(b),vincolate=(b.n<12).sum(),piani=9*nh,
                          attesa_min=min(delay),scarto_massimo=max(errors),errori=0))
    assert len(records)==31
    pd.DataFrame(records).to_csv(OUT/f'verifica_piani_{m}.csv',index=False)
    print(m,len(records),max(r['scarto_massimo'] for r in records),flush=True)
for m in sys.argv[5:] or ['TR','USA','EU']:main(m)
