"""F07. Eseguire con Python 3.12. Argomenti radice di F06, uscita, mercato."""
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
names=list('HFRPMT')
with np.load(P/f'run/{m}_piani.npz') as z:d=dict(z)
days,mo,ix,bm=d['days'],d['mo'],d['ix'],int(d['bm'])
n=len(days)
assert np.array_equal(mo,np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated()))
assert len(mo)==83 and mo[-1]==n-1
idx=np.maximum(0,mo-1)
month=np.minimum(81,np.searchsorted(mo,np.arange(n),side='right')-1)
arrays=tuple(d[k] for k in ('op','lo','pc','ok','conf','med'))+(d['div'] if m=='TR' else None,)
sim=prepara(d,arrays,d['vol'])
nav={};orders={};stats=[];scelte=[];controlli=[]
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
def vote(t,y,z):
    delta=[];market=[]
    for h in (3,6,12):
        if t>=h:
            i,j=idx[t-h],idx[t]
            assert i<j<mo[t]
            a=y[j]/y[i];b=z[j]/z[i]
            delta.append(a>b);market.append(b>1.)
    return (sum(delta)*2>len(delta),sum(market)*2>len(market)) if delta else (True,True)
def choose(t,curves):
    if t<12:return 'H',{}
    i,j=idx[max(0,t-24)],idx[t]
    assert i<j<mo[t]
    sc={}
    for k in names:
        z=np.log(curves[k][i:j+1])
        sc[k]=z[-1]-z[0]-(np.maximum.accumulate(z)-z).max()
    return next(k for k in names if sc[k]>=max(sc.values())-1.e-12),sc
def misura(t,d,ids,w,lunghezza=63):
    r=mo[t];v=r-1;u=v-lunghezza
    if u<0:return np.nan,np.nan
    def rend(j):
        if not (d['ok'][u,j] and d['ok'][v,j] and d['op'][u,j]>0 and d['op'][v,j]>0):return np.nan
        return (d['op'][v,j]+d['div'][u+1:v+1,j].sum())/d['op'][u,j]-1
    mercato=rend(bm)
    idx=w[r]>0
    if not idx.any():return mercato,np.nan
    ret=[rend(int(j)) for j in ids[r,idx]]
    return mercato,np.average(ret,weights=w[r,idx])-mercato
def run(g,s,name,quotas,b=0):
    kk=key(g,s,name,b)
    lag,volume,bp,slip=S[s]
    args=(m,ids,w,mode,dist,cp,mo[b])
    cfg=dict(lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=quotas[month],bm=bm)
    y,o,logs,c=sim(*args,mo[-1],**cfg)
    assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6
    assert y[0]==10000 and y.min()>0 and (o['day']<mo[-1]).all()
    if name=='I':
        assert (o['id']==bm).all() and (o['qty']>0).all() and len(o)>0
    if g=='FULL' and s=='c1' and not b:
        for t in (36,48,72):
            cut=mo[t]
            y0,o0,*_=sim(*args,cut,**cfg)
            np.testing.assert_array_equal(y0,y[:cut+1])
            np.testing.assert_array_equal(o0,o[o['day']<cut])
            controlli.append(dict(area=m,regola=name,termine=str(days[cut])[:10],saldi=len(y0),ordini=len(o0),errori=0))
    o['id']=ix[o['id']]
    if name=='H':
        old=('lungo' if not b else 'breve')+'_'+g+'_'+s+'_H_EJ'
        np.testing.assert_array_equal(refy[old],y)
        np.testing.assert_array_equal(refo[old],o)
    nav[kk]=y;orders[kk]=o
    rec=dict(area=m,chiave=kk,gruppo=g,periodo='lungo' if not b else 'breve',scenario=s,regola=name,**metric(y,days[mo[b]:]),
             ordini=len(o),costi=o['fee'].sum(),stop=int(o['stop'].sum()),pesi_attivi=100*quotas[b:,0].mean(),pesi_indice=100*quotas[b:,1].mean(),cambi=int((np.diff(quotas[b:],axis=0)!=0).any(1).sum()),incroci=c['incroci'],oltre_due=c['extra_due'],aperti=logs[5])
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
        ids,w,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m][:,ix]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        qs={k:np.tile([1.,0.],(82,1)) for k in 'HIFRPMTNLVDCABQS'}
        qs['I'][:]=[0.,1.];qs['F'][:]=[.5,.5]
        for s in S:
            run(g,s,'H',qs['H'])
            if g=='FULL':run(g,s,'I',qs['I'])
            else:
                kk=key(g,s,'I');k=key('FULL',s,'I')
                nav[kk]=nav[k];orders[kk]=orders[k]
                stats.append(dict(by_index[k],gruppo=g,chiave=kk))
        h=nav[key(g,'c1','H')];i=nav[key(g,'c1','I')]
        records=[]
        for t in range(82):
            strong,positive=vote(t,h,i)
            assert vote(t,h[:mo[t]],i[:mo[t]])==(strong,positive)
            if not strong:
                qs['R'][t]=[0,1];qs['P'][t]=[.5,.5];qs['M'][t]=[.5,.5 if positive else 0]
            if not positive:qs['T'][t]=[.5,0]
            mk,adv=misura(t,d,ids,w)
            if mk>0 and adv<=1e-12:
                qs['L'][t]=[.5,.5];qs['D'][t]=[0.,1.]
                if adv<-.0072:qs['A'][t]=[.5,.5]
            if mk<=0:qs['V'][t]=[.5,0]
            qs['C'][t]=qs['V'][t] if mk<=0 else qs['L'][t]
            extra={}
            for q,name in [(42,'B'),(84,'Q')]:
                a,b=misura(t,d,ids,w,q)
                if a>0 and b<=1e-12:qs[name][t]=[.5,.5]
                extra['mercato'+str(q)]=a;extra['vantaggio'+str(q)]=b
            if not strong:qs['S'][t]=qs['L'][t]
            records.append(dict(area=m,gruppo=g,t=t,**extra,mercato63=mk,vantaggio=adv,mese=str(days[mo[t]])[:10],ultimo_dato=str(days[idx[t]])[:10] if t>0 else '',taglio=str(days[idx[t]])[:10] if t>=3 else '',forte=strong,positivo=positive))
        for z in names[1:]+list('LVDCABQS'):run(g,'c1',z,qs[z])
        curves={z:nav[key(g,'c1',z)] for z in names}
        for t,r in enumerate(records):
            k,sc=choose(t,curves)
            assert (k,sc)==choose(t,{z:u[:mo[t]] for z,u in curves.items()})
            qs['N'][t]=qs[k][t]
            r.update(scelta=k,**{'score_'+z:v for z,v in sc.items()})
            for z in qs:r['H_'+z],r['I_'+z]=qs[z][t]
        scelte.extend(records)
        run(g,'c1','N',qs['N'])
        for s in list(S)[1:]:
            for z in 'FRPMTNLVDCABQS':run(g,s,z,qs[z])
        if g=='FULL':
            for s in S:
                for z in qs:run(g,s,z,qs[z],48)
            by_index={v['chiave']:v for v in stats}

        info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==2048
assert len(controlli)==48
write('esiti',stats);write('decisioni',scelte);write('tagli',controlli)
np.savez_compressed(U/f'{m}_nav.npz',days=days,**nav)
np.savez_compressed(U/f'{m}_ordini.npz',**orders)
info('OK')
