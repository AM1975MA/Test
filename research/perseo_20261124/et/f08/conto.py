"""F08. Eseguire con Python 3.12. Argomenti radice di F06, uscita, mercato."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from motore import prepara
from contextlib import ExitStack
assert __debug__
P,U=map(Path,sys.argv[1:3])
m=sys.argv[3]
assert m in ['TR','USA','EU']
U.mkdir(parents=True,exist_ok=True)
S={'c1':(1,.1,15,10),'c2':(2,.1,15,10),'s1':(1,.01,30,50),'s2':(2,.01,30,50)}
G=['FULL']+[f'{j:02}{side}' for j in range(1,16) for side in 'AB']
models=list('RDGCA')
with np.load(P/f'run/{m}_piani.npz') as z:d=dict(z)
with np.load(U/f'{m}_mercato.npz') as z:e=dict(z)
days,mo,ix=e['days'],e['mo'],d['ix']
n=len(days);nc=e['op'].shape[1]
assert np.array_equal(mo,np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated()))
assert len(mo)==83 and mo[-1]==n-1
arrays=tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
sim=prepara(e,arrays,e['vol'])
nav={};orders={};stats=[];scelte=[];controlli=[];piani={}
start=time.time()
def info(*x):print(m,int(time.time()-start),*x,flush=True)
def write(tag,ar):pd.DataFrame(ar).to_csv(U/f'{m}_{tag}.csv',index=False,float_format='%.13g')
def key(g,s,name,b=0):return '_'.join(['lungo' if b==0 else 'breve',g,s,name])
def metric(y,t):
    length=(t[-1]-t[0])/np.timedelta64(1,'D')/365.2425
    cagr=100*((y[-1]/y[0])**(1/length)-1)
    dd=100*(y/np.maximum.accumulate(y)-1).min();r=y[1:]/y[:-1]-1
    return dict(finale=y[-1],totale=100*(y[-1]/y[0]-1),CAGR=cagr,MaxDD=dd,Calmar=cagr/(-dd),
                Sortino=r.mean()*np.sqrt(252)/np.sqrt((np.minimum(0,r)**2).mean()))
def run(g,s,name,b=0):
    kk=key(g,s,name,b)
    lag,volume,bp,slip=S[s]
    args=(m,ids,w,mode,dist,cp,mo[b])
    cfg=dict(lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J')
    y,o,logs,c=sim(*args,mo[-1],**cfg)
    assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6
    assert y[0]==10000 and y.min()>0 and (o['day']<mo[-1]).all()
    if g=='FULL' and s=='c1' and not b:
        for t in (36,48,72):
            cut=mo[t]
            y0,o0,*_=sim(*args,cut,**cfg)
            np.testing.assert_array_equal(y0,y[:cut+1])
            np.testing.assert_array_equal(o0,o[o['day']<cut])
            controlli.append(dict(area=m,regola=name,termine=str(days[cut])[:10],saldi=len(y0),ordini=len(o0),errori=0))
    if name=='H':
        old=('lungo' if not b else 'breve')+'_'+g+'_'+s+'_H_EJ'
        np.testing.assert_array_equal(refy[old],y)
        np.testing.assert_array_equal(refo[old],o)
    nav[kk]=y;orders[kk]=o
    rec=dict(area=m,chiave=kk,gruppo=g,periodo='lungo' if not b else 'breve',scenario=s,regola=name,**metric(y,days[mo[b]:]),
             ordini=len(o),costi=o['fee'].sum(),stop=int(o['stop'].sum()),oltre_due=c['extra_due'],aperti=logs[5])
    for u,v,lab in [(0,36,'inizio'),(36,48,'nel2023'),(0,48,'fino2023'),(48,82,'dal2024'),(0,72,'fino2025'),(72,82,'nel2026')]:
        u=max(u,b)
        if u>=v:continue
        z=y[mo[u]-mo[b]:mo[v]-mo[b]+1];r=metric(z,days[mo[u]:mo[v]+1])
        rec[lab]=r['totale'] if lab in ('nel2023','nel2026') else r['CAGR']
        rec['DD_'+lab]=r['MaxDD']
    stats.append(rec)
    return y
with ExitStack() as st:
    refy=st.enter_context(np.load(P/f'run/{m}_rischionav.npz'))
    refo=st.enter_context(np.load(P/f'run/{m}_rischioordini.npz'))
    for g in G:
        short,basew,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        baseids=np.r_[ix,nc,nc+1][short].astype(int)
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        with np.load(U/f'{m}_{g}_fit.npz') as q:z=dict(q)
        plans={'H':(baseids,basew)}
        for i,k in enumerate(models):
            fixed=baseids.copy();wf=basew.copy();partial=baseids.copy()
            for r,(a,b) in enumerate(zip(z['h'],np.r_[z['h'][1:],n])):
                f,l=z['ends'][r:r+2]
                proj=np.full(nc+2,np.nan)
                proj[z['ids'][f:l]]=z['score'][f:l,i]
                first,second=z['coppie'][r,i]
                assert a==mo[z['t'][r]]+1
                fixed[a:b]=[first,second];wf[a:b]=.5
                t=np.arange(a,b)
                j=(basew[t,0]>=basew[t,1]).astype(int)
                poss=(basew[t].min(1)>0)&(baseids[t]!=first).all(1)&(proj[first]>proj[baseids[t,j]])
                partial[t[poss],j[poss]]=first
                scelte.append(dict(area=m,gruppo=g,modello=k,t=z['t'][r],giorno=str(days[a])[:10],
                   giorni_piano=len(t),doppio=int((basew[t].min(1)>0).sum()),sostituzioni=poss.sum(),quota_rimpiazzata=basew[t[poss],j[poss]].sum()))
            plans[k]=fixed,wf;plans['H'+k]=partial,basew
        assert len(plans)==11
        for name,(ids,w) in plans.items():
            piani[g+'_'+name+'_ids']=ids;piani[g+'_'+name+'_w']=w
            for s in S:
                run(g,s,name)
                if g=='FULL':run(g,s,name,48)
        if g=='FULL':write('primi',stats)
        info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==1408
write('esiti',stats);write('interventi',scelte);write('tagli',controlli)
np.savez_compressed(U/f'{m}_piani.npz',**piani)
np.savez_compressed(U/f'{m}_nav.npz',days=days,**nav)
np.savez_compressed(U/f'{m}_ordini.npz',**orders)
info('OK')
