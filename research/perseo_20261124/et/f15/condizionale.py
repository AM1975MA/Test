"""F15. Analisi supplementare registrata dopo la diagnosi della prova iniziale."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from segnali import calendario,obiettivi,OBI
from criteri import G
assert __debug__
ARM='abcdefghijk'
def fit(days,Z,I,H,x,s):
    h=calendario(days)
    assert len(x)==len(s)==len(h)
    weak=x[:,6]<-.5;n=len(h)
    last=np.full(n,-1);size=np.zeros(n,int);nval=size.copy();tot=size.copy()
    p=np.full((n,4,9),np.nan);mse=p.copy()
    target=np.full((n,9),np.nan);pred=target.copy();base=target.copy()
    sel=np.full((n,9),-1);freq=np.full(n,np.nan);end=h+22;start=0
    for j,d in enumerate(h):
        stop=np.searchsorted(end,d-5,'right')
        if stop>start:
            assert end[stop-1]<=d-5
            target[start:stop]=obiettivi(Z[:d-4],I[:d-4],H[:d-4],h[start:stop],s[start:stop])
            start=stop
        tot[j]=stop
        if not weak[j] or stop<26:continue
        freq[j]=target[:stop,0].mean()
        k=np.flatnonzero(weak[:stop]);size[j]=len(k)
        if len(k):last[j]=end[k[-1]]
        if len(k)<4:continue
        u=target[k];avg=base[j]=u.mean(0)
        dif=np.square(x[k]-x[j])
        dist=.5*(dif[:,:15].mean(1)+dif[:,15:].mean(1))
        sim=np.exp2(-2*dist);rec=np.exp2((k-j)/26.)
        for r,w in enumerate([np.ones(len(k)),rec,sim,rec*sim]):
            p[j,r]=np.average(u,axis=0,weights=w)
        val=k[np.isfinite(p[k,0,0])][-26:];nval[j]=len(val)
        if len(val):mse[j]=np.mean(np.square(p[val]-target[val,None,:]),axis=0)
        if len(val)<6:pred[j]=p[j].mean(0)
        else:
            c=mse[j];sel[j]=(c<=c.min(0)+1.e-12).argmax(0)
            pred[j]=p[j,sel[j],np.arange(9)]
    return dict(h=h,x=x,s=s,p=p,mse=mse,pred=pred,base=base,scelta=sel,frequenza=freq,n=tot,n_deboli=size,nval=nval,ultimo=last)
def flags(db):
    p,b=db['pred'],db['base'];x=db['x']
    weak=(x[:,6]<-.5)&(db['n']>=26)
    up=x[:,0]>0
    veto=(up&(p[:,3]>=b[:,3]-1.e-12))|((x[:,10]>0)&(p[:,4]>b[:,4]+1.e-12))
    A=p[:,2]>=1.;C=p[:,5]-p[:,6]>.003
    D=2*p[:,5]-p[:,6]>.003;F=2*p[:,7]-p[:,8]>.003
    risk=p[:,0]>db['frequenza']+1e-12
    acts=np.column_stack([A,A&~veto,C,D,D&~veto,F,F&~veto,A&~veto,A&risk&~veto,weak,weak&~up])
    assert not acts[~weak].any()
    return dict(zip(ARM,acts.T))
def run(L,B,T,U,m):
    audit=[];rows=[]
    with np.load(L/f'{m}_nav.npz') as ctrl,np.load(B/f'{m}_nav.npz') as ref:
        days=ctrl['days'];np.testing.assert_array_equal(days,ref['days'])
        mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        for g in G:
            H,I=[ctrl[f'lungo_{g}_c1_{k}'] for k in 'HI'];Z=ref[f'lungo_{g}_c1_Z']
            with np.load(T/f'{m}_{g}_fit.npz') as db:x,s,h=db['x'],db['s'],db['h']
            z=fit(days,Z,I,H,x,s);fg=flags(z)
            np.savez_compressed(U/f'{m}_{g}_fit.npz',**z)
            y=obiettivi(Z,I,H,h,z['s']);v=z['ultimo'];gap=np.where(v>=0,h-v,99999);assert gap.min()>=5
            cuts=0
            if g=='FULL':
                for c in [36,48,72]:
                    stop=mo[c]+1;ni=len(calendario(days[:stop]))
                    short=fit(days[:stop],Z[:stop],I[:stop],H[:stop],x[:ni],s[:ni])
                    for k,u in short.items():np.testing.assert_array_equal(u,z[k][:len(u)])
                    cuts+=1
            ready=np.isfinite(z['pred'][:,0])
            audit.append(dict(area=m,gruppo=g,revisioni=len(h),emesse=ready.sum(),valutabili=(ready&np.isfinite(y[:,0])).sum(),
               margine=gap.min(),prima=str(days[h[ready][0]])[:10],tagli=cuts))
            for i in np.flatnonzero(fg['j']):
                a=dict(area=m,gruppo=g,t=int(np.searchsorted(mo,h[i],'right')-1),apertura=h[i],giorno=str(days[h[i]])[:10],
                   ultimo=z['ultimo'][i],n=z['n'][i],n_deboli=z['n_deboli'][i],fino=h[i]+22,**{k:int(vv[i]) for k,vv in fg.items()})
                for k,r in [('esito',y),('p',z['pred']),('base',z['base']),('scelta',z['scelta'])]:
                    for u,col in enumerate(OBI):a[k+'_'+col]=r[i,u]
                if h[i]+22<len(Z):
                    for lab,val in [('Z',Z),('I',I),('H',H)]:a['r5_'+lab]=val[h[i]+6]/val[h[i]+1]-1
                rows.append(a)
    for k,data in [('audit',audit),('previsioni',rows)]:pd.DataFrame(data).to_csv(U/f'{m}_{k}.csv',index=False,float_format='%.15g')
    print(m,'OK',flush=True)
if __name__=='__main__':
    L,B,T,U=map(Path,sys.argv[1:5]);U.mkdir(exist_ok=True,parents=True)
    for m in sys.argv[5:] or ['TR','USA','EU']:run(L,B,T,U,m)
