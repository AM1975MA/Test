"""F08B. Argomenti radice F06, uscita, area, dati originali e simulazioni F07."""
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
Q,L=map(Path,sys.argv[4:6])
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
def state(x,idx,mask):
    b=x[:,idx];r=np.diff(b);a=np.nanstd(r[-21:]);c=np.nanstd(r)
    mov=x[-1,mask]-x[-22,mask];f=mov[np.isfinite(mov)]
    return [int(b[-1]>b[-64]) if np.isfinite(b[-1]+b[-64]) else -1,
        int(a>c) if np.isfinite(a+c) else -1,int(np.mean(f>0)>.5) if len(f) else -1]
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
    if g=='FULL' and s=='c1' and not b:
        for t in (36,48,72):
            cut=mo[t]
            y0,o0,*_=sim(*args,cut,**cfg)
            np.testing.assert_array_equal(y0,y[:cut+1])
            np.testing.assert_array_equal(o0,o[o['day']<cut])
            controlli.append(dict(area=m,regola=name,termine=str(days[cut])[:10],saldi=len(y0),ordini=len(o0),errori=0))
    o['id']=ix[o['id']]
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
with np.load(Q/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
    k=pd.DatetimeIndex(raw['dates']).get_indexer(days);assert np.all(np.diff(k)==1)
    o=k[0];log=np.log(raw['close'][:k[-1]+1])
group=pd.read_csv(Q/'W17/privato/universo.csv',keep_default_na=False).query("market==@m")
dense=[]
for t in range(82):
    h=mo[t]+o
    snap=log[h-127:h]
    dense.append(np.isfinite(snap[-1])&(np.isfinite(np.diff(snap,axis=0)).sum(0)>=100))
def predict(states,t,navh,navf,mo):
    dates=np.flatnonzero(mo[1:t+1]+5<=mo[t])
    if not len(dates):return np.nan,np.nan,0,-1,0.
    a,b=mo[dates],mo[dates+1]
    assert b.max()+5<=mo[t]
    reg=states[dates];today=states[t]
    dist=((reg>=0)&(today>=0)&(reg!=today)).sum(1)
    raw=np.exp2(-dist);w=raw/raw.sum()
    delta=np.log(navf[b]/navf[a])-np.log(navh[b]/navh[a])
    return w@delta,(raw@np.sign(delta))/raw.sum(),len(a),b[-1],1./(w@w)
past=pd.read_csv(L/f'{m}_decisioni.csv')
weights={}
with np.load(L/f'{m}_nav.npz') as prev, np.load(L/f'{m}_ordini.npz') as oldorders:
    assert np.array_equal(days,prev['days'])
    for g in G:
        ids,w,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m][:,ix]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        keep=np.ones(len(group),bool) if g=='FULL' else group[g].to_numpy(bool)
        t0=past[past.gruppo==g].sort_values('t')
        navh,navf=[prev[key(g,'c1',k)] for k in 'HF']
        q={k:np.tile([1.,0.],(82,1)) for k in 'VKLH'}
        states=np.empty((82,4),int);W=np.zeros((82,82))
        for t in range(82):
            h=mo[t]+o
            mk,adv=misura(t,d,ids,w)
            isL=bool(mk>0 and adv<=1.e-12)
            states[t]=state(log[h-127:h],int(ix[bm]),dense[t]&keep)+[int(isL)]
            margin,sgn,count,last,eff=predict(states,t,navh,navf,mo)
            if count:
                check=predict(states[:t+1],t,navh[:mo[t]],navf[:mo[t]],mo[:t+1])
                assert (margin,sgn,count,last,eff)==check
                a=states[:count];b=states[t]
                w0=np.exp2(-((a>=0)&(b>=0)&(a!=b)).sum(1));W[t,:count]=w0/w0.sum()
            if isL:
                q['L'][t]=[.5,.5]
                if count<12 or margin>0:q['V'][t]=[.5,.5]
                if count<12 or sgn>0:q['K'][t]=[.5,.5]
            scelte.append(dict(area=m,gruppo=g,t=t,mese=str(days[mo[t]])[:10],ultimo=str(days[last])[:10] if last>=0 else '',
                attesa=mo[t]-last if last>=0 else np.nan,n=count,eff=eff,salita=states[t,0],vol=states[t,1],ampiezza=states[t,2],
                H_L=q['L'][t,0],I_L=q['L'][t,1],vantaggio_log=margin*100,segno=sgn,
                H_V=q['V'][t,0],I_V=q['V'][t,1],H_K=q['K'][t,0],I_K=q['K'][t,1]))
        np.testing.assert_array_equal(q['L'],t0[['H_L','I_L']].to_numpy())
        weights[g]=W
        for s in S:
            for b in ([0,48] if g=='FULL' else [0]):
                for name in 'VKLH':
                    kk=key(g,s,name,b)
                    run(g,s,name,q[name],b)
                    if name in 'LH':
                        np.testing.assert_array_equal(nav.pop(kk),prev[kk])
                        np.testing.assert_array_equal(orders.pop(kk),oldorders[kk])
        if g=='FULL':write('primi',stats)
        info(g,len(stats))
assert len(stats)==512 and len(nav)==len(orders)==256
write('esiti',stats);write('decisioni',scelte);write('tagli',controlli)
np.savez_compressed(U/f'{m}_pesi.npz',**weights)
np.savez_compressed(U/f'{m}_nav.npz',days=days,**nav)
np.savez_compressed(U/f'{m}_ordini.npz',**orders)
info('OK')
